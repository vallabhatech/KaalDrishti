# Evaluation Metrics Utility

**Status reviewed: 2026-12-03**  
**Current data status:** no real labeled test dataset is adopted; no project performance results are available.

The script [`scripts/evaluate_metrics.py`](../scripts/evaluate_metrics.py) calculates binary alert metrics from a CSV that the user has already prepared as a held-out test set. It does not train a model, split data, select a threshold, or claim that the rows are truly independent. Follow [EVALUATION_SPLITS.md](EVALUATION_SPLITS.md) and [BASELINES.md](BASELINES.md) before using it for a study.

The utility uses Python's standard library only; no machine-learning dependency is needed.

## Input contract

Each CSV row must represent one held-out evaluation example. Required columns:

- A ground-truth column with exactly two label values (default negative `0`, positive `1`; both are configurable).
- Either a prediction column containing those same two labels, **or** a numeric score column where higher means more anomalous.
- A finite threshold when a score column is used. An alert is produced when `score >= threshold`.
- Optionally, a scenario/group column for separate per-group counts and metrics.

Do not use the synthetic simulator's `event_type` as independent ground truth or prediction: the rule already matches that scenario key. Do not pass training or validation rows as test input. Labels must be independently assigned for the intended task.

## Examples

For model scores, set the threshold in advance from validation data. The script applies it to the supplied test rows; it never tunes the threshold:

```bash
python scripts/evaluate_metrics.py \
  --input data/heldout_test.csv \
  --actual-column label \
  --score-column anomaly_score \
  --positive-label attack \
  --negative-label benign \
  --threshold 0.65 \
  --group-column scenario \
  --output reports/test_metrics.json
```

For predictions from an existing rule baseline, write predictions as the same two labels and omit the threshold. The rule mapping must be defined without consulting ground-truth labels:

```bash
python scripts/evaluate_metrics.py \
  --input data/heldout_rule_predictions.csv \
  --actual-column label \
  --prediction-column rule_prediction \
  --positive-label attack \
  --negative-label benign \
  --group-column scenario \
  --output reports/rule_baseline_metrics.json
```

The files and results above are examples of the input/output format only; no such dataset or report is included in this repository.

## Report contents

The JSON report records the input columns, test-set size, actual class counts, alert counts, confusion matrix, threshold (or an explicit no-threshold explanation), and metrics.

- **False-positive rate:** `FP / (FP + TN)`, with numerator, denominator, and percentage. The report separately records false-positive count.
- **Precision:** `TP / (TP + FP)`.
- **Recall:** `TP / (TP + FN)`.
- **F1:** `2TP / (2TP + FP + FN)`.
- **Accuracy:** included only as a secondary metric, never as the sole result.
- **ROC-AUC:** included only in score mode with both classes present; computed from score ranks with average ranks for ties.
- **PR-AUC:** the report key is explicitly named `pr_auc_average_precision`; it uses step-wise average precision over descending distinct score thresholds. This avoids ambiguity with trapezoidal PR-AUC.
- **Per-scenario breakdown:** included when `--group-column` is supplied; each group reports its own test size, class counts, confusion matrix, and precision/recall/F1/FPR.

Every ratio metric includes its numerator and denominator. Undefined rates are emitted as JSON `null` with a zero denominator (for example, FPR when there are no benign examples). ROC-AUC and average precision are `null` with a reason if either class is absent. Prediction-only mode omits ranking metrics because class predictions alone do not provide ranking scores.

## Limitations and interpretation

This is a metrics calculator, not a dataset auditor or model validator. It cannot know whether the supplied rows are a genuine test partition, whether labels are trustworthy, whether groups leak across partitions, or whether a threshold was selected without test data. Record the dataset version/checksum, split manifest, preprocessing, threshold selection process, and exact command alongside results.

A valid report requires independent ground truth and a compatible prediction source. The active KaalDrishti simulator provides neither: its scenario key chooses the rule, and it has no benign/attack observation stream. Therefore, **do not run the evaluator on generated simulator events to create a threat-detection claim**. Current results remain “not evaluated.”
