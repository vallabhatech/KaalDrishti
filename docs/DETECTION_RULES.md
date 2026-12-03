# Detection Rules

The rules below are deterministic mappings for predefined synthetic test events. The API matches the exact `event_type`; it does not analyze raw activity to infer a threat.

| Rule ID | Event type | Alert title | Severity | ATT&CK reference |
|---|---|---|---|---|
| KD-AUTH-001 | `auth.bruteforce` | Authentication brute-force scenario | high | T1110 |
| KD-EXEC-001 | `process.suspicious` | Suspicious process execution scenario | high | T1059 |
| KD-PER-001 | `persistence.attempt` | Persistence modification scenario | critical | T1547 |
| KD-NET-001 | `network.unexpected` | Unexpected outbound network scenario | medium | T1071 |
| KD-FILE-001 | `file.integrity` | Protected-file integrity-change scenario | high | T1565 |

## Alert fields

- **Rule ID and title** identify the configured rule that matched.
- **Severity** is a static label assigned in the rule table; it is not calculated from event evidence.
- **Reason** explains that the synthetic event type matched the rule.
- **ATT&CK reference** provides a training-oriented technique identifier. It does not verify a real technique or compromise.

There is no confidence/probability score. Earlier versions of the local SQLite schema may contain a legacy `confidence` column; the application migrates that column out and does not use or expose it. Any historical fixed numeric confidence values are retired constants, not model probabilities or measured confidence.

## Interpretation

A test event with `event_type = "auth.bruteforce"` receives KD-AUTH-001 because the simulator labels it with that scenario. The project does not examine authentication logs, count failures, calculate a false-positive rate, or establish threat-detection accuracy.

The existing rules are an operational baseline only. They receive the simulator's `event_type`, use exact-match lookup, and have no score threshold. No dataset comparison has been run. See [BASELINES.md](BASELINES.md) for the baseline input, applicability limits, and future comparison protocol.


## Explainability and score distinction

Each accepted API response and stored recent-alert record includes the matched rule ID, rule title, reason, configured severity, ATT&CK reference, and received_at timestamp. The analyst console displays these fields. received_at is when the API accepted the event in UTC; the current event schema does not contain a source occurrence timestamp.

No measured feature is extracted: the sole selector is the exact simulator-provided event_type. There is no model score or numeric threshold. Severity is a static configured impact category and must not be described as model confidence or unusualness. See [ALERT_EXPLAINABILITY.md](ALERT_EXPLAINABILITY.md) for the complete event-to-alert path.
