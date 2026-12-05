import copy
import time
from typing import Any, Dict, List, Optional
from ar_biz_agent_eval.agents.base import BaseAgent
from ar_biz_agent_eval.core.models import Message, SessionState, ToolCall, ToolResult
from ar_biz_agent_eval.core.scenario import Scenario
from ar_biz_agent_eval.environments.base import BaseEnvironment
from ar_biz_agent_eval.environments.business_suite import BusinessEnvironment


def _merge_initial_state(environment: BaseEnvironment, state_patch: Dict[str, Any]) -> None:
    """Merge scenario initial_state (top-level or context.initial_state) into environment.state."""
    if not state_patch or not isinstance(state_patch, dict):
        return
    for svc_or_key, payload in state_patch.items():
        if isinstance(payload, dict) and svc_or_key in ("crm", "erp", "billing", "support"):
            # Nested service block (e.g. initial_state.support.tickets / initial_state.erp.inventory)
            for k, v in payload.items():
                existing = environment.state.get(k)
                if isinstance(existing, dict) and isinstance(v, dict):
                    existing.update(copy.deepcopy(v))
                elif isinstance(existing, dict) and isinstance(v, list):
                    for item in v:
                        if isinstance(item, dict):
                            item_key = item.get("id") or item.get("sku") or item.get("ticket_id") or item.get("invoice_id")
                            if item_key:
                                existing[item_key] = copy.deepcopy(item)
                elif isinstance(existing, list) and isinstance(v, list):
                    existing.extend(copy.deepcopy(v))
                else:
                    environment.state[k] = copy.deepcopy(v)
        else:
            existing = environment.state.get(svc_or_key)
            if isinstance(existing, dict) and isinstance(payload, dict):
                existing.update(copy.deepcopy(payload))
            else:
                environment.state[svc_or_key] = copy.deepcopy(payload)


class EvaluationRunner:
    """Orchestrates multi-turn evaluation sessions between an Agent and a BusinessEnvironment."""

    def __init__(self, max_tool_iterations_per_turn: int = 5):
        self.max_tool_iterations_per_turn = max_tool_iterations_per_turn

    def run_scenario(
        self,
        scenario: Scenario,
        agent: BaseAgent,
        environment: Optional[BaseEnvironment] = None,
    ) -> SessionState:
        """Run an end-to-end evaluation session for a specific scenario."""
        if environment is None:
            environment = BusinessEnvironment()

        # Apply initial environment state from scenario.initial_state and scenario.context.initial_state
        if scenario.initial_state:
            _merge_initial_state(environment, scenario.initial_state)
        if isinstance(scenario.context, dict) and scenario.context.get("initial_state"):
            _merge_initial_state(environment, scenario.context["initial_state"])

        session = SessionState(
            scenario_id=scenario.id,
            agent_name=agent.name,
            model_name=agent.model_name,
        )
        session.metadata["usage"] = {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
            "cost": 0.0,
        }
        agent.reset()

        tools = environment.get_tools()

        for turn_idx, turn in enumerate(scenario.turns):
            # 1. User Turn
            user_msg = Message(role="user", content=turn.user_message)
            session.add_message(user_msg)

            # 2. Agent Turn Loop (allows multi-step tool calls if needed)
            turn_context = {
                "turn_index": turn_idx,
                "expected_turn": turn,
                "dialect": scenario.dialect.value,
                "domain": scenario.domain.value,
                "scenario": scenario,
                "cultural_rubric": scenario.cultural_rubric,
            }

            for iteration in range(self.max_tool_iterations_per_turn):
                start_time = time.time()
                response = agent.act(session.messages, tools, context=turn_context)
                latency = round(time.time() - start_time, 4)

                # Accumulate token usage & cost telemetry if reported
                usage = (response.metadata or {}).get("usage") or {}
                if isinstance(usage, dict):
                    u_acc = session.metadata["usage"]
                    u_acc["prompt_tokens"] += int(usage.get("prompt_tokens") or 0)
                    u_acc["completion_tokens"] += int(usage.get("completion_tokens") or 0)
                    u_acc["total_tokens"] += int(usage.get("total_tokens") or 0)
                    if usage.get("cost") is not None:
                        u_acc["cost"] += float(usage.get("cost") or 0.0)

                if (response.metadata or {}).get("error"):
                    session.metadata.setdefault("errors", []).append(response.metadata["error"])

                agent_msg = Message(
                    role="assistant",
                    content=response.message,
                    tool_calls=response.tool_calls or [],
                )
                session.add_message(agent_msg)
                session.turn_index += 1

                if not response.tool_calls:
                    # Agent concluded conversational response
                    break

                # Execute tool calls in the environment
                for tc in response.tool_calls:
                    exec_result = environment.execute_tool(tc.tool_name, tc.arguments)
                    tool_res = ToolResult(
                        tool_name=tc.tool_name,
                        arguments=tc.arguments,
                        result=exec_result.data if exec_result.success else None,
                        error=exec_result.error,
                        call_id=tc.call_id,
                        latency_seconds=latency,
                    )
                    # Note: record_tool_call already appends the role='tool' message
                    session.record_tool_call(tool_res)

                # If this was mock agent, break turn loop after executing turn's scripted tools
                if getattr(agent, "mode", None) in ("golden", "blunt_refusal", "faulty_params", "hallucinated_tool"):
                    break

        return session
