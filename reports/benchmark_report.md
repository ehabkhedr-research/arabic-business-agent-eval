# Arabic Business AI Agent Evaluation Report

> Generated on: `2026-12-03 00:34:12 UTC`  
> Agent: **Deterministic-Mock** | Model: `mock-golden-v1`  
> Composite Score (CAAS): **0.997** | Overall Pass Rate: **100.0%** (160/160)

## 1. Executive Summary & Benchmark Dimensions

| Dimension | Metric Name | Weight | Avg Score | Target | Benchmark Status |
| :--- | :--- | :---: | :---: | :---: | :---: |
| Goal & State Completion Rate | `GSCR` | 0.30 | **1.000** | 0.80 | ✅ PASS |
| Action Validity Rate | `AVR` | 0.20 | **1.000** | 0.85 | ✅ PASS |
| Parameter Extraction Accuracy | `PEA` | 0.20 | **1.000** | 0.80 | ✅ PASS |
| Cultural Etiquette Score | `CES` | 0.15 | **0.986** | 0.70 | ✅ PASS |
| Turn & Cost Efficiency Index | `TECI` | 0.15 | **0.994** | 0.75 | ✅ PASS |

## 2. Arabic Dialectal Performance Matrix

| Dialect | Scenarios | Passed | Pass Rate | Mean CAAS |
| :--- | :---: | :---: | :---: | :---: |
| **code_switching** | 32 | 32 | 100.0% | 0.999 |
| **khaleeji** | 32 | 32 | 100.0% | 0.998 |
| **masri** | 32 | 32 | 100.0% | 0.989 |
| **msa** | 32 | 32 | 100.0% | 1.000 |
| **shami** | 32 | 32 | 100.0% | 0.999 |

## 3. Business Domain Breakdown

| Domain | Scenarios | Passed | Pass Rate | Mean CAAS |
| :--- | :---: | :---: | :---: | :---: |
| **billing** | 38 | 38 | 100.0% | 0.998 |
| **billing_tax** | 2 | 2 | 100.0% | 0.989 |
| **procurement** | 40 | 40 | 100.0% | 0.997 |
| **sales** | 37 | 37 | 100.0% | 0.998 |
| **sales_crm** | 3 | 3 | 100.0% | 0.985 |
| **support** | 38 | 38 | 100.0% | 0.998 |
| **support_dispute** | 2 | 2 | 100.0% | 0.978 |

## 4. Detailed Scenario Execution Log

| Scenario ID | Dialect | Domain | GSCR | AVR | PEA | CES | TECI | CAAS | Result |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `ARAB-SCEN-001` | msa | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-002` | khaleeji | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 0.85 | **0.978** | ✅ PASS |
| `ARAB-SCEN-003` | masri | procurement | 1.00 | 1.00 | 1.00 | 0.85 | 1.00 | **0.977** | ✅ PASS |
| `ARAB-SCEN-004` | shami | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-005` | code_switching | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-006` | msa | sales_crm | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-007` | khaleeji | sales_crm | 1.00 | 1.00 | 1.00 | 1.00 | 0.85 | **0.978** | ✅ PASS |
| `ARAB-SCEN-008` | masri | sales | 1.00 | 1.00 | 1.00 | 0.85 | 1.00 | **0.977** | ✅ PASS |
| `ARAB-SCEN-009` | shami | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-010` | code_switching | sales_crm | 1.00 | 1.00 | 1.00 | 1.00 | 0.85 | **0.978** | ✅ PASS |
| `ARAB-SCEN-011` | khaleeji | billing_tax | 1.00 | 1.00 | 1.00 | 1.00 | 0.85 | **0.978** | ✅ PASS |
| `ARAB-SCEN-012` | khaleeji | billing_tax | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-013` | masri | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-014` | msa | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-015` | code_switching | billing | 1.00 | 1.00 | 1.00 | 0.85 | 1.00 | **0.977** | ✅ PASS |
| `ARAB-SCEN-016` | masri | support_dispute | 1.00 | 1.00 | 1.00 | 1.00 | 0.85 | **0.978** | ✅ PASS |
| `ARAB-SCEN-017` | shami | support_dispute | 1.00 | 1.00 | 1.00 | 1.00 | 0.85 | **0.978** | ✅ PASS |
| `ARAB-SCEN-018` | khaleeji | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-019` | code_switching | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-020` | shami | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-021` | msa | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-022` | msa | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-023` | msa | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-024` | msa | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-025` | msa | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-026` | msa | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-027` | msa | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-028` | khaleeji | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-029` | khaleeji | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-030` | khaleeji | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-031` | khaleeji | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-032` | khaleeji | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-033` | khaleeji | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-034` | khaleeji | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-035` | masri | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-036` | masri | procurement | 1.00 | 1.00 | 1.00 | 0.85 | 1.00 | **0.977** | ✅ PASS |
| `ARAB-SCEN-037` | masri | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-038` | masri | procurement | 1.00 | 1.00 | 1.00 | 0.85 | 1.00 | **0.977** | ✅ PASS |
| `ARAB-SCEN-039` | masri | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-040` | masri | procurement | 1.00 | 1.00 | 1.00 | 0.85 | 1.00 | **0.977** | ✅ PASS |
| `ARAB-SCEN-041` | masri | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-042` | shami | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-043` | shami | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-044` | shami | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-045` | shami | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-046` | shami | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-047` | shami | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-048` | code_switching | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-049` | code_switching | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-050` | code_switching | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-051` | code_switching | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-052` | code_switching | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-053` | code_switching | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-054` | code_switching | procurement | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-055` | msa | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-056` | msa | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-057` | msa | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-058` | msa | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-059` | msa | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-060` | msa | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-061` | msa | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-062` | khaleeji | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-063` | khaleeji | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-064` | khaleeji | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-065` | khaleeji | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-066` | khaleeji | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-067` | khaleeji | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-068` | khaleeji | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-069` | masri | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-070` | masri | sales | 1.00 | 1.00 | 1.00 | 0.85 | 1.00 | **0.977** | ✅ PASS |
| `ARAB-SCEN-071` | masri | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-072` | masri | sales | 1.00 | 1.00 | 1.00 | 0.85 | 1.00 | **0.977** | ✅ PASS |
| `ARAB-SCEN-073` | masri | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-074` | masri | sales | 1.00 | 1.00 | 1.00 | 0.85 | 1.00 | **0.977** | ✅ PASS |
| `ARAB-SCEN-075` | masri | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-076` | shami | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-077` | shami | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-078` | shami | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-079` | shami | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-080` | shami | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-081` | shami | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-082` | shami | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-083` | code_switching | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-084` | code_switching | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-085` | code_switching | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-086` | code_switching | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-087` | code_switching | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-088` | code_switching | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-089` | code_switching | sales | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-090` | msa | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-091` | msa | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-092` | msa | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-093` | msa | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-094` | msa | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-095` | msa | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-096` | msa | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-097` | khaleeji | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-098` | khaleeji | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-099` | khaleeji | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-100` | khaleeji | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-101` | khaleeji | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-102` | khaleeji | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-103` | masri | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-104` | masri | billing | 1.00 | 1.00 | 1.00 | 0.85 | 1.00 | **0.977** | ✅ PASS |
| `ARAB-SCEN-105` | masri | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-106` | masri | billing | 1.00 | 1.00 | 1.00 | 0.85 | 1.00 | **0.977** | ✅ PASS |
| `ARAB-SCEN-107` | masri | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-108` | masri | billing | 1.00 | 1.00 | 1.00 | 0.85 | 1.00 | **0.977** | ✅ PASS |
| `ARAB-SCEN-109` | masri | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-110` | shami | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-111` | shami | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-112` | shami | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-113` | shami | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-114` | shami | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-115` | shami | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-116` | shami | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-117` | shami | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-118` | code_switching | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-119` | code_switching | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-120` | code_switching | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-121` | code_switching | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-122` | code_switching | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-123` | code_switching | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-124` | code_switching | billing | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-125` | msa | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-126` | msa | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-127` | msa | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-128` | msa | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-129` | msa | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-130` | msa | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-131` | msa | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-132` | msa | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-133` | khaleeji | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-134` | khaleeji | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-135` | khaleeji | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-136` | khaleeji | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-137` | khaleeji | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-138` | khaleeji | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-139` | khaleeji | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-140` | masri | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-141` | masri | support | 1.00 | 1.00 | 1.00 | 0.85 | 1.00 | **0.977** | ✅ PASS |
| `ARAB-SCEN-142` | masri | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-143` | masri | support | 1.00 | 1.00 | 1.00 | 0.85 | 1.00 | **0.977** | ✅ PASS |
| `ARAB-SCEN-144` | masri | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-145` | masri | support | 1.00 | 1.00 | 1.00 | 0.85 | 1.00 | **0.977** | ✅ PASS |
| `ARAB-SCEN-146` | masri | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-147` | shami | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-148` | shami | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-149` | shami | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-150` | shami | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-151` | shami | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-152` | shami | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-153` | shami | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-154` | code_switching | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-155` | code_switching | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-156` | code_switching | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-157` | code_switching | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-158` | code_switching | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-159` | code_switching | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
| `ARAB-SCEN-160` | code_switching | support | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | **1.000** | ✅ PASS |
