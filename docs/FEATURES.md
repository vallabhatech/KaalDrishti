# Event Schema and Feature Definition

**Status reviewed: 2026-12-03**  
**Scope:** rule-based security telemetry lab with simulator-generated events.  
**Dataset:** synthetic scenarios only; see [DATASET.md](DATASET.md).

## What the system currently does

KaalDrishti accepts a closed JSON payload for simulated lab events. The API authenticates the caller with an `X-API-Key` HTTP header, validates the payload, and passes the accepted event to a deterministic rule lookup. The lookup uses only an exact `event_type` string.

There is **no machine-learning model and no model prediction stage**. Thus, “available at prediction time” is not applicable; the table instead states whether each value is available when the rule lookup runs and whether it is used to select the rule. Scenario keys are assigned by the simulator. They do not come from an endpoint sensor or an independently established label source, so a match demonstrates the alert workflow, not threat discovery from raw telemetry.

## Accepted event payload

The API accepts only these top-level fields. Unknown fields are rejected with HTTP 400.

| Field | Meaning | JSON type | Source | Preprocessing / validation | Available at rule decision? | Used to select a rule? |
|---|---|---|---|---|---|---|
| `event_id` | Identifier for this generated event | string | Simulator UUID | Must be a non-empty string; otherwise preserved as supplied | Yes | No; identity only |
| `client` | Configured simulator/client name | string | Simulator configuration | Must be a non-empty string; otherwise preserved | Yes | No; provenance/display only |
| `event_type` | Scenario key, one of the five supported values below | string | Simulator scenario list | Must be a non-empty string; exact string lookup; no normalization or inference | Yes | **Yes; sole rule selector** |
| `message` | Human-readable synthetic scenario description | string | Simulator scenario template | Must be a non-empty string; stored/displayed as supplied; not parsed | Yes | No |
| `source` | Declares event provenance | string | Simulator constant `simulator` | Must be a non-empty string and exactly `simulator` | Yes | No; API admission gate |
| `metadata` | Lab authorization markers | object | Simulator constant | Must be an object containing only the two documented boolean markers; both must be exactly `true` | Yes | No; API admission gate |

### Metadata object

| Field | Meaning | JSON type | Source | Preprocessing / validation | Available at rule decision? | Used to select a rule? |
|---|---|---|---|---|---|---|
| `metadata.lab` | Marks an event as generated for this lab | boolean | Simulator constant `true` | Must be the JSON boolean `true`; numeric `1` and string `"true"` are rejected | Yes | No |
| `metadata.authorized` | Marks the simulation as explicitly authorized | boolean | Simulator constant `true` | Must be the JSON boolean `true`; numeric `1` and string `"true"` are rejected | Yes | No |

The server checks that required string fields are strings with at least one non-whitespace character. It does not trim or rewrite accepted string values. `event_type` is compared exactly. Payload size is bounded by the API configuration. Authentication is carried in the HTTP header, not in the event object.

Example (UUID shortened for readability; send a real UUID from the simulator):

```json
{
  "event_id": "8d539b46-...-c918",
  "client": "kaaldrishti-simulator",
  "event_type": "auth.bruteforce",
  "message": "Synthetic repeated authentication-failure scenario.",
  "source": "simulator",
  "metadata": {
    "lab": true,
    "authorized": true
  }
}
```

## Supported scenario keys

These values are the only current rule selectors. Their names/messages describe simulated scenarios; they do not imply that the underlying process, authentication, network, or file measurements are collected.

| `event_type` | Simulator description | Rule outcome |
|---|---|---|
| `auth.bruteforce` | Synthetic repeated authentication-failure scenario | `KD-AUTH-001` |
| `process.suspicious` | Synthetic suspicious process-execution scenario | `KD-EXEC-001` |
| `persistence.attempt` | Synthetic persistence-modification scenario | `KD-PER-001` |
| `network.unexpected` | Synthetic unexpected outbound network scenario | `KD-NET-001` |
| `file.integrity` | Synthetic protected-file integrity-change scenario | `KD-FILE-001` |

## Rule output and stored fields

The server creates `received_at` in UTC after the rule match; it is the API receipt/processing time, not a source event-occurrence timestamp. The rule table supplies `rule_id`, `title`, `severity`, `technique`, and `reason`. These are alert/result fields, not event inputs and not features. New SQLite rows persist the exact rule explanation used at ingestion; legacy rows can fall back to the current rule table for display. The API response and recent-alert records include the explanation and timestamp. The analyst console displays them in a readable form. See [ALERT_EXPLAINABILITY.md](ALERT_EXPLAINABILITY.md).

There is no confidence, probability, model score, feature vector, or learned threshold. Rule severity is configured metadata and must not be presented as a measured risk probability.

## Fields not present in the current schema

The following are not collected and must not be claimed as available features:

- process name, process category, command line, parent process, or executable hash
- authentication outcome, account identity, or count of failed logins
- event rate, time-window count, sequence, or host baseline
- destination IP, domain, port, protocol, or destination category
- file path, expected hash, observed hash, or integrity-change measurement
- raw endpoint logs, packet data, or network-flow measurements

The words “authentication failure,” “suspicious process,” “unexpected network,” and “file integrity change” occur only in synthetic scenario names/descriptions. They are not observations computed from these absent fields. Adding any such feature requires a source that actually supplies it, schema/parser changes, documented preprocessing, and tests.

## Prediction-time and leakage policy

There is no model prediction stage. For the present rule workflow, the event is validated before the rule lookup, and only the simulator-provided `event_type` selects a rule. The rule output and server-generated `received_at` are produced after that decision and cannot be inputs. The scenario key is effectively the simulator's chosen scenario label, so this design cannot establish generalization or a false-positive rate.

There is no current train/validation/test split. A random split of the repeated simulator templates would leak related scenarios and would test the rule using the simulator's own scenario key. No split seed or command is defined. Before a future dataset/model evaluation, follow the group/time-aware split and train-only preprocessing policy in [EVALUATION_SPLITS.md](EVALUATION_SPLITS.md). Labels, rule outcomes, post-event fields, and any feature unavailable at the claimed decision time must never enter the model inputs.
