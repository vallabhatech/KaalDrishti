"""Deterministic rule mappings for synthetic security-event scenarios."""

from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Detection:
    rule_id: str
    title: str
    severity: str
    technique: str
    reason: str


RULES = {
    "auth.bruteforce": Detection(
        "KD-AUTH-001",
        "Authentication brute-force scenario",
        "high",
        "T1110",
        "Synthetic authentication-failure scenario matched its configured rule.",
    ),
    "process.suspicious": Detection(
        "KD-EXEC-001",
        "Suspicious process execution scenario",
        "high",
        "T1059",
        "Synthetic process-execution scenario matched its configured rule.",
    ),
    "persistence.attempt": Detection(
        "KD-PER-001",
        "Persistence modification scenario",
        "critical",
        "T1547",
        "Synthetic persistence-modification scenario matched its configured rule.",
    ),
    "network.unexpected": Detection(
        "KD-NET-001",
        "Unexpected outbound network scenario",
        "medium",
        "T1071",
        "Synthetic unexpected-network scenario matched its configured rule.",
    ),
    "file.integrity": Detection(
        "KD-FILE-001",
        "Protected-file integrity-change scenario",
        "high",
        "T1565",
        "Synthetic file-integrity scenario matched its configured rule.",
    ),
}


def detect(event: dict) -> Detection | None:
    """Return configured alert metadata for an exact event-type match."""
    detection = RULES.get(str(event.get("event_type")))
    return detection


def detection_record(detection: Detection) -> dict[str, str]:
    """Serialize rule metadata without implying a model score."""
    return asdict(detection)
