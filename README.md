# Healthcare Claims Anomaly Agent

An AI agent that autonomously analyzes Medicare Part D pharmacy claims data,
decides which anomaly detection tools to run, interprets the findings,
and produces a structured FWA investigation report — no human in the loop between steps.

**Built by:** [SunshineKeys](https://github.com/SunshineKeys)  
**Stack:** Python · Anthropic Claude API · DuckDB · pandas  
**Data:** CMS Medicare Part D Prescribers by Provider and Drug (schema-matched, 57,763 rows)

---

## What it does

The agent receives a single goal, then figures out the rest on its own:

```
think → pick tool → run tool → observe result → think again → repeat → write report
```

On a recent run, the agent independently recognized that all five detection tools
were statistically independent and executed them in parallel — a decision that wasn't
hardcoded. It then cross-referenced findings across tools before writing its report,
noting where two different detection methods flagged the same prescriber and treating
that overlap as stronger signal. That kind of reasoning is the point of the project.

---

## Detection modules

| Module | Method | Fraud pattern caught |
|---|---|---|
| Prescriber volume outliers | Z-score ≥ 3σ by specialty | Opioid/benzo overprescribers, pill mill patterns |
| DAW cost anomaly | Cost-per-claim > 3× drug median | Brand billing fraud, NDC substitution |
| Duplicate prescriber | Same name + city, multiple NPIs | Claim-splitting to evade audit thresholds |
| Specialty mismatch | Top-decile volume, wrong specialty | Surrogate prescribing, credential misuse |
| Cost outlier | IQR-based (robust to skew) | Billing errors, unbundling, upcoding |

---

## Example output

On a 57,763-row dataset, the agent flagged 243 records across five fraud typologies
and produced this summary — written by the agent, not by me:

> *"The most critical findings center on two prescribers — NPI 1856050388 and NPI 1061486139
> — who each appear across multiple drug categories with z-scores of 12–17, indicating
> controlled substance prescribing volumes 12 to 17 standard deviations above their specialty
> peers, a pattern strongly consistent with pill mill operations or surrogate prescribing.
> Additionally, one Internal Medicine prescriber (Jessica Rivera, HI) is billing Humira at
> $3,412 per claim versus the $85 median — a 40x anomaly totaling $3.3M — warranting urgent
> DAW code audit and NDC verification."*

The agent also generated this priority investigation queue unprompted:

| Priority | Prescriber / Group | Typology | Est. Exposure |
|---|---|---|---|
| 🔴 Critical | Kenneth Kim (NPI 1856050388) | Controlled substance — multi-drug | 53K–68K claims |
| 🔴 Critical | James Adams (NPI 1061486139) | Controlled substance — opioids + stimulants | Multi-drug |
| 🔴 Critical | Jessica Rivera (NPI 1491806906) | Humira cost fraud | $3.3M |
| 🔴 Critical | Andrew Kim (NPI 1452286408) | Humira cost fraud | $4.4M |
| 🟠 High | Elizabeth Sanchez (5 NPIs) | NPI splitting / identity fraud | $6.8M |
| 🟠 High | Elizabeth Lewis (4 NPIs) | NPI splitting / identity fraud | $6.0M |
| 🟠 High | Anthony Harris (4 NPIs) | NPI splitting / identity fraud | $5.3M |

---

## Setup

**1. Clone the repo**
```bash
git clone https://github.com/SunshineKeys/Healthcare-Claims-Anomaly-Agent
cd Healthcare-Claims-Anomaly-Agent
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Get an Anthropic API key**
Go to [console.anthropic.com](https://console.anthropic.com) → API Keys → Create Key.
Each agent run costs a few cents.

**4. Set your API key**
```bash
# Mac/Linux
export ANTHROPIC_API_KEY=sk-ant-your-key-here

# Windows PowerShell
$env:ANTHROPIC_API_KEY="sk-ant-your-key-here"
```

**5. Run the agent**
```bash
python agent.py
```

The agent prints its reasoning at each step in real time and writes a full markdown
investigation report to `reports/` when it finishes.

---

## Project structure

```
Healthcare-Claims-Anomaly-Agent/
├── agent.py                          # Agent loop, tool definitions, dispatcher
├── requirements.txt
├── README.md
├── data/
│   ├── part_d_claims.csv             # 57,763-row CMS-schema dataset (agent-facing)
│   ├── part_d_full.csv               # Ground truth with anomaly labels (validation)
│   ├── claims.db                     # DuckDB database
│   └── README_columns.md             # Column definitions and anomaly type reference
├── tools/
│   ├── load_claims.py                # Dataset orientation tool
│   ├── run_prescriber_volume_outliers.py
│   ├── run_daw_cost_anomaly.py
│   ├── run_duplicate_prescriber.py
│   ├── run_specialty_mismatch.py
│   ├── run_cost_outlier.py
│   └── write_report.py               # Markdown report generator
└── reports/
    └── anomaly_report_*.md           # Agent-generated investigation reports
```

---

## Swapping in real CMS data

The dataset used here is synthetic but exactly mirrors the CMS schema, so swapping
in real data requires no code changes.

1. Download the 2022 file from [CMS Medicare Part D Prescribers by Provider and Drug](https://data.cms.gov/provider-summary-by-type-of-service/medicare-part-d-prescribers/medicare-part-d-prescribers-by-provider-and-drug)
2. Rename it to `data/part_d_claims.csv`
3. Reload the database:
```python
import duckdb
con = duckdb.connect("data/claims.db")
con.execute("CREATE OR REPLACE TABLE claims AS SELECT * FROM 'data/part_d_claims.csv'")
```
4. Run `python agent.py` — everything else works as-is.

---

## Background

This project came out of 5+ years working in pharmacy operations and Medicaid claims
processing. The fraud patterns the agent detects — pill mill prescribing, NPI splitting,
DAW code abuse — aren't hypothetical. They're the kinds of things that show up in real
claims data and that real compliance teams spend significant time investigating manually.

The goal was to build something that could triage that workload automatically, explain
its own reasoning, and hand off a prioritized investigation queue to a human reviewer —
not replace the reviewer.

---

*All flagged records are statistical anomalies generated for investigative triage only.
No finding constitutes a determination of fraud or culpability. Human review is required
before any compliance or enforcement action is taken.*
