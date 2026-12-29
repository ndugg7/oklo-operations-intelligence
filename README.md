# Operations Intelligence

**AI-Assisted Internal Business Operations, Policy & Compliance Platform**

- **Creator:** Nandlal Duggirala
- **Purpose:** Independent proof of concept supporting an application for the **Operations Associate** position at Oklo Inc.
- **Live Public Demo:** [https://oklo-operations-intelligence.onrender.com](https://oklo-operations-intelligence.onrender.com) *(Render Free Docker Web Service — initial cold start may take ~30–50 seconds after inactivity)*
- **Health Endpoint:** [https://oklo-operations-intelligence.onrender.com/api/health](https://oklo-operations-intelligence.onrender.com/api/health)
- **Repository:** [https://github.com/ndugg7/operations-intelligence](https://github.com/ndugg7/operations-intelligence)
- **Role Reference:** [Oklo Operations Associate Job Description](https://job-boards.greenhouse.io/oklo/jobs/6239167004)
- **Company Reference:** [oklo.com](https://oklo.com/)

> **Synthetic Data & Non-Affiliation Disclaimer:** This project is an independent portfolio demonstration created by Nandlal Duggirala. It is **not** affiliated with, endorsed by, or an official product of Oklo Inc. All internal records—150 employees, 8 departments, 25 policy documents, 1,500 operational requests, 2,000 corporate card transactions, 1,843 receipts/invoices, 100 internal audit controls, 150 operational exceptions, and 75 corrective actions—are 100% fictional and deterministically generated (seed `20260401`). Scope is strictly internal administrative business operations—not nuclear plant operations, reactor engineering, or NRC regulatory compliance.

---

## Business Problem (Situation, Complication, Resolution)

- **Situation:** As an advanced fission clean-energy company scales across engineering, finance, people operations, IT, legal, and commercial functions, internal business operations must support an expanding workforce across headquarters and remote arrangements.
- **Complication:** Organizational growth increases repetitive employee questions, policy version changes, monthly corporate card invoice reconciliation workloads, operational exceptions, and recurring quarterly internal control reviews. These are illustrative scaling challenges—not verified deficiencies in Oklo's actual operations.
- **Resolution:** **Operations Intelligence** unifies six focused internal operations modules on top of a validated synthetic SQLite database and a version-aware hybrid retrieval engine:
  1. **Executive Overview** — Cross-functional KPIs with explicit definitions/denominators, department/date filters, monthly trends, department bottlenecks, and a prioritized human-attention queue.
  2. **Employee Operations Copilot** — Version-aware hybrid retrieval (BM25 + TF-IDF cosine) paired with read-only analytical tools, source citations, superseded-version exclusion, and principled abstention on out-of-scope questions.
  3. **Operations Request Center** — Searchable register of 1,500 employee inquiries with SLA resolution analytics, department backlogs, and repeated-question detection to identify confusing policies.
  4. **Expense Intelligence** — Monthly corporate card reconciliation workspace in integer cents, tracking missing receipts, suspected duplicates (unverified, never auto-labeled fraud), invoice mismatches, approval threshold exceptions, non-double-counted overlapping exposures, transaction-level evidence inspection, and downloadable Markdown/CSV reports.
  5. **Internal Audit & Compliance Readiness** — Quarterly internal administrative control tracker, evidence completion metrics, overdue CAPA prioritization, department readiness scores (explicitly non-regulatory), control detail inspection, and downloadable quarterly management reports.
  6. **Knowledge & Methodology** — Transparent provenance, live 11/11 automated validation report, data dictionary, analytical formulas, retrieval architecture, policy directory, and governance boundaries.

---

## Three Primary Demonstration Workflows

| Scenario | Workflow | Key Demonstrated Capability |
|---|---|---|
| **Scenario 1** | Employee Travel Policy Inquiry (`/copilot`) | Retrieves active `POL-TRV-001 v2.1` ($75/day itemized meal cap, $25 receipt threshold, 10-business-day submission), explicitly excludes superseded `POL-TRV-001-V1 v1.0`, attaches citations and escalation rules, and abstains cleanly on out-of-scope questions (e.g., reactor physics or stock price). |
| **Scenario 2** | Monthly Corporate Card Reconciliation (`/expenses?month=2026-03`) | Calculates March 2026 spend (**$113,230.25** across 190 txns), isolates **65 unreconciled transactions** (**$45,812.75** deduplicated union), surfaces **29 missing receipts**, **5 suspected duplicate pairs** (**$2,114.00** 1x excess exposure), **14 invoice mismatches** (**$1,768.10** absolute variance), **8 overlapping multi-flag txns**, inspects supporting evidence, and exports Finance review packets. |
| **Scenario 3** | Quarterly Internal Audit Preparation (`/audit?quarter=2026-Q1`) | Evaluates Q1 2026 internal administrative readiness across 25 controls (**84.0% reviewed**, **76.0% evidence submitted**, **6 exceptions**, **4 overdue CAPAs**), orders remediation priorities, inspects linked policies/CAPAs, and exports a concise quarterly management report. |

---

## Verified Analytical Highlights (Synthetic 12-Month Period: Apr 2025 – Mar 2026)

1. **Documentation Friction Drives 38.9% of Requests:** Three repeated policy topics generated **583 of 1,500** employee inquiries—led by post-travel itemized receipt & $75 meal cap confusion after the July 2025 policy update (**260 inquiries, 17.3%**), lost receipt affidavit steps (**173, 11.5%**), and benefits QLE 30-day window rules (**150, 10.0%**).
2. **Accurate Financial Exposure Without Double Counting:** Across 2,000 card transactions totaling **$1,124,911.50**, deduplicated unreconciled spend is **$231,092.50** (309 distinct transactions). Twenty-six transactions carry multiple simultaneous flags (including **$6,234.00** overlapping between missing receipts and suspected duplicate excess), explicitly separated so reconciliation exposure is never inflated.
3. **Actionable Q1 2026 Audit Prioritization:** While 12-month evidence completion stands at **93.0%**, active Q1 2026 sits at **76.0%** (6 outstanding evidence packets, 6 control exceptions, 4 overdue CAPAs), enabling Business Operations to target High-priority overdue CAPAs first before quarterly management review.

---

## Quick Start (Local Development)

### Prerequisites
- Python 3.11+
- Node.js 20+

### 1. Generate & Validate Synthetic Database + Run Backend
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate  |  macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python data/generate_data.py
python data/validate_data.py
pytest -v
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### 2. Run Frontend (Dev Server or Production Bundle)
```bash
cd frontend
npm install
npm run dev      # Development with Vite proxy to :8000
# OR build static bundle served directly by FastAPI on :8000:
npm run build
```

### 3. Single-Container Docker Run
```bash
docker build -t operations-intelligence .
docker run -p 10000:10000 operations-intelligence
# Health check: http://localhost:10000/api/health
```

No external API keys or paid services are required. The Employee Operations Copilot operates transparently in **deterministic hybrid retrieval (Okapi BM25 + TF-IDF cosine) + predefined read-only analytical tools** mode (`ENABLE_GEMINI_SYNTHESIS=false`). Optional server-side Gemini synthesis is disabled by default.

---

## Documentation Index

- [ARCHITECTURE.md](ARCHITECTURE.md) — System design, API surface, hybrid RAG pipeline, security guardrails, and Docker deployment.
- [DATA_DICTIONARY.md](DATA_DICTIONARY.md) — Complete schema, synthetic counts, and field definitions for all 9 SQLite tables.
- [METHODOLOGY.md](METHODOLOGY.md) — Analytical formulas, denominators, integer-cent reconciliation math, and retrieval scoring.
- [SOURCES.md](SOURCES.md) — Public Oklo information sources and synthetic dataset provenance.
- [LIMITATIONS.md](LIMITATIONS.md) — Scope boundaries, AI limitations, human approval requirements, and production gaps.
- [TEST_REPORT.md](TEST_REPORT.md) — Validation checks, hand-calculated verification results, security tests, and browser QA summary.
