# Public Sources & Data Provenance

## 1. Public Information Sources

Only publicly accessible information was consulted to frame the business context of this independent prototype:

1. **Oklo Inc. Official Website** — [https://oklo.com/](https://oklo.com/)
   - Used solely to understand Oklo's public mission: developing advanced fast fission power plants (Aurora) to provide clean, reliable, and affordable energy.
2. **Oklo Operations Associate Job Posting (Greenhouse)** — [https://job-boards.greenhouse.io/oklo/jobs/6239167004](https://job-boards.greenhouse.io/oklo/jobs/6239167004)
   - Used solely to align prototype workflows with the public functional responsibilities of the Operations Associate role:
     - Primary point of contact for employee inquiries regarding HR operations, payroll, benefits, and travel policies.
     - Maintaining, documenting, and refining internal company policies and operational procedures.
     - Cross-functional collaboration across People Ops, IT, Finance, and Engineering.
     - Quarterly audit reporting and recurring internal compliance reviews.
     - Identifying process inefficiencies and managing monthly general operations corporate card invoices.
     - Publicly stated remote/HQ travel context (inspired the fictional quarterly Santa Clara HQ travel policy scenario).

---

## 2. Synthetic Dataset Provenance

- **Generator:** `backend/data/generate_data.py` (deterministic random seed `20260401`)
- **Policy Corpus:** `backend/data/policy_corpus.py` (25 clearly labeled fictional policies authored specifically for this demonstration)
- **Validator:** `backend/data/validate_data.py` (11 automated referential, chronological, arithmetic, and overlap checks)

No proprietary Oklo internal data, employee rosters, policy documents, financial statements, or non-public records were accessed, inferred, or replicated. The 8 department names, policy caps, approval thresholds ($500 / $2,500 / $10,000), transaction ledger, and audit controls are purely illustrative.
