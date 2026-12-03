"""Authenticated API for the local synthetic security telemetry lab."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from flask import Flask, jsonify, request

from config import API_TOKEN, HOST, MAX_REQUEST_BYTES, PORT
from detection import detect, detection_record
from storage import EventStore

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = MAX_REQUEST_BYTES
store = EventStore()


def authorized() -> bool:
    """Return whether the caller supplied the configured API token."""
    return bool(API_TOKEN) and request.headers.get("X-API-Key") == API_TOKEN


@app.get("/")
def home():
    return jsonify(service="KaalDrishti", purpose="rule-based security telemetry lab", status="ok")


@app.get("/health")
def health():
    return jsonify(status="ok", authentication_configured=bool(API_TOKEN))


@app.get("/api/events")
def recent_events():
    if not authorized():
        return jsonify(error="unauthorized"), 401
    return jsonify(events=store.recent())


@app.post("/api/events")
def ingest_event():
    if not authorized():
        return jsonify(error="unauthorized"), 401

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify(error="request body must be a JSON object"), 400

    required = ("event_id", "client", "event_type", "message", "source")
    missing = [key for key in required if not payload.get(key)]
    if missing:
        return jsonify(error="missing required fields", fields=missing), 400

    metadata: Any = payload.get("metadata")
    if (
        payload["source"] != "simulator"
        or not isinstance(metadata, dict)
        or metadata.get("authorized") is not True
    ):
        return jsonify(error="only authorized simulated lab events are accepted"), 400

    detection = detect(payload)
    if detection is None:
        return jsonify(error="unsupported event type"), 422

    received_at = datetime.now(timezone.utc).isoformat()  # noqa: UP017
    detection_data = detection_record(detection)
    store.save(payload, detection_data, received_at)
    return jsonify(
        status="accepted",
        event_id=payload["event_id"],
        detection=detection_data,
        received_at=received_at,
    ), 202


@app.errorhandler(413)
def request_too_large(_error):
    return jsonify(error="request too large"), 413


if __name__ == "__main__":
    app.run(host=HOST, port=PORT)
