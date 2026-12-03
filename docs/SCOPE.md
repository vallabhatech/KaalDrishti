# Project Scope

## Project identity

**KaalDrishti is a rule-based security telemetry lab that demonstrates synthetic event ingestion and alert workflows.**

The intended use is learning and demonstration. This scope describes what the code currently does; it is not a product-readiness or security-efficacy claim.

## In scope

- Generate predefined, synthetic security-event scenarios.
- Authenticate API clients with an API key.
- Validate the event shape and require an explicit simulator authorization marker.
- Match an event's `event_type` to a deterministic rule.
- Return a detection record containing the rule ID, title, configured severity, reason, and an ATT&CK technique reference.
- Store accepted event records in a local SQLite database.
- Review recent records through an authenticated API or the analyst console.
- Run software-quality and workflow tests through GitHub Actions.
- Calculate standard binary alert metrics from an externally prepared, held-out CSV using the evaluation utility. This does not add a dataset, model, split, or project performance claim.

## Data source and inputs

The only event source included in the active application is the repository's own simulator and synthetic tests. The application does not currently read operating-system telemetry, endpoint sensors, public security datasets, or real incident logs. See [the dataset and provenance record](DATASET.md) for generator details and the review of a public dataset candidate.

The rule engine uses one input for its match: the exact `event_type` string. Other event fields are validated or retained for display/storage; they are not model features. For example, the current `auth.bruteforce` scenario is emitted already labeled by the simulator. The implementation does not count failed logins or discover a brute-force pattern from raw authentication records.

## How an alert is generated

1. A client submits a JSON event to `POST /api/events` with a valid `X-API-Key`.
2. The API checks required fields, that `source` is `simulator`, and that both `metadata.lab` and `metadata.authorized` are exactly `true`.
3. The deterministic rule table looks up the event's `event_type`.
4. A matching event receives the rule's predefined ID, title, severity, reason, and ATT&CK reference.
5. The accepted event and rule metadata are stored in SQLite and returned to the client.
6. An analyst can retrieve recent stored records through `GET /api/events`.

An unmatched event is rejected. A matched synthetic scenario demonstrates a rule firing; it does not establish that a real attack happened.

## Severity, ATT&CK references, and baseline

Severity is a static label configured for each rule. It is not an impact score computed from evidence. ATT&CK identifiers are reference mappings for the training scenarios; the mapping is not validation by MITRE or confirmation of an observed technique.

The existing exact-match rules are the operational baseline: their input is the simulator-provided `event_type`, and they have no numeric threshold. Because that field is also how the synthetic scenario is labeled, this baseline cannot be fairly scored as detection performance. No anomaly model or dataset baseline comparison has been run. The alert path and displayed explanation are documented in [ALERT_EXPLAINABILITY.md](ALERT_EXPLAINABILITY.md). See [BASELINES.md](BASELINES.md).

There is no confidence score, probability, learned model, feature vector, baseline metric, or detection-accuracy claim in the active implementation.

## Metrics and evaluation claims

[`../scripts/evaluate_metrics.py`](../scripts/evaluate_metrics.py) calculates and saves metrics for a user-supplied binary held-out CSV. It reports FPR and false-positive count, precision, recall, F1, confusion matrix, test-set and class counts, the score threshold when applicable, optional ROC-AUC/average precision, and optional per-group results. It does not train, split, select thresholds, or establish that input labels or partitions are valid.

No report is currently published. The lab has no labeled real-world test set or independent ground truth, so false-positive rate, precision, recall, F1, ROC-AUC, and threat-detection accuracy are not measured for KaalDrishti. The synthetic API tests verify input validation, deterministic rule mapping, persistence, and responses only. See [EVALUATION_METRICS.md](EVALUATION_METRICS.md) for usage and limitations.

For future comparisons, use compatible data fields, leakage-safe splits, train-only preprocessing, and validation-only threshold selection as described in [EVALUATION_SPLITS.md](EVALUATION_SPLITS.md) and [BASELINES.md](BASELINES.md).

## Out of scope

- Real-time monitoring of a user's device or network.
- Collecting real endpoint/process/authentication telemetry.
- Malware execution, stealth, evasion, persistence, or destructive testing.
- Machine-learning anomaly detection or supervised threat classification.
- Claims of production-grade endpoint protection or measured threat-detection performance.

## Roadmap document

The repository's `AI_Endpoint_Threat_Detection_Platform_Roadmap.docx` is retained as an archived proposal. It may discuss ideas beyond this project's active implementation. Follow this scope document and the current source code when describing KaalDrishti.
