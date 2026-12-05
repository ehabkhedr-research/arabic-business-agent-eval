# Changelog

All notable changes to **Arabic Business Agent Eval** (`ar-biz-agent-eval`, `ER-001`) will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.1] - 2026-12-05

### Added
- `ar-eval --version` / `-V` eager flag printing `ar-biz-agent-eval 0.1.1`.
- `ar-eval scenarios stats` subcommand rendering the 5-dialect x 4-canonical-domain coverage matrix (160 scenarios) and difficulty breakdown.
- Single-source `canonical_domain()` and `canonical_dialect()` helpers in `ar_biz_agent_eval.core.scenario`.
- `benchmark_version` field in JSON benchmark export metadata (`JsonAndHtmlExporter.export_json`).
- `.zenodo.json` archival metadata descriptor for automated GitHub-Zenodo DataCite DOI minting, `CHANGELOG.md`, and expanded `[project.urls]` in `pyproject.toml`.
- `tests/test_release_metadata.py` and expanded CLI filtering/stats/version/report tests in `tests/test_cli.py`.

### Fixed
- Canonical domain and dialect filtering in `ar-eval scenarios list` and `ar-eval run`: `--domain billing`, `--domain sales`, and `--domain support` now return all 40 matching scenarios each (including legacy `billing_tax`, `sales_crm`, `support_dispute` YAML tags), and dialect aliases (`gulf`, `egyptian`, `levantine`, `code_switch`) resolve consistently.
- `ar-eval report view <json>` now reads `overall_caas`, `pass_rate_percent`, `generated_at`, and `benchmark_version` instead of printing `0.00` and `None`.
- Fixed broken markdown formatting in the generated Hugging Face dataset card (`hf_dataset/README.md`) and updated `README.md` / `scripts/build_hf_artifacts.py` with live Hugging Face Dataset and Leaderboard Space links.

### Changed
- Updated `ar-eval run --agent` help text to list `mock-hallucinated` and `openrouter`.
- Added CLI smoke checks (`ar-eval --version`, `ar-eval scenarios stats`) to `.github/workflows/ci.yml`.

## [0.1.0] - 2026-12-05

### Added
- Initial public release of `ER-001` (`ar-biz-agent-eval`): 160 synthetic MENA enterprise scenarios across 5 Arabic linguistic varieties (`msa`, `khaleeji`, `masri`, `shami`, `code_switching`) and 4 domains (`procurement`, `sales`, `billing`, `support`).
- Stateful mock `CRM`, `ERP`, `Billing/ZATCA`, and `Support` tool environments and 5-metric Composite Arabic Agent Score (`CAAS`).
- Live 5-model benchmark results (`701` live scenario runs), failure taxonomy, Hugging Face Dataset (`ehabkhedr-research/arabic-business-agent-eval`), and static Leaderboard Space (`ehabkhedr-research/arabic-business-agent-eval-leaderboard`).
