"""Tests for deterministic synthetic dataset generation and 11-point data validation."""

from __future__ import annotations

import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(BACKEND_DIR / "data") not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR / "data"))

from generate_data import generate_database  # type: ignore
from validate_data import run_validation  # type: ignore


def test_deterministic_regeneration_and_validation(tmp_path: Path):
    db1 = tmp_path / "run1.db"
    db2 = tmp_path / "run2.db"

    counts1 = generate_database(db1)
    counts2 = generate_database(db2)
    assert counts1 == counts2

    report1 = run_validation(db1)
    report2 = run_validation(db2)

    assert report1["all_passed"] is True
    assert report1["passed_checks"] == report1["total_checks"] == 11
    assert report1["table_counts"] == report2["table_counts"]

    # Verify exact required synthetic dataset counts
    tc = report1["table_counts"]
    assert tc["departments"] == 8
    assert tc["employees"] == 150
    assert tc["policies"] == 25
    assert tc["operational_requests"] == 1500
    assert tc["card_transactions"] == 2000
    assert 1600 <= tc["receipts_invoices"] <= 2000
    assert tc["audit_controls"] == 100
    assert tc["operational_exceptions"] == 150
    assert tc["corrective_actions"] == 75
