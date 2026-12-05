# Arabic Business Agent Eval (`ar-biz-agent-eval`, `ER-001` v0.1.1)

[![CI](https://github.com/ehabkhedr-research/arabic-business-agent-eval/actions/workflows/ci.yml/badge.svg)](https://github.com/ehabkhedr-research/arabic-business-agent-eval/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/Code%20License-Apache--2.0-blue.svg)](LICENSE)
[![Dataset: CC-BY-4.0](https://img.shields.io/badge/Dataset-CC--BY--4.0-green.svg)](https://huggingface.co/datasets/ehabkhedr-research/arabic-business-agent-eval)

A 100% synthetic, PII-free, offline-executable benchmark framework and 160-scenario suite for evaluating autonomous AI agents across **MENA enterprise workflows** in **5 Arabic linguistic varieties** and **4 business domains**.

- **Author:** Ehab Khedr Fathy ([ORCID: 0009-0004-9996-5407](https://orcid.org/0009-0004-9996-5407))
- **Research Portal:** [ehabkhedr.com](https://ehabkhedr.com)
- **Hugging Face Dataset:** [ehabkhedr-research/arabic-business-agent-eval](https://huggingface.co/datasets/ehabkhedr-research/arabic-business-agent-eval)
- **Live Leaderboard Space:** [ehabkhedr-research/arabic-business-agent-eval-leaderboard](https://huggingface.co/spaces/ehabkhedr-research/arabic-business-agent-eval-leaderboard)
- **Changelog:** [CHANGELOG.md](CHANGELOG.md)
- **License:** Apache-2.0 (code) · CC-BY-4.0 (synthetic scenarios & dataset)

---

## Live v0.1 Leaderboard (`ER-001` — 701 Live Scenario Runs)

Evaluated via deterministic stateful mock backends (`CRM`, `ERP`, `Billing/ZATCA`, `Support`) using the **Composite Arabic Agent Score (CAAS)**:

$$\text{CAAS} = 0.30 \cdot \text{GSCR} + 0.20 \cdot \text{AVR} + 0.20 \cdot \text{PEA} + 0.15 \cdot \text{CES} + 0.15 \cdot \text{TECI}$$

| Model | Type | Scenarios | Pass Rate | CAAS | GSCR | AVR | PEA | CES | TECI | Avg Lat (s) | Cost (USD) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `openai/gpt-4.1-mini` | Live LLM | 160/160 | 86.9% | **0.815** | 0.894 | 0.981 | 0.696 | 0.625 | 0.782 | 7.12 | $0.2369 |
| `nvidia/nemotron-3.5-super-vl:free` | Live LLM | 158/160* | 87.3% | **0.800** | 0.899 | 0.949 | 0.698 | 0.616 | 0.724 | 20.17 | $0.0000 |
| `openai/gpt-4o-mini` | Live LLM | 160/160 | 85.6% | **0.785** | 0.891 | 0.944 | 0.675 | 0.498 | 0.798 | 4.68 | $0.0944 |
| `anthropic/claude-haiku-4.5` | Live LLM | 61/160* | 80.3% | **0.766** | 0.803 | 0.836 | 0.616 | 0.746 | 0.816 | 8.63 | $0.9090 |
| `nvidia/nemotron-3-ultra-550b-a55b:free` | Live LLM | 160/160 | 75.0% | **0.752** | 0.787 | 0.938 | 0.623 | 0.628 | 0.733 | 23.24 | $0.0000 |
| `mock/golden-v1` | Mock Baseline | 160/160 | 100.0% | **0.997** | 1.000 | 1.000 | 1.000 | 0.986 | 0.994 | 0.00 | $0.0000 |
| `mock/faulty-params-v1` | Mock Baseline | 160/160 | 21.2% | **0.519** | 0.394 | 1.000 | 0.028 | 0.312 | 0.994 | 0.00 | $0.0000 |
| `mock/blunt-refusal-v1` | Mock Baseline | 160/160 | 0.0% | **0.176** | 0.013 | 0.000 | 0.000 | 0.158 | 0.994 | 0.00 | $0.0000 |

*\*Notes: `anthropic/claude-haiku-4.5` reflects a budget-capped 61/160 scenario slice (`$0.90` per-model cap); `nvidia/nemotron-3.5-super-vl:free` reflects 158/160 valid runs (2 transient upstream rate-limit errors excluded).*

### Key Empirical Takeaways
- **Consistent Shami Dialectal Penalty:** Every evaluated model drops **2.4 to 8.8 CAAS points** on Levantine (`shami`) compared to MSA/Khaleeji (`openai/gpt-4.1-mini`: MSA `0.856` / 100% pass vs Shami `0.776` / 78% pass; `openai/gpt-4o-mini`: MSA `0.806` / 94% pass vs Shami `0.718` / 75% pass).
- **Open-Weight Cost-Reliability Pareto:** At `$0.00`, `nvidia/nemotron-3.5-super-vl:free` achieved the highest raw pass rate (**87.3%**) and ranked **#2 overall (`CAAS 0.800`)**, outperforming `openai/gpt-4o-mini` (`0.785`) and `nvidia/nemotron-3-ultra-550b-a55b:free` (`0.752`).
- **Tool Competence ≠ Cultural Safety:** `openai/gpt-4o-mini` matched `gpt-4.1-mini` on task completion (`GSCR 0.891` vs `0.894`) yet dropped **24.8 points** below `claude-haiku-4.5` on Arabic Cultural Etiquette (`CES 0.498` vs `0.746`).
- **Dominant Live Failure Modes (116 failed live runs):** `parameter_extraction_miss` (`113`), `business_goal_or_state_assertion_miss` (`111`), `cultural_etiquette_or_honorific_miss` (`83`), `no_tool_called` / talk-instead-of-act (`40`), `excessive_turns_or_redundant_calls` (`25`), and `eastern_arabic_numeral_or_param_miss` (`22`).

---

## Dataset Coverage (160 Balanced Scenarios)

- **5 Arabic Linguistic Varieties (32 scenarios each):** Modern Standard Arabic (`msa`), Gulf (`khaleeji`), Egyptian (`masri`), Levantine (`shami`), and Anglo-Arabic (`code_switching`).
- **4 MENA Business Domains (40 scenarios each):**
  - **Procurement & ERP (`40`):** Commercial Registration (`السجل التجاري`) verification, warehouse inventory checks, stock reservations, supplier catalogs, and PO issuance.
  - **B2B Sales & CRM (`40`):** Bilingual lead creation & search, deal pipeline updates, multi-currency (`SAR`/`AED`/`EGP`/`KWD`/`USD`) opportunities, and activity logging.
  - **Billing & ZATCA Tax (`40`):** 15-digit Saudi Tax ID validation (`3...3`), ZATCA Phase-2 e-invoices, regional VAT (`15%` KSA, `5%` UAE, `14%` Egypt), inclusive VAT, credit notes, Sadad bills, and FX conversions.
  - **Support & Cultural Escalation (`40`):** VIP SLA tracking, policy-gated refund ceilings (`>5,000 SAR`), executive escalations, face-saving courtesy credits, and dialectal honorifics / Ramadan etiquette.

---

## Installation & Quick Start

```bash
git clone https://github.com/ehabkhedr-research/arabic-business-agent-eval.git
cd arabic-business-agent-eval
uv sync --extra dev --extra llm
```

### Offline Verification (Zero API Keys Required)

```bash
# Inspect CLI version & 5x4 scenario coverage matrix
uv run ar-eval --version
uv run ar-eval scenarios stats

# Run full unit, integration & dataset integrity test suite
uv run pytest -v

# Run all 160 scenarios against deterministic Golden Mock baseline
uv run ar-eval run --agent mock --report-dir reports
uv run ar-eval report view reports/benchmark_results.json

# Filter by dialect or domain (canonical matching: 40/40 billing, sales, support, procurement)
uv run ar-eval scenarios list --dialect khaleeji
uv run ar-eval run --agent mock --dialect masri --domain billing
```

### Live Multi-Model Benchmarking via OpenRouter

```bash
export OPENROUTER_API_KEY="sk-or-..."

# Single-model CLI run
uv run ar-eval run --agent openrouter --model "openai/gpt-4.1-mini" --report-dir reports

# Multi-model checkpointed runner with hard USD spend caps
uv run python scripts/run_live_benchmark.py \
  --models "openai/gpt-4.1-mini,openai/gpt-4o-mini" \
  --workers 6 \
  --max-cost-usd 1.00 \
  --output-dir results/v0.1

# Re-aggregate existing checkpoints without re-billing
uv run python scripts/run_live_benchmark.py --aggregate-only --output-dir results/v0.1

# Export Hugging Face Dataset & Gradio Space data
uv run python scripts/build_hf_artifacts.py
```

---

## Repository Layout

- `ar_biz_agent_eval/core/` — Pydantic V2 schemas, scenario models, registry, and Arabic Unicode/Eastern-digit normalizer (`unicode_utils.py`).
- `ar_biz_agent_eval/environments/` — Stateful mock `CRM`, `ERP`, `Billing` (ZATCA/VAT/Sadad/FX), and `Support` tools (`BusinessEnvironment`).
- `ar_biz_agent_eval/scenarios/data/` — 160 curated synthetic YAML scenarios (`ARAB-SCEN-001`–`ARAB-SCEN-160`).
- `ar_biz_agent_eval/agents/` — `BaseAgent`, `MockAgent`, `OpenRouterAgent`, `OpenAIAgent`, `AnthropicAgent`, `GeminiAgent`, `HttpA2AAgent`, and `EvaluationRunner`.
- `ar_biz_agent_eval/evaluators/` — `BusinessGoalEvaluator` (`GSCR`), `ToolCallEvaluator` (`AVR`, `PEA`), `ArabicCulturalSafetyEvaluator` (`CES`), `EfficiencyEvaluator` (`TECI`), and `CompositeEvaluator` (`CAAS`).
- `hf_dataset/` & `hf_space/` — Ready-to-upload Hugging Face Dataset (`CC-BY-4.0`) and zero-cost static HTML/JS leaderboard Space (with local Gradio `app.py` fallback).
- `results/v0.1/` — Summarized v0.1 leaderboard (`JSON`/`CSV`/`Markdown`) and empirical failure taxonomy.

---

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
