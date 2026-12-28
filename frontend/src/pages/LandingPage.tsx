import React from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  CreditCard,
  ExternalLink,
  MessageSquareText,
  ShieldCheck,
} from 'lucide-react';

export const LandingPage: React.FC = () => {
  return (
    <div>
      <section className="landing-hero">
        <span className="landing-eyebrow">Independent Portfolio Proof of Concept</span>
        <h1 className="landing-title">Operations Intelligence</h1>
        <p style={{ margin: '0 0 14px', fontSize: 14, fontWeight: 600, color: 'var(--accent-primary)' }}>
          AI-Assisted Business Operations, Policy &amp; Compliance Platform · Created by Nandlal Duggirala
        </p>
        <p className="landing-lead">
          Supporting an application for the <strong>Operations Associate</strong> role at Oklo Inc. As an advanced
          clean-energy organization scales across engineering, finance, people operations, and commercial teams,
          internal business operations must handle rising inquiry volumes, policy revisions, monthly corporate card
          reconciliation, and recurring internal control reviews without sacrificing accuracy, confidentiality, or
          employee experience.
        </p>

        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap', alignItems: 'center' }}>
          <Link to="/overview" className="btn btn-primary">
            Open Interactive Demonstration <ArrowRight size={15} />
          </Link>
          <Link to="/knowledge" className="btn btn-secondary">
            Data Dictionary &amp; Methodology
          </Link>
          <a
            href="https://github.com/ndugg7/oklo-operations-intelligence"
            target="_blank"
            rel="noreferrer"
            className="btn btn-secondary"
          >
            GitHub Repository <ExternalLink size={14} />
          </a>
        </div>
      </section>

      <div className="callout callout-warn">
        <strong>Synthetic Data &amp; Scope Disclaimer:</strong> This application is an independent portfolio project
        created by Nandlal Duggirala and is <strong>not</strong> an official Oklo Inc. system. All 150 employees, 8
        departments, 25 policy documents, 1,500 operational requests, 2,000 corporate card transactions, 1,843
        receipts/invoices, 100 audit controls, 150 operational exceptions, and 75 corrective actions are 100% fictional
        and deterministically generated (seed <span className="mono">20260401</span>). Scope is strictly internal
        administrative business operations — not nuclear plant operations, reactor engineering, or NRC regulatory
        compliance.
      </div>

      <div style={{ marginBottom: 14 }}>
        <h2 className="panel-title" style={{ fontSize: 17 }}>
          Three Primary Demonstration Workflows
        </h2>
        <p className="panel-meta" style={{ margin: '4px 0 0' }}>
          Launch any core workflow directly below to verify deterministic analytics, version-aware policy retrieval,
          supporting evidence inspection, and downloadable management reports.
        </p>
      </div>

      <div className="grid-3">
        <div className="panel" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: 'var(--accent-primary)', marginBottom: 8 }}>
              <MessageSquareText size={18} />
              <span style={{ fontSize: 11.5, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.06em' }}>
                Scenario 1 · Policy Intelligence
              </span>
            </div>
            <h3 style={{ margin: '0 0 8px', fontSize: 16 }}>Employee Travel Policy Inquiry</h3>
            <p style={{ margin: '0 0 12px', fontSize: 13, color: 'var(--text-secondary)' }}>
              Ask what documentation is required after business travel. The hybrid BM25 + TF-IDF retriever fetches
              current fictional policy <span className="mono">POL-TRV-001 v2.1</span>, explicitly excludes superseded{' '}
              <span className="mono">v1.0</span>, cites source sections, and states escalation paths — while abstaining
              on out-of-scope or unsupported questions.
            </p>
          </div>
          <Link
            to="/copilot?q=What+documentation+do+I+need+to+submit+after+business+travel%3F"
            className="btn btn-primary btn-sm"
            style={{ width: 'fit-content' }}
          >
            Run Scenario 1 <ArrowRight size={14} />
          </Link>
        </div>

        <div className="panel" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: 'var(--accent-primary)', marginBottom: 8 }}>
              <CreditCard size={18} />
              <span style={{ fontSize: 11.5, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.06em' }}>
                Scenario 2 · Financial Operations
              </span>
            </div>
            <h3 style={{ margin: '0 0 8px', fontSize: 16 }}>Monthly Corporate Card Reconciliation</h3>
            <p style={{ margin: '0 0 12px', fontSize: 13, color: 'var(--text-secondary)' }}>
              Review March 2026 corporate card spend in integer cents, surface missing receipts, suspected duplicate
              pairs (flagged for human verification, never auto-labeled fraud), and invoice mismatches without
              double-counting overlapping exposures, then download the Finance review packet.
            </p>
          </div>
          <Link to="/expenses?month=2026-03" className="btn btn-primary btn-sm" style={{ width: 'fit-content' }}>
            Run Scenario 2 <ArrowRight size={14} />
          </Link>
        </div>

        <div className="panel" style={{ display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: 'var(--accent-primary)', marginBottom: 8 }}>
              <ShieldCheck size={18} />
              <span style={{ fontSize: 11.5, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.06em' }}>
                Scenario 3 · Internal Audit Readiness
              </span>
            </div>
            <h3 style={{ margin: '0 0 8px', fontSize: 16 }}>Quarterly Internal Audit Preparation</h3>
            <p style={{ margin: '0 0 12px', fontSize: 13, color: 'var(--text-secondary)' }}>
              Assess Q1 2026 internal administrative control readiness across 8 departments, locate missing evidence
              packets and overdue corrective actions (CAPAs), inspect each control&apos;s governing policy, and export
              a concise quarterly management report.
            </p>
          </div>
          <Link to="/audit?quarter=2026-Q1" className="btn btn-primary btn-sm" style={{ width: 'fit-content' }}>
            Run Scenario 3 <ArrowRight size={14} />
          </Link>
        </div>
      </div>

      <div className="panel">
        <div className="panel-header">
          <h3 className="panel-title">Architecture &amp; Governance Highlights</h3>
          <span className="badge badge-ok">11 / 11 Data Validation Checks Passing</span>
        </div>
        <div className="grid-3" style={{ marginBottom: 0 }}>
          <div>
            <strong style={{ fontSize: 13 }}>Deterministic Read-Only Analytics</strong>
            <p style={{ margin: '4px 0 0', fontSize: 12.5, color: 'var(--text-secondary)' }}>
              Every dashboard metric is calculated directly from SQLite in read-only mode using integer cents for
              currency, explicit denominators, and zero-division guards.
            </p>
          </div>
          <div>
            <strong style={{ fontSize: 13 }}>Version-Aware Hybrid RAG</strong>
            <p style={{ margin: '4px 0 0', fontSize: 12.5, color: 'var(--text-secondary)' }}>
              Combines Okapi BM25 lexical ranking, TF-IDF bigram cosine similarity, superseded-policy exclusion,
              prompt-injection hygiene, and strict out-of-scope abstention.
            </p>
          </div>
          <div>
            <strong style={{ fontSize: 13 }}>Human-in-the-Loop Controls</strong>
            <p style={{ margin: '4px 0 0', fontSize: 12.5, color: 'var(--text-secondary)' }}>
              Never auto-approves expenses, executes financial/payroll changes, or claims regulatory compliance.
              Produces auditable evidence and clear escalation guidance.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
