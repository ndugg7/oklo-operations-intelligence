# Technical Architecture — Operations Intelligence

## 1. Design Philosophy

Operations Intelligence is built as a lightweight, zero-external-dependency, single-container web application suitable for free-tier deployment (Render Docker Web Service) while demonstrating disciplined operational engineering:

- **Single-Origin Production Architecture:** FastAPI serves both the JSON/CSV/Markdown REST API (`/api/*`) and the compiled React + TypeScript SPA (`frontend/dist`), eliminating CORS complexity and multi-service hosting overhead.
- **Deterministic Read-Only Analytics:** All dashboard figures are calculated on demand from SQLite opened strictly in URI read-only mode (`mode=ro` + `PRAGMA query_only = ON`). No public request can mutate records.
- **Hybrid Retrieval Without Paid Vector Infrastructure:** Combines Okapi BM25 lexical scoring with scikit-learn TF-IDF bigram cosine similarity over 140+ structured document chunks, keeping total memory footprint well within free-tier limits.

---

## 2. System Component Diagram

```text
+-------------------------------------------------------------------+
|               Browser Client (React 19 + TypeScript)              |
|  Landing | Overview | Copilot | Requests | Expenses | Audit | Docs |
+---------------------------------+---------------------------------+
                                  | HTTPS (Same Origin)
+---------------------------------v---------------------------------+
|                FastAPI Application (Python 3.12)                  |
|  - Security Headers & Sliding-Window Rate Limiter                 |
|  - Strict Pydantic & Regex Parameter Validation                   |
|  - /api/health  /api/overview  /api/copilot/*  /api/requests      |
|  - /api/expenses/*  /api/audit/*  /api/knowledge                  |
+----------------+----------------------------------+---------------+
                 |                                  |
+----------------v----------------+  +--------------v---------------+
| Predefined Read-Only Analytical |  | Hybrid RAG & Copilot Engine  |
| Tools (app/analytics.py)        |  | (app/rag.py, app/copilot.py) |
| - Integer-cent expense math     |  | - Query Classifier           |
| - Overlap-aware exposure union  |  | - BM25 + TF-IDF Cosine Index |
| - SLA & backlog calculations    |  | - Superseded Version Filter  |
| - Audit readiness & CAPA tracking| | - Relevance Abstention Gate  |
| - Report exports (CSV / MD)     |  | - Prompt-Injection Sanitizer |
+----------------+----------------+  | - Optional Gated Gemini Hook |
                 |                   +--------------+---------------+
                 +-----------------+----------------+
                                   | SQLite URI mode=ro
                  +----------------v----------------+
                  |  ops_intelligence.db (SQLite)   |
                  |  9 normalized tables, FK checks |
                  |  Reproducibly built (seed 20260401)
                  +---------------------------------+
```

---

## 3. Retrieval & Copilot Pipeline

```text
Employee Question
   │
   ▼
[1. Out-of-Scope & Safety Guardrail Gate]
   ├── Rejects reactor/NRC engineering, stock advice, PII/salary, SQL syntax, unrelated trivia -> Structured Abstention
   ▼
[2. Query Classification]
   ├── policy_inquiry | expense_threshold_check | analytical_expenses | analytical_audit | analytical_requests
   ▼
[3. Hybrid Retrieval + Structured Tools]
   ├── Okapi BM25 (domain synonyms) + TF-IDF unigram/bigram cosine similarity
   ├── Active-only policy filter (records excluded superseded versions in audit trail)
   ├── Optional predefined read-only analytical tool calls (no free-form SQL)
   ▼
[4. Evidence Relevance Threshold & Sanitization]
   ├── Abstains if hybrid score < 0.16 or zero direct token overlap
   ├── Strips instruction-override patterns from retrieved text (untrusted data hygiene)
   ▼
[5. Grounded 7-Part Structured Response]
   ├── Concise Answer · Policy Requirements · Exceptions · Citations · Version Info · Next Action · Escalation Guidance
   └── Optional server-side Gemini synthesis (OFF by default; bounded timeout & hourly cap)
```

---

## 4. Security & Confidentiality Controls

- **Zero Real Data:** 100% synthetic records; no connection to HRIS, payroll, benefits, banking, or corporate card APIs.
- **No Arbitrary SQL:** All queries are predefined parameterized SQLite statements with regex-validated inputs.
- **Read-Only Storage:** SQLite connections enforce `mode=ro` and `PRAGMA query_only = ON`.
- **Untrusted Corpus Hygiene:** Retrieved document chunks are sanitized against prompt-injection patterns and never executed as instructions.
- **HTTP Hardening:** `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, and per-IP sliding-window rate limits (`120 req/min` general API, `30 req/min` copilot).
- **Secrets Isolation:** `.env` is gitignored; zero API keys are required or embedded in source, frontend bundles, or Docker images.

---

## 5. Deployment Topology

A multi-stage `Dockerfile` builds the Vite frontend in `node:22-alpine`, installs backend dependencies in `python:3.12-slim`, runs `generate_data.py` and `validate_data.py` at image build time, and serves both API and static frontend via `uvicorn` on `$PORT` (default `10000`) with a `/api/health` health check configured in `render.yaml`.
