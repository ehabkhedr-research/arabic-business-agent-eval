"""Interactive Gradio Leaderboard & Failure Trace Explorer for ER-001 v0.1."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

import gradio as gr
import pandas as pd
import plotly.express as px

DATA_DIR = Path(__file__).resolve().parent / "data"


def load_json(name: str) -> Dict[str, Any]:
    path = DATA_DIR / name
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def load_scenarios() -> List[Dict[str, Any]]:
    path = DATA_DIR / "scenarios.jsonl"
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


LEADERBOARD = load_json("leaderboard_v0.1.json")
TAXONOMY = load_json("failure_taxonomy_v0.1.json")
SCENARIOS = load_scenarios()


def build_leaderboard_df(include_mocks: bool = True) -> pd.DataFrame:
    rows = []
    for m in LEADERBOARD.get("models", []):
        if not include_mocks and m.get("is_baseline_mock"):
            continue
        rows.append(
            {
                "Model": m["model_id"],
                "Type": "Mock Baseline" if m.get("is_baseline_mock") else "Live LLM",
                "Scenarios": m["scenarios"],
                "Pass Rate (%)": round(m["pass_rate"] * 100, 1),
                "CAAS": round(m["caas"], 3),
                "GSCR": round(m.get("GSCR", 0.0), 3),
                "AVR": round(m.get("AVR", 0.0), 3),
                "PEA": round(m.get("PEA", 0.0), 3),
                "CES": round(m.get("CES", 0.0), 3),
                "TECI": round(m.get("TECI", 0.0), 3),
                "Avg Latency (s)": round(m.get("avg_latency_s", 0.0), 2),
                "Cost (USD)": round(m.get("total_cost_usd", 0.0), 4),
            }
        )
    return pd.DataFrame(rows)


def build_dialect_chart(metric: str = "caas"):
    rows = []
    for m in LEADERBOARD.get("models", []):
        if m.get("is_baseline_mock"):
            continue
        for dialect, stats in (m.get("by_dialect") or {}).items():
            val = stats["caas"] if metric == "caas" else round(stats["pass_rate"] * 100, 1)
            rows.append({"Model": m["model_id"], "Dialect": dialect, "Value": val})
    if not rows:
        return None
    df = pd.DataFrame(rows)
    title = "Mean CAAS by Arabic Dialect" if metric == "caas" else "Pass Rate (%) by Arabic Dialect"
    fig = px.bar(
        df,
        x="Dialect",
        y="Value",
        color="Model",
        barmode="group",
        title=title,
        labels={"Value": "CAAS" if metric == "caas" else "Pass Rate (%)"},
    )
    fig.update_layout(height=440)
    return fig


def build_domain_chart(metric: str = "caas"):
    rows = []
    for m in LEADERBOARD.get("models", []):
        if m.get("is_baseline_mock"):
            continue
        for dom, stats in (m.get("by_domain") or {}).items():
            val = stats["caas"] if metric == "caas" else round(stats["pass_rate"] * 100, 1)
            rows.append({"Model": m["model_id"], "Domain": dom, "Value": val})
    if not rows:
        return None
    df = pd.DataFrame(rows)
    title = "Mean CAAS by MENA Business Domain" if metric == "caas" else "Pass Rate (%) by Business Domain"
    fig = px.bar(
        df,
        x="Domain",
        y="Value",
        color="Model",
        barmode="group",
        title=title,
        labels={"Value": "CAAS" if metric == "caas" else "Pass Rate (%)"},
    )
    fig.update_layout(height=440)
    return fig


def filter_failures(model_filter: str, tag_filter: str) -> pd.DataFrame:
    rows = []
    for ex in TAXONOMY.get("sample_failure_traces", []):
        if model_filter != "All" and ex.get("model_id") != model_filter:
            continue
        if tag_filter != "All" and tag_filter not in ex.get("failure_tags", []):
            continue
        rows.append(
            {
                "Scenario": ex["scenario_id"],
                "Model": ex["model_id"],
                "Dialect": ex["dialect"],
                "Domain": ex["domain"],
                "CAAS": ex["caas"],
                "Failure Tags": ", ".join(ex.get("failure_tags", [])),
                "Reply Excerpt": ex.get("reply_excerpt", ""),
            }
        )
    return pd.DataFrame(rows)


def filter_scenarios(dialect: str, domain: str) -> pd.DataFrame:
    rows = []
    for s in SCENARIOS:
        if dialect != "All" and s.get("dialect") != dialect:
            continue
        if domain != "All" and s.get("domain") != domain:
            continue
        rows.append(
            {
                "ID": s["id"],
                "Dialect": s["dialect"],
                "Domain": s["domain"],
                "Difficulty": s["difficulty"],
                "Turns": s["num_turns"],
                "Title (AR)": s["title_ar"],
                "Description": s["description"],
            }
        )
    return pd.DataFrame(rows)


with gr.Blocks(title="Arabic Business Agent Eval (ER-001 v0.1)") as demo:
    gr.Markdown(
        """
# Arabic Business Agent Eval (`ER-001` v0.1)
**Dialect-Aware Multi-Turn Tool-Calling Benchmark for MENA Enterprise Agents**

- **Coverage:** 160 synthetic scenarios across 5 varieties (`msa`, `khaleeji`, `masri`, `shami`, `code_switching`) × 4 domains (`procurement`, `sales`, `billing`, `support`)
- **Author:** Ehab Khedr Fathy ([ORCID: 0009-0004-9996-5407](https://orcid.org/0009-0004-9996-5407)) · [ehabkhedr.com](https://ehabkhedr.com)
- **Code:** [github.com/ehabkhedr-research/arabic-business-agent-eval](https://github.com/ehabkhedr-research/arabic-business-agent-eval)
        """
    )

    with gr.Tab("Overall Leaderboard"):
        include_mocks_cb = gr.Checkbox(label="Include Calibration Mock Baselines", value=True)
        lb_table = gr.Dataframe(value=build_leaderboard_df(True), interactive=False, wrap=True)
        include_mocks_cb.change(build_leaderboard_df, inputs=include_mocks_cb, outputs=lb_table)

    with gr.Tab("Dialect & Domain Matrix"):
        metric_radio = gr.Radio(choices=["caas", "pass_rate"], value="caas", label="Metric")
        dialect_plot = gr.Plot(value=build_dialect_chart("caas"))
        domain_plot = gr.Plot(value=build_domain_chart("caas"))
        metric_radio.change(build_dialect_chart, inputs=metric_radio, outputs=dialect_plot)
        metric_radio.change(build_domain_chart, inputs=metric_radio, outputs=domain_plot)

    with gr.Tab("Failure Trace Explorer"):
        tax_counts = pd.DataFrame(
            [{"Failure Mode": k, "Count": v} for k, v in (TAXONOMY.get("failure_tag_counts") or {}).items()]
        )
        gr.Dataframe(value=tax_counts, label="Empirical Failure Mode Counts (Live Models)", interactive=False)
        model_opts = ["All"] + sorted({ex["model_id"] for ex in TAXONOMY.get("sample_failure_traces", [])})
        tag_opts = ["All"] + sorted((TAXONOMY.get("failure_tag_counts") or {}).keys())
        with gr.Row():
            m_dd = gr.Dropdown(choices=model_opts, value="All", label="Filter by Model")
            t_dd = gr.Dropdown(choices=tag_opts, value="All", label="Filter by Failure Tag")
        fail_table = gr.Dataframe(value=filter_failures("All", "All"), interactive=False, wrap=True)
        m_dd.change(filter_failures, inputs=[m_dd, t_dd], outputs=fail_table)
        t_dd.change(filter_failures, inputs=[m_dd, t_dd], outputs=fail_table)

    with gr.Tab("Scenario Browser & Citation"):
        with gr.Row():
            d_dd = gr.Dropdown(
                choices=["All", "msa", "khaleeji", "masri", "shami", "code_switching"],
                value="All",
                label="Dialect",
            )
            dom_dd = gr.Dropdown(
                choices=["All", "procurement", "sales", "billing", "support"],
                value="All",
                label="Domain",
            )
        scen_table = gr.Dataframe(value=filter_scenarios("All", "All"), interactive=False, wrap=True)
        d_dd.change(filter_scenarios, inputs=[d_dd, dom_dd], outputs=scen_table)
        dom_dd.change(filter_scenarios, inputs=[d_dd, dom_dd], outputs=scen_table)
        gr.Markdown(
            """
### BibTeX Citation
```bibtex
@misc{fathy2026arabicbusinessagenteval,
  author       = {Fathy, Ehab Khedr},
  title        = {Arabic Business Agent Eval: Dialect-Aware Multi-Turn Tool-Calling Benchmark for MENA Enterprise Agents (ER-001 v0.1)},
  year         = {2026},
  month        = {dec},
  publisher    = {Ehab Khedr Research},
  howpublished = {\\url{https://github.com/ehabkhedr-research/arabic-business-agent-eval}}
}
```
            """
        )


if __name__ == "__main__":
    demo.launch()
