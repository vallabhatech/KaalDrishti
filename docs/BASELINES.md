# Baseline Definition and Comparison Policy

**Status reviewed: 2026-12-03**  
**Active project:** rule-based synthetic security telemetry lab.  
**Anomaly model evaluated:** none.  
**Measured baseline results:** none.

## Baseline available today: exact-match simulator rules

The existing deterministic rule table is the only baseline implementation in the active project. It is an **operational workflow baseline**, not a measured benchmark.

| Aspect | Current rule baseline |
|---|---|
| Input | The simulator-provided categorical `event_type` only. Other accepted payload fields are provenance, authorization, identity, or display/storage data and do not affect rule selection. |
| Decision | Exact string lookup in the configured `RULES` mapping. A supported key returns its fixed rule record; an unsupported key returns no detection and the API rejects the event. |
| Threshold | None. This is a categorical exact-match rule, not a score-threshold detector. Severity is static rule metadata and does not change the decision. |
| Label source | The simulator itself assigns the scenario key. It is not independent ground truth. |
| Dataset applicability | No real dataset is currently adopted, downloaded, parsed, or evaluated. The current API schema does not represent the flow-level measurements of the reviewed CICIDS2017 candidate. |
| Current comparison result | None. No anomaly model or compatible labeled dataset exists for a fair comparison. |

Because `event_type` is already the simulator's selected scenario and the rule engine matches that same value, the synthetic tests only verify expected rule dispatch. They do not measure baseline detection performance. In a future benchmark, the rules may be compared only if their inputs can be derived consistently from dataset fields that are available before the decision and without reading the target label. Never map a dataset's attack label directly to `event_type`; that would echo the answer into the baseline.

## Why no frequency, threshold, or Isolation Forest result is reported

The current event schema has no numeric event count, time-window rate, or measured endpoint/network feature. Therefore, a frequency/threshold baseline would require inventing inputs. An Isolation Forest baseline would also be invalid because there is no selected dataset with an audited numeric feature matrix. Do not run either method on the simulator's categorical scenario key and present it as anomaly detection.

## Protocol for a future fair baseline comparison

Before comparison, select and inspect a compatible dataset, define an independent target, and create leakage-safe group/time partitions as described in [EVALUATION_SPLITS.md](EVALUATION_SPLITS.md). For every baseline, record its inputs, preprocessing, alert direction, threshold-selection method, and frozen value.

### Existing-rule baseline

- Use only raw dataset fields that exist and are available at the claimed alert time.
- Define a documented feature-to-rule mapping without looking at target labels.
- Keep alert logic and severities fixed before evaluating the test partition.
- If the current event schema cannot express the fields needed by the rules, report the rules as **not applicable** instead of translating target labels into rule inputs.

### Simple frequency or numeric threshold baseline

- Use only an actual numeric feature or aggregation supported by the dataset and available at decision time.
- Define the aggregation window, grouping key, missing-value handling, and whether high or low values trigger alerts.
- Fit any learned baseline statistics on training data only.
- Choose the threshold on validation data only using a declared operating objective (for example, the lowest threshold meeting a predeclared false-positive-rate cap, if the validation labels and sample sizes support that estimate).
- Freeze the threshold before one final evaluation on the untouched test partition. Report the chosen value and its validation selection rule.

### Isolation Forest baseline

Use only if the selected dataset contains suitable numeric features. Document the exact input columns, scaling or other transforms, training population (for example, the training benign subset if labels are suitable and that use is declared), implementation/library version, random seed, and contamination/score-threshold procedure. Fit the model and preprocessing on training data only. Select the anomaly-score threshold on validation data only under a predeclared objective; do not use test labels to tune it. Report the frozen threshold and test results with the same partitions and metrics used for other methods.

## Metrics utility

[`scripts/evaluate_metrics.py`](../scripts/evaluate_metrics.py) saves FPR and FP count, precision, recall, F1, confusion matrix, test-set size, explicit threshold, optional score-based ROC-AUC and average precision, and optional per-group results. Its usage and report definitions are in [EVALUATION_METRICS.md](EVALUATION_METRICS.md). It computes metrics only; it does not create a dataset split, fit a model, validate label quality, or select a threshold. It must be run only on independent predictions for a held-out test set. No report is currently generated because no compatible labeled test set exists.

## Scores, confidence, and reporting

The active code has no model probability, calibrated confidence, or anomaly score. Rule severity is a configured string (for example, `high` or `critical`), not a confidence value. A legacy SQLite `confidence` column is removed by schema migration and is not read or exposed. Any historical fixed confidence numbers must be treated as retired constants, not model probabilities or measured confidence.

Do not claim accuracy, false-positive rate, precision, recall, F1, ROC-AUC, or comparative improvement from the current synthetic workflow. Report “not evaluated” until a compatible dataset, independent target, leakage-safe split, and baseline evaluation are actually implemented and run. See [DATASET.md](DATASET.md), [FEATURES.md](FEATURES.md), and [EVALUATION_SPLITS.md](EVALUATION_SPLITS.md).
