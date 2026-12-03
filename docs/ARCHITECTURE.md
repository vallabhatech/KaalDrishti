# Architecture

KaalDrishti is a local-first, rule-based security telemetry lab. Its active pipeline uses synthetic event scenarios and deterministic event-type matching.

## Components

- **Scenario simulator (`main.py`)** creates predefined synthetic events and sends them to the API.
- **Ingestion API (`server.py`)** authenticates the API key, validates required fields, and restricts accepted sources to explicitly authorized simulator events.
- **Rule table (`detection.py`)** maps an exact event type to static alert metadata. It does not inspect host behavior or calculate a model score.
- **SQLite store (`storage.py`)** keeps accepted events and the exact rule explanation returned at ingestion, including rule ID, title, severity, reason, and technique.
- **Analyst console (`control_gui.py`)** sends a selected synthetic scenario and displays the API response.
- **GitHub Actions** runs lint, compilation, and synthetic API tests across supported Python versions.

## Data flow

```text
main.py or analyst console
          ↓
POST /api/events + X-API-Key
          ↓
JSON validation + simulator authorization marker
          ↓
detection.py: exact event_type lookup
          ↓
rule ID + title + severity + reason + ATT&CK reference
          ↓
SQLite persistence
          ↓
GET /api/events or API response for analyst review
```

## Trust boundaries

- The simulator is the only source accepted by the current ingestion endpoint.
- The API key authenticates a client; the simulator marker is a lab guard, not proof that an event is genuine.
- The API binds to `127.0.0.1` by default. Keep the lab local unless you deliberately configure and secure a different deployment.
- SQLite is local evidence storage for the demonstration, not tamper-proof or production-grade evidence management.

## Current limitations

There is no endpoint sensor, external dataset, feature extraction, model score, numeric threshold, alert lifecycle, or measured false-positive rate. Rule severity is configured metadata. The API receipt timestamp is not a source event-occurrence timestamp. The tests establish expected software behavior for synthetic inputs only. See [Alert Explainability](ALERT_EXPLAINABILITY.md) for exact field meanings and limitations.

## Future changes

Any future expansion should remain within the stated rule-based lab scope unless the project is deliberately re-scoped. A new model or real telemetry pipeline would need its own data-source, consent, security, and evaluation documentation before its results are described.
