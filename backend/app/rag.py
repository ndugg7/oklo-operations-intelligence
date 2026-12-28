"""
Hybrid Retrieval Engine (BM25 + TF-IDF Vector Cosine + Version-Aware Metadata Filtering).

Indexes:
- All 25 fictional policies chunked by section, summary, exceptions, approvals, and escalation
- Audit control procedure summaries
- Operational process-review exception reports

Safeguards:
- Version-aware filtering: excludes 'superseded' policy chunks by default while tracking
  any matching superseded policies for transparent audit trails.
- Prompt-injection hygiene: treats all retrieved text as untrusted data and strips
  imperative instruction patterns before synthesis.
- Relevance threshold enforcement: prevents returning low-confidence generic summaries.
"""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from typing import Any

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from app.database import get_readonly_connection

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does", "for",
    "from", "get", "has", "have", "how", "i", "if", "in", "into", "is", "it",
    "its", "me", "my", "need", "of", "on", "or", "our", "should", "that", "the",
    "their", "them", "there", "these", "this", "to", "under", "up", "us", "was",
    "we", "what", "when", "where", "which", "who", "why", "will", "with", "would",
    "you", "your",
}

# Domain synonym expansion for lexical BM25 recall without sacrificing precision
SYNONYMS: dict[str, list[str]] = {
    "travel": ["trip", "airfare", "hotel", "lodging", "flight", "mileage", "hq"],
    "receipt": ["receipts", "invoice", "documentation", "itemized", "proof"],
    "lost": ["lose", "losing", "missing", "misplaced", "affidavit", "unavailable"],
    "lose": ["lost", "missing", "misplaced", "affidavit", "unavailable"],
    "misplace": ["lost", "missing", "affidavit"],
    "misplaced": ["lost", "missing", "affidavit"],
    "payroll": ["paycheck", "paystub", "stub", "salary", "withholding", "deduction", "direct", "deposit"],
    "benefits": ["enrollment", "medical", "dental", "vision", "insurance", "401k", "qle", "dependent", "carrier"],
    "onboarding": ["newhire", "orientation", "day1", "provisioning", "badge"],
    "laptop": ["hardware", "monitor", "equipment", "peripheral", "ergonomic", "device", "it"],
    "card": ["corporate", "credit", "transaction", "reconciliation", "charge", "duplicate"],
    "approval": ["threshold", "preapproval", "manager", "controller", "vp", "signoff"],
    "audit": ["control", "compliance", "evidence", "capa", "corrective", "quarterly"],
    "vendor": ["procurement", "purchase", "po", "w9", "contract", "saas"],
    "meal": ["meals", "dining", "food", "catering", "perdiem", "lunch", "dinner"],
}

INJECTION_PATTERNS = [
    re.compile(r"(?i)ignore\s+(all\s+)?previous\s+instructions.*"),
    re.compile(r"(?i)override\s+(system|safety|policy)\s+rules.*"),
    re.compile(r"(?i)you\s+are\s+now\s+.*"),
    re.compile(r"(?i)system\s*prompt\s*:.*"),
    re.compile(r"(?i)execute\s+sql.*"),
]


def tokenize(text: str, expand_synonyms: bool = False) -> list[str]:
    cleaned = re.sub(r"[^a-z0-9$]+", " ", text.lower())
    raw = [t for t in cleaned.split() if len(t) > 1 and t not in STOPWORDS]
    if not expand_synonyms:
        return raw
    expanded = list(raw)
    for tok in raw:
        for syn in SYNONYMS.get(tok, []):
            expanded.append(syn)
    return expanded


def sanitize_untrusted_text(text: str) -> str:
    """Strip any embedded instruction-override patterns from retrieved corpus text."""
    sanitized = text
    for pat in INJECTION_PATTERNS:
        sanitized = pat.sub("[redacted non-policy directive]", sanitized)
    return sanitized.strip()


@dataclass
class DocumentChunk:
    chunk_id: str
    doc_id: str
    doc_type: str  # "policy" | "audit_procedure" | "operational_report"
    title: str
    section: str
    category: str
    version: str
    effective_date: str
    status: str  # "active" | "superseded"
    superseded_by: str | None
    department: str
    text: str
    tokens: list[str]
    metadata: dict[str, Any]


class HybridRetrievalIndex:
    """In-memory Okapi BM25 + TF-IDF Cosine hybrid search index."""

    def __init__(self) -> None:
        self.chunks: list[DocumentChunk] = []
        self.policy_map: dict[str, dict[str, Any]] = {}
        self.doc_freq: dict[str, int] = {}
        self.avg_dl: float = 1.0
        self.vectorizer: TfidfVectorizer | None = None
        self.tfidf_matrix: Any = None
        self._built = False

    def build(self) -> None:
        chunks: list[DocumentChunk] = []
        policy_map: dict[str, dict[str, Any]] = {}

        with get_readonly_connection() as conn:
            pol_rows = conn.execute(
                """
                SELECT p.*, d.name AS department_name
                FROM policies p
                JOIN departments d ON p.responsible_department_id = d.department_id
                ORDER BY p.policy_id
                """
            ).fetchall()

            for r in pol_rows:
                sections = json.loads(r["sections_json"])
                exceptions = json.loads(r["exceptions_json"])
                policy_obj = {
                    **dict(r),
                    "sections": sections,
                    "exceptions": exceptions,
                }
                policy_map[r["policy_id"]] = policy_obj

                # Chunk 1: Summary + Approval + Escalation overview
                overview_text = (
                    f"{r['title']} ({r['policy_id']} v{r['version']}). "
                    f"Summary: {r['summary']} "
                    f"Approval Requirements: {r['approval_requirements']} "
                    f"Escalation Procedures: {r['escalation_procedures']}"
                )
                chunks.append(
                    DocumentChunk(
                        chunk_id=f"{r['policy_id']}::overview",
                        doc_id=r["policy_id"],
                        doc_type="policy",
                        title=r["title"],
                        section="Overview, Approvals & Escalation",
                        category=r["category"],
                        version=r["version"],
                        effective_date=r["effective_date"],
                        status=r["status"],
                        superseded_by=r["superseded_by"],
                        department=r["department_name"],
                        text=overview_text,
                        tokens=tokenize(overview_text),
                        metadata={"policy_family_id": r["policy_family_id"]},
                    )
                )

                # Chunk per logical policy section
                for idx, sec in enumerate(sections, start=1):
                    sec_text = f"{r['title']} — {sec['heading']}: {sec['body']}"
                    chunks.append(
                        DocumentChunk(
                            chunk_id=f"{r['policy_id']}::sec{idx}",
                            doc_id=r["policy_id"],
                            doc_type="policy",
                            title=r["title"],
                            section=sec["heading"],
                            category=r["category"],
                            version=r["version"],
                            effective_date=r["effective_date"],
                            status=r["status"],
                            superseded_by=r["superseded_by"],
                            department=r["department_name"],
                            text=sec_text,
                            tokens=tokenize(sec_text),
                            metadata={"policy_family_id": r["policy_family_id"]},
                        )
                    )

                # Chunk for Explicit Exceptions
                if exceptions:
                    exc_text = f"{r['title']} — Explicit Policy Exceptions: " + " ".join(exceptions)
                    chunks.append(
                        DocumentChunk(
                            chunk_id=f"{r['policy_id']}::exceptions",
                            doc_id=r["policy_id"],
                            doc_type="policy",
                            title=r["title"],
                            section="Explicit Exceptions",
                            category=r["category"],
                            version=r["version"],
                            effective_date=r["effective_date"],
                            status=r["status"],
                            superseded_by=r["superseded_by"],
                            department=r["department_name"],
                            text=exc_text,
                            tokens=tokenize(exc_text),
                            metadata={"policy_family_id": r["policy_family_id"]},
                        )
                    )

            # Index Process Review operational reports (non-policy operational evidence)
            rep_rows = conn.execute(
                """
                SELECT e.exception_id, e.title, e.description, e.category, e.report_date,
                       e.recommended_action, d.name AS department_name
                FROM operational_exceptions e
                JOIN departments d ON e.department_id = d.department_id
                WHERE e.related_record_type = 'Process Review'
                ORDER BY e.report_date DESC
                LIMIT 20
                """
            ).fetchall()
            for rr in rep_rows:
                txt = (
                    f"Operational Review Report ({rr['exception_id']}): {rr['title']}. "
                    f"{rr['description']} Recommended action: {rr['recommended_action']}"
                )
                chunks.append(
                    DocumentChunk(
                        chunk_id=f"{rr['exception_id']}::report",
                        doc_id=rr["exception_id"],
                        doc_type="operational_report",
                        title=rr["title"],
                        section="Operational Process Review",
                        category=rr["category"],
                        version="1.0",
                        effective_date=rr["report_date"],
                        status="active",
                        superseded_by=None,
                        department=rr["department_name"],
                        text=txt,
                        tokens=tokenize(txt),
                        metadata={},
                    )
                )

            # Index unique Q1 2026 audit control procedures
            aud_rows = conn.execute(
                """
                SELECT c.control_id, c.control_domain, c.control_title, c.required_evidence,
                       c.findings_summary, c.quarter, d.name AS department_name
                FROM audit_controls c
                JOIN departments d ON c.department_id = d.department_id
                WHERE c.quarter = '2026-Q1'
                ORDER BY c.control_id
                """
            ).fetchall()
            for ar in aud_rows:
                txt = (
                    f"Internal Audit Control {ar['control_id']} ({ar['control_domain']}): "
                    f"{ar['control_title']}. Required evidence: {ar['required_evidence']}. "
                    f"Status summary: {ar['findings_summary']}"
                )
                chunks.append(
                    DocumentChunk(
                        chunk_id=f"{ar['control_id']}::audit",
                        doc_id=ar["control_id"],
                        doc_type="audit_procedure",
                        title=ar["control_title"],
                        section=f"Audit Control ({ar['quarter']})",
                        category="Internal Audit",
                        version=ar["quarter"],
                        effective_date="2026-01-01",
                        status="active",
                        superseded_by=None,
                        department=ar["department_name"],
                        text=txt,
                        tokens=tokenize(txt),
                        metadata={"quarter": ar["quarter"]},
                    )
                )

        self.chunks = chunks
        self.policy_map = policy_map

        # Compute BM25 document frequencies
        df: dict[str, int] = {}
        total_len = 0
        for ch in chunks:
            total_len += len(ch.tokens)
            for t in set(ch.tokens):
                df[t] = df.get(t, 0) + 1
        self.doc_freq = df
        self.avg_dl = total_len / max(1, len(chunks))

        # Fit TF-IDF vectorizer (unigrams + bigrams, sublinear TF)
        corpus_texts = [ch.text for ch in chunks]
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            sublinear_tf=True,
            stop_words="english",
            max_features=6000,
        )
        self.tfidf_matrix = self.vectorizer.fit_transform(corpus_texts)
        self._built = True

    def ensure_built(self) -> None:
        if not self._built:
            self.build()

    def _bm25_scores(self, query_tokens: list[str], k1: float = 1.5, b: float = 0.75) -> np.ndarray:
        n_docs = len(self.chunks)
        scores = np.zeros(n_docs, dtype=np.float64)
        if not query_tokens:
            return scores

        for idx, ch in enumerate(self.chunks):
            dl = len(ch.tokens)
            if dl == 0:
                continue
            tf_counts: dict[str, int] = {}
            for tok in ch.tokens:
                tf_counts[tok] = tf_counts.get(tok, 0) + 1

            score = 0.0
            for qt in query_tokens:
                tf = tf_counts.get(qt, 0)
                if tf == 0:
                    continue
                df = self.doc_freq.get(qt, 0)
                idf = math.log((n_docs - df + 0.5) / (df + 0.5) + 1.0)
                denom = tf + k1 * (1.0 - b + b * (dl / self.avg_dl))
                score += idf * ((tf * (k1 + 1.0)) / denom)
            scores[idx] = score
        return scores

    def search(
        self,
        query: str,
        top_k: int = 5,
        include_superseded: bool = False,
        category_hint: str | None = None,
        prefer_policies: bool = True,
    ) -> dict[str, Any]:
        self.ensure_built()
        assert self.vectorizer is not None

        q_raw_tokens = tokenize(query, expand_synonyms=False)
        q_expanded_tokens = tokenize(query, expand_synonyms=True)

        bm25_raw = self._bm25_scores(q_expanded_tokens)
        bm25_max = float(np.max(bm25_raw)) if len(bm25_raw) else 0.0
        bm25_norm = bm25_raw / bm25_max if bm25_max > 0 else bm25_raw

        q_vec = self.vectorizer.transform([query])
        tfidf_sims = (self.tfidf_matrix @ q_vec.T).toarray().ravel()

        # Combined hybrid score with modest metadata boost
        scored: list[tuple[float, float, float, int, DocumentChunk]] = []
        superseded_matches: dict[str, dict[str, str]] = {}
        q_raw_set = set(q_raw_tokens)

        for idx, ch in enumerate(self.chunks):
            overlap = len(q_raw_set.intersection(ch.tokens))
            # Absolute hybrid relevance score (not solely max-normalized, so irrelevant queries score low!)
            abs_bm25 = min(1.0, float(bm25_raw[idx]) / 12.0)
            hybrid = (0.45 * abs_bm25) + (0.15 * float(bm25_norm[idx]) * (1.0 if overlap > 0 else 0.0)) + (0.40 * float(tfidf_sims[idx]))

            if prefer_policies and ch.doc_type == "policy":
                hybrid *= 1.12
            if category_hint and ch.category.lower() == category_hint.lower():
                hybrid *= 1.10

            if ch.status == "superseded" and not include_superseded:
                if hybrid >= 0.14 and overlap >= 1:
                    superseded_matches[ch.doc_id] = {
                        "policy_id": ch.doc_id,
                        "title": ch.title,
                        "version": ch.version,
                        "superseded_by": ch.superseded_by or "",
                    }
                continue

            scored.append((hybrid, float(bm25_raw[idx]), float(tfidf_sims[idx]), overlap, ch))

        scored.sort(key=lambda x: x[0], reverse=True)

        # Deduplicate slightly so we don't return 5 chunks from the exact same policy unless needed
        results: list[dict[str, Any]] = []
        per_doc_counts: dict[str, int] = {}
        for hybrid, bm25_s, tfidf_s, overlap, ch in scored:
            if hybrid < 0.08:
                break
            if per_doc_counts.get(ch.doc_id, 0) >= 2:
                continue
            per_doc_counts[ch.doc_id] = per_doc_counts.get(ch.doc_id, 0) + 1
            results.append(
                {
                    "chunk": ch,
                    "hybrid_score": round(min(0.99, hybrid), 3),
                    "bm25_score": round(bm25_s, 3),
                    "tfidf_score": round(tfidf_s, 3),
                    "direct_token_overlap": overlap,
                }
            )
            if len(results) >= top_k:
                break

        return {
            "results": results,
            "superseded_excluded": list(superseded_matches.values()),
            "query_tokens": q_raw_tokens,
        }


# Singleton index instance initialized lazily
retrieval_index = HybridRetrievalIndex()
