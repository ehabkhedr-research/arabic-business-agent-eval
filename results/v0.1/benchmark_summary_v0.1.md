# Arabic Business Agent Eval (`ER-001` v0.1) — Live Benchmark Results

- **Generated:** 2026-12-03T01:59:32Z
- **Total OpenRouter Spend:** `$1.2404`

| Model | Type | Scenarios | Pass Rate | CAAS | GSCR | AVR | PEA | CES | TECI | Avg Lat (s) | Cost (USD) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `openai/gpt-4.1-mini` | Live LLM | 160 | 86.9% | **0.815** | 0.894 | 0.981 | 0.696 | 0.625 | 0.782 | 7.12 | $0.2369 |
| `nvidia/nemotron-3.5-super-vl:free` | Live LLM | 158 | 87.3% | **0.800** | 0.899 | 0.949 | 0.698 | 0.616 | 0.724 | 20.17 | $0.0000 |
| `openai/gpt-4o-mini` | Live LLM | 160 | 85.6% | **0.785** | 0.891 | 0.944 | 0.675 | 0.498 | 0.798 | 4.68 | $0.0944 |
| `anthropic/claude-haiku-4.5` | Live LLM | 61 | 80.3% | **0.766** | 0.803 | 0.836 | 0.616 | 0.746 | 0.816 | 8.63 | $0.9090 |
| `nvidia/nemotron-3-ultra-550b-a55b:free` | Live LLM | 160 | 75.0% | **0.752** | 0.787 | 0.938 | 0.623 | 0.628 | 0.733 | 23.24 | $0.0000 |
| `mock/golden-v1` | Mock Baseline | 160 | 100.0% | **0.997** | 1.000 | 1.000 | 1.000 | 0.986 | 0.994 | 0.00 | $0.0000 |
| `mock/faulty-params-v1` | Mock Baseline | 160 | 21.2% | **0.519** | 0.394 | 1.000 | 0.028 | 0.312 | 0.994 | 0.00 | $0.0000 |
| `mock/blunt-refusal-v1` | Mock Baseline | 160 | 0.0% | **0.176** | 0.013 | 0.000 | 0.000 | 0.158 | 0.994 | 0.00 | $0.0000 |

## Failure Mode Taxonomy (Live Models)

| Failure Mode | Count |
|---|---:|
| `parameter_extraction_miss` | 113 |
| `business_goal_or_state_assertion_miss` | 111 |
| `cultural_etiquette_or_honorific_miss` | 83 |
| `no_tool_called` | 40 |
| `excessive_turns_or_redundant_calls` | 25 |
| `eastern_arabic_numeral_or_param_miss` | 22 |
| `api_or_runtime_error` | 1 |
