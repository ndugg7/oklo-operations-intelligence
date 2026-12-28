# Limitations, Scope Boundaries & Governance

## 1. Strict Domain Scope Boundary

- **Internal Business Operations Only:** Operations Intelligence models internal corporate administration—employee policy inquiries, request triage, monthly corporate card invoice reconciliation, and internal administrative control checks.
- **Not Nuclear / Regulatory Compliance:** This prototype does **not** address nuclear reactor operations, reactor engineering, NRC licensing, radiation safety, nuclear fuel supply chains, or statutory/GAAP/SOX compliance certification. A high internal audit evidence percentage indicates documentation readiness within synthetic internal controls—not verified legal or regulatory compliance.

---

## 2. Synthetic Data Limitations

- All 150 employees, 25 policies, 1,500 requests, 2,000 card transactions, 1,843 receipts/invoices, 100 audit controls, 150 operational exceptions, and 75 corrective actions are fictional.
- Patterns such as repeated post-v2.1 travel meal inquiries, suspected duplicate pairs, and Q1 2026 overdue CAPAs were intentionally seeded to demonstrate analytical reasoning; they do **not** reflect actual operational deficiencies or cost savings at Oklo Inc.
- No causal claims, projected cost savings, or unverified ROI metrics are asserted.

---

## 3. AI & Retrieval Limitations

- **Deterministic Engine by Default:** Without an explicitly configured project-local Gemini API key (`ENABLE_GEMINI_SYNTHESIS=false`), the Copilot operates purely via deterministic hybrid retrieval (BM25 + TF-IDF cosine) and predefined read-only analytical functions. It is never represented as a live generative LLM.
- **Finite Corpus Coverage:** The retriever answers only from the 25 fictional internal policies, operational reviews, and predefined database aggregations. Novel phrasing outside domain terminology or topics outside the corpus triggers structured abstention rather than speculative guessing.
- **No Unstructured Free-Text SQL:** Users cannot execute arbitrary SQL queries against the database; analytical questions map exclusively to validated, read-only Python functions.

---

## 4. Mandatory Human-in-the-Loop Safeguards

Operations Intelligence is strictly a decision-support platform and never executes automated decisions:
- Never approves expenses, reimbursements, or purchase orders.
- Never modifies payroll, tax withholdings, bank routing, or benefits elections.
- Never classifies suspected duplicate card charges as confirmed fraud.
- Never signs off on quarterly internal audit controls without human management review.

---

## 5. Gap Between Prototype and Enterprise Production

Deploying an equivalent tool internally for an actual organization would require:
1. Enterprise SSO and role-based access control (RBAC) isolating confidential payroll, HR, and financial records.
2. Authenticated integrations with real HRIS, payroll, benefits, corporate card, and ERP systems.
3. Encrypted object storage for real receipts, W-9 forms, and audit workpapers with immutable retention logs.
4. Formal IT security review, change-management workflows, and legal approval of live policy text.
