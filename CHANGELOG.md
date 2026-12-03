# Changelog

## 2026-12-03 — Baseline and comparison limits documented

- Documented the exact-match rules as the active operational baseline, including its input and lack of a numeric threshold.
- Recorded why it cannot produce a valid dataset comparison or model-performance metrics from the simulator.
- Defined input, preprocessing, and threshold-selection requirements for future rule, numeric-threshold, frequency, or Isolation Forest comparisons.
- Clarified that retired fixed confidence values are not model probabilities or measured confidence.

## 2026-12-03 — Scope clarified as a rule-based telemetry lab

- Declared KaalDrishti's active scope as a synthetic, rule-based security telemetry lab.
- Documented the event source, rule input, alert-generation path, limitations, and claims the project does not make.
- Removed static confidence values from the active detection and API response; added migration for older local databases.
- Renamed the simulated network event to `network.unexpected` to avoid implying measured anomaly detection.
- Set localhost as the default API bind address.
- Added coverage for all configured rules and for legacy database migration.
- Marked the platform roadmap document as an archived proposal, not the active scope.

## 2026-09-30 — Defensive platform rebuild

- Rebuilt KaalDrishti around endpoint security telemetry and rule-based detection.
- Added simulated event scenarios for defensive workflow testing.
- Added rule-based detection with severity and ATT&CK technique mapping.
- Added authenticated event ingestion and recent-event API.
- Added local SQLite event storage.
- Rebuilt the analyst GUI around scenario generation and detection results.
- Expanded automated API and rule tests.
- Kept CI, environment configuration, and repository hygiene improvements.
- Removed sensor-capture and persistence-oriented runtime paths from the active architecture.
