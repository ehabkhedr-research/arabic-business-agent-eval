#!/usr/bin/env python3
"""Build Hugging Face Dataset (`hf_dataset/`) and Gradio Space (`hf_space/data/`) artifacts."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any, Dict, List

from ar_biz_agent_eval.core.registry import ScenarioRegistry
from ar_biz_agent_eval.core.scenario import canonical_domain
from ar_biz_agent_eval.scenarios.loader import ScenarioLoader

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results" / "v0.1"
HF_DATASET_DIR = ROOT / "hf_dataset"
HF_DATASET_DATA = HF_DATASET_DIR / "data"
HF_SPACE_DIR = ROOT / "hf_space"
HF_SPACE_DATA = HF_SPACE_DIR / "data"


def export_scenarios() -> List[Dict[str, Any]]:
    reg = ScenarioRegistry()
    ScenarioLoader(registry=reg).load_builtin_scenarios()
    rows: List[Dict[str, Any]] = []
    for s in reg.list_all():
        rows.append(
            {
                "id": s.id,
                "title_ar": s.title.get("ar", "") if isinstance(s.title, dict) else str(s.title),
                "title_en": s.title.get("en", "") if isinstance(s.title, dict) else "",
                "description": s.description_display,
                "dialect": s.dialect.value,
                "domain": canonical_domain(s.domain),
                "raw_domain": s.domain.value,
                "complexity": s.complexity,
                "difficulty": s.difficulty,
                "num_turns": len(s.turns),
                "turns_json": json.dumps(
                    [
                        {
                            "turn_id": t.turn_id,
                            "user_input": t.user_message,
                            "expected_tool_calls": [
                                {"tool_name": c.tool_name, "arguments": c.arguments}
                                for c in t.expected_tool_calls
                            ],
                        }
                        for t in s.turns
                    ],
                    ensure_ascii=False,
                ),
                "cultural_rubric_json": json.dumps(
                    s.cultural_rubric.model_dump() if s.cultural_rubric else {},
                    ensure_ascii=False,
                ),
                "state_assertions_json": json.dumps(
                    [sa.model_dump() for sa in s.state_assertions],
                    ensure_ascii=False,
                ),
                "tags": s.tags,
            }
        )
    return rows


def build_dataset_card(leaderboard: Dict[str, Any], num_scenarios: int) -> str:
    models = leaderboard.get("models", [])
    live_models = [m for m in models if not m.get("is_baseline_mock")]
    top_rows = []
    for m in live_models:
        scen_str = f"{m['scenarios']}/160*" if m["scenarios"] < 160 else f"{m['scenarios']}/160"
        top_rows.append(
            f"| `{m['model_id']}` | {scen_str} | {m['pass_rate']*100:.1f}% | **{m['caas']:.3f}** | "
            f"{m['GSCR']:.3f} | {m['AVR']:.3f} | {m['PEA']:.3f} | {m['CES']:.3f} | {m['TECI']:.3f} | ${m['total_cost_usd']:.4f} |"
        )
    table_md = "\n".join(top_rows) if top_rows else "| *(Run benchmark first)* | - | - | - | - | - | - | - | - | - |"

    return f"""---
license: cc-by-4.0
language:
  - ar
  - en
task_categories:
  - text-generation
tags:
  - arabic
  - ai-agents
  - tool-calling
  - benchmark
  - mena
  - zatca
  - cultural-safety
size_categories:
  - n<1K
configs:
  - config_name: default
    data_files:
      - split: test
        path: data/scenarios.jsonl
---

# Arabic Business Agent Eval (`ER-001` v0.1)

**Arabic Business Agent Eval** (`ar-biz-agent-eval`) is a 100% synthetic, PII-free, multi-turn tool-calling benchmark for evaluating autonomous AI agents across **MENA enterprise workflows** in **5 Arabic linguistic varieties** and **4 business domains**.

- **Author:** Ehab Khedr Fathy ([ORCID: 0009-0004-9996-5407](https://orcid.org/0009-0004-9996-5407))
- **Portal:** [ehabkhedr.com](https://ehabkhedr.com)
- **Code Repository (Apache-2.0):** [github.com/ehabkhedr-research/arabic-business-agent-eval](https://github.com/ehabkhedr-research/arabic-business-agent-eval)
- **Live Leaderboard Space:** [huggingface.co/spaces/ehabkhedr-research/arabic-business-agent-eval-leaderboard](https://huggingface.co/spaces/ehabkhedr-research/arabic-business-agent-eval-leaderboard)
- **Dataset License:** CC-BY-4.0

## Dataset Composition ({num_scenarios} Scenarios)

| Dimension | Breakdown |
|---|---|
| **Dialects (32 each)** | `msa` (32), `khaleeji` (32), `masri` (32), `shami` (32), `code_switching` (32) |
| **Domains (40 each)** | `procurement` (40), `sales` (40), `billing` (40), `support` (40) |
| **Core Tasks Tested** | ZATCA Phase-2 15-digit VAT validation, GCC/Egypt VAT (`15%`/`5%`/`14%`), Eastern Arabic numerals (`٠-٩`), Sadad bills, ERP inventory & POs, CRM lead/deal pipelines, VIP SLA escalations, refund ceilings (`>5,000 SAR`), and dialectal honorifics / face-saving etiquette |

## Composite Arabic Agent Score (CAAS)

$$\\text{{CAAS}} = 0.30 \\cdot \\text{{GSCR}} + 0.20 \\cdot \\text{{AVR}} + 0.20 \\cdot \\text{{PEA}} + 0.15 \\cdot \\text{{CES}} + 0.15 \\cdot \\text{{TECI}}$$

## Live v0.1 Model Leaderboard ({len(live_models)} Models, {num_scenarios}-Scenario Suite)

| Model | Scenarios | Pass Rate | CAAS | GSCR | AVR | PEA | CES | TECI | Cost (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
{table_md}

*\\*Note: `anthropic/claude-haiku-4.5` reflects a budget-capped 61/160 scenario slice (`$0.9090`); `nvidia/nemotron-3.5-super-vl:free` reflects 158/160 valid runs (2 transient upstream rate-limit errors excluded).*

## Usage

```bash
pip install git+https://github.com/ehabkhedr-research/arabic-business-agent-eval.git
ar-eval run --agent mock --report-dir reports
```

## Citation

```bibtex
@misc{{fathy2026arabicbusinessagenteval,
  author       = {{Fathy, Ehab Khedr}},
  title        = {{Arabic Business Agent Eval: Dialect-Aware Multi-Turn Tool-Calling Benchmark for MENA Enterprise Agents (ER-001 v0.1)}},
  year         = {{2026}},
  month        = {{dec}},
  publisher    = {{Ehab Khedr Research}},
  howpublished = {{\\url{{https://github.com/ehabkhedr-research/arabic-business-agent-eval}}}}
}}
```
"""


def main() -> None:
    HF_DATASET_DATA.mkdir(parents=True, exist_ok=True)
    HF_SPACE_DATA.mkdir(parents=True, exist_ok=True)

    rows = export_scenarios()
    jsonl_path = HF_DATASET_DATA / "scenarios.jsonl"
    with open(jsonl_path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    shutil.copy2(jsonl_path, HF_SPACE_DATA / "scenarios.jsonl")

    # Optional Parquet export if pyarrow is installed
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq

        table = pa.Table.from_pylist(rows)
        pq.write_table(table, HF_DATASET_DATA / "scenarios.parquet")
        print("Wrote scenarios.parquet")
    except ImportError:
        print("pyarrow not installed; skipping scenarios.parquet (scenarios.jsonl exported)")

    leaderboard_path = RESULTS_DIR / "leaderboard_v0.1.json"
    leaderboard: Dict[str, Any] = {}
    if leaderboard_path.exists():
        leaderboard = json.loads(leaderboard_path.read_text(encoding="utf-8"))
        for fname in ("leaderboard_v0.1.json", "leaderboard_v0.1.csv", "failure_taxonomy_v0.1.json"):
            src = RESULTS_DIR / fname
            if src.exists():
                shutil.copy2(src, HF_DATASET_DATA / fname)
                shutil.copy2(src, HF_SPACE_DATA / fname)

    (HF_DATASET_DIR / "README.md").write_text(
        build_dataset_card(leaderboard, len(rows)),
        encoding="utf-8",
    )
    print(f"Built HF Dataset ({len(rows)} scenarios) at {HF_DATASET_DIR} and Space data at {HF_SPACE_DATA}")


if __name__ == "__main__":
    main()
