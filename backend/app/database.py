"""Read-only SQLite connection helper and reproducible database bootstrap."""

from __future__ import annotations

import sqlite3
import sys
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from app.config import BACKEND_DIR, settings


def ensure_database_exists(db_path: Path | None = None) -> Path:
    """Create the deterministic synthetic SQLite database if it does not yet exist."""
    target = db_path or settings.db_path
    if not target.exists():
        data_dir = BACKEND_DIR / "data"
        if str(data_dir) not in sys.path:
            sys.path.insert(0, str(data_dir))
        from generate_data import generate_database  # type: ignore

        generate_database(target)
    return target


@contextmanager
def get_readonly_connection(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    """
    Open a strictly read-only SQLite connection.

    Using SQLite URI `mode=ro` plus `PRAGMA query_only = ON` ensures no API request
    or analytical function can ever modify underlying operational records.
    """
    target = ensure_database_exists(db_path)
    uri = f"file:{target.as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only = ON;")
    try:
        yield conn
    finally:
        conn.close()
