## 2026-12-03 — Persist and display alert explanations

- Documented the event-to-alert path and the absence of feature extraction, model score, and numeric threshold.
- Saved the exact rule ID, title, reason, severity, and technique with new alert records so later rule-table changes do not rewrite their explanations.
- Kept a compatibility fallback for older stored alerts that predate persisted rule explanations.
- Formatted analyst-console output with rule, reason, configured severity, and API receipt timestamp labeled as receipt time.
- Added tests for API and stored alert explanations, timestamp semantics, and explanation persistence.

# Changelog

## 2026-12-03 — Add held-out metrics utility

- Added a standard-library CLI that saves binary alert metrics from a supplied held-out CSV to JSON.
- Included false-positive count/rate, precision, recall, F1, accuracy as a secondary metric, confusion matrix, threshold, test/class counts, optional score-based ROC-AUC and average precision, and optional per-group breakdowns.
- Added validation for labels, finite scores and thresholds, malformed CSV rows, and score/threshold prediction consistency.
- Documented that the tool does not create splits, choose thresholds, train models, or produce current project performance results.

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
