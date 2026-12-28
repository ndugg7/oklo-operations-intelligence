# Methodology — Analytical Formulas & Retrieval Design

## 1. Guiding Analytical Principles

1. **Zero Invented Numbers:** Every displayed figure is computed directly from SQLite tables using deterministic Python/SQL aggregations.
2. **Integer-Cent Financial Math:** All monetary values (`amount_cents`, `invoice_amount_cents`, `variance_cents`) are stored and aggregated as integer cents and converted to dollars only at display/serialization boundaries.
3. **Explicit Denominators & Zero-Division Safety:** Every KPI states both its operational definition and its exact denominator. Percentage helpers guard against zero denominators (`safe_pct` returns `0.0%`).
4. **Non-Double-Counted Exposure Reporting:** Individual corporate card transactions can carry multiple simultaneous exception flags (e.g., both Missing Receipt and Suspected Duplicate or Threshold Exceeded). Reports distinguish category totals from the deduplicated union of unreconciled transactions.

---

## 2. Core Analytical Formulas

### Employee Operations
- **Open Employee Requests:** Count of `operational_requests` where `status != 'Resolved'` in the selected filter scope (denominator: total requests in scope). When a Department filter is applied in Executive Overview, requests are scoped by `responsible_department_id` so top KPIs match the Department Bottlenecks table exactly.
- **Median & Average Resolution Time:** `median(days_open)` and `mean(days_open)` across `status = 'Resolved'`, where `days_open = resolved_date - submitted_date` in calendar days.
- **Overdue Open Requests:** Count of active unresolved requests (`status != 'Resolved'`) where `days_open > sla_target_days` as of `2026-03-31` (SLAs: Urgent = 2d, High = 4d, Medium = 7d, Low = 12d). Denominator: open unresolved requests.
- **Escalation Rate:** `(requests with escalation_status != 'None') / total_requests * 100`.
- **Policy Documentation Opportunities:** Groups `is_repeated_question = 1` inquiries by `(question_topic, policy_id)` to quantify where updated FAQ callouts or checklists would reduce recurring employee friction.

### Corporate Card & Invoice Reconciliation
- **Total Corporate Card Spend:** `SUM(amount_cents)` over `card_transactions` in scope.
- **Deduplicated Unreconciled Spend:** `SUM(amount_cents)` over distinct `card_transactions` where `reconciliation_status != 'Reconciled'`.
- **Documentation Completion Rate:** `(transactions with is_missing_receipt = 0) / total_transactions * 100`.
- **Suspected Duplicate Exposure:** `SUM(amount_cents)` where `is_duplicate_excess = 1`. Each flagged duplicate pair has 1 primary candidate and 1 excess duplicate candidate; counting 1x avoids inflating exposure by 2x. All duplicates are labeled *Suspected* pending human employee/vendor confirmation—never automatically classified as fraud.
- **Invoice Mismatch Variance:** `SUM(ABS(amount_cents - invoice_amount_cents))` where `is_invoice_mismatch = 1` (variances exceeding fictional $5.00 tolerance).
- **Overlapping Exception Disclosure:** Explicitly reports the count and dollar amount of transactions with `> 1` active exception flag (and specifically the Missing Receipt ∩ Suspected Duplicate Excess overlap).

### Internal Administrative Audit Readiness
- **Controls Reviewed %:** `(controls with review_status != 'Pending Review') / total_controls * 100`.
- **Evidence Completion %:** `(controls with evidence_status = 'Submitted') / total_controls * 100`.
- **Overdue Corrective Actions:** Count of `corrective_actions` where `completion_status = 'Overdue'` (guaranteed `completed_date IS NULL` and `due_date < 2026-03-31`).
- **Department Internal Readiness Score:** `clamp(0, 100, 0.5 * evidence_completion_pct + 0.5 * control_pass_pct - 4.0 * overdue_capas)`. Explicitly framed as an internal administrative documentation/remediation metric—**never** equated with legal, financial-statement, or nuclear regulatory compliance.

---

## 3. Hybrid Retrieval Scoring

1. **Chunking:** All 25 fictional policies are segmented into section-level chunks (Overview/Approvals/Escalations, each numbered policy section, and Explicit Exceptions), plus Q1 2026 audit control summaries and operational process reviews.
2. **Okapi BM25 (`k1 = 1.5, b = 0.75`):** Tokenized lexical matching with a focused business-operations synonym table (e.g., `lose`/`lost` ↔ `missing`/`affidavit`).
3. **TF-IDF Vector Cosine Similarity:** Scikit-learn `TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, stop_words='english')` cosine similarity between query and chunk vectors.
4. **Hybrid Score & Version Filtering:**
   - Combines bounded absolute BM25, normalized BM25 (gated on direct token overlap), and TF-IDF cosine similarity, with modest metadata boosts for active policies and matching domain categories.
   - Excludes `status = 'superseded'` chunks by default while capturing matching superseded policy IDs in `superseded_versions_excluded` for full auditability.
   - Abstains whenever an explicit out-of-scope guardrail matches or top policy evidence falls below threshold (`hybrid_score < 0.16` or `direct_token_overlap < 1`).
