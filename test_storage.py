"""Storage migration tests for removing the retired static score column."""

import sqlite3

from storage import EventStore


def test_legacy_confidence_column_is_removed_without_losing_events(tmp_path):
    database_path = tmp_path / "legacy.db"
    with sqlite3.connect(database_path) as connection:
        connection.execute(
            """CREATE TABLE events (
                event_id TEXT PRIMARY KEY,
                received_at TEXT NOT NULL,
                client TEXT NOT NULL,
                event_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                confidence REAL NOT NULL,
                technique TEXT,
                payload TEXT NOT NULL
            )"""
        )
        connection.execute(
            "INSERT INTO events VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                "old-1",
                "2026-01-01T00:00:00+00:00",
                "legacy-client",
                "auth.bruteforce",
                "high",
                0.94,
                "T1110",
                "{}",
            ),
        )

    store = EventStore(str(database_path))
    records = store.recent()

    assert len(records) == 1
    assert records[0]["event_id"] == "old-1"
    assert records[0]["rule_id"] == "KD-AUTH-001"

    with sqlite3.connect(database_path) as connection:
        columns = {
            row[1] for row in connection.execute("PRAGMA table_info(events)").fetchall()
        }
    assert "confidence" not in columns
