"""
Deterministic synthetic dataset generator for Operations Intelligence.

Generates a completely fictional, internally consistent 12-month operational dataset
(2025-04-01 to 2026-03-31, AS_OF_DATE = 2026-03-31) stored in SQLite.
All monetary amounts are stored in integer cents.
Seed: 20260401.
"""

from __future__ import annotations

import json
import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

from policy_corpus import DEPARTMENTS, DISCLAIMER, POLICIES

SEED = 20260401
PERIOD_START = date(2025, 4, 1)
PERIOD_END = date(2026, 3, 31)
AS_OF_DATE = date(2026, 3, 31)

MONTHS = [
    ("2025-04", date(2025, 4, 1), date(2025, 4, 30)),
    ("2025-05", date(2025, 5, 1), date(2025, 5, 31)),
    ("2025-06", date(2025, 6, 1), date(2025, 6, 30)),
    ("2025-07", date(2025, 7, 1), date(2025, 7, 31)),
    ("2025-08", date(2025, 8, 1), date(2025, 8, 31)),
    ("2025-09", date(2025, 9, 1), date(2025, 9, 30)),
    ("2025-10", date(2025, 10, 1), date(2025, 10, 31)),
    ("2025-11", date(2025, 11, 1), date(2025, 11, 30)),
    ("2025-12", date(2025, 12, 1), date(2025, 12, 31)),
    ("2026-01", date(2026, 1, 1), date(2026, 1, 31)),
    ("2026-02", date(2026, 2, 1), date(2026, 2, 28)),
    ("2026-03", date(2026, 3, 1), date(2026, 3, 31)),
]

# Clearly synthetic, ordinary-sounding fictional name pools (no real Oklo staff)
FIRST_NAMES = [
    "Aarav", "Elena", "Marcus", "Priya", "Daniel", "Hannah", "Keiko", "Mateo",
    "Nadia", "Samuel", "Clara", "Devon", "Sonia", "Lucas", "Mei", "Trevor",
    "Amara", "Owen", "Farah", "Caleb", "Tessa", "Victor", "Rohan", "Lydia",
    "Gavin", "Yuki", "Daria", "Noah", "Anika", "Brett", "Leila", "Simon",
    "Naomi", "Rafael", "Kendra", "Tariq", "Maren", "Eli", "Zoya", "Colin",
]
LAST_NAMES = [
    "Patel", "Morales", "Chen", "Vance", "Okafor", "Lindholm", "Kowalski", "Nguyen",
    "Alvarez", "Bennett", "Sato", "Haddad", "Brooks", "Nair", "Galloway", "Kim",
    "Ferreira", "Sorensen", "Kulkarni", "Mercer", "Tanaka", "Chavez", "Dalton", "Bauer",
    "Ibrahim", "Whitaker", "Park", "Delgado", "Sinclair", "Menon", "Holm", "Caruso",
]

DEPT_EMPLOYEE_COUNTS = {
    "DEPT-01": 16,  # Business Operations
    "DEPT-02": 14,  # People Operations
    "DEPT-03": 16,  # Finance
    "DEPT-04": 18,  # Information Technology
    "DEPT-05": 42,  # Engineering
    "DEPT-06": 18,  # Business Development
    "DEPT-07": 14,  # Legal and Administration
    "DEPT-08": 12,  # Executive Operations
}  # Sum = 150

SLA_BY_PRIORITY = {
    "Urgent": 2,
    "High": 4,
    "Medium": 7,
    "Low": 12,
}

REQUEST_TEMPLATES = [
    # Repeated high-frequency cluster #1: Travel documentation & quarterly HQ meal rules (post-v2.1 update)
    {
        "category": "Travel & Reimbursement",
        "responsible_department_id": "DEPT-01",
        "policy_id": "POL-TRV-001",
        "question_topic": "Post-travel receipt & $75 meal cap rules",
        "subject": "Clarification on itemized travel receipts and $75/day meal limit",
        "description": "Employee asked whether the $75/day meal limit is a flat per diem or requires itemized receipts after quarterly HQ travel.",
        "is_repeated": 1,
        "weight": 18,
        "next_action": "Share POL-TRV-001 v2.1 quick-reference guide and remind traveler that itemized receipts >= $25 are due within 10 business days.",
    },
    {
        "category": "Travel & Reimbursement",
        "responsible_department_id": "DEPT-01",
        "policy_id": "POL-RMT-015",
        "question_topic": "Quarterly HQ travel lodging cap & booking window",
        "subject": "Quarterly Santa Clara HQ visit hotel cap exception inquiry",
        "description": "Remote employee requested guidance when preferred Bay Area hotel rates exceeded the $275/night Tier-1 cap during a conference week.",
        "is_repeated": 1,
        "weight": 12,
        "next_action": "Verify 14-day booking window and collect comparable hotel rate screenshot per POL-TRV-001 v2.1 exception rules.",
    },
    {
        "category": "Travel & Reimbursement",
        "responsible_department_id": "DEPT-03",
        "policy_id": "POL-EXP-002",
        "question_topic": "Out-of-pocket reimbursement status & ACH timeline",
        "subject": "Status check on submitted out-of-pocket expense reimbursement",
        "description": "Employee followed up on payout timing for an approved out-of-pocket business expense report.",
        "is_repeated": 0,
        "weight": 7,
        "next_action": "Confirm Finance approval date and advise employee of next biweekly ACH reimbursement batch.",
    },
    # Repeated high-frequency cluster #2: Lost receipts & card thresholds
    {
        "category": "Receipt & Card Documentation",
        "responsible_department_id": "DEPT-01",
        "policy_id": "POL-LRA-021",
        "question_topic": "Lost corporate card receipt affidavit steps",
        "subject": "How to document a lost corporate card receipt",
        "description": "Cardholder misplaced a meal or transit receipt and asked how to clear the missing documentation flag before monthly close.",
        "is_repeated": 1,
        "weight": 14,
        "next_action": "Instruct employee to request merchant copy first; if unavailable, submit signed Lost Receipt Affidavit (POL-LRA-021) within 10 business days.",
    },
    {
        "category": "Receipt & Card Documentation",
        "responsible_department_id": "DEPT-03",
        "policy_id": "POL-CRD-003",
        "question_topic": "Corporate card $500 / $2,500 pre-approval threshold",
        "subject": "Approval check for corporate card purchase above $500",
        "description": "Employee asked whether a planned vendor or equipment charge requires manager or VP/Finance pre-approval under current policy v1.4.",
        "is_repeated": 1,
        "weight": 10,
        "next_action": "Confirm charge amount against POL-CRD-003 v1.4 tiers (>$500 manager; >$2,500 VP + Controller) and attach written sign-off.",
    },
    # Repeated high-frequency cluster #3: Benefits QLE & enrollment errors
    {
        "category": "Benefits Administration",
        "responsible_department_id": "DEPT-02",
        "policy_id": "POL-BEN-006",
        "question_topic": "Qualifying Life Event (QLE) 30-day window & dependent docs",
        "subject": "Qualifying Life Event enrollment documentation question",
        "description": "Employee asked which documents are needed to add a dependent and how the 30-day QLE portal deadline works under v2.0.",
        "is_repeated": 1,
        "weight": 12,
        "next_action": "Route to People Operations (DEPT-02) to verify QLE date and portal document upload within the 30-calendar-day window.",
    },
    {
        "category": "Benefits Administration",
        "responsible_department_id": "DEPT-02",
        "policy_id": "POL-BEN-006",
        "question_topic": "Incorrect benefits plan tier or carrier sync issue",
        "subject": "Correction needed for benefits enrollment deduction",
        "description": "Employee reported a discrepancy between selected medical/dental tier and carrier or pay-stub deduction.",
        "is_repeated": 0,
        "weight": 7,
        "next_action": "Escalate to People Operations Benefits Lead (DEPT-02) to audit election timestamp and coordinate carrier/payroll sync.",
    },
    # Payroll inquiries
    {
        "category": "Payroll Inquiry",
        "responsible_department_id": "DEPT-03",
        "policy_id": "POL-PAY-005",
        "question_topic": "Pay stub deduction or tax withholding discrepancy",
        "subject": "Payroll withholding or deduction verification request",
        "description": "Employee requested review of state tax withholding or benefit deduction line on most recent pay stub.",
        "is_repeated": 0,
        "weight": 8,
        "next_action": "Triage via Business Operations and route confidentially to Finance Payroll (DEPT-03) for human verification.",
    },
    {
        "category": "Payroll Inquiry",
        "responsible_department_id": "DEPT-03",
        "policy_id": "POL-PAY-005",
        "question_topic": "Direct deposit update or off-cycle pay adjustment",
        "subject": "Direct deposit timing and payroll adjustment inquiry",
        "description": "Employee updated direct deposit details close to payroll cutoff and asked when changes take effect.",
        "is_repeated": 0,
        "weight": 5,
        "next_action": "Verify payroll cutoff date with Finance Payroll (DEPT-03); confirm off-cycle threshold (> $250) if underpayment occurred.",
    },
    # IT Equipment & Access
    {
        "category": "IT Equipment & Access",
        "responsible_department_id": "DEPT-04",
        "policy_id": "POL-IT-008",
        "question_topic": "Home-office $400 peripheral allowance & standard hardware",
        "subject": "Ergonomic monitor and peripheral allowance request",
        "description": "Remote/hybrid employee requested clarification or approval for home-office monitor and dock under the $400 allowance.",
        "is_repeated": 1,
        "weight": 9,
        "next_action": "Confirm employee has not exhausted the one-time $400 peripheral allowance and coordinate IT asset tagging.",
    },
    {
        "category": "IT Equipment & Access",
        "responsible_department_id": "DEPT-04",
        "policy_id": "POL-SAA-018",
        "question_topic": "New workplace SaaS license or seat renewal",
        "subject": "Approval request for team software license",
        "description": "Team member requested a paid SaaS seat not currently listed in the pre-approved workplace catalog.",
        "is_repeated": 0,
        "weight": 6,
        "next_action": "Submit IT security review and Finance budget check per POL-SAA-018 before charging any corporate card.",
    },
    # Onboarding Support
    {
        "category": "Onboarding Support",
        "responsible_department_id": "DEPT-02",
        "policy_id": "POL-ONB-007",
        "question_topic": "Two-week HQ onboarding travel & Day-1 readiness",
        "subject": "New hire HQ orientation logistics and badge/laptop checklist",
        "description": "Hiring manager or new hire requested status on Day-1 laptop delivery, badge activation, and initial two-week HQ hotel logistics.",
        "is_repeated": 0,
        "weight": 7,
        "next_action": "Coordinate across People Ops, IT, and Business Ops to confirm checklist completion 48 hours before start date.",
    },
    # Procurement & Vendor
    {
        "category": "Procurement & Vendor",
        "responsible_department_id": "DEPT-07",
        "policy_id": "POL-PRC-009",
        "question_topic": "New vendor W-9 onboarding & PO threshold ($2.5k/$10k)",
        "subject": "Vendor intake and Purchase Order approval request",
        "description": "Department coordinator submitted a new administrative vendor for W-9 verification and PO issuance.",
        "is_repeated": 0,
        "weight": 6,
        "next_action": "Collect W-9/banking verification for Finance and verify two competitive quotes if total spend >= $10,000.",
    },
    # Policy Clarification
    {
        "category": "Policy Clarification",
        "responsible_department_id": "DEPT-01",
        "policy_id": "POL-TRN-019",
        "question_topic": "Annual $2,000 conference & training budget eligibility",
        "subject": "Professional development and conference budget inquiry",
        "description": "Employee asked whether an industry conference registration and associated travel count separately against the $2,000 learning budget.",
        "is_repeated": 0,
        "weight": 5,
        "next_action": "Clarify POL-TRN-019 budget rules with People Ops and confirm manager pre-approval before registration.",
    },
    {
        "category": "Policy Clarification",
        "responsible_department_id": "DEPT-07",
        "policy_id": "POL-CNF-011",
        "question_topic": "Confidential document handling & retention rules",
        "subject": "Guidance on sharing operational documents with external vendor",
        "description": "Team member requested confirmation on NDA and encrypted transfer requirements before sharing internal administrative files.",
        "is_repeated": 0,
        "weight": 4,
        "next_action": "Verify NDA execution with Legal and Administration (DEPT-07) and enforce encrypted transfer per POL-CNF-011.",
    },
]

VENDORS_BY_CATEGORY = {
    "Airfare & Rail": [
        ("Pacific Sky Airlines (Fictional)", 28000, 92000),
        ("WestCoast Air Lines (Fictional)", 31000, 88000),
        ("BayLink Commuter Rail (Fictional)", 2200, 14500),
    ],
    "Lodging": [
        ("Silicon Valley Plaza Hotel (Fictional)", 22000, 118000),
        ("Santa Clara Meridian Suites (Fictional)", 24000, 125000),
        ("Capital District Inn (Fictional)", 18500, 79000),
    ],
    "Ground Transport": [
        ("MetroRide Transit (Fictional)", 1800, 9500),
        ("BayArea Shuttle Co (Fictional)", 3200, 16000),
        ("Horizon Fleet Rentals (Fictional)", 9500, 38000),
    ],
    "Travel & Team Meals": [
        ("Orchard Bistro & Grill (Fictional)", 2100, 29500),
        ("Mission Street Cafe (Fictional)", 1800, 12000),
        ("Harborview Catering Co (Fictional)", 14000, 68000),
    ],
    "Workplace Software & SaaS": [
        ("CloudWork Suite Inc (Fictional)", 4900, 145000),
        ("DocFlow Enterprise (Fictional)", 6500, 185000),
        ("MetricPulse Analytics (Fictional)", 8900, 210000),
    ],
    "Office & IT Supplies": [
        ("TechDesk Peripherals (Fictional)", 3500, 62000),
        ("Valley Office Supply (Fictional)", 2400, 39000),
        ("ErgoWorks Direct (Fictional)", 12500, 44000),
    ],
    "Conferences & Training": [
        ("CleanEnergy Ops Summit (Fictional)", 45000, 285000),
        ("Enterprise Ops Institute (Fictional)", 29000, 145000),
    ],
    "Professional Services": [
        ("Redwood Advisory Group (Fictional)", 45000, 320000),
        ("ClearPath Recruiting Tools (Fictional)", 35000, 240000),
    ],
}

POLICY_FOR_EXPENSE_CATEGORY = {
    "Airfare & Rail": "POL-TRV-001",
    "Lodging": "POL-TRV-001",
    "Ground Transport": "POL-TRV-001",
    "Travel & Team Meals": "POL-MLS-020",
    "Workplace Software & SaaS": "POL-SAA-018",
    "Office & IT Supplies": "POL-IT-008",
    "Conferences & Training": "POL-TRN-019",
    "Professional Services": "POL-PRC-009",
}

AUDIT_CONTROL_CATALOG = [
    ("Expense Controls", "Monthly Corporate Card Statement Reconciliation Sign-off", "DEPT-01", "POL-REC-014", "Signed monthly reconciliation checklist and exception log", "Business Operations"),
    ("Expense Controls", "Itemized Receipt Completeness Sampling (>= $25)", "DEPT-03", "POL-RCP-004", "25-transaction quarterly receipt sample and variance workpaper", "Finance Operations"),
    ("Expense Controls", "High-Value Spend Pre-Approval Verification (> $500 / > $2,500)", "DEPT-03", "POL-CRD-003", "Pre-approval emails/tickets matched to charges exceeding thresholds", "Finance Operations"),
    ("Expense Controls", "Lost Receipt Affidavit Cap & Controller Sign-off Review", "DEPT-01", "POL-LRA-021", "Affidavit ledger confirming <= 3 per employee and Controller sign-off >= $150", "Business Operations"),
    ("Travel Controls", "Quarterly HQ Travel Lodging Cap & Exception Documentation", "DEPT-01", "POL-TRV-001", "Sampled HQ travel folios and rate-exception screenshots", "Business Operations"),
    ("Travel Controls", "Business Meals Attendee List & Upward Approval Check", "DEPT-06", "POL-MLS-020", "Commercial dining receipts with attendee rosters and manager approvals", "Business Development Ops"),
    ("Payroll & Benefits Admin", "Payroll Discrepancy Dual-Verification Audit Log", "DEPT-03", "POL-PAY-005", "Payroll adjustment tickets showing Preparer and Controller dual sign-off", "Finance Payroll"),
    ("Payroll & Benefits Admin", "Benefits QLE 30-Day Documentation & Carrier Reconciliation", "DEPT-02", "POL-BEN-006", "Quarterly QLE enrollment log reconciled against carrier invoice roster", "People Operations"),
    ("Payroll & Benefits Admin", "Employee Onboarding Pre-Day-1 Checklist Completion", "DEPT-02", "POL-ONB-007", "Completed cross-functional onboarding checklists for quarterly hires", "People Operations"),
    ("Access & IT Provisioning", "Separated Employee Same-Day SSO Revocation Verification", "DEPT-04", "POL-OFF-017", "HR separation roster cross-checked against IT IdP revocation timestamps", "IT Operations"),
    ("Access & IT Provisioning", "IT Hardware Asset Inventory & Peripheral Allowance Cap Check", "DEPT-04", "POL-IT-008", "Endpoint asset register reconciled to quarterly hardware purchases", "IT Operations"),
    ("Access & IT Provisioning", "Workplace SaaS License Renewal & Shadow-IT Card Audit", "DEPT-04", "POL-SAA-018", "SaaS inventory reconciled against recurring corporate card charges", "IT Operations"),
    ("Procurement Documentation", "New Administrative Vendor W-9 & Banking Verification", "DEPT-03", "POL-PRC-009", "Vendor onboarding packets with W-9 and dual-verified ACH records", "Finance Accounts Payable"),
    ("Procurement Documentation", "Competitive Quote & Legal Review Check (>= $10,000 Spend)", "DEPT-07", "POL-PRC-009", "Purchase orders >= $10k with two quotes or sole-source approval", "Legal and Administration"),
    ("Policy Governance", "Quarterly Policy Version Register & Superseded Archive Check", "DEPT-01", "POL-RET-010", "Active policy index verifying superseded versions are clearly marked", "Business Operations"),
    ("Policy Governance", "New-Hire Policy Acknowledgment Completion Rate", "DEPT-02", "POL-ONB-007", "LMS/HR attestation report for Travel, Confidentiality, and IT policies", "People Operations"),
    ("Confidentiality & Retention", "Restricted HR/Finance Folder Access Least-Privilege Review", "DEPT-07", "POL-CNF-011", "Quarterly permission audit of restricted HR and Finance shared drives", "Legal and Administration"),
    ("Confidentiality & Retention", "Administrative Incident Response SLA & Closure Review", "DEPT-01", "POL-INC-012", "Incident register showing 4-hour triage and root-cause sign-offs", "Business Operations"),
    ("Cross-Functional Ops", "Escalated Employee Request SLA & Handoff Review", "DEPT-01", "POL-ESC-016", "Quarterly escalation log verifying cross-team ownership resolution", "Business Operations"),
    ("Cross-Functional Ops", "Engineering Travel & Conference Budget Pre-Approval Sample", "DEPT-05", "POL-TRN-019", "Sampled Engineering conference registrations vs $2,000 annual cap", "Engineering Operations"),
    ("Cross-Functional Ops", "Engineering Software & Workstation Exception Sign-off", "DEPT-05", "POL-IT-008", "VP and IT approvals for non-standard engineering workstation requests", "Engineering Operations"),
    ("Cross-Functional Ops", "Executive Off-site & Board Logistics Reconciliation", "DEPT-08", "POL-REC-014", "Executive event invoices matched to approved budgets and receipts", "Executive Operations"),
    ("Cross-Functional Ops", "Executive Confidentiality & External Sharing NDA Check", "DEPT-08", "POL-CNF-011", "External partner data-room sharing log verified against active NDAs", "Executive Operations"),
    ("Confidentiality & Retention", "Document Retention 7-Year Financial Archive Integrity Check", "DEPT-07", "POL-RET-010", "Archive completeness verification for prior-quarter reconciliation packets", "Legal and Administration"),
    ("Expense Controls", "Commercial Client Entertainment Policy Adherence Review", "DEPT-06", "POL-MLS-020", "Quarterly review of client meal expenses > $100/person for VP sign-off", "Business Development Ops"),
]  # 25 controls per quarter x 4 quarters = 100 audit controls!


def random_date_between(rng: random.Random, start: date, end: date) -> date:
    if end <= start:
        return start
    delta = (end - start).days
    return start + timedelta(days=rng.randint(0, delta))


def add_business_days(start: date, business_days: int) -> date:
    current = start
    added = 0
    while added < business_days:
        current += timedelta(days=1)
        if current.weekday() < 5:
            added += 1
    return current


def generate_database(db_path: Path) -> dict[str, int]:
    rng = random.Random(SEED)
    schema_path = Path(__file__).parent / "schema.sql"
    schema_sql = schema_path.read_text(encoding="utf-8")

    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(str(db_path))
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.executescript(schema_sql)

    # 0. Metadata
    metadata_rows = [
        ("seed", str(SEED)),
        ("period_start", PERIOD_START.isoformat()),
        ("period_end", PERIOD_END.isoformat()),
        ("as_of_date", AS_OF_DATE.isoformat()),
        ("disclaimer", DISCLAIMER),
        ("generator_version", "1.0.0"),
    ]
    conn.executemany("INSERT INTO dataset_metadata (key, value) VALUES (?, ?)", metadata_rows)

    # 1. Departments (8)
    conn.executemany(
        """
        INSERT INTO departments (department_id, name, cost_center, functional_lead_role, description)
        VALUES (:department_id, :name, :cost_center, :functional_lead_role, :description)
        """,
        DEPARTMENTS,
    )

    # 2. Policies (25: 21 active + 4 superseded)
    policy_rows = []
    for p in POLICIES:
        policy_rows.append(
            (
                p["policy_id"],
                p["policy_family_id"],
                p["title"],
                p["category"],
                p["version"],
                p["status"],
                p["superseded_by"],
                p["effective_date"],
                p["superseded_date"],
                p["responsible_department_id"],
                p["summary"],
                json.dumps(p["sections"]),
                json.dumps(p["exceptions"]),
                p["approval_requirements"],
                p["escalation_procedures"],
                DISCLAIMER,
            )
        )
    conn.executemany(
        """
        INSERT INTO policies (
            policy_id, policy_family_id, title, category, version, status,
            superseded_by, effective_date, superseded_date, responsible_department_id,
            summary, sections_json, exceptions_json, approval_requirements,
            escalation_procedures, disclaimer
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        policy_rows,
    )

    # 3. Fictional Employees (150)
    used_names: set[str] = set()
    employees: list[dict] = []
    emp_counter = 1
    work_arrangements = ["HQ - Santa Clara", "Remote (Quarterly HQ Travel)", "Hybrid"]
    work_weights = [0.46, 0.34, 0.20]

    for dept_id, count in DEPT_EMPLOYEE_COUNTS.items():
        for i in range(count):
            while True:
                full_name = f"{rng.choice(FIRST_NAMES)} {rng.choice(LAST_NAMES)}"
                if full_name not in used_names:
                    used_names.add(full_name)
                    break

            # 140 Active, 4 On Leave, 6 Separated overall
            if emp_counter in {19, 57, 94, 132}:
                status = "On Leave"
            elif emp_counter in {28, 63, 88, 109, 127, 146}:
                status = "Separated"
            else:
                status = "Active"

            # Onboarding dates span 2022-01-10 to 2025-11-15 so everyone has realistic tenure
            if i < int(count * 0.78):
                onboard_date = random_date_between(rng, date(2022, 1, 10), date(2025, 3, 25))
            else:
                onboard_date = random_date_between(rng, date(2025, 4, 1), date(2025, 11, 15))

            arrangement = rng.choices(work_arrangements, weights=work_weights, k=1)[0]
            emp = {
                "employee_id": f"EMP-{emp_counter:04d}",
                "display_name": full_name,
                "department_id": dept_id,
                "employment_status": status,
                "work_arrangement": arrangement,
                "onboarding_date": onboard_date,
            }
            employees.append(emp)
            emp_counter += 1

    conn.executemany(
        """
        INSERT INTO employees (
            employee_id, display_name, department_id, employment_status,
            work_arrangement, onboarding_date, is_synthetic
        ) VALUES (?, ?, ?, ?, ?, ?, 1)
        """,
        [
            (
                e["employee_id"],
                e["display_name"],
                e["department_id"],
                e["employment_status"],
                e["work_arrangement"],
                e["onboarding_date"].isoformat(),
            )
            for e in employees
        ],
    )

    # 4. Employee Operational Requests (1,500)
    # Monthly volume grows modestly over the 12-month scaling period (98 -> 152/month = 1,500 exact)
    monthly_req_counts = [98, 104, 110, 128, 122, 124, 130, 126, 132, 136, 138, 152]
    assert sum(monthly_req_counts) == 1500

    template_weights = [t["weight"] for t in REQUEST_TEMPLATES]
    priorities = ["Urgent", "High", "Medium", "Low"]
    priority_weights = [0.06, 0.22, 0.50, 0.22]
    escalation_reasons_pool = [
        "Policy exception above standard threshold requires Finance/Lead review",
        "Cross-functional dependency between People Ops and Finance Payroll",
        "SLA target exceeded due to missing vendor or carrier confirmation",
        "Ambiguity after July 2025 policy version update required clarification",
        "Requires Department Lead approval before administrative processing",
    ]

    request_rows = []
    req_idx = 1
    for m_idx, (month_str, m_start, m_end) in enumerate(MONTHS):
        count_for_month = monthly_req_counts[m_idx]
        for _ in range(count_for_month):
            # Pick employee already onboarded by m_end
            eligible_emps = [e for e in employees if e["onboarding_date"] <= m_end]
            emp = rng.choice(eligible_emps)
            earliest_submit = max(m_start, emp["onboarding_date"])
            submitted = random_date_between(rng, earliest_submit, m_end)

            # Slight spike in travel/meal policy inquiries after July 2025 v2.1 update (m_idx >= 3)
            local_weights = list(template_weights)
            if m_idx >= 3:
                local_weights[0] = 24  # Travel receipt & $75 meal cap confusion
                local_weights[3] = 17  # Lost receipt affidavit
            if m_idx >= 4:
                local_weights[5] = 15  # Benefits v2.0 QLE portal window

            tpl = rng.choices(REQUEST_TEMPLATES, weights=local_weights, k=1)[0]
            priority = rng.choices(priorities, weights=priority_weights, k=1)[0]
            if tpl["category"] == "Payroll Inquiry" and rng.random() < 0.35:
                priority = "High"
            sla_days = SLA_BY_PRIORITY[priority]

            # Recent months have realistic open backlog; older months are overwhelmingly resolved
            if m_idx <= 8:
                is_resolved = rng.random() < 0.992
            elif m_idx == 9:
                is_resolved = rng.random() < 0.96
            elif m_idx == 10:
                is_resolved = rng.random() < 0.88
            else:  # 2026-03
                is_resolved = rng.random() < 0.56

            if is_resolved:
                # Department-specific realistic resolution distributions (Finance & Legal slightly slower)
                resp_dept = tpl["responsible_department_id"]
                base_days = {
                    "DEPT-01": (1, 6),
                    "DEPT-02": (2, 8),
                    "DEPT-03": (2, 10),
                    "DEPT-04": (1, 5),
                    "DEPT-07": (3, 12),
                }.get(resp_dept, (1, 7))
                if priority == "Urgent":
                    dur = rng.randint(0, 3)
                elif priority == "High":
                    dur = rng.randint(1, min(6, base_days[1]))
                else:
                    dur = rng.randint(base_days[0], base_days[1])
                resolved = min(AS_OF_DATE, submitted + timedelta(days=dur))
                days_open = (resolved - submitted).days
                status = "Resolved"
                is_overdue = 0  # Overdue KPI tracks active unresolved requests past SLA
                if days_open > sla_days and rng.random() < 0.45:
                    esc_status = rng.choice(["Escalated to Specialist", "Escalated to Department Lead"])
                    esc_reason = rng.choice(escalation_reasons_pool)
                elif rng.random() < 0.08:
                    esc_status = "Escalated to Specialist"
                    esc_reason = rng.choice(escalation_reasons_pool)
                else:
                    esc_status = "None"
                    esc_reason = None
            else:
                resolved = None
                days_open = (AS_OF_DATE - submitted).days
                is_overdue = 1 if days_open > sla_days else 0
                if is_overdue and rng.random() < 0.55:
                    status = "Escalated"
                    esc_status = rng.choice(["Escalated to Department Lead", "Escalated to Legal/Finance"])
                    esc_reason = rng.choice(escalation_reasons_pool)
                else:
                    status = rng.choices(
                        ["Open", "In Progress", "Pending Employee Info", "Escalated"],
                        weights=[0.36, 0.34, 0.20, 0.10],
                        k=1,
                    )[0]
                    if status == "Escalated":
                        esc_status = rng.choice(["Escalated to Specialist", "Escalated to Department Lead"])
                        esc_reason = rng.choice(escalation_reasons_pool)
                    else:
                        esc_status = "None"
                        esc_reason = None

            request_rows.append(
                (
                    f"REQ-{req_idx:04d}",
                    emp["employee_id"],
                    emp["department_id"],
                    tpl["responsible_department_id"],
                    tpl["category"],
                    tpl["question_topic"],
                    tpl["subject"],
                    tpl["description"],
                    submitted.isoformat(),
                    resolved.isoformat() if resolved else None,
                    status,
                    priority,
                    sla_days,
                    days_open,
                    is_overdue,
                    esc_status,
                    esc_reason,
                    tpl["policy_id"],
                    tpl["is_repeated"],
                    tpl["next_action"],
                )
            )
            req_idx += 1

    conn.executemany(
        """
        INSERT INTO operational_requests (
            request_id, employee_id, department_id, responsible_department_id,
            category, question_topic, subject, description, submitted_date,
            resolved_date, status, priority, sla_target_days, days_open,
            is_overdue, escalation_status, escalation_reason, policy_id,
            is_repeated_question, recommended_next_action
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        request_rows,
    )

    # 5. Corporate Card Transactions (2,000) & Receipts/Invoices (~1,820)
    # Exact monthly transaction counts summing to 2,000, with 190 in March 2026 (Scenario 2 focus month)
    monthly_txn_counts = [142, 148, 154, 162, 166, 168, 172, 170, 174, 176, 178, 190]
    assert sum(monthly_txn_counts) == 2000

    expense_categories = list(VENDORS_BY_CATEGORY.keys())
    category_weights = [0.16, 0.15, 0.14, 0.21, 0.13, 0.11, 0.05, 0.05]

    txn_records: list[dict] = []
    doc_records: list[dict] = []
    txn_idx = 1
    doc_idx = 1
    dup_group_idx = 1

    # Reserve exact duplicate pairs across months (total 18 pairs = 36 transactions; 5 pairs in 2026-03!)
    dup_pairs_per_month = [1, 1, 1, 1, 1, 1, 1, 1, 2, 1, 2, 5]  # sum = 18 pairs (36 txns)

    for m_idx, (month_str, m_start, m_end) in enumerate(MONTHS):
        total_for_month = monthly_txn_counts[m_idx]
        n_dup_pairs = dup_pairs_per_month[m_idx]
        n_regular = total_for_month - (n_dup_pairs * 2)

        eligible_emps = [e for e in employees if e["onboarding_date"] <= m_end]

        # Build regular transactions first
        for r_i in range(n_regular):
            emp = rng.choice(eligible_emps)
            earliest_dt = max(m_start, emp["onboarding_date"])
            t_date = random_date_between(rng, earliest_dt, m_end)
            cat = rng.choices(expense_categories, weights=category_weights, k=1)[0]
            vendor_name, lo_c, hi_c = rng.choice(VENDORS_BY_CATEGORY[cat])
            # Round to realistic cents
            amount_cents = rng.randint(lo_c // 25, hi_c // 25) * 25
            policy_id = POLICY_FOR_EXPENSE_CATEGORY[cat]

            # Exception probability higher in March 2026 (active close month) and moderate in earlier months
            is_march = month_str == "2026-03"
            is_recent = m_idx >= 10

            is_missing = 0
            is_mismatch = 0
            is_threshold = 0
            is_late = 0
            requires_manual = 0

            roll = rng.random()
            if is_march:
                if roll < 0.085:
                    is_missing = 1
                elif roll < 0.135:
                    is_mismatch = 1
                elif roll < 0.175:
                    is_late = 1
                elif roll < 0.215:
                    is_threshold = 1
                    amount_cents = max(amount_cents, rng.randint(560, 2900) * 100)
                elif roll < 0.24:
                    # Intentional overlap: Missing receipt AND exceeds $500 approval threshold!
                    is_missing = 1
                    is_threshold = 1
                    amount_cents = max(amount_cents, rng.randint(620, 1950) * 100)
            elif is_recent:
                if roll < 0.065:
                    is_missing = 1
                elif roll < 0.095:
                    is_mismatch = 1
                elif roll < 0.125:
                    is_late = 1
                elif roll < 0.15:
                    is_threshold = 1
                    amount_cents = max(amount_cents, rng.randint(550, 2800) * 100)
                elif roll < 0.165:
                    is_missing = 1
                    is_threshold = 1
                    amount_cents = max(amount_cents, rng.randint(580, 1750) * 100)
            else:
                if roll < 0.055:
                    is_missing = 1
                elif roll < 0.072:
                    is_mismatch = 1
                elif roll < 0.095:
                    is_late = 1
                elif roll < 0.11:
                    is_threshold = 1
                    amount_cents = max(amount_cents, rng.randint(540, 2750) * 100)
                elif roll < 0.118:
                    is_missing = 1
                    is_threshold = 1
                    amount_cents = max(amount_cents, rng.randint(610, 1800) * 100)

            # Guarantee non-threshold transactions above $500 have documented pre-approval
            # (i.e. only flagged threshold exceptions lack pre-approval)
            has_exception = any([is_missing, is_mismatch, is_threshold, is_late])
            reasons = []
            if is_missing:
                reasons.append("Missing itemized receipt")
            if is_mismatch:
                reasons.append("Invoice amount mismatch exceeds $5.00 tolerance")
            if is_threshold:
                if amount_cents > 250000:
                    reasons.append("Exceeds $2,500 VP/Controller pre-approval threshold")
                else:
                    reasons.append("Exceeds $500 manager pre-approval threshold")
            if is_late:
                reasons.append("Documentation submitted past 10-business-day SLA")

            if has_exception:
                requires_manual = 1
                exception_reason = "; ".join(reasons)
                if is_missing and not (is_mismatch or is_threshold):
                    recon_status = "Pending Documentation"
                elif is_mismatch or is_threshold:
                    recon_status = "Exception"
                else:
                    recon_status = "Needs Review"

                if is_threshold:
                    approval_status = "Pending Escalation"
                elif is_mismatch:
                    approval_status = "Flagged"
                else:
                    approval_status = "Pending Manager Review"
            else:
                exception_reason = None
                recon_status = "Reconciled"
                approval_status = "Approved"

            tid = f"TXN-{txn_idx:04d}"
            txn_idx += 1

            # Create receipt/invoice record ONLY when receipt is NOT missing
            invoice_id = None
            if is_missing:
                receipt_status = "Missing"
            else:
                doc_id = f"DOC-{doc_idx:04d}"
                doc_idx += 1
                invoice_id = doc_id

                if is_late:
                    receipt_status = "Late"
                    submit_offset = rng.randint(15, 28)
                    submitted_dt = min(AS_OF_DATE, t_date + timedelta(days=submit_offset))
                    # Ensure days_to_submit > 14 for late documentation; backdate t_date if near month end
                    if (submitted_dt - t_date).days <= 14:
                        t_date = max(earliest_dt, submitted_dt - timedelta(days=16))
                        if (submitted_dt - t_date).days <= 14:
                            # If month end prevented 15-day gap, convert cleanly to Pending Review / Missing
                            receipt_status = "Missing"
                            is_missing = 1
                            is_late = 0
                            invoice_id = None
                            doc_idx -= 1
                            reasons = ["Missing itemized receipt"] + [r for r in reasons if "past 10-business-day" not in r]
                            exception_reason = "; ".join(reasons)
                            recon_status = "Pending Documentation" if not (is_mismatch or is_threshold) else "Exception"
                else:
                    receipt_status = "Pending Review" if is_mismatch else "Verified"
                    submit_offset = rng.randint(0, 9)
                    submitted_dt = min(AS_OF_DATE, t_date + timedelta(days=submit_offset))

                if invoice_id is not None:
                    days_to_sub = (submitted_dt - t_date).days
                    if is_mismatch:
                        # Intentional discrepancy between $12.50 and $285.00
                        delta_cents = rng.choice([-1, 1]) * rng.randint(1250, 28500)
                        inv_amount = max(500, amount_cents + delta_cents)
                        if inv_amount == amount_cents:
                            inv_amount = amount_cents + 2500
                        variance_cents = amount_cents - inv_amount
                        ver_status = "Amount Mismatch"
                        notes = (
                            f"Card charge ${amount_cents/100:,.2f} differs from vendor document "
                            f"${inv_amount/100:,.2f} (variance ${abs(variance_cents)/100:,.2f}). "
                            "Flagged for Finance invoice review."
                        )
                    elif is_late:
                        inv_amount = amount_cents
                        variance_cents = 0
                        ver_status = "Late Submission"
                        notes = f"Receipt uploaded {days_to_sub} calendar days after transaction (> 10 business day standard)."
                    else:
                        inv_amount = amount_cents
                        variance_cents = 0
                        ver_status = "Matched"
                        notes = "Itemized documentation verified against settled card transaction."

                    doc_type = (
                        "Vendor Invoice"
                        if cat in ("Workplace Software & SaaS", "Professional Services", "Conferences & Training")
                        else "Itemized Receipt"
                    )
                    doc_records.append(
                        {
                            "document_id": doc_id,
                            "transaction_id": tid,
                            "document_type": doc_type,
                            "vendor_on_document": vendor_name,
                            "invoice_amount_cents": inv_amount,
                            "document_date": t_date.isoformat(),
                            "submitted_date": submitted_dt.isoformat(),
                            "days_to_submit": days_to_sub,
                            "verification_status": ver_status,
                            "variance_cents": variance_cents,
                            "notes": notes,
                        }
                    )

            txn_records.append(
                {
                    "transaction_id": tid,
                    "employee_id": emp["employee_id"],
                    "department_id": emp["department_id"],
                    "transaction_date": t_date.isoformat(),
                    "billing_month": month_str,
                    "vendor": vendor_name,
                    "amount_cents": amount_cents,
                    "expense_category": cat,
                    "receipt_status": receipt_status,
                    "invoice_id": invoice_id,
                    "reconciliation_status": recon_status,
                    "approval_status": approval_status,
                    "exception_reason": exception_reason,
                    "is_missing_receipt": is_missing,
                    "is_suspected_duplicate": 0,
                    "duplicate_group_id": None,
                    "is_duplicate_excess": 0,
                    "is_invoice_mismatch": is_mismatch,
                    "is_threshold_exceeded": is_threshold,
                    "is_late_documentation": is_late,
                    "requires_manual_review": requires_manual,
                    "policy_id": policy_id,
                }
            )

        # Build intentional Suspected Duplicate pairs (clearly flagged as suspected, never auto-fraud!)
        for p_i in range(n_dup_pairs):
            emp = rng.choice(eligible_emps)
            earliest_dt = max(m_start, emp["onboarding_date"])
            latest_first = max(earliest_dt, m_end - timedelta(days=2))
            first_date = random_date_between(rng, earliest_dt, latest_first)
            second_date = min(m_end, first_date + timedelta(days=rng.randint(0, 1)))

            cat = rng.choice(["Workplace Software & SaaS", "Lodging", "Travel & Team Meals", "Office & IT Supplies"])
            vendor_name, lo_c, hi_c = rng.choice(VENDORS_BY_CATEGORY[cat])
            amount_cents = rng.randint(max(lo_c, 8500) // 100, min(hi_c, 95000) // 100) * 100
            policy_id = POLICY_FOR_EXPENSE_CATEGORY[cat]
            dup_gid = f"DUP-{dup_group_idx:03d}"
            dup_group_idx += 1

            # Make ~1/3 of duplicate excess records ALSO missing a receipt to test non-double-counted overlap!
            overlap_missing_on_second = (p_i % 2 == 0)

            for pair_pos, t_dt in enumerate([first_date, second_date]):
                tid = f"TXN-{txn_idx:04d}"
                txn_idx += 1
                is_excess = 1 if pair_pos == 1 else 0
                is_missing_dup = 1 if (is_excess and overlap_missing_on_second) else 0
                is_thresh_dup = 1 if (amount_cents > 50000 and is_excess and p_i == 0 and month_str == "2026-03") else 0

                reasons = [
                    f"Suspected duplicate charge ({dup_gid}) — requires manual verification with employee/vendor (not confirmed fraud)"
                ]
                if is_missing_dup:
                    reasons.append("Missing itemized receipt")
                if is_thresh_dup:
                    reasons.append("Exceeds $500 manager pre-approval threshold")

                inv_id = None
                if is_missing_dup:
                    rec_status = "Missing"
                else:
                    doc_id = f"DOC-{doc_idx:04d}"
                    doc_idx += 1
                    inv_id = doc_id
                    rec_status = "Pending Review"
                    sub_dt = min(AS_OF_DATE, t_dt + timedelta(days=rng.randint(1, 5)))
                    doc_records.append(
                        {
                            "document_id": doc_id,
                            "transaction_id": tid,
                            "document_type": "Vendor Invoice" if cat == "Workplace Software & SaaS" else "Itemized Receipt",
                            "vendor_on_document": vendor_name,
                            "invoice_amount_cents": amount_cents,
                            "document_date": t_dt.isoformat(),
                            "submitted_date": sub_dt.isoformat(),
                            "days_to_submit": (sub_dt - t_dt).days,
                            "verification_status": "Pending Verification",
                            "variance_cents": 0,
                            "notes": f"Linked to suspected duplicate group {dup_gid}; verify whether merchant billed twice.",
                        }
                    )

                txn_records.append(
                    {
                        "transaction_id": tid,
                        "employee_id": emp["employee_id"],
                        "department_id": emp["department_id"],
                        "transaction_date": t_dt.isoformat(),
                        "billing_month": month_str,
                        "vendor": vendor_name,
                        "amount_cents": amount_cents,
                        "expense_category": cat,
                        "receipt_status": rec_status,
                        "invoice_id": inv_id,
                        "reconciliation_status": "Needs Review" if not is_thresh_dup else "Exception",
                        "approval_status": "Flagged",
                        "exception_reason": "; ".join(reasons),
                        "is_missing_receipt": is_missing_dup,
                        "is_suspected_duplicate": 1,
                        "duplicate_group_id": dup_gid,
                        "is_duplicate_excess": is_excess,
                        "is_invoice_mismatch": 0,
                        "is_threshold_exceeded": is_thresh_dup,
                        "is_late_documentation": 0,
                        "requires_manual_review": 1,
                        "policy_id": policy_id,
                    }
                )

    conn.executemany(
        """
        INSERT INTO card_transactions (
            transaction_id, employee_id, department_id, transaction_date, billing_month,
            vendor, amount_cents, expense_category, receipt_status, invoice_id,
            reconciliation_status, approval_status, exception_reason, is_missing_receipt,
            is_suspected_duplicate, duplicate_group_id, is_duplicate_excess,
            is_invoice_mismatch, is_threshold_exceeded, is_late_documentation,
            requires_manual_review, policy_id
        ) VALUES (
            :transaction_id, :employee_id, :department_id, :transaction_date, :billing_month,
            :vendor, :amount_cents, :expense_category, :receipt_status, :invoice_id,
            :reconciliation_status, :approval_status, :exception_reason, :is_missing_receipt,
            :is_suspected_duplicate, :duplicate_group_id, :is_duplicate_excess,
            :is_invoice_mismatch, :is_threshold_exceeded, :is_late_documentation,
            :requires_manual_review, :policy_id
        )
        """,
        txn_records,
    )

    conn.executemany(
        """
        INSERT INTO receipts_invoices (
            document_id, transaction_id, document_type, vendor_on_document,
            invoice_amount_cents, document_date, submitted_date, days_to_submit,
            verification_status, variance_cents, notes
        ) VALUES (
            :document_id, :transaction_id, :document_type, :vendor_on_document,
            :invoice_amount_cents, :document_date, :submitted_date, :days_to_submit,
            :verification_status, :variance_cents, :notes
        )
        """,
        doc_records,
    )

    # 6. Audit Control Checks (100: 25 per quarter across 4 quarters)
    quarters = [
        ("2025-Q2", date(2025, 6, 15)),
        ("2025-Q3", date(2025, 9, 15)),
        ("2025-Q4", date(2025, 12, 15)),
        ("2026-Q1", date(2026, 3, 15)),
    ]
    audit_rows = []
    controls_with_findings: list[dict] = []
    aud_idx = 1

    for q_idx, (q_label, q_deadline) in enumerate(quarters):
        for c_idx, (domain, title, dept_id, pol_id, req_ev, team) in enumerate(AUDIT_CONTROL_CATALOG):
            cid = f"AUD-{aud_idx:03d}"
            aud_idx += 1

            is_current_q = q_label == "2026-Q1"
            roll = rng.random()

            if is_current_q:
                # Active Q4 FY2026 review (2026-Q1 calendar): realistic mix of Passed, Exception, Incomplete/Pending
                if c_idx in {1, 2, 7, 9, 13, 19}:  # 6 clear exceptions across key depts
                    ev_status = "Submitted" if c_idx not in {7, 13} else "Incomplete"
                    rev_status = "Exception Identified"
                    sev = "High" if c_idx in {2, 9} else "Medium"
                    sub_date = (q_deadline + timedelta(days=rng.randint(-4, 5))).isoformat()
                    findings = (
                        f"Internal control review identified documentation or approval gaps in {title.lower()}; "
                        "corrective action assigned for human follow-up."
                    )
                elif c_idx in {3, 11, 16, 23}:  # 4 missing/pending evidence controls
                    ev_status = "Missing"
                    rev_status = "Pending Review"
                    sev = "Medium" if c_idx in {11, 16} else "Low"
                    sub_date = None
                    findings = (
                        f"Required internal administrative evidence ({req_ev.lower()}) has not yet been uploaded "
                        "for Q1 2026 review."
                    )
                elif c_idx in {4, 14, 20}:  # 3 passed with observation
                    ev_status = "Submitted"
                    rev_status = "Passed with Observation"
                    sev = "Low"
                    sub_date = (q_deadline - timedelta(days=rng.randint(1, 5))).isoformat()
                    findings = (
                        "Evidence complete and control met; minor turnaround-time improvement recommended "
                        "in next quarterly cycle."
                    )
                else:
                    ev_status = "Submitted"
                    rev_status = "Passed"
                    sev = "None"
                    sub_date = (q_deadline - timedelta(days=rng.randint(2, 8))).isoformat()
                    findings = "Internal administrative control evidence reviewed and complete for period."
            else:
                # Historical quarters mostly closed with documented observations/exceptions
                if roll < 0.56:
                    ev_status = "Submitted"
                    rev_status = "Passed"
                    sev = "None"
                    sub_date = (q_deadline - timedelta(days=rng.randint(1, 8))).isoformat()
                    findings = "Internal administrative control evidence reviewed and verified."
                elif roll < 0.78:
                    ev_status = "Submitted"
                    rev_status = "Passed with Observation"
                    sev = "Low"
                    sub_date = (q_deadline + timedelta(days=rng.randint(-2, 4))).isoformat()
                    findings = "Minor administrative formatting observation logged for process refinement."
                else:
                    ev_status = "Submitted" if rng.random() < 0.85 else "Incomplete"
                    rev_status = "Exception Identified"
                    sev = rng.choices(["High", "Medium", "Low"], weights=[0.22, 0.55, 0.23], k=1)[0]
                    sub_date = (q_deadline + timedelta(days=rng.randint(0, 7))).isoformat()
                    findings = f"Historical control exception documented for {title.lower()}; tracked via CAPA."

            row = {
                "control_id": cid,
                "quarter": q_label,
                "control_domain": domain,
                "control_title": title,
                "department_id": dept_id,
                "policy_id": pol_id,
                "required_evidence": req_ev,
                "evidence_status": ev_status,
                "evidence_submission_date": sub_date,
                "review_status": rev_status,
                "exception_severity": sev,
                "responsible_team": team,
                "scope_classification": "Internal Administrative Control (Non-Regulatory)",
                "findings_summary": findings,
                "q_deadline": q_deadline,
            }
            audit_rows.append(row)
            if rev_status != "Passed":
                controls_with_findings.append(row)

    conn.executemany(
        """
        INSERT INTO audit_controls (
            control_id, quarter, control_domain, control_title, department_id,
            policy_id, required_evidence, evidence_status, evidence_submission_date,
            review_status, exception_severity, responsible_team, scope_classification,
            findings_summary
        ) VALUES (
            :control_id, :quarter, :control_domain, :control_title, :department_id,
            :policy_id, :required_evidence, :evidence_status, :evidence_submission_date,
            :review_status, :exception_severity, :responsible_team, :scope_classification,
            :findings_summary
        )
        """,
        audit_rows,
    )

    # 7. Corrective Action Records (75) — strictly tied to controls with findings
    capa_rows = []
    # Distribute 75 CAPAs across controls_with_findings (some high/medium controls get 2 actions)
    selected_controls: list[dict] = []
    # Guarantee every non-Passed control gets at least 1 CAPA
    for ctrl in controls_with_findings:
        selected_controls.append(ctrl)
    # Add second follow-up CAPA to High/Medium controls until we reach exactly 75
    extra_pool = [c for c in controls_with_findings if c["exception_severity"] in ("High", "Medium")]
    idx_extra = 0
    while len(selected_controls) < 75:
        selected_controls.append(extra_pool[idx_extra % len(extra_pool)])
        idx_extra += 1
    selected_controls = selected_controls[:75]

    action_verbs = [
        ("Remediate missing documentation", "Collect and archive missing supporting documentation and verify completeness with Business Operations."),
        ("Update workflow checklist", "Revise internal departmental checklist and communicate updated steps to team leads."),
        ("Perform manager refresher briefing", "Conduct short administrative refresher on approval thresholds and submission timelines."),
        ("Reconcile system roster mismatch", "Cross-check internal HR/IT/Finance rosters and document reconciliation sign-off."),
        ("Establish pre-close reminder cadence", "Implement automated 5-day pre-close documentation reminder for cardholders and control owners."),
    ]

    for cap_idx, ctrl in enumerate(selected_controls, start=1):
        verb_title, verb_desc = action_verbs[cap_idx % len(action_verbs)]
        priority = "High" if ctrl["exception_severity"] == "High" else ("Medium" if ctrl["exception_severity"] == "Medium" else "Low")
        sla_offset = {"High": 15, "Medium": 30, "Low": 45}[priority]

        created_dt = min(AS_OF_DATE - timedelta(days=3), ctrl["q_deadline"] + timedelta(days=rng.randint(1, 7)))
        due_dt = created_dt + timedelta(days=sla_offset)

        if ctrl["quarter"] in ("2025-Q2", "2025-Q3"):
            # Earlier quarters: completed cleanly, except 2 lingering overdue items for realism
            if cap_idx in {7, 19}:
                comp_status = "Overdue"
                due_dt = min(due_dt, AS_OF_DATE - timedelta(days=rng.randint(12, 35)))
                completed_dt = None
            else:
                comp_status = "Completed"
                completed_dt = min(AS_OF_DATE, created_dt + timedelta(days=rng.randint(5, sla_offset + 4)))
        elif ctrl["quarter"] == "2025-Q4":
            if rng.random() < 0.72:
                comp_status = "Completed"
                completed_dt = min(AS_OF_DATE, created_dt + timedelta(days=rng.randint(6, sla_offset)))
            else:
                comp_status = "Overdue"
                due_dt = min(due_dt, AS_OF_DATE - timedelta(days=rng.randint(5, 28)))
                completed_dt = None
        else:
            # Active 2026-Q1 quarter: mix of Overdue (past due before Mar 31), In Progress (due in April), Scheduled, Completed
            if priority == "High" and cap_idx % 2 == 0:
                created_dt = date(2026, 3, 5)
                due_dt = date(2026, 3, 22)
                comp_status = "Overdue"
                completed_dt = None
            elif cap_idx % 5 == 0:
                created_dt = date(2026, 3, 10)
                due_dt = date(2026, 3, 28)
                completed_dt = date(2026, 3, 26)
                comp_status = "Completed"
            elif cap_idx % 3 == 0:
                created_dt = date(2026, 3, 18)
                due_dt = date(2026, 4, rng.randint(5, 22))
                comp_status = "In Progress"
                completed_dt = None
            else:
                created_dt = date(2026, 3, 20)
                due_dt = date(2026, 4, rng.randint(10, 30))
                comp_status = "Scheduled"
                completed_dt = None

        capa_rows.append(
            (
                f"CAPA-{cap_idx:03d}",
                ctrl["control_id"],
                ctrl["department_id"],
                f"{verb_title} — {ctrl['control_title']}",
                verb_desc,
                ctrl["responsible_team"],
                priority,
                created_dt.isoformat(),
                due_dt.isoformat(),
                completed_dt.isoformat() if completed_dt else None,
                comp_status,
            )
        )

    conn.executemany(
        """
        INSERT INTO corrective_actions (
            action_id, control_id, department_id, action_title, action_description,
            owner_team, priority, created_date, due_date, completed_date, completion_status
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        capa_rows,
    )

    # 8. Operational Exceptions and Reports (150)
    exception_txns = [t for t in txn_records if t["requires_manual_review"] == 1]
    escalated_reqs = [r for r in request_rows if r[15] != "None"]
    exception_controls = [c for c in audit_rows if c["review_status"] in ("Exception Identified", "Pending Review")]

    op_exc_rows = []
    exc_idx = 1

    # 60 linked to expense exceptions
    for t in rng.sample(exception_txns, min(60, len(exception_txns))):
        sev = "High" if (t["is_threshold_exceeded"] or t["is_suspected_duplicate"]) else "Medium"
        st = "Open" if t["billing_month"] == "2026-03" else rng.choices(["Resolved", "Under Review", "Open"], weights=[0.72, 0.18, 0.10], k=1)[0]
        op_exc_rows.append(
            (
                f"EXC-{exc_idx:03d}",
                t["transaction_date"],
                t["billing_month"],
                t["department_id"],
                t["policy_id"],
                "Expense Reconciliation Exception",
                sev,
                f"Card Exception ({t['transaction_id']}): {t['vendor']}",
                t["exception_reason"] or "Transaction requires manual reconciliation review.",
                "Transaction",
                t["transaction_id"],
                st,
                "Inspect supporting evidence and coordinate resolution with cardholder and Finance.",
            )
        )
        exc_idx += 1

    # 45 linked to escalated operational requests
    for r in rng.sample(escalated_reqs, min(45, len(escalated_reqs))):
        sev = "High" if r[11] in ("Urgent", "High") else "Medium"
        st = "Resolved" if r[10] == "Resolved" else ("Under Review" if r[10] == "Escalated" else "Open")
        op_exc_rows.append(
            (
                f"EXC-{exc_idx:03d}",
                r[8],
                r[8][:7],
                r[3],
                r[17],
                "Operational Request Escalation",
                sev,
                f"Escalated Inquiry ({r[0]}): {r[5]}",
                r[16] or "Operational request escalated for specialist or lead decision.",
                "Request",
                r[0],
                st,
                r[19],
            )
        )
        exc_idx += 1

    # 25 linked to audit control findings
    for c in exception_controls[:25]:
        rep_dt = c["evidence_submission_date"] or c["q_deadline"].isoformat()
        sev = c["exception_severity"] if c["exception_severity"] in ("Low", "Medium", "High") else "Low"
        st = "Open" if c["quarter"] == "2026-Q1" else ("Resolved" if rng.random() < 0.8 else "Under Review")
        op_exc_rows.append(
            (
                f"EXC-{exc_idx:03d}",
                rep_dt,
                rep_dt[:7],
                c["department_id"],
                c["policy_id"],
                "Internal Audit Control Finding",
                sev,
                f"Audit Control Finding ({c['control_id']}): {c['control_title']}",
                c["findings_summary"],
                "Audit Control",
                c["control_id"],
                st,
                "Track assigned CAPA to completion and verify evidence upload prior to quarterly sign-off.",
            )
        )
        exc_idx += 1

    # Fill remaining to exactly 150 with Process Review reports (policy friction & monthly close summaries)
    process_templates = [
        ("DEPT-01", "POL-TRV-001", "Policy Documentation Friction", "Medium", "Repeated employee confusion on v2.1 $75 meal cap vs flat per diem", "Add side-by-side v1.0 vs v2.1 FAQ box and itemized receipt checklist to onboarding hub."),
        ("DEPT-02", "POL-BEN-006", "Policy Documentation Friction", "Medium", "High inquiry volume on 30-day QLE portal upload steps", "Publish 1-page visual QLE documentation guide in Benefits portal."),
        ("DEPT-01", "POL-LRA-021", "Reconciliation Process Gap", "Low", "Cardholders submitting affidavits before requesting merchant copies", "Add automated prompt in expense form requiring merchant-contact confirmation."),
        ("DEPT-03", "POL-CRD-003", "Approval Workflow Friction", "High", "Pre-approval emails stored outside expense tool causing review delays", "Standardize pre-approval attachment field on all card charges above $500."),
        ("DEPT-04", "POL-SAA-018", "Vendor & SaaS Governance", "Medium", "Recurring small SaaS tools charged to personal corporate cards", "Conduct quarterly card-to-SaaS sweep and migrate approved tools to IT virtual cards."),
    ]
    while exc_idx <= 150:
        m_str, m_s, m_e = MONTHS[(exc_idx - 1) % len(MONTHS)]
        p_dept, p_pol, p_cat, p_sev, p_title, p_rec = process_templates[exc_idx % len(process_templates)]
        r_dt = random_date_between(rng, m_s, m_e)
        st = "Open" if m_str in ("2026-02", "2026-03") else "Resolved"
        op_exc_rows.append(
            (
                f"EXC-{exc_idx:03d}",
                r_dt.isoformat(),
                m_str,
                p_dept,
                p_pol,
                p_cat,
                p_sev,
                f"Process Review ({m_str}): {p_title}",
                f"Periodic Business Operations review identified operational improvement opportunity: {p_title}.",
                "Process Review",
                None,
                st,
                p_rec,
            )
        )
        exc_idx += 1

    conn.executemany(
        """
        INSERT INTO operational_exceptions (
            exception_id, report_date, reporting_month, department_id, policy_id,
            category, severity, title, description, related_record_type,
            related_record_id, status, recommended_action
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        op_exc_rows,
    )

    conn.commit()

    counts = {}
    for tbl in [
        "departments",
        "employees",
        "policies",
        "operational_requests",
        "card_transactions",
        "receipts_invoices",
        "audit_controls",
        "operational_exceptions",
        "corrective_actions",
    ]:
        counts[tbl] = conn.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]

    conn.close()
    return counts


if __name__ == "__main__":
    default_db = Path(__file__).parent / "ops_intelligence.db"
    result_counts = generate_database(default_db)
    print(f"Generated synthetic database at: {default_db}")
    for k, v in result_counts.items():
        print(f"  {k}: {v}")
