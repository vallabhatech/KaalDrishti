# KaalDrishti

**A rule-based security telemetry lab**

KaalDrishti demonstrates how explicitly authorized, synthetic security events can be authenticated, validated, matched against deterministic rules, stored, and reviewed. It is a learning prototype for event ingestion and alert workflows.

## Scope

This repository is a **rule-based security telemetry lab**. It does not currently collect real endpoint telemetry, train an anomaly-detection model, compare a model with a dataset baseline, or evaluate against a labeled security dataset. The rule severities are configured labels; they are not measured accuracy, calibrated confidence, or probabilities. See [the scope statement](docs/SCOPE.md), [dataset provenance record](docs/DATASET.md), and [baseline definition](docs/BASELINES.md).

A standard-library script can calculate metrics from an independently labeled, already-held-out binary CSV, but no such dataset or result is included. See [evaluation metrics](docs/EVALUATION_METRICS.md). The script does not train models, split data, or select thresholds.

All simulator events are synthetic. The app does not capture keystrokes, clipboard contents, webcam frames, screenshots, credentials, or establish covert persistence.

## Event-to-alert flow

```text
Synthetic scenario
      ↓
Authenticated Flask API
      ↓
Payload and simulator authorization checks
      ↓
Deterministic event-type rule match
      ↓
Alert details: rule ID, title, severity, reason, ATT&CK reference
      ↓
SQLite event store → authenticated recent-alert API / analyst console
```

The selected rule is based only on the event type. The current implementation does not extract behavioral features or infer that an endpoint is compromised.

## Synthetic scenarios

The simulator can emit five named scenarios: repeated authentication failures, suspicious process execution, a persistence modification attempt, unexpected outbound network activity, and a protected-file integrity change. Each is a predefined test event mapped to a deterministic rule. These scenarios exercise the workflow; they are not live detections.

## Run the lab

See [How to Run](docs/HOW_TO_RUN.md) for setup instructions. By default, the API listens on localhost. Configure a development API token before starting the server, simulator, or analyst console.

## Automated checks

GitHub Actions runs Ruff and the automated tests on every push and pull request, and can be started manually from the **Actions** tab. Tests run on Python 3.10–3.13 and use synthetic test inputs with temporary SQLite databases.

A green Actions run means the code checks and synthetic workflow tests passed. It does **not** measure real-world detection performance. Check the repository’s [Actions](https://github.com/vallabhatech/KaalDrishti/actions) page for the latest run.

## Project documents

- [Scope and limitations](docs/SCOPE.md)
- [Dataset and data provenance](docs/DATASET.md)
- [Event schema and features](docs/FEATURES.md)
- [Alert explainability](docs/ALERT_EXPLAINABILITY.md)
- [Baseline definition and comparison policy](docs/BASELINES.md)
- [Leakage-safe evaluation splits](docs/EVALUATION_SPLITS.md)
- [Metrics utility and report format](docs/EVALUATION_METRICS.md)
- [Architecture and alert flow](docs/ARCHITECTURE.md)
- [Detection rules](docs/DETECTION_RULES.md)
- [Threat model](docs/THREAT_MODEL.md)
- [Run guide](docs/HOW_TO_RUN.md)

The included `AI_Endpoint_Threat_Detection_Platform_Roadmap.docx` is an archived proposal, not the active scope or a description of implemented capabilities. The scope document above is authoritative for the current project.

## License

No license is currently declared.
