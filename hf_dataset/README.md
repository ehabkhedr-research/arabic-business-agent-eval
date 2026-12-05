---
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

## Dataset Composition (160 Scenarios)

| Dimension | Breakdown |
|---|---|
| **Dialects (32 each)** | `msa` (32), `khaleeji` (32), `masri` (32), `shami` (32), `code_switching` (32) |
| **Domains (40 each)** | `procurement` (40), `sales` (40), `billing` (40), `support` (40) |
| **Core Tasks Tested** | ZATCA Phase-2 15-digit VAT validation, GCC/Egypt VAT (`15%`/`5%`/`14%`), Eastern Arabic numerals (`٠-٩`), Sadad bills, ERP inventory & POs, CRM lead/deal pipelines, VIP SLA escalations, refund ceilings (`>5,000 SAR`), and dialectal honorifics / face-saving etiquette |

## Composite Arabic Agent Score (CAAS)

$$\text{CAAS} = 0.30 \cdot \text{GSCR} + 0.20 \cdot \text{AVR} + 0.20 \cdot \text{PEA} + 0.15 \cdot \text{CES} + 0.15 \cdot \text{TECI}$$

## Live v0.1 Model Leaderboard (5 Models, 160-Scenario Suite)

| Model | Scenarios | Pass Rate | CAAS | GSCR | AVR | PEA | CES | TECI | Cost (USD) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `openai/gpt-4.1-mini` | 160/160 | 86.9% | **0.815** | 0.894 | 0.981 | 0.696 | 0.625 | 0.782 | $0.2369 |
| `nvidia/nemotron-3.5-super-vl:free` | 158/160* | 87.3% | **0.800** | 0.899 | 0.949 | 0.698 | 0.616 | 0.724 | $0.0000 |
| `openai/gpt-4o-mini` | 160/160 | 85.6% | **0.785** | 0.891 | 0.944 | 0.675 | 0.498 | 0.798 | $0.0944 |
| `anthropic/claude-haiku-4.5` | 61/160* | 80.3% | **0.766** | 0.803 | 0.836 | 0.616 | 0.746 | 0.816 | $0.9090 |
| `nvidia/nemotron-3-ultra-550b-a55b:free` | 160/160 | 75.0% | **0.752** | 0.787 | 0.938 | 0.623 | 0.628 | 0.733 | $0.0000 |

*\*Note: `anthropic/claude-haiku-4.5` reflects a budget-capped 61/160 scenario slice (`$0.9090`); `nvidia/nemotron-3.5-super-vl:free` reflects 158/160 valid runs (2 transient upstream rate-limit errors excluded).*

## Usage

```bash
pip install git+https://github.com/ehabkhedr-research/arabic-business-agent-eval.git
ar-eval run --agent mock --report-dir reports
```

## Citation

```bibtex
@misc{fathy2026arabicbusinessagenteval,
  author       = {Fathy, Ehab Khedr},
  title        = {Arabic Business Agent Eval: Dialect-Aware Multi-Turn Tool-Calling Benchmark for MENA Enterprise Agents (ER-001 v0.1)},
  year         = {2026},
  month        = {dec},
  publisher    = {Ehab Khedr Research},
  howpublished = {\url{https://github.com/ehabkhedr-research/arabic-business-agent-eval}}
}
```
