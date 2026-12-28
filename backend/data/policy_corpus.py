"""
Fictional internal business operations policy corpus for Operations Intelligence.

DISCLAIMER: Every document in this module is 100% fictional and authored solely for
an independent portfolio demonstration. None of these policies represent actual
Oklo Inc. internal policies, legal advice, or regulatory requirements.
"""

from __future__ import annotations

DISCLAIMER = (
    "FICTIONAL DEMONSTRATION POLICY — Created exclusively for an independent "
    "Operations Intelligence proof of concept. Not an official Oklo Inc. policy "
    "and does not constitute legal, tax, HR, or regulatory compliance guidance."
)

DEPARTMENTS = [
    {
        "department_id": "DEPT-01",
        "name": "Business Operations",
        "cost_center": "CC-100",
        "functional_lead_role": "Director of Business Operations (Fictional)",
        "description": "Internal policy stewardship, employee operations desk, cross-functional coordination, monthly card reconciliation, and internal administrative audit readiness.",
    },
    {
        "department_id": "DEPT-02",
        "name": "People Operations",
        "cost_center": "CC-200",
        "functional_lead_role": "VP of People Operations (Fictional)",
        "description": "Employee lifecycle administration, onboarding coordination, benefits enrollment operations, and HR documentation.",
    },
    {
        "department_id": "DEPT-03",
        "name": "Finance",
        "cost_center": "CC-300",
        "functional_lead_role": "Controller (Fictional)",
        "description": "Accounting controls, accounts payable, payroll processing, corporate card administration, and expense approvals.",
    },
    {
        "department_id": "DEPT-04",
        "name": "Information Technology",
        "cost_center": "CC-400",
        "functional_lead_role": "Head of IT Operations (Fictional)",
        "description": "Endpoint provisioning, identity and access management, workplace SaaS tooling, and device lifecycle tracking.",
    },
    {
        "department_id": "DEPT-05",
        "name": "Engineering",
        "cost_center": "CC-500",
        "functional_lead_role": "VP of Engineering (Fictional)",
        "description": "Technical design, R&D teams, and engineering staff supported by internal administrative operations (non-reactor-control scope).",
    },
    {
        "department_id": "DEPT-06",
        "name": "Business Development",
        "cost_center": "CC-600",
        "functional_lead_role": "VP of Commercial Partnerships (Fictional)",
        "description": "Customer partnerships, conference participation, site visits, and commercial travel coordination.",
    },
    {
        "department_id": "DEPT-07",
        "name": "Legal and Administration",
        "cost_center": "CC-700",
        "functional_lead_role": "General Counsel & Admin Lead (Fictional)",
        "description": "Contract review, vendor governance, administrative document retention, and confidentiality standards.",
    },
    {
        "department_id": "DEPT-08",
        "name": "Executive Operations",
        "cost_center": "CC-800",
        "functional_lead_role": "Chief of Staff (Fictional)",
        "description": "Leadership meeting cadence, strategic off-sites, board logistics, and cross-functional executive support.",
    },
]


POLICIES = [
    # 1. Corporate Travel Policy (ACTIVE v2.1)
    {
        "policy_id": "POL-TRV-001",
        "policy_family_id": "FAM-TRV",
        "title": "Corporate Travel & Business Trip Policy",
        "category": "Travel & Reimbursement",
        "version": "2.1",
        "status": "active",
        "superseded_by": None,
        "effective_date": "2025-07-01",
        "superseded_date": None,
        "responsible_department_id": "DEPT-01",
        "summary": (
            "Defines booking rules, daily meal caps ($75/day domestic), lodging guidelines, "
            "and post-trip documentation requirements (within 10 business days of trip completion) "
            "for authorized business travel and quarterly HQ visits."
        ),
        "sections": [
            {
                "heading": "Booking & Airfare Standards",
                "body": (
                    "Employees must book economy-class domestic airfare through the approved travel portal "
                    "at least 14 calendar days in advance whenever feasible. Rail and standard rideshare "
                    "are eligible for ground transport; rental cars require a business justification when "
                    "rideshare is impractical."
                ),
            },
            {
                "heading": "Lodging & Daily Meal Allowance",
                "body": (
                    "Standard business-class hotels are capped at $275/night in Tier-1 metro areas "
                    "(including Santa Clara / San Francisco Bay Area) and $200/night in other cities, "
                    "excluding taxes. Individual travel meals are capped at $75 per day (up from $50/day "
                    "under retired v1.0) based on actual itemized receipts; this is not a flat cash per diem."
                ),
            },
            {
                "heading": "Post-Travel Documentation Requirements",
                "body": (
                    "Within 10 business days of returning from business travel, the traveler must submit "
                    "an expense report containing: (1) itemized receipts for every single charge of $25 or more "
                    "(and for all lodging and airfare regardless of amount), (2) airfare e-ticket itinerary showing "
                    "fare class and payment method, (3) itemized hotel folio showing room rate and taxes separately "
                    "from incidentals, and (4) stated business purpose and travel dates."
                ),
            },
            {
                "heading": "Quarterly HQ Travel for Remote Employees",
                "body": (
                    "Under this fictional policy, remote employees traveling to Santa Clara headquarters "
                    "for scheduled quarterly team meetings or initial two-week onboarding follow the same "
                    "Tier-1 lodging cap ($275/night) and 10-business-day documentation window."
                ),
            },
        ],
        "exceptions": [
            "Emergency or last-minute travel booked fewer than 14 days in advance is permitted with written manager approval attached to the expense report.",
            "Hotel rates exceeding the metro cap by up to 20% during major local conferences are permitted if the employee attaches a screenshot showing comparable hotels exceeded the cap.",
            "Non-itemized transit fares under $25 (e.g., local rail kiosk tickets) do not require a receipt unless requested during Finance review.",
        ],
        "approval_requirements": (
            "Trips estimated under $1,500 require direct manager approval prior to booking. "
            "Trips estimated at $1,500 or more, or any international trip, require Department Lead "
            "and Finance pre-approval prior to ticketing."
        ),
        "escalation_procedures": (
            "For travel exceptions exceeding policy caps by more than 20%, multi-city international itineraries, "
            "or urgent rebooking disputes, submit an escalation ticket to Business Operations (DEPT-01), "
            "which coordinates review with Finance (DEPT-03) within 2 business days."
        ),
    },
    # 2. Corporate Travel Policy (SUPERSEDED v1.0)
    {
        "policy_id": "POL-TRV-001-V1",
        "policy_family_id": "FAM-TRV",
        "title": "Corporate Travel & Business Trip Policy (Legacy v1.0 — Superseded)",
        "category": "Travel & Reimbursement",
        "version": "1.0",
        "status": "superseded",
        "superseded_by": "POL-TRV-001",
        "effective_date": "2024-01-15",
        "superseded_date": "2025-07-01",
        "responsible_department_id": "DEPT-01",
        "summary": (
            "RETIRED VERSION: Superseded on 2025-07-01 by POL-TRV-001 v2.1. Previously enforced "
            "a $50/day meal limit, 14-business-day submission window, and $75 receipt threshold."
        ),
        "sections": [
            {
                "heading": "Superseded Meal & Receipt Thresholds",
                "body": (
                    "HISTORICAL ONLY — DO NOT APPLY TO CURRENT TRAVEL. Prior v1.0 capped travel meals "
                    "at $50 per day, allowed 14 business days to submit travel receipts, and required "
                    "itemized receipts only for expenses of $75 or more."
                ),
            }
        ],
        "exceptions": [
            "Retired policy — exceptions are no longer granted under v1.0. Apply POL-TRV-001 v2.1."
        ],
        "approval_requirements": "Superseded by POL-TRV-001 v2.1.",
        "escalation_procedures": "Refer all current travel questions to POL-TRV-001 v2.1 and Business Operations.",
    },
    # 3. Expense Reimbursement Policy (ACTIVE v2.0)
    {
        "policy_id": "POL-EXP-002",
        "policy_family_id": "FAM-EXP",
        "title": "Employee Expense Reimbursement Policy",
        "category": "Travel & Reimbursement",
        "version": "2.0",
        "status": "active",
        "superseded_by": None,
        "effective_date": "2025-06-01",
        "superseded_date": None,
        "responsible_department_id": "DEPT-03",
        "summary": (
            "Establishes eligibility, submission deadlines (30 calendar days for out-of-pocket expenses, "
            "10 business days for travel), tiered approval thresholds, and payout schedules for employee reimbursements."
        ),
        "sections": [
            {
                "heading": "Eligible Out-of-Pocket Expenses",
                "body": (
                    "Employees without a corporate card, or when a vendor does not accept corporate cards, "
                    "may pay out-of-pocket for approved business travel, client meals, office supplies under $150, "
                    "and pre-approved training materials. Personal expenses, commuter mileage to primary work "
                    "locations, and unapproved software subscriptions are non-reimbursable."
                ),
            },
            {
                "heading": "Submission Deadlines & Payout Cadence",
                "body": (
                    "Out-of-pocket expenses must be submitted within 30 calendar days of the transaction date "
                    "(10 business days for business travel). Approved expense reports are queued for ACH "
                    "reimbursement within two biweekly payroll/AP cycles following Finance verification."
                ),
            },
            {
                "heading": "Tiered Approval Thresholds",
                "body": (
                    "Single expenses up to $500 require direct manager approval. Single expenses from $500.01 "
                    "to $2,500 require direct manager approval plus Finance Operations review. Expenses above "
                    "$2,500 require Department VP and Finance Controller pre-approval before incurring the cost."
                ),
            },
        ],
        "exceptions": [
            "Expenses submitted between 31 and 60 calendar days late require written justification and Controller approval; expenses over 60 days late may be declined under tax accountability guidelines.",
            "Team off-site catering above $500 may be submitted under a single consolidated invoice with attendee list attached.",
        ],
        "approval_requirements": (
            "Direct Manager for <= $500; Manager + Finance review for $500.01–$2,500; "
            "Department VP + Finance Controller pre-approval for > $2,500."
        ),
        "escalation_procedures": (
            "Disputed reimbursement rejections or delayed ACH payouts beyond 15 business days should be "
            "escalated to Finance Operations (DEPT-03) via the Expense Inquiry queue."
        ),
    },
    # 4. Expense Reimbursement Policy (SUPERSEDED v1.0)
    {
        "policy_id": "POL-EXP-002-V1",
        "policy_family_id": "FAM-EXP",
        "title": "Employee Expense Reimbursement Policy (Legacy v1.0 — Superseded)",
        "category": "Travel & Reimbursement",
        "version": "1.0",
        "status": "superseded",
        "superseded_by": "POL-EXP-002",
        "effective_date": "2024-02-01",
        "superseded_date": "2025-06-01",
        "responsible_department_id": "DEPT-03",
        "summary": (
            "RETIRED VERSION: Superseded on 2025-06-01 by POL-EXP-002 v2.0. Previously allowed "
            "60-day standard submission windows and manager-only approvals up to $1,000."
        ),
        "sections": [
            {
                "heading": "Superseded Approval Rules",
                "body": (
                    "HISTORICAL ONLY — DO NOT APPLY. Legacy v1.0 allowed 60 calendar days for standard "
                    "reimbursements and required only manager approval up to $1,000."
                ),
            }
        ],
        "exceptions": ["Retired policy — apply POL-EXP-002 v2.0."],
        "approval_requirements": "Superseded by POL-EXP-002 v2.0.",
        "escalation_procedures": "Refer to POL-EXP-002 v2.0.",
    },
    # 5. Corporate Card Usage Policy (ACTIVE v1.4)
    {
        "policy_id": "POL-CRD-003",
        "policy_family_id": "FAM-CRD",
        "title": "Corporate Card Issuance, Usage & Approval Threshold Policy",
        "category": "Receipt & Card Documentation",
        "version": "1.4",
        "status": "active",
        "superseded_by": None,
        "effective_date": "2025-05-01",
        "superseded_date": None,
        "responsible_department_id": "DEPT-03",
        "summary": (
            "Governs corporate card eligibility, permitted spend categories, $500 manager pre-approval "
            "and $2,500 VP/Finance thresholds, prohibition on split transactions, and monthly statement deadlines."
        ),
        "sections": [
            {
                "heading": "Permitted & Prohibited Usage",
                "body": (
                    "Corporate cards are issued for authorized business travel, workplace supplies, approved "
                    "software tools, and team/client meals. Cash advances, personal purchases, gift cards "
                    "without People Operations authorization, and splitting a single purchase into multiple "
                    "charges to stay below approval thresholds are strictly prohibited."
                ),
            },
            {
                "heading": "Pre-Approval Thresholds",
                "body": (
                    "Any single corporate card transaction exceeding $500 requires documented manager "
                    "pre-approval (except routine pre-approved airfare/hotel bookings under $1,500 covered "
                    "by an approved travel authorization). Any single transaction exceeding $2,500 requires "
                    "both Department VP and Finance Controller written pre-approval before charging."
                ),
            },
            {
                "heading": "Monthly Reconciliation Responsibility",
                "body": (
                    "Cardholders must upload itemized receipts, select accurate cost centers, and enter "
                    "business justifications within 10 business days of the transaction date and no later "
                    "than the 3rd business day of the following month for monthly close."
                ),
            },
        ],
        "exceptions": [
            "Accidental personal charges on a corporate card must be reported to Finance within 5 business days and repaid via approved reimbursement offset—never ignored.",
            "Recurring approved SaaS subscriptions billed to an IT or Operations virtual card are covered by annual procurement approval rather than per-month manager sign-off.",
        ],
        "approval_requirements": (
            "Manager pre-approval > $500; Department VP + Finance Controller pre-approval > $2,500. "
            "Card issuance or limit increases require Department Lead and Finance sign-off."
        ),
        "escalation_procedures": (
            "Cardholders with 3 or more unsubmitted receipts past 15 business days or repeated threshold "
            "violations are flagged by Business Operations (DEPT-01) to Finance (DEPT-03) and the "
            "employee's manager for human review; cards are never automatically cancelled without review."
        ),
    },
    # 6. Corporate Card Usage Policy (SUPERSEDED v1.0)
    {
        "policy_id": "POL-CRD-003-V1",
        "policy_family_id": "FAM-CRD",
        "title": "Corporate Card Usage Policy (Legacy v1.0 — Superseded)",
        "category": "Receipt & Card Documentation",
        "version": "1.0",
        "status": "superseded",
        "superseded_by": "POL-CRD-003",
        "effective_date": "2024-01-10",
        "superseded_date": "2025-05-01",
        "responsible_department_id": "DEPT-03",
        "summary": (
            "RETIRED VERSION: Superseded on 2025-05-01 by POL-CRD-003 v1.4. Previously set single-charge "
            "manager pre-approval at $1,000 instead of $500."
        ),
        "sections": [
            {
                "heading": "Superseded Thresholds",
                "body": (
                    "HISTORICAL ONLY — DO NOT APPLY. Legacy v1.0 required manager pre-approval only "
                    "above $1,000 and VP approval above $5,000."
                ),
            }
        ],
        "exceptions": ["Retired policy — apply POL-CRD-003 v1.4."],
        "approval_requirements": "Superseded by POL-CRD-003 v1.4.",
        "escalation_procedures": "Refer to POL-CRD-003 v1.4.",
    },
    # 7. Receipt & Supporting Documentation Standards (ACTIVE v1.3)
    {
        "policy_id": "POL-RCP-004",
        "policy_family_id": "FAM-RCP",
        "title": "Receipt & Supporting Documentation Standards",
        "category": "Receipt & Card Documentation",
        "version": "1.3",
        "status": "active",
        "superseded_by": None,
        "effective_date": "2025-07-01",
        "superseded_date": None,
        "responsible_department_id": "DEPT-01",
        "summary": (
            "Specifies required receipt elements, the $25 itemized receipt threshold, invoice matching "
            "rules, and the 10-business-day upload deadline for all corporate card and reimbursement items."
        ),
        "sections": [
            {
                "heading": "What Constitutes a Valid Itemized Receipt",
                "body": (
                    "Every expense of $25 or more (and all airfare, hotel, and vendor invoices of any amount) "
                    "requires an itemized receipt or vendor invoice showing: (1) merchant legal or DBA name, "
                    "(2) transaction date, (3) line-item description of goods or services purchased, "
                    "(4) tax, tip, and total amount paid, and (5) proof of payment. Credit card slip "
                    "summaries showing only a lump total without line items are insufficient for meals and lodging."
                ),
            },
            {
                "heading": "Submission Timing & Late Documentation",
                "body": (
                    "Receipts must be uploaded within 10 business days (14 calendar days) of the transaction "
                    "or trip completion date. Uploads submitted after 10 business days are marked as Late "
                    "Documentation and require Business Operations / Finance verification during monthly close."
                ),
            },
            {
                "heading": "Invoice-to-Card Matching Tolerance",
                "body": (
                    "Vendor invoice totals must match the settled corporate card charge. Variances of $5.00 "
                    "or less attributable to currency conversion or rounding may be documented with a short note; "
                    "variances exceeding $5.00 are flagged as Invoice Amount Mismatches and require vendor "
                    "clarification or credit memo verification before reconciliation sign-off."
                ),
            },
        ],
        "exceptions": [
            "If an itemized receipt is permanently lost despite contacting the vendor, the employee must follow the Lost Receipt Affidavit Procedure (POL-LRA-021).",
            "Local transit, parking meters, and tolls under $25 without printed receipts are exempt from itemized upload if business purpose and date are noted.",
        ],
        "approval_requirements": (
            "Standard matching verified by Business Operations; variances > $5.00 or repeated missing "
            "receipts require Finance Operations review."
        ),
        "escalation_procedures": (
            "If a vendor refuses to reissue an itemized invoice or a billing discrepancy exceeds $50, "
            "escalate to Business Operations (DEPT-01) and Finance (DEPT-03) for formal vendor dispute tracking."
        ),
    },
    # 8. Payroll Inquiry & Discrepancy Resolution Procedure (ACTIVE v1.2)
    {
        "policy_id": "POL-PAY-005",
        "policy_family_id": "FAM-PAY",
        "title": "Payroll Inquiry & Discrepancy Resolution Procedure",
        "category": "Payroll Inquiry",
        "version": "1.2",
        "status": "active",
        "superseded_by": None,
        "effective_date": "2025-04-01",
        "superseded_date": None,
        "responsible_department_id": "DEPT-03",
        "summary": (
            "Guides employees on reporting pay stub discrepancies, tax withholding questions, direct deposit "
            "issues, and off-cycle adjustment verification timelines while safeguarding confidential payroll data."
        ),
        "sections": [
            {
                "heading": "How to Report a Payroll Discrepancy",
                "body": (
                    "Employees who identify an error in net pay, hours, overtime, tax withholding, benefit "
                    "deductions, or direct deposit routing must submit a confidential ticket through the "
                    "Operations Request portal under category 'Payroll Inquiry' within 5 business days of the "
                    "pay date. Include pay period dates and a brief description—never email full SSNs, bank "
                    "account numbers, or unencrypted tax documents."
                ),
            },
            {
                "heading": "Triage & Resolution Service Levels",
                "body": (
                    "Business Operations (DEPT-01) performs initial intake triage within 1 business day "
                    "and routes verified payroll calculations exclusively to Finance Payroll Specialists "
                    "(DEPT-03). Confirmed underpayments exceeding $250 or missed paychecks are prioritized "
                    "for off-cycle correction within 2 business days; minor adjustments under $250 are "
                    "corrected on the next scheduled payroll cycle after written confirmation to the employee."
                ),
            },
            {
                "heading": "Confidentiality & Authorization Boundaries",
                "body": (
                    "Payroll adjustments require dual human verification by Finance Payroll and the "
                    "Controller or Payroll Manager. No automated system, AI assistant, or Operations Associate "
                    "outside Payroll is permitted to directly alter payroll records or bank details."
                ),
            },
        ],
        "exceptions": [
            "Benefit deduction discrepancies caused by an enrollment feed lag are co-investigated with People Operations (DEPT-02) before a retroactive adjustment is issued.",
            "State tax reciprocity updates for newly relocated employees take effect on the next payroll cutoff once People Operations confirms work-location documentation.",
        ],
        "approval_requirements": (
            "All payroll adjustments require Finance Payroll verification and Controller/Payroll Manager "
            "written sign-off."
        ),
        "escalation_procedures": (
            "Missed paychecks, urgent underpayments > $250, or unresolved discrepancies past 3 business "
            "days are escalated immediately to the Finance Payroll Lead (DEPT-03) and People Operations "
            "Partner (DEPT-02)."
        ),
    },
    # 9. Benefits Administration & Enrollment Inquiry Procedure (ACTIVE v2.0)
    {
        "policy_id": "POL-BEN-006",
        "policy_family_id": "FAM-BEN",
        "title": "Benefits Administration & Enrollment Inquiry Procedure",
        "category": "Benefits Administration",
        "version": "2.0",
        "status": "active",
        "superseded_by": None,
        "effective_date": "2025-08-01",
        "superseded_date": None,
        "responsible_department_id": "DEPT-02",
        "summary": (
            "Explains department ownership (People Operations) for medical/dental/vision/401(k) enrollment "
            "corrections, the 30-calendar-day Qualifying Life Event (QLE) window, and carrier sync escalation."
        ),
        "sections": [
            {
                "heading": "Department Ownership & Intake",
                "body": (
                    "People Operations (DEPT-02) is the primary department responsible for handling "
                    "incorrect benefits enrollments, plan tier questions, dependent additions, 401(k) "
                    "deferral administration, and insurance carrier eligibility discrepancies. Business "
                    "Operations (DEPT-01) assists with initial routing and status tracking but cannot "
                    "modify employee benefit elections."
                ),
            },
            {
                "heading": "New Hire & Qualifying Life Event (QLE) Deadlines",
                "body": (
                    "New hires must complete initial benefit elections within 30 calendar days of their "
                    "start date. Mid-year changes due to a Qualifying Life Event (marriage, birth/adoption, "
                    "loss of prior coverage) must be submitted in the benefits portal with supporting "
                    "documentation within 30 calendar days of the event date."
                ),
            },
            {
                "heading": "Correcting an Incorrect Benefits Enrollment",
                "body": (
                    "If an employee observes an incorrect plan tier, missing dependent, or erroneous payroll "
                    "benefit deduction, submit a 'Benefits Administration' request immediately. People "
                    "Operations verifies the original election timestamp, coordinates retroactive carrier "
                    "corrections where eligible, and notifies Finance Payroll (DEPT-03) if a payroll "
                    "deduction adjustment is needed."
                ),
            },
        ],
        "exceptions": [
            "Administrative carrier-feed errors (where the employee elected correctly on time but the vendor file failed) are corrected retroactively without penalizing the employee's 30-day deadline.",
            "Medical claim coverage disputes (whether a specific clinical procedure is covered) must be handled directly with the insurance carrier; internal staff never collect medical records.",
        ],
        "approval_requirements": (
            "Carrier-feed corrections require People Operations Manager approval; retroactive payroll "
            "deduction adjustments also require Finance Payroll verification."
        ),
        "escalation_procedures": (
            "Urgent active-coverage blocks (e.g., pharmacy or provider unable to verify coverage after "
            "timely enrollment) are escalated immediately to the People Operations Benefits Lead (DEPT-02) "
            "for same-day carrier broker outreach."
        ),
    },
    # 10. Benefits Administration Policy (SUPERSEDED v1.0)
    {
        "policy_id": "POL-BEN-006-V1",
        "policy_family_id": "FAM-BEN",
        "title": "Benefits Administration Procedure (Legacy v1.0 — Superseded)",
        "category": "Benefits Administration",
        "version": "1.0",
        "status": "superseded",
        "superseded_by": "POL-BEN-006",
        "effective_date": "2024-03-01",
        "superseded_date": "2025-08-01",
        "responsible_department_id": "DEPT-02",
        "summary": (
            "RETIRED VERSION: Superseded on 2025-08-01 by POL-BEN-006 v2.0. Previously used manual "
            "email forms for QLE changes instead of the self-service portal."
        ),
        "sections": [
            {
                "heading": "Superseded Intake Process",
                "body": "HISTORICAL ONLY — DO NOT APPLY. Legacy v1.0 processed enrollment corrections via PDF email attachments.",
            }
        ],
        "exceptions": ["Retired policy — apply POL-BEN-006 v2.0."],
        "approval_requirements": "Superseded by POL-BEN-006 v2.0.",
        "escalation_procedures": "Refer to POL-BEN-006 v2.0.",
    },
    # 11. Employee Onboarding Operational Guide (ACTIVE v1.5)
    {
        "policy_id": "POL-ONB-007",
        "policy_family_id": "FAM-ONB",
        "title": "Employee Onboarding Cross-Functional Operational Guide",
        "category": "Onboarding Support",
        "version": "1.5",
        "status": "active",
        "superseded_by": None,
        "effective_date": "2025-04-15",
        "superseded_date": None,
        "responsible_department_id": "DEPT-02",
        "summary": (
            "Coordinates pre-day-1 readiness across People Ops, IT, Business Ops, and Finance—including "
            "fictional two-week HQ orientation travel logistics, laptop provisioning, badge access, and checklist sign-off."
        ),
        "sections": [
            {
                "heading": "Pre-Start Provisioning Timeline",
                "body": (
                    "At least 10 business days before a new hire's start date, People Operations triggers "
                    "the cross-functional onboarding checklist: IT (DEPT-04) provisions standard laptop and SSO "
                    "accounts, Business Operations (DEPT-01) arranges facility badge access and HQ orientation "
                    "travel (for remote hires attending initial two-week HQ onboarding), and Finance (DEPT-03) "
                    "activates payroll and expense portal profiles."
                ),
            },
            {
                "heading": "First-Week Administrative Milestones",
                "body": (
                    "Within the first 5 business days, new hires complete I-9/employment verification via "
                    "People Operations, acknowledge core internal policies (Travel, Expense, Confidentiality, "
                    "IT Acceptable Use), and verify direct deposit and benefits portal access."
                ),
            },
        ],
        "exceptions": [
            "Expedited start dates with fewer than 10 business days notice require an Urgent Onboarding tag and direct coordination between People Ops and IT to provide temporary loaner equipment if shipping delays occur.",
        ],
        "approval_requirements": (
            "Hiring manager approves role-specific software access; People Operations signs off on "
            "overall Day-1 readiness checklist completion."
        ),
        "escalation_procedures": (
            "Unfulfilled laptop shipments or missing SSO credentials within 48 hours of start date are "
            "escalated to Business Operations (DEPT-01) and IT Operations Lead (DEPT-04)."
        ),
    },
    # 12. IT Equipment & Software Request Policy (ACTIVE v1.3)
    {
        "policy_id": "POL-IT-008",
        "policy_family_id": "FAM-IT",
        "title": "IT Equipment, Peripherals & Software Request Policy",
        "category": "IT Equipment & Access",
        "version": "1.3",
        "status": "active",
        "superseded_by": None,
        "effective_date": "2025-05-15",
        "superseded_date": None,
        "responsible_department_id": "DEPT-04",
        "summary": (
            "Defines standard hardware packages, home-office peripheral allowances ($400 one-time for "
            "remote/hybrid hires), software license approval workflows, and asset inventory tracking."
        ),
        "sections": [
            {
                "heading": "Standard Hardware & Home-Office Peripherals",
                "body": (
                    "IT (DEPT-04) issues one company-managed laptop and power adapter to every employee. "
                    "Remote and hybrid employees are eligible for a one-time $400 ergonomic peripheral "
                    "allowance (monitor, keyboard, mouse, headset) via IT procurement or approved reimbursement "
                    "with itemized receipts. All company-owned hardware must be logged in the IT asset register."
                ),
            },
            {
                "heading": "Software & Access Requests",
                "body": (
                    "Requests for standard pre-approved workplace apps (Google Workspace, productivity tools, "
                    "approved collaboration suites) are fulfilled by IT within 2 business days after manager "
                    "confirmation. New paid SaaS tools not on the approved catalog require IT security review "
                    "and Procurement/Finance approval (POL-SAA-018) prior to purchase."
                ),
            },
        ],
        "exceptions": [
            "Specialized engineering workstations exceeding standard laptop pricing ($3,000+) require Engineering VP and IT Lead sign-off.",
            "Ergonomic accommodations supported by People Operations follow a separate accommodation workflow outside the $400 standard cap.",
        ],
        "approval_requirements": (
            "Standard peripherals <= $400: Direct Manager + IT; Non-standard hardware or new paid software: "
            "Manager + IT Security Review + Finance (if > $500)."
        ),
        "escalation_procedures": (
            "Hardware replacement requests due to device failure blocking work are escalated as High Priority "
            "to IT Operations (DEPT-04) for next-business-day courier swap."
        ),
    },
    # 13. Procurement & Vendor Approval Policy (ACTIVE v2.1)
    {
        "policy_id": "POL-PRC-009",
        "policy_family_id": "FAM-PRC",
        "title": "Administrative Procurement & Vendor Onboarding Policy",
        "category": "Procurement & Vendor",
        "version": "2.1",
        "status": "active",
        "superseded_by": None,
        "effective_date": "2025-06-15",
        "superseded_date": None,
        "responsible_department_id": "DEPT-07",
        "summary": (
            "Establishes vendor due diligence, W-9/banking verification, competitive quote thresholds "
            "($10,000+), and Legal/Finance contract sign-off for general business operations vendors."
        ),
        "sections": [
            {
                "heading": "Vendor Onboarding & Purchase Order Thresholds",
                "body": (
                    "New administrative vendors paid by invoice require a completed Vendor Intake Form, "
                    "tax W-9/W-8BEN, and Finance banking verification before payment. Purchases from $2,500 "
                    "to $9,999 require a Purchase Order approved by the Department Lead and Finance. "
                    "Purchases of $10,000 or more require two written competitive quotes (or a sole-source "
                    "justification memo) and Legal contract review."
                ),
            },
            {
                "heading": "Separation from Technical/Nuclear Supply Chain",
                "body": (
                    "This policy governs general corporate administrative vendors (office services, HR tools, "
                    "general IT SaaS, events, consulting). Specialized nuclear-grade or safety-related engineering "
                    "procurement is entirely outside this platform's scope."
                ),
            },
        ],
        "exceptions": [
            "Emergency facility repairs under $5,000 may proceed with verbal Director of Business Operations approval and retroactive PO documentation within 3 business days.",
        ],
        "approval_requirements": (
            "< $2,500: Manager; $2,500–$9,999: Department Lead + Finance PO; >= $10,000: Department VP + "
            "Finance Controller + Legal review."
        ),
        "escalation_procedures": (
            "Contract redlines, non-standard indemnification clauses, or sole-source waivers >= $10,000 "
            "escalate to Legal and Administration (DEPT-07) and Finance (DEPT-03)."
        ),
    },
    # 14. Administrative Document Retention Policy (ACTIVE v1.2)
    {
        "policy_id": "POL-RET-010",
        "policy_family_id": "FAM-RET",
        "title": "Administrative Document Retention & Archival Policy",
        "category": "Policy Clarification",
        "version": "1.2",
        "status": "active",
        "superseded_by": None,
        "effective_date": "2025-04-01",
        "superseded_date": None,
        "responsible_department_id": "DEPT-07",
        "summary": (
            "Defines retention periods for internal operational records: 7 years for financial/expense/audit "
            "records, 4 years for general operational tickets, and versioned archival for superseded policies."
        ),
        "sections": [
            {
                "heading": "Retention Schedule by Record Class",
                "body": (
                    "Corporate card statements, itemized receipts, vendor invoices, reconciliation sign-offs, "
                    "and internal audit workpapers are retained for 7 years in immutable read-only archives. "
                    "Superseded internal policy versions are preserved indefinitely in an archived repository "
                    "with clear 'Superseded' metadata so historical audits can reference the policy effective "
                    "at the time of a transaction."
                ),
            },
            {
                "heading": "Legal Hold Precedence",
                "body": (
                    "Any active Legal Hold issued by Legal and Administration (DEPT-07) suspends routine "
                    "disposition for covered administrative records until formally lifted in writing."
                ),
            },
        ],
        "exceptions": [
            "Temporary working drafts that do not constitute final approvals or official records may be purged after 90 days unless under Legal Hold.",
        ],
        "approval_requirements": (
            "Any early destruction or retention schedule change requires Legal and Administration (DEPT-07) "
            "written sign-off."
        ),
        "escalation_procedures": (
            "Questions regarding potential legal holds or missing archival audit evidence escalate to "
            "Legal and Administration (DEPT-07) and Business Operations (DEPT-01)."
        ),
    },
    # 15. Information Confidentiality & Handling Policy (ACTIVE v1.4)
    {
        "policy_id": "POL-CNF-011",
        "policy_family_id": "FAM-CNF",
        "title": "Internal Information Confidentiality & Data Handling Policy",
        "category": "Policy Clarification",
        "version": "1.4",
        "status": "active",
        "superseded_by": None,
        "effective_date": "2025-04-01",
        "superseded_date": None,
        "responsible_department_id": "DEPT-07",
        "summary": (
            "Establishes least-privilege handling for sensitive HR, payroll, benefits, and financial "
            "documentation, prohibiting unapproved external sharing or storage in unsecured channels."
        ),
        "sections": [
            {
                "heading": "Data Classification & Restricted Operational Data",
                "body": (
                    "Employee payroll details, benefits enrollments, compensation records, corporate card "
                    "account numbers, and internal audit exception workpapers are classified as Restricted "
                    "Internal Information. Access is strictly need-to-know by functional role."
                ),
            },
            {
                "heading": "Handling & Tooling Safeguards",
                "body": (
                    "Employees must never paste restricted employee PII, bank details, or confidential "
                    "financial extracts into public AI tools, personal email accounts, or unapproved "
                    "file-sharing links. Operational tickets must reference employee IDs rather than full "
                    "personal identifiers whenever possible."
                ),
            },
        ],
        "exceptions": [
            "Authorized external financial auditors or benefits brokers may receive restricted files exclusively via encrypted portal after NDA verification by Legal.",
        ],
        "approval_requirements": (
            "External sharing of Restricted Internal Information requires Department Lead and Legal/IT approval."
        ),
        "escalation_procedures": (
            "Suspected inadvertent disclosure of confidential HR or financial files must be reported "
            "within 4 hours via the Internal Operational Incident Procedure (POL-INC-012) to IT and Legal."
        ),
    },
    # 16. Internal Operational Incident Reporting Procedure (ACTIVE v1.1)
    {
        "policy_id": "POL-INC-012",
        "policy_family_id": "FAM-INC",
        "title": "Internal Administrative Incident Reporting Procedure",
        "category": "Policy Clarification",
        "version": "1.1",
        "status": "active",
        "superseded_by": None,
        "effective_date": "2025-05-01",
        "superseded_date": None,
        "responsible_department_id": "DEPT-01",
        "summary": (
            "Covers reporting and triage of internal business-operations incidents (lost company laptop, "
            "suspected corporate card compromise, misrouted confidential file). Explicitly separate from "
            "physical/nuclear safety event reporting."
        ),
        "sections": [
            {
                "heading": "Scope: Administrative & Workplace Incidents Only",
                "body": (
                    "This procedure applies strictly to internal administrative incidents: lost or stolen "
                    "corporate devices, suspected fraudulent corporate card charges, accidental misrouting "
                    "of confidential HR/finance attachments, or systemic payroll/vendor portal outages. "
                    "It does NOT govern nuclear safety, environmental, or regulatory facility reporting."
                ),
            },
            {
                "heading": "Reporting & Response Windows",
                "body": (
                    "Report lost corporate cards immediately to the card issuer and Finance (DEPT-03) within "
                    "4 hours. Report lost laptops or misrouted confidential files to IT (DEPT-04) and Legal "
                    "(DEPT-07) within 4 hours so remote device lock or access revocation can be initiated."
                ),
            },
        ],
        "exceptions": [
            "Routine expense mistakes (e.g., forgetting a receipt) are handled through normal reconciliation rather than incident reporting unless unauthorized card use is suspected.",
        ],
        "approval_requirements": (
            "Incident closure requires root-cause documentation reviewed by Business Operations and the "
            "relevant functional lead (IT, Finance, or Legal)."
        ),
        "escalation_procedures": (
            "High-severity administrative incidents involving suspected external fraud or unauthorized "
            "data exposure escalate immediately to IT Security, Legal, and Executive Operations."
        ),
    },
    # 17. Quarterly Internal Audit & Control Review Procedure (ACTIVE v2.0)
    {
        "policy_id": "POL-AUD-013",
        "policy_family_id": "FAM-AUD",
        "title": "Quarterly Internal Administrative Audit & Control Review Procedure",
        "category": "Policy Clarification",
        "version": "2.0",
        "status": "active",
        "superseded_by": None,
        "effective_date": "2025-04-01",
        "superseded_date": None,
        "responsible_department_id": "DEPT-01",
        "summary": (
            "Defines the recurring quarterly review of internal administrative controls (expense sampling, "
            "access revocation, onboarding checklists, policy attestations), evidence deadlines, and "
            "corrective action tracking. Explicitly non-regulatory."
        ),
        "sections": [
            {
                "heading": "Internal Administrative Control Scope",
                "body": (
                    "Business Operations coordinates a quarterly internal administrative control review across "
                    "all departments covering: corporate card reconciliation completeness, approval threshold "
                    "adherence, IT offboarding access revocation, onboarding documentation, vendor W-9 files, "
                    "and policy version acknowledgments. Passing internal controls indicates administrative "
                    "process readiness and does NOT constitute statutory, financial-statement, or nuclear "
                    "regulatory compliance certification."
                ),
            },
            {
                "heading": "Evidence Submission & Corrective Action SLAs",
                "body": (
                    "Department control owners must upload required audit evidence by business day 10 of the "
                    "final month of each quarter. Identified exceptions receive a severity rating (High, Medium, "
                    "Low) and a formal Corrective Action (CAPA) with an assigned owner and due date: High = 15 "
                    "calendar days, Medium = 30 calendar days, Low = 45 calendar days."
                ),
            },
        ],
        "exceptions": [
            "A one-time 10-day corrective action extension may be granted by the Director of Business Operations and Finance Controller when vendor-side evidence is pending.",
        ],
        "approval_requirements": (
            "Quarterly management audit summaries are reviewed by Business Operations, Finance, and "
            "Executive Operations leadership."
        ),
        "escalation_procedures": (
            "Any High-severity exception or corrective action overdue by more than 7 calendar days is "
            "escalated to the responsible Department Lead and Executive Operations (DEPT-08)."
        ),
    },
    # 18. Monthly Corporate Card Reconciliation SOP (ACTIVE v1.3)
    {
        "policy_id": "POL-REC-014",
        "policy_family_id": "FAM-REC",
        "title": "Monthly Corporate Card & Invoice Reconciliation SOP",
        "category": "Receipt & Card Documentation",
        "version": "1.3",
        "status": "active",
        "superseded_by": None,
        "effective_date": "2025-06-01",
        "superseded_date": None,
        "responsible_department_id": "DEPT-01",
        "summary": (
            "Standard operating procedure for reconciling monthly corporate card statements against receipts "
            "and vendor invoices, triaging suspected duplicates and mismatches, and preparing Finance review packets."
        ),
        "sections": [
            {
                "heading": "Five-Step Monthly Close Workflow",
                "body": (
                    "By business day 5 of each month, Business Operations (DEPT-01) performs: (1) transaction "
                    "completeness check against the card statement total, (2) receipt and invoice matching "
                    "verification, (3) duplicate-charge screening (flagging identical employee/vendor/amount "
                    "pairs within 48 hours as Suspected Duplicates for human verification—never auto-labeling "
                    "as fraud), (4) approval threshold audit (> $500 and > $2,500), and (5) compilation of the "
                    "Monthly Reconciliation Exception Report for Finance (DEPT-03) sign-off."
                ),
            },
            {
                "heading": "Non-Overlapping Exposure Reporting",
                "body": (
                    "Because a single transaction can simultaneously lack a receipt and be flagged as a "
                    "suspected duplicate or threshold exception, monthly reports must state both category-level "
                    "counts/amounts and the deduplicated union of unreconciled spend to avoid double counting."
                ),
            },
        ],
        "exceptions": [
            "Recurring SaaS charges under active annual vendor contracts may reference the master annual invoice rather than a new monthly PDF if the monthly charge matches the contracted amount.",
        ],
        "approval_requirements": (
            "Business Operations prepares the reconciliation package; Finance Controller/Accounting Manager "
            "performs final monthly close approval."
        ),
        "escalation_procedures": (
            "Unresolved card exceptions still open after business day 8 escalate to Finance Operations "
            "(DEPT-03) and the cardholder's direct manager."
        ),
    },
    # 19. Remote Work & Quarterly HQ Travel Guide (ACTIVE v1.2)
    {
        "policy_id": "POL-RMT-015",
        "policy_family_id": "FAM-RMT",
        "title": "Remote Work & Quarterly Headquarters Travel Coordination Guide",
        "category": "Travel & Reimbursement",
        "version": "1.2",
        "status": "active",
        "superseded_by": None,
        "effective_date": "2025-07-15",
        "superseded_date": None,
        "responsible_department_id": "DEPT-01",
        "summary": (
            "Operational logistics guide for fictional remote employees traveling twice per quarter to "
            "Santa Clara HQ for team meetings, off-sites, and initial two-week onboarding."
        ),
        "sections": [
            {
                "heading": "Quarterly HQ Visit Coordination",
                "body": (
                    "Remote employees scheduled to visit Santa Clara HQ twice per quarter book airfare and "
                    "preferred-rate hotels via the travel portal at least 14 days before the event. Ground "
                    "transportation between SJC/SFO airports and HQ/hotel is reimbursable with itemized receipts."
                ),
            },
            {
                "heading": "Initial Two-Week HQ Onboarding Travel",
                "body": (
                    "Newly hired remote employees completing their initial two-week HQ orientation coordinate "
                    "lodging and travel directly with Business Operations (DEPT-01) and People Operations "
                    "(DEPT-02) prior to Day 1 so extended-stay corporate rates are applied."
                ),
            },
        ],
        "exceptions": [
            "Personal travel extensions added onto a quarterly HQ trip are permitted at the employee's own incremental expense; the employee must attach a fare comparison screenshot taken at booking time.",
        ],
        "approval_requirements": (
            "Standard quarterly HQ visits are pre-authorized by the department calendar; personal trip "
            "extensions require manager acknowledgment."
        ),
        "escalation_procedures": (
            "Hotel block shortages or travel schedule conflicts during company-wide off-sites escalate "
            "to Business Operations (DEPT-01)."
        ),
    },
    # 20. Cross-Functional Escalation Matrix (ACTIVE v1.1)
    {
        "policy_id": "POL-ESC-016",
        "policy_family_id": "FAM-ESC",
        "title": "Cross-Functional Operational Escalation Matrix",
        "category": "Policy Clarification",
        "version": "1.1",
        "status": "active",
        "superseded_by": None,
        "effective_date": "2025-05-01",
        "superseded_date": None,
        "responsible_department_id": "DEPT-01",
        "summary": (
            "Maps ownership and escalation tiers across Business Operations, People Ops, Finance, IT, "
            "and Legal so employee operational requests never stall between teams."
        ),
        "sections": [
            {
                "heading": "Primary Routing Ownership",
                "body": (
                    "Business Operations (DEPT-01): general policy guidance, travel/reconciliation triage, "
                    "quarterly audit coordination. People Operations (DEPT-02): benefits, onboarding milestones, "
                    "HR records. Finance (DEPT-03): payroll calculations, card limits, AP/invoice disputes. "
                    "IT (DEPT-04): laptops, SSO, software licenses. Legal & Admin (DEPT-07): contracts, "
                    "retention, confidentiality."
                ),
            },
            {
                "heading": "Escalation Triggers",
                "body": (
                    "Requests automatically qualify for human escalation when: (1) SLA target is breached by "
                    "> 2 business days, (2) financial impact exceeds $2,500, (3) payroll or active healthcare "
                    "coverage is disrupted, or (4) policy guidance is ambiguous across two departments."
                ),
            },
        ],
        "exceptions": [
            "Urgent payroll or active medical coverage issues bypass standard Level-1 triage and route directly to Functional Leads.",
        ],
        "approval_requirements": "Cross-departmental policy updates require both affected Department Leads and Business Operations.",
        "escalation_procedures": "Unresolved cross-functional bottlenecks exceeding 5 business days escalate to Executive Operations (DEPT-08).",
    },
    # 21. Offboarding & Access Revocation Procedure (ACTIVE v1.2)
    {
        "policy_id": "POL-OFF-017",
        "policy_family_id": "FAM-OFF",
        "title": "Employee Offboarding, Card Closure & Access Revocation Procedure",
        "category": "IT Equipment & Access",
        "version": "1.2",
        "status": "active",
        "superseded_by": None,
        "effective_date": "2025-04-01",
        "superseded_date": None,
        "responsible_department_id": "DEPT-02",
        "summary": (
            "Ensures timely revocation of SSO/facility access, corporate card closure, final expense "
            "reconciliation, and laptop return when an employee separates from the company."
        ),
        "sections": [
            {
                "heading": "Same-Day Access & Card Controls",
                "body": (
                    "Upon receiving separation confirmation from People Operations (DEPT-02), IT (DEPT-04) "
                    "revokes SSO and application access on the final business day, Finance (DEPT-03) suspends "
                    "the corporate card, and Business Operations (DEPT-01) deactivates facility badges and "
                    "initiates prepaid return shipping for company laptops."
                ),
            },
            {
                "heading": "Final Expense Closeout",
                "body": (
                    "Departing employees must submit any final pending business expenses and receipts at least "
                    "3 business days before separation whenever feasible so Finance can finalize reconciliation."
                ),
            },
        ],
        "exceptions": [
            "Involuntary separations trigger immediate coordinated access revocation timed with the People Operations notification meeting.",
        ],
        "approval_requirements": "People Operations initiates; IT, Finance, and Business Operations each log completion evidence for quarterly audit verification.",
        "escalation_procedures": "Unreturned laptops after 14 calendar days or lingering active SSO accounts escalate immediately to IT Lead and Legal (DEPT-07).",
    },
    # 22. SaaS Subscription & Renewal Governance (ACTIVE v1.1)
    {
        "policy_id": "POL-SAA-018",
        "policy_family_id": "FAM-SAA",
        "title": "Workplace SaaS Subscription & Renewal Governance Policy",
        "category": "Procurement & Vendor",
        "version": "1.1",
        "status": "active",
        "superseded_by": None,
        "effective_date": "2025-06-01",
        "superseded_date": None,
        "responsible_department_id": "DEPT-04",
        "summary": (
            "Prevents shadow IT and duplicate software charges by requiring IT/Finance review before "
            "putting recurring SaaS subscriptions on individual corporate cards."
        ),
        "sections": [
            {
                "heading": "Prohibition on Unapproved Individual Card SaaS",
                "body": (
                    "Employees may not put recurring team software subscriptions exceeding $100/month on "
                    "individual corporate cards without prior IT (DEPT-04) security clearance and Finance "
                    "(DEPT-03) budget check. Approved subscriptions are consolidated onto managed IT/Finance "
                    "virtual cards or annual vendor invoices."
                ),
            },
            {
                "heading": "Renewal Review Window",
                "body": (
                    "SaaS owners must review active seat utilization 45 days before auto-renewal and confirm "
                    "continuation or cancellation with Business Operations and Finance."
                ),
            },
        ],
        "exceptions": [
            "Short-term (< 30 day) single-user trial tools under $50 that process zero confidential company data may be expensed with manager approval.",
        ],
        "approval_requirements": "IT Security + Finance Operations for any recurring SaaS > $100/month.",
        "escalation_procedures": "Unauthorized recurring SaaS charges discovered during monthly card reconciliation are flagged to IT and Finance for vendor consolidation.",
    },
    # 23. Conference, Training & Professional Development Policy (ACTIVE v1.0)
    {
        "policy_id": "POL-TRN-019",
        "policy_family_id": "FAM-TRN",
        "title": "Conference, Training & Professional Development Reimbursement Policy",
        "category": "Travel & Reimbursement",
        "version": "1.0",
        "status": "active",
        "superseded_by": None,
        "effective_date": "2025-05-01",
        "superseded_date": None,
        "responsible_department_id": "DEPT-02",
        "summary": (
            "Provides a fictional $2,000 annual learning and conference budget per active employee, "
            "requiring manager pre-approval and proof of registration or completion."
        ),
        "sections": [
            {
                "heading": "Annual Budget & Eligible Programs",
                "body": (
                    "Active full-time employees may request up to $2,000 per 12-month fiscal period for "
                    "job-relevant conferences, certifications, workshops, and technical courses. Registration "
                    "fees are subject to standard corporate card and expense thresholds."
                ),
            },
            {
                "heading": "Documentation Requirements",
                "body": (
                    "Submit itemized registration invoices and manager pre-approval before charging fees "
                    "above $500. Travel associated with approved conferences follows POL-TRV-001 v2.1."
                ),
            },
        ],
        "exceptions": [
            "Role-mandatory certifications exceeding $2,000 may be funded from the department training cost center with Department VP approval.",
        ],
        "approval_requirements": "Direct Manager pre-approval for all registrations; Finance co-approval if total exceeds $500 single charge.",
        "escalation_procedures": "Questions regarding annual budget balance or eligibility route to People Operations (DEPT-02).",
    },
    # 24. Business Meals & Client Entertainment Guidelines (ACTIVE v1.1)
    {
        "policy_id": "POL-MLS-020",
        "policy_family_id": "FAM-MLS",
        "title": "Business Meals & Team Off-Site Dining Guidelines",
        "category": "Receipt & Card Documentation",
        "version": "1.1",
        "status": "active",
        "superseded_by": None,
        "effective_date": "2025-07-01",
        "superseded_date": None,
        "responsible_department_id": "DEPT-03",
        "summary": (
            "Requires itemized food/beverage receipts, attendee names and titles, and business topic for "
            "team or external partner meals, with per-person spending limits."
        ),
        "sections": [
            {
                "heading": "Attendee & Itemized Documentation",
                "body": (
                    "All business meals (internal working sessions or external client/partner dining) require "
                    "an itemized receipt showing food and beverages separately, the full list of attendees "
                    "(name and organization), and the stated business purpose. Standard caps are $40/person "
                    "for internal team working meals and $100/person for external partner dinners."
                ),
            },
            {
                "heading": "Most Senior Employee Pays",
                "body": (
                    "When multiple employees dine together on company business, the most senior employee "
                    "present must pay and submit the expense so approvals always flow upward."
                ),
            },
        ],
        "exceptions": [
            "Executive-hosted partner dinners exceeding $100/person require Executive Operations or VP pre-approval.",
        ],
        "approval_requirements": "Direct manager (or next-level supervisor if the manager attended) plus Finance review if total bill > $500.",
        "escalation_procedures": "Meal expenses missing itemized breakdowns or attendee lists are returned as incomplete during monthly reconciliation by Business Operations.",
    },
    # 25. Lost Receipt Affidavit & Exception Approval Procedure (ACTIVE v1.2)
    {
        "policy_id": "POL-LRA-021",
        "policy_family_id": "FAM-LRA",
        "title": "Lost Receipt Affidavit & Missing Documentation Exception Procedure",
        "category": "Receipt & Card Documentation",
        "version": "1.2",
        "status": "active",
        "superseded_by": None,
        "effective_date": "2025-07-01",
        "superseded_date": None,
        "responsible_department_id": "DEPT-01",
        "summary": (
            "Explains exact steps when a corporate card receipt is lost: request a vendor copy first, "
            "then submit a signed Lost Receipt Affidavit (capped at 3 affidavits per employee per 12-month "
            "period and requiring Finance Controller review if >= $150)."
        ),
        "sections": [
            {
                "heading": "Step 1: Attempt Vendor Re-Issuance",
                "body": (
                    "If a corporate card or travel receipt is lost, the employee must first contact the "
                    "merchant, hotel, or airline to request a duplicate itemized receipt or invoice. Most "
                    "airlines, hotels, and major software vendors can reissue itemized copies electronically."
                ),
            },
            {
                "heading": "Step 2: Lost Receipt Affidavit Submission",
                "body": (
                    "If the merchant cannot reissue an itemized receipt, the employee must complete and sign "
                    "the internal Lost Receipt Affidavit form within the 10-business-day reconciliation window, "
                    "detailing the merchant name, transaction date, exact amount, business purpose, why the "
                    "receipt is unavailable, and confirming no personal or unallowable items were included."
                ),
            },
            {
                "heading": "Limits & Mandatory Escalation",
                "body": (
                    "Employees may submit no more than 3 Lost Receipt Affidavits per 12-month period. "
                    "Affidavits for charges under $150 require direct manager signature and Business Operations "
                    "verification. Affidavits for charges of $150 or more require both direct manager and "
                    "Finance Controller approval. Lost receipts for hotel folios or airfare are not eligible "
                    "for affidavits without written confirmation from the vendor that no copy exists."
                ),
            },
        ],
        "exceptions": [
            "Charges under $25 for transit, tolls, or parking meters do not require a Lost Receipt Affidavit.",
            "A 4th affidavit in a 12-month period requires Finance Controller exception review and refresher card-policy acknowledgment.",
        ],
        "approval_requirements": (
            "< $150: Direct Manager + Business Operations; >= $150 or > 3 affidavits/year: "
            "Direct Manager + Finance Controller."
        ),
        "escalation_procedures": (
            "Unresolved missing receipts past month-end close or repeated lost receipts escalate to "
            "Finance Operations (DEPT-03) and the cardholder's manager for human review."
        ),
    },
]
