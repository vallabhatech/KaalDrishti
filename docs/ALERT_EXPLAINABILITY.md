# Alert Explainability

**Status reviewed: 2026-12-03**  
**Active scope:** deterministic rules over authorized synthetic events.  
**Machine-learning model / score:** none.

This document describes the explanation attached to each accepted alert. KaalDrishti currently has no feature extraction, model inference, numeric score, or numeric threshold. It uses the simulator-provided event_type key as a categorical rule selector.

## Event-to-alert path

| Stage | Current behavior | Explanation exposed |
|---|---|---|
| 1. Event submitted | Simulator sends a JSON object to POST /api/events with X-API-Key. | event_id, event_type, message, client, source, and lab metadata are part of the event payload. |
| 2. Schema validation | API requires documented fields and types, rejects unknown fields, requires source=simulator, and requires both lab authorization markers to be true. Unsupported event types are rejected. | Invalid events return an error and are not stored as alerts. |
| 3. Feature extraction | Not performed. The simulator has already supplied a scenario key. | No measured features contribute. The only decision input is the exact event_type string. |
| 4. Rule/model score | Exact lookup in detection.RULES maps the scenario key to a configured Detection record. No model or score is calculated. | The alert includes rule_id, title, reason, technique, and configured severity. |
| 5. Threshold | None. A supported event type matches exactly; an unknown type is rejected. | No score threshold is used or reported. |
| 6. Severity | Static rule metadata: high, medium, or critical. | Severity is a configured impact category for the simulated rule, not a score, probability, or observed impact measurement. |
| 7. Timestamp | Server creates received_at in UTC after the rule matches. The event schema has no source occurrence timestamp. | Display it as “API receipt time (UTC),” not as the time the simulated activity occurred on a host. |
| 8. Storage and review | SQLite saves the accepted event plus the exact alert explanation captured at ingestion. GET /api/events returns recent alert records. | Stored record includes receipt timestamp, event type, rule ID, title, reason, severity, technique, client, and event ID. |

The event message is synthetic context and is not parsed to select a rule. The ATT&CK technique is a configured reference associated with the simulated rule, not proof that a real technique occurred.

## What an alert contains

The accepted POST /api/events response and GET /api/events records expose:

- **Event identity:** event_id and event_type.
- **Timestamp:** received_at, the UTC time the API received and processed the accepted event; no source event time is available.
- **Rule explanation:** rule_id, title, and reason naming the exact configured mapping that fired.
- **Configured severity:** static category from the rule table.
- **Technique reference:** rule-associated ATT&CK identifier.
- **Model score:** absent; the current system does not compute one.
- **Contributing measured features:** none; only the categorical event_type selects a rule.

The analyst console formats these fields for each accepted alert and labels the timestamp as API receipt time. Error responses for rejected events remain errors and do not produce an alert record.

## Severity versus model score

| Term | Meaning here |
|---|---|
| Severity | Static impact category configured on a rule. It is not calculated from telemetry. |
| Model score | A numeric measure from a model. KaalDrishti has no model score. |
| Confidence or probability | Not produced. Historical fixed confidence constants were retired and are not measurements. |

Do not describe high severity as high confidence, a probability, or a measured level of unusualness.

## Limits and historical records

Older SQLite rows predate persisted rule explanations. During migration, their rule ID, title, and reason are reconstructed from the current rule table when listed; this is a compatibility fallback, not a guarantee that those details were captured historically. New alerts persist their explanation at ingestion so later rule-table edits do not rewrite the displayed explanation.

No alert is evidence of a real security incident: all accepted inputs are simulator events. See FEATURES.md for the payload schema and DETECTION_RULES.md for the rule mappings.
