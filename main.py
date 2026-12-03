"""KaalDrishti synthetic security-event simulator and API client."""

from __future__ import annotations

import time
import uuid

import requests

from config import API_TOKEN, CLIENT_NAME, CLOUD_ENDPOINT, SEND_INTERVAL_SECONDS

SCENARIOS = [
    ("auth.bruteforce", "Synthetic repeated authentication-failure scenario."),
    ("process.suspicious", "Synthetic suspicious process-execution scenario."),
    ("persistence.attempt", "Synthetic persistence-modification scenario."),
    ("network.unexpected", "Synthetic unexpected outbound network scenario."),
    ("file.integrity", "Synthetic protected-file integrity-change scenario."),
]


def build_event(event_type: str, message: str) -> dict:
    """Build an explicitly authorized synthetic lab event."""
    return {
        "event_id": str(uuid.uuid4()),
        "client": CLIENT_NAME,
        "event_type": event_type,
        "message": message,
        "source": "simulator",
        "metadata": {"lab": True, "authorized": True},
    }


def send_event(event: dict) -> bool:
    """Send one synthetic event to the configured API."""
    headers = {"Content-Type": "application/json"}
    if API_TOKEN:
        headers["X-API-Key"] = API_TOKEN
    try:
        response = requests.post(CLOUD_ENDPOINT, json=event, headers=headers, timeout=10)
        response.raise_for_status()
        print(f"accepted {event['event_type']} -> {event['event_id']}")
        return True
    except requests.RequestException as exc:
        print(f"delivery failed: {exc}")
        return False


def main() -> None:
    print("KaalDrishti — rule-based security telemetry lab")
    print("Synthetic scenarios only; no endpoint sensors or user-content capture.")
    sequence = 0
    while True:
        event_type, message = SCENARIOS[sequence % len(SCENARIOS)]
        sequence += 1
        send_event(build_event(event_type, message))
        time.sleep(SEND_INTERVAL_SECONDS)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStopped cleanly.")
