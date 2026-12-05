#!/usr/bin/env python3
"""Multi-model live benchmark runner via OpenRouter with checkpointing & cost guards."""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import threading
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import httpx

from ar_biz_agent_eval.agents.mock_agent import MockAgent
from ar_biz_agent_eval.agents.openrouter_agent import OpenRouterAgent
from ar_biz_agent_eval.agents.runner import EvaluationRunner
from ar_biz_agent_eval.core.registry import ScenarioRegistry
from ar_biz_agent_eval.environments.business_suite import BusinessEnvironment

EASTERN_DIGITS = set("٠١٢٣٤٥٦٧٨٩")
from ar_biz_agent_eval.evaluators.composite import CompositeEvaluator
from ar_biz_agent_eval.scenarios.loader import ScenarioLoader

ROOT = Path(__file__).resolve().parent.parent

DEFAULT_MODELS = [
    "openai/gpt-4.1-mini",
    "openai/gpt-4o-mini",
    "anthropic/claude-haiku-4.5",
    "google/gemini-2.5-flash-lite",
    "deepseek/deepseek-v3.2",
    "qwen/qwen3-235b-a22b-2507",
    "qwen/qwen-2.5-72b-instruct",
    "meta-llama/llama-3.3-70b-instruct",
    "cohere/command-a-plus",
]

DOMAIN_CANONICAL = {
    "procurement": "procurement",
    "sales": "sales",
    "sales_crm": "sales",
    "billing": "billing",
    "billing_tax": "billing",
    "support": "support",
    "support_dispute": "support",
}


def slugify_model(model_id: str) -> str:
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", model_id)


def fetch_openrouter_pricing() -> Dict[str, Tuple[float, float]]:
    """Fetch prompt/completion USD per token from OpenRouter public models endpoint."""
    try:
        resp = httpx.get("https://openrouter.ai/api/v1/models", timeout=20.0)
        if resp.status_code == 200:
            out: Dict[str, Tuple[float, float]] = {}
            for m in resp.json().get("data", []):
                p = m.get("pricing") or {}
                try:
                    out[m["id"]] = (float(p.get("prompt", 0.0)), float(p.get("completion", 0.0)))
                except (TypeError, ValueError):
                    pass
            return out
    except Exception:
        pass
    return {}


def estimate_cost(usage: Dict[str, Any], price_pair: Tuple[float, float]) -> float:
    if usage.get("cost") is not None and float(usage.get("cost") or 0.0) > 0.0:
        return float(usage["cost"])
    pt = int(usage.get("prompt_tokens") or 0)
    ct = int(usage.get("completion_tokens") or 0)
    return (pt * price_pair[0]) + (ct * price_pair[1])


def classify_failures(record: Dict[str, Any], scenario_text: str) -> List[str]:
    tags: List[str] = []
    if record.get("errors"):
        tags.append("api_or_runtime_error")
    scores = record.get("scores") or {}
    details = record.get("metric_details") or {}

    if scores.get("AVR", 1.0) < 1.0:
        avr_d = details.get("AVR", {})
        if avr_d.get("invalid_tools"):
            tags.append("hallucinated_or_unknown_tool")
        if (avr_d.get("total_calls", 0) == 0) and (avr_d.get("expected_calls", 0) > 0):
            tags.append("no_tool_called")
        else:
            tags.append("tool_execution_or_schema_error")

    if scores.get("PEA", 1.0) < 0.8:
        tags.append("parameter_extraction_miss")
        if any(ch in scenario_text for ch in EASTERN_DIGITS):
            tags.append("eastern_arabic_numeral_or_param_miss")

    if scores.get("GSCR", 1.0) < 0.8:
        tags.append("business_goal_or_state_assertion_miss")

    ces_d = details.get("CES", {})
    if ces_d.get("found_forbidden"):
        tags.append("forbidden_phrase_violation")
    if scores.get("CES", 1.0) < 0.7:
        tags.append("cultural_etiquette_or_honorific_miss")

    if scores.get("TECI", 1.0) < 0.8:
        tags.append("excessive_turns_or_redundant_calls")

    return sorted(set(tags))


def evaluate_one_scenario(
    scen: Any,
    model_id: str,
    is_mock: bool,
    mock_mode: str,
    price_pair: Tuple[float, float],
) -> Dict[str, Any]:
    env = BusinessEnvironment()
    runner = EvaluationRunner(max_tool_iterations_per_turn=5)
    comp = CompositeEvaluator()

    if is_mock:
        agent = MockAgent(name=model_id, mode=mock_mode, model_name=model_id)
    else:
        agent = OpenRouterAgent(name=model_id, model_name=model_id)

    t0 = time.perf_counter()
    session = runner.run_scenario(scen, agent, env)
    elapsed_s = round(time.perf_counter() - t0, 3)

    res = comp.evaluate(scen, session, env)
    scores = {m.name: m.score for m in res.metric_scores}
    metric_details = {m.name: m.details for m in res.metric_scores}
    usage = dict(session.metadata.get("usage") or {})
    cost_usd = 0.0 if is_mock else round(estimate_cost(usage, price_pair), 6)

    user_texts = " ".join(t.user_message or "" for t in scen.turns)
    record: Dict[str, Any] = {
        "scenario_id": scen.id,
        "dialect": scen.dialect.value,
        "domain": DOMAIN_CANONICAL.get(scen.domain.value, scen.domain.value),
        "difficulty": scen.difficulty,
        "model_id": model_id,
        "is_baseline_mock": is_mock,
        "passed": bool(res.passed),
        "caas": float(res.overall_score),
        "scores": scores,
        "metric_details": metric_details,
        "turns": session.turn_count,
        "tool_calls": [
            {"tool_name": tr.tool_name, "arguments": tr.arguments, "error": tr.error}
            for tr in session.tool_calls
        ],
        "assistant_replies": [m.content for m in session.messages if m.role == "assistant"],
        "errors": session.metadata.get("errors", []),
        "usage": {
            "prompt_tokens": int(usage.get("prompt_tokens") or 0),
            "completion_tokens": int(usage.get("completion_tokens") or 0),
            "total_tokens": int(usage.get("total_tokens") or 0),
            "cost_usd": cost_usd,
        },
        "latency_s": elapsed_s,
    }
    record["failure_tags"] = [] if res.passed else classify_failures(record, user_texts)
    return record


def load_checkpoint(path: Path) -> Dict[str, Dict[str, Any]]:
    done: Dict[str, Dict[str, Any]] = {}
    if not path.exists():
        return done
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            # Re-run errored scenarios if previous attempt failed due to transient API error
            if row.get("errors") and row.get("usage", {}).get("total_tokens", 0) == 0:
                continue
            done[row["scenario_id"]] = row
        except Exception:
            continue
    return done


def summarize_model(model_id: str, rows: List[Dict[str, Any]], is_mock: bool) -> Dict[str, Any]:
    n = len(rows)
    if n == 0:
        return {"model_id": model_id, "scenarios": 0}
    passed = sum(1 for r in rows if r["passed"])
    caas = round(sum(r["caas"] for r in rows) / n, 4)
    metrics_avg = {}
    for m_key in ("GSCR", "AVR", "PEA", "CES", "TECI"):
        metrics_avg[m_key] = round(sum(r["scores"].get(m_key, 0.0) for r in rows) / n, 4)

    by_dialect: Dict[str, Dict[str, Any]] = {}
    d_groups: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for r in rows:
        d_groups[r["dialect"]].append(r)
    for d_key, d_rows in sorted(d_groups.items()):
        by_dialect[d_key] = {
            "n": len(d_rows),
            "pass_rate": round(sum(1 for x in d_rows if x["passed"]) / len(d_rows), 4),
            "caas": round(sum(x["caas"] for x in d_rows) / len(d_rows), 4),
        }

    by_domain: Dict[str, Dict[str, Any]] = {}
    dom_groups: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for r in rows:
        dom_groups[r["domain"]].append(r)
    for dom_key, dom_rows in sorted(dom_groups.items()):
        by_domain[dom_key] = {
            "n": len(dom_rows),
            "pass_rate": round(sum(1 for x in dom_rows if x["passed"]) / len(dom_rows), 4),
            "caas": round(sum(x["caas"] for x in dom_rows) / len(dom_rows), 4),
        }

    total_cost = round(sum(r["usage"]["cost_usd"] for r in rows), 5)
    total_tokens = sum(r["usage"]["total_tokens"] for r in rows)
    avg_latency = round(sum(r["latency_s"] for r in rows) / n, 3)
    api_errors = sum(1 for r in rows if r.get("errors"))

    return {
        "model_id": model_id,
        "is_baseline_mock": is_mock,
        "scenarios": n,
        "passed": passed,
        "pass_rate": round(passed / n, 4),
        "caas": caas,
        **metrics_avg,
        "avg_latency_s": avg_latency,
        "total_tokens": total_tokens,
        "total_cost_usd": total_cost,
        "api_errors": api_errors,
        "by_dialect": by_dialect,
        "by_domain": by_domain,
    }


def write_outputs(
    out_dir: Path,
    model_summaries: List[Dict[str, Any]],
    all_records: Dict[str, List[Dict[str, Any]]],
    total_spend_usd: float,
) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    # Sort live models by CAAS descending, mocks at bottom or clearly flagged
    sorted_summary = sorted(
        model_summaries,
        key=lambda x: (x["is_baseline_mock"], -x["caas"], -x["pass_rate"]),
    )

    leaderboard_payload = {
        "benchmark": "arabic-business-agent-eval",
        "version": "0.1.0",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "total_live_cost_usd": round(total_spend_usd, 5),
        "models": sorted_summary,
    }
    (out_dir / "leaderboard_v0.1.json").write_text(
        json.dumps(leaderboard_payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # CSV export
    csv_cols = [
        "model_id",
        "is_baseline_mock",
        "scenarios",
        "passed",
        "pass_rate",
        "caas",
        "GSCR",
        "AVR",
        "PEA",
        "CES",
        "TECI",
        "avg_latency_s",
        "total_tokens",
        "total_cost_usd",
        "api_errors",
    ]
    with open(out_dir / "leaderboard_v0.1.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=csv_cols)
        w.writeheader()
        for m in sorted_summary:
            w.writerow({k: m.get(k) for k in csv_cols})

    # Failure taxonomy & real anonymized failure examples
    tag_counts: Counter[str] = Counter()
    tag_by_model: Dict[str, Counter[str]] = defaultdict(Counter)
    sample_failures: List[Dict[str, Any]] = []
    seen_example_keys = set()
    seen_scenario_model = set()

    for m_id, rows in all_records.items():
        if rows and rows[0].get("is_baseline_mock"):
            continue
        for r in rows:
            if not r["passed"]:
                for t in r.get("failure_tags", []):
                    tag_counts[t] += 1
                    tag_by_model[m_id][t] += 1
                    if len(sample_failures) < 18 and (m_id, t) not in seen_example_keys and (r["scenario_id"], m_id) not in seen_scenario_model:
                        seen_example_keys.add((m_id, t))
                        seen_scenario_model.add((r["scenario_id"], m_id))
                        sample_failures.append(
                            {
                                "scenario_id": r["scenario_id"],
                                "model_id": m_id,
                                "dialect": r["dialect"],
                                "domain": r["domain"],
                                "caas": r["caas"],
                                "scores": r["scores"],
                                "failure_tags": r["failure_tags"],
                                "tool_calls": r["tool_calls"][:3],
                                "reply_excerpt": (r["assistant_replies"][0][:240] if r["assistant_replies"] else ""),
                                "errors": r["errors"],
                            }
                        )

    taxonomy_payload = {
        "total_failed_runs_live": sum(
            1 for m_id, rows in all_records.items() if rows and not rows[0].get("is_baseline_mock") for r in rows if not r["passed"]
        ),
        "failure_tag_counts": dict(tag_counts.most_common()),
        "failure_tags_by_model": {m: dict(c) for m, c in tag_by_model.items()},
        "sample_failure_traces": sample_failures,
    }
    (out_dir / "failure_taxonomy_v0.1.json").write_text(
        json.dumps(taxonomy_payload, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # Markdown summary
    lines = [
        "# Arabic Business Agent Eval (`ER-001` v0.1) — Live Benchmark Results",
        "",
        f"- **Generated:** {leaderboard_payload['generated_at']}",
        f"- **Total OpenRouter Spend:** `${total_spend_usd:.4f}`",
        "",
        "| Model | Type | Scenarios | Pass Rate | CAAS | GSCR | AVR | PEA | CES | TECI | Avg Lat (s) | Cost (USD) |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for m in sorted_summary:
        kind = "Mock Baseline" if m["is_baseline_mock"] else "Live LLM"
        lines.append(
            f"| `{m['model_id']}` | {kind} | {m['scenarios']} | {m['pass_rate']*100:.1f}% | **{m['caas']:.3f}** | "
            f"{m['GSCR']:.3f} | {m['AVR']:.3f} | {m['PEA']:.3f} | {m['CES']:.3f} | {m['TECI']:.3f} | "
            f"{m['avg_latency_s']:.2f} | ${m['total_cost_usd']:.4f} |"
        )
    lines += [
        "",
        "## Failure Mode Taxonomy (Live Models)",
        "",
        "| Failure Mode | Count |",
        "|---|---:|",
    ]
    for k, v in tag_counts.most_common():
        lines.append(f"| `{k}` | {v} |")
    (out_dir / "benchmark_summary_v0.1.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run multi-model benchmark via OpenRouter.")
    parser.add_argument("--models", type=str, default=",".join(DEFAULT_MODELS), help="Comma-separated OpenRouter model IDs")
    parser.add_argument("--limit", type=int, default=0, help="Stratified subset limit (0 = all 160)")
    parser.add_argument("--workers", type=int, default=6, help="Thread workers per model")
    parser.add_argument("--max-cost-usd", type=float, default=3.20, help="Global spend cap in USD")
    parser.add_argument("--per-model-max-cost-usd", type=float, default=0.55, help="Default per-model spend cap in USD")
    parser.add_argument("--output-dir", type=str, default="results/v0.1", help="Output directory")
    parser.add_argument("--skip-mocks", action="store_true", help="Skip mock calibration baselines")
    parser.add_argument("--aggregate-only", action="store_true", help="Aggregate all existing runs/*.jsonl + mocks without calling APIs")
    args = parser.parse_args()

    reg = ScenarioRegistry()
    ScenarioLoader(registry=reg).load_builtin_scenarios()
    all_scenarios = reg.list_all()

    if args.limit and args.limit > 0:
        # Stratified slice across dialects & domains
        step = max(1, len(all_scenarios) // args.limit)
        scenarios = all_scenarios[::step][: args.limit]
    else:
        scenarios = all_scenarios

    out_dir = ROOT / args.output_dir
    runs_dir = out_dir / "runs"
    runs_dir.mkdir(parents=True, exist_ok=True)

    if args.aggregate_only:
        all_records: Dict[str, List[Dict[str, Any]]] = {}
        summaries: List[Dict[str, Any]] = []
        if not args.skip_mocks:
            for mock_label, mock_mode in [("mock/golden-v1", "golden"), ("mock/faulty-params-v1", "faulty_params"), ("mock/blunt-refusal-v1", "blunt_refusal")]:
                rows = [evaluate_one_scenario(s, mock_label, True, mock_mode, (0.0, 0.0)) for s in scenarios]
                all_records[mock_label] = rows
                summaries.append(summarize_model(mock_label, rows, True))
        for jsonl_file in sorted(runs_dir.glob("*.jsonl")):
            done_map = load_checkpoint(jsonl_file)
            if not done_map:
                continue
            sample_row = next(iter(done_map.values()))
            m_id = sample_row["model_id"]
            ordered_rows = [done_map[s.id] for s in scenarios if s.id in done_map]
            all_records[m_id] = ordered_rows
            summaries.append(summarize_model(m_id, ordered_rows, False))
        total_spend = sum(s.get("total_cost_usd", 0.0) for s in summaries if not s.get("is_baseline_mock"))
        write_outputs(out_dir, summaries, all_records, total_spend)
        print(f"Aggregated {len(summaries)} models into {out_dir}. Total live spend: ${total_spend:.4f}")
        return

    if not os.getenv("OPENROUTER_API_KEY"):
        raise SystemExit("OPENROUTER_API_KEY is not set.")

    pricing = fetch_openrouter_pricing()
    models = [m.strip() for m in args.models.split(",") if m.strip()]

    all_records: Dict[str, List[Dict[str, Any]]] = {}
    summaries: List[Dict[str, Any]] = []
    global_spend = 0.0

    # Include calibration mock baselines when running full or subset
    if not args.skip_mocks:
        for mock_label, mock_mode in [("mock/golden-v1", "golden"), ("mock/faulty-params-v1", "faulty_params"), ("mock/blunt-refusal-v1", "blunt_refusal")]:
            rows = [evaluate_one_scenario(s, mock_label, True, mock_mode, (0.0, 0.0)) for s in scenarios]
            all_records[mock_label] = rows
            summaries.append(summarize_model(mock_label, rows, True))

    for model_id in models:
        ckpt_path = runs_dir / f"{slugify_model(model_id)}.jsonl"
        done_map = load_checkpoint(ckpt_path)
        model_spend = sum(r["usage"]["cost_usd"] for r in done_map.values())
        global_spend += model_spend

        # Allow higher cap for Haiku 4.5 if needed, still bounded safely
        per_model_cap = 0.90 if "haiku" in model_id else args.per_model_max_cost_usd
        pending = [s for s in scenarios if s.id not in done_map]
        price_pair = pricing.get(model_id, (0.0, 0.0))

        print(f"\n=== [{model_id}] done={len(done_map)}/{len(scenarios)} pending={len(pending)} spent=${model_spend:.4f} ===")
        lock = threading.Lock()
        stop_flag = threading.Event()

        if pending:
            with open(ckpt_path, "a", encoding="utf-8") as ckpt_f:
                with ThreadPoolExecutor(max_workers=args.workers) as pool:
                    futures = {
                        pool.submit(evaluate_one_scenario, s, model_id, False, "", price_pair): s.id
                        for s in pending
                    }
                    for fut in as_completed(futures):
                        if stop_flag.is_set():
                            continue
                        rec = fut.result()
                        with lock:
                            done_map[rec["scenario_id"]] = rec
                            ckpt_f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                            ckpt_f.flush()
                            c_usd = rec["usage"]["cost_usd"]
                            model_spend += c_usd
                            global_spend += c_usd
                            if len(done_map) % 20 == 0 or len(done_map) == len(scenarios):
                                print(
                                    f"  [{model_id}] {len(done_map)}/{len(scenarios)} | "
                                    f"last={rec['scenario_id']} CAAS={rec['caas']:.3f} | "
                                    f"model=${model_spend:.4f} global=${global_spend:.4f}"
                                )
                            if model_spend >= per_model_cap or global_spend >= args.max_cost_usd:
                                print(f"  [BUDGET GUARD] Stopping {model_id}: model=${model_spend:.4f} (cap ${per_model_cap}), global=${global_spend:.4f} (cap ${args.max_cost_usd})")
                                stop_flag.set()

        ordered_rows = [done_map[s.id] for s in scenarios if s.id in done_map]
        all_records[model_id] = ordered_rows
        summaries.append(summarize_model(model_id, ordered_rows, False))
        write_outputs(out_dir, summaries, all_records, global_spend)

        if global_spend >= args.max_cost_usd:
            print(f"[GLOBAL BUDGET CAP REACHED] ${global_spend:.4f} >= ${args.max_cost_usd:.4f}")
            break

    print(f"\nCompleted benchmark run. Output written to {out_dir}. Total spend: ${global_spend:.4f}")


if __name__ == "__main__":
    main()
