"""Storage migration and explainability persistence tests."""

import sqlite3

from detection import Detection, RULES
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
    assert records[0]["reason"] == RULES["auth.bruteforce"].reason

    with sqlite3.connect(database_path) as connection:
        columns = {
            row[1] for row in connection.execute("PRAGMA table_info(events)").fetchall()
        }
    assert "confidence" not in columns
    assert {"rule_id", "title", "reason"} <= columns


def test_alert_explanation_is_persisted_not_reconstructed_from_current_rules(
    tmp_path, monkeypatch
):
    store = EventStore(str(tmp_path / "events.db"))
    event = {
        "event_id": "persisted-alert",
        "client": "pytest",
        "event_type": "auth.bruteforce",
        "message": "synthetic test event",
        "source": "simulator",
        "metadata": {"lab": True, "authorized": True},
    }
    original = {
        "rule_id": "KD-AUTH-001",
        "title": "Title at alert time",
        "severity": "high",
        "reason": "Reason captured when the alert fired.",
        "technique": "T1110",
    }
    store.save(event, original, "2026-12-03T12:00:00+00:00")

    monkeypatch.setitem(
        RULES,
        "auth.bruteforce",
        Detection("KD-AUTH-CHANGED", "Changed title", "low", "T1110", "Changed reason"),
    )
    alert = store.recent()[0]

    assert alert["rule_id"] == "KD-AUTH-001"
    assert alert["title"] == "Title at alert time"
    assert alert["reason"] == "Reason captured when the alert fired."
    assert alert["severity"] == "high"
    assert alert["received_at"] == "2026-12-03T12:00:00+00:00"
