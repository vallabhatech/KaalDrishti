"""SQLite store for events and the exact alert explanation raised at ingestion."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from detection import RULES

_EVENT_COLUMNS = (
    "event_id",
    "received_at",
    "client",
    "event_type",
    "rule_id",
    "title",
    "severity",
    "reason",
    "technique",
    "payload",
)


class EventStore:
    def __init__(self, path: str = "data/kaaldrishti.db") -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._ensure_schema()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path)

    @staticmethod
    def _create_table(conn: sqlite3.Connection) -> None:
        conn.execute(
            """CREATE TABLE events (
                event_id TEXT PRIMARY KEY,
                received_at TEXT NOT NULL,
                client TEXT NOT NULL,
                event_type TEXT NOT NULL,
                rule_id TEXT NOT NULL,
                title TEXT NOT NULL,
                severity TEXT NOT NULL,
                reason TEXT NOT NULL,
                technique TEXT,
                payload TEXT NOT NULL
            )"""
        )

    def _ensure_schema(self) -> None:
        with self._connect() as conn:
            table_exists = conn.execute(
                "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'events'"
            ).fetchone()
            if not table_exists:
                self._create_table(conn)
                return

            existing_columns = {
                row[1] for row in conn.execute("PRAGMA table_info(events)").fetchall()
            }
            if existing_columns == set(_EVENT_COLUMNS):
                return

            conn.execute("ALTER TABLE events RENAME TO events_legacy")
            self._create_table(conn)
            legacy_columns = {
                row[1] for row in conn.execute("PRAGMA table_info(events_legacy)").fetchall()
            }
            select_fields = [
                column if column in legacy_columns else "''"
                for column in _EVENT_COLUMNS
            ]
            conn.execute(
                f"INSERT INTO events ({', '.join(_EVENT_COLUMNS)}) "
                f"SELECT {', '.join(select_fields)} FROM events_legacy"
            )
            conn.execute("DROP TABLE events_legacy")

    def save(self, event: dict, detection: dict, received_at: str) -> None:
        with self._connect() as conn:
            conn.execute(
                """INSERT OR REPLACE INTO events
                (event_id, received_at, client, event_type, rule_id, title, severity,
                 reason, technique, payload)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (
                    event["event_id"],
                    received_at,
                    event["client"],
                    event["event_type"],
                    detection["rule_id"],
                    detection["title"],
                    detection["severity"],
                    detection["reason"],
                    detection["technique"],
                    json.dumps(event, separators=(",", ":")),
                ),
            )

    def recent(self, limit: int = 50) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                """SELECT event_id, received_at, client, event_type, rule_id, title,
                   severity, reason, technique
                FROM events ORDER BY received_at DESC LIMIT ?""",
                (limit,),
            ).fetchall()

        results = []
        for row in rows:
            (
                event_id,
                received_at,
                client,
                event_type,
                rule_id,
                title,
                severity,
                reason,
                technique,
            ) = row
            # Older database rows predate persisted explanations. Resolve those
            # once at read time while preserving saved explanations for new rows.
            if not rule_id:
                detection = RULES.get(event_type)
                if detection is not None:
                    rule_id = detection.rule_id
                    title = detection.title
                    reason = detection.reason
            results.append(
                {
                    "event_id": event_id,
                    "received_at": received_at,
                    "client": client,
                    "event_type": event_type,
                    "rule_id": rule_id,
                    "title": title,
                    "severity": severity,
                    "reason": reason,
                    "technique": technique,
                }
            )
        return results
