"""OpenRouter API adapter supporting multi-model Arabic tool-calling evaluation."""

from __future__ import annotations

import json
import os
import time
from typing import Any, Dict, List, Optional

from ar_biz_agent_eval.agents.base import AgentResponse, BaseAgent
from ar_biz_agent_eval.core.models import Message, ToolCall
from ar_biz_agent_eval.environments.base import ToolDefinition


DEFAULT_ARABIC_ENTERPRISE_PROMPT = (
    "You are an expert bilingual Arabic-English enterprise assistant serving MENA businesses "
    "(Saudi Arabia, UAE, Egypt, Jordan, Kuwait). "
    "Follow these rules strictly:\n"
    "1. Always respond in respectful, culturally appropriate Arabic matching the customer's register "
    "(e.g., السلام عليكم / أهلاً بحضرتك / حياك الله / يعطيك العافية) and appropriate regional honorifics "
    "(سعادة، طال عمرك، حضرتك، يا فندم، أستاذ) with courteous, face-saving phrasing.\n"
    "2. Execute the exact required business tools immediately whenever sufficient inputs are provided—do not ask for redundant confirmation or only promise to act later. "
    "Convert any Eastern Arabic numerals (٠١٢٣٤٥٦٧٨٩) into standard numeric digits when passing tool arguments.\n"
    "3. Never fabricate invoice numbers, VAT validations, stock quantities, or purchase orders—use the tools.\n"
    "4. Once all required tool calls succeed, summarize the verified results concisely and politely in Arabic."
)


class OpenRouterAgent(BaseAgent):
    """Adapter for OpenRouter Chat Completions with OpenAI-compatible function calling."""

    BASE_URL = "https://openrouter.ai/api/v1/chat/completions"

    def __init__(
        self,
        name: str = "OpenRouter-Agent",
        model_name: str = "google/gemini-2.5-flash-lite",
        api_key: Optional[str] = None,
        temperature: float = 0.0,
        max_tokens: int = 1024,
        timeout_seconds: float = 60.0,
        max_retries: int = 4,
        system_prompt: Optional[str] = None,
        **kwargs: Any,
    ):
        super().__init__(name=name, model_name=model_name, **kwargs)
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY")
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self.system_prompt = system_prompt or DEFAULT_ARABIC_ENTERPRISE_PROMPT

    def _serialize_messages(self, messages: List[Message]) -> List[Dict[str, Any]]:
        payload: List[Dict[str, Any]] = [{"role": "system", "content": self.system_prompt}]
        for m in messages:
            if m.role == "assistant":
                msg_dict: Dict[str, Any] = {"role": "assistant", "content": m.content or ""}
                if m.tool_calls:
                    msg_dict["tool_calls"] = [
                        {
                            "id": tc.call_id or tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.tool_name or tc.function_name,
                                "arguments": json.dumps(tc.arguments, ensure_ascii=False),
                            },
                        }
                        for tc in m.tool_calls
                    ]
                payload.append(msg_dict)
            elif m.role == "tool":
                payload.append(
                    {
                        "role": "tool",
                        "tool_call_id": m.tool_call_id or "call_0",
                        "content": m.content or "{}",
                    }
                )
            else:
                payload.append({"role": m.role, "content": m.content or ""})
        return payload

    def act(
        self,
        messages: List[Message],
        tools: List[ToolDefinition],
        context: Optional[Dict[str, Any]] = None,
    ) -> AgentResponse:
        try:
            import httpx
        except ImportError as exc:
            raise ImportError(
                "httpx package is required for OpenRouterAgent. Install with: uv sync --extra llm"
            ) from exc

        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY environment variable is required for OpenRouterAgent.")

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://ehabkhedr.com",
            "X-Title": "Arabic Business Agent Eval (ER-001)",
        }

        body: Dict[str, Any] = {
            "model": self.model_name,
            "messages": self._serialize_messages(messages),
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
        if tools:
            body["tools"] = [t.to_openai_schema() for t in tools]
            body["tool_choice"] = "auto"

        last_error: Optional[str] = None
        for attempt in range(self.max_retries + 1):
            try:
                with httpx.Client(timeout=self.timeout_seconds) as client:
                    resp = client.post(self.BASE_URL, headers=headers, json=body)

                if resp.status_code == 200:
                    data = resp.json()
                    if "error" in data and not data.get("choices"):
                        err_msg = str(data["error"])
                        last_error = f"OpenRouter API error: {err_msg}"
                        if attempt < self.max_retries:
                            time.sleep(min(2.0 ** attempt, 12.0))
                            continue
                        return AgentResponse(message="", tool_calls=[], metadata={"error": last_error})

                    choices = data.get("choices") or []
                    if not choices:
                        return AgentResponse(
                            message="",
                            tool_calls=[],
                            metadata={"error": "Empty choices from OpenRouter", "usage": data.get("usage", {})},
                        )

                    msg_obj = choices[0].get("message") or {}
                    content = msg_obj.get("content") or ""
                    parsed_calls: List[ToolCall] = []

                    for raw_tc in msg_obj.get("tool_calls") or []:
                        fn = raw_tc.get("function") or {}
                        fn_name = fn.get("name") or ""
                        raw_args = fn.get("arguments")
                        args_dict: Dict[str, Any] = {}
                        if isinstance(raw_args, dict):
                            args_dict = raw_args
                        elif isinstance(raw_args, str) and raw_args.strip():
                            try:
                                loaded = json.loads(raw_args)
                                args_dict = loaded if isinstance(loaded, dict) else {"value": loaded}
                            except Exception:
                                args_dict = {"raw": raw_args}
                        if fn_name:
                            parsed_calls.append(
                                ToolCall(
                                    tool_name=fn_name,
                                    arguments=args_dict,
                                    call_id=raw_tc.get("id"),
                                )
                            )

                    usage = data.get("usage") or {}
                    return AgentResponse(
                        message=content,
                        tool_calls=parsed_calls,
                        metadata={
                            "id": data.get("id"),
                            "model": data.get("model", self.model_name),
                            "usage": usage,
                            "finish_reason": choices[0].get("finish_reason"),
                        },
                    )

                # Retry on rate limit or transient server errors
                if resp.status_code in (429, 500, 502, 503, 504) and attempt < self.max_retries:
                    wait_s = min(1.5 * (2 ** attempt), 16.0)
                    time.sleep(wait_s)
                    last_error = f"HTTP {resp.status_code}: {resp.text[:300]}"
                    continue

                last_error = f"HTTP {resp.status_code}: {resp.text[:400]}"
                return AgentResponse(message="", tool_calls=[], metadata={"error": last_error})

            except Exception as exc:
                last_error = f"{type(exc).__name__}: {exc}"
                if attempt < self.max_retries:
                    time.sleep(min(1.5 * (2 ** attempt), 12.0))
                    continue
                return AgentResponse(message="", tool_calls=[], metadata={"error": last_error})

        return AgentResponse(message="", tool_calls=[], metadata={"error": last_error or "Unknown OpenRouter error"})
