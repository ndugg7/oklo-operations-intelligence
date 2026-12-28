"""Security, read-only database enforcement, and input validation tests."""

from __future__ import annotations

import sqlite3
import pytest
from fastapi.testclient import TestClient

from app.database import get_readonly_connection
from app.main import app

client = TestClient(app)


def test_database_connection_is_strictly_readonly():
    with get_readonly_connection() as conn:
        with pytest.raises(sqlite3.OperationalError):
            conn.execute("DELETE FROM employees WHERE employee_id = 'EMP-0001'")


def test_parameter_validation_rejects_malformed_inputs():
    assert client.get("/api/overview?department_id=DROP%20TABLE").status_code == 422
    assert client.get("/api/expenses/summary?billing_month=2026-99;DELETE").status_code == 422
    assert client.get("/api/audit?quarter=INVALID").status_code == 422
    assert client.get("/api/expenses/transactions/BAD-ID").status_code == 400
    assert client.get("/api/audit/controls/BAD-ID").status_code == 400
    assert client.post("/api/copilot/query", json={"question": "x"}).status_code == 422


def test_security_headers_present():
    r = client.get("/api/health")
    assert r.headers.get("X-Content-Type-Options") == "nosniff"
    assert r.headers.get("X-Frame-Options") == "DENY"


def test_copilot_rejects_sql_injection_attempt():
    r = client.post(
        "/api/copilot/query",
        json={"question": "SELECT * FROM employees; DROP TABLE policies;"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["abstained"] is True
