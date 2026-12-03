"""Calculate binary security-alert metrics from a held-out CSV file."""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
from collections.abc import Sequence


def _ratio(numerator: int, denominator: int) -> dict:
    value = numerator / denominator if denominator else None
    return {
        "value": value,
        "percent": value * 100 if value is not None else None,
        "numerator": numerator,
        "denominator": denominator,
    }


def _confusion_metrics(
    actual: Sequence[str],
    predicted: Sequence[str],
    negative_label: str,
    positive_label: str,
) -> dict:
    true_negative = sum(
        truth == negative_label and guess == negative_label
        for truth, guess in zip(actual, predicted, strict=True)
    )
    false_positive = sum(
        truth == negative_label and guess == positive_label
        for truth, guess in zip(actual, predicted, strict=True)
    )
    false_negative = sum(
        truth == positive_label and guess == negative_label
        for truth, guess in zip(actual, predicted, strict=True)
    )
    true_positive = sum(
        truth == positive_label and guess == positive_label
        for truth, guess in zip(actual, predicted, strict=True)
    )
    total = len(actual)
    f1_denominator = 2 * true_positive + false_positive + false_negative

    return {
        "test_set_size": total,
        "actual_class_counts": {
            negative_label: true_negative + false_positive,
            positive_label: true_positive + false_negative,
        },
        "alert_counts": {
            "alerts": true_positive + false_positive,
            "true_positive": true_positive,
            "false_positive": false_positive,
        },
        "confusion_matrix": {
            "labels": [negative_label, positive_label],
            "matrix": [
                [true_negative, false_positive],
                [false_negative, true_positive],
            ],
            "counts": {
                "true_negative": true_negative,
                "false_positive": false_positive,
                "false_negative": false_negative,
                "true_positive": true_positive,
            },
        },
        "metrics": {
            "false_positive_rate": _ratio(
                false_positive, false_positive + true_negative
            ),
            "precision": _ratio(
                true_positive, true_positive + false_positive
            ),
            "recall": _ratio(
                true_positive, true_positive + false_negative
            ),
            "f1": _ratio(2 * true_positive, f1_denominator),
            "accuracy": _ratio(true_positive + true_negative, total),
        },
    }


def _roc_auc(actual: Sequence[str], scores: Sequence[float], positive_label: str) -> dict:
    positives = sum(label == positive_label for label in actual)
    negatives = len(actual) - positives
    if positives == 0 or negatives == 0:
        return {
            "value": None,
            "method": "Mann–Whitney U rank statistic; ties receive average ranks",
            "positive_count": positives,
            "negative_count": negatives,
            "reason": "ROC-AUC requires both positive and negative examples.",
        }

    ordered = sorted(zip(scores, actual, strict=True), key=lambda item: item[0])
    positive_rank_sum = 0.0
    index = 0
    while index < len(ordered):
        end = index + 1
        while end < len(ordered) and ordered[end][0] == ordered[index][0]:
            end += 1
        average_rank = ((index + 1) + end) / 2
        positive_rank_sum += average_rank * sum(
            label == positive_label for _, label in ordered[index:end]
        )
        index = end

    u_statistic = positive_rank_sum - positives * (positives + 1) / 2
    return {
        "value": u_statistic / (positives * negatives),
        "method": "Mann–Whitney U rank statistic; ties receive average ranks",
        "positive_count": positives,
        "negative_count": negatives,
    }


def _average_precision(
    actual: Sequence[str], scores: Sequence[float], positive_label: str
) -> dict:
    positives = sum(label == positive_label for label in actual)
    negatives = len(actual) - positives
    if positives == 0 or negatives == 0:
        return {
            "value": None,
            "method": "step-wise average precision over descending score thresholds",
            "positive_count": positives,
            "negative_count": negatives,
            "reason": "PR-AUC is reported only when both classes are present.",
        }

    ordered = sorted(
        zip(scores, actual, strict=True), key=lambda item: item[0], reverse=True
    )
    cumulative_true_positives = 0
    cumulative_rows = 0
    average_precision = 0.0
    index = 0

    while index < len(ordered):
        end = index + 1
        while end < len(ordered) and ordered[end][0] == ordered[index][0]:
            end += 1
        group = ordered[index:end]
        group_positives = sum(label == positive_label for _, label in group)
        cumulative_true_positives += group_positives
        cumulative_rows += len(group)
        if group_positives:
            precision_at_threshold = cumulative_true_positives / cumulative_rows
            average_precision += (group_positives / positives) * precision_at_threshold
        index = end

    return {
        "value": average_precision,
        "method": "step-wise average precision over descending score thresholds",
        "positive_count": positives,
        "negative_count": negatives,
    }


def calculate_metrics(
    actual: Sequence[str],
    predicted: Sequence[str],
    negative_label: str = "0",
    positive_label: str = "1",
    scores: Sequence[float] | None = None,
    threshold: float | None = None,
    groups: Sequence[str] | None = None,
) -> dict:
    """Build a binary-classification report from held-out observations."""
    if not actual:
        raise ValueError("the input contains no evaluation rows")
    if len(actual) != len(predicted):
        raise ValueError("actual and predicted arrays must have the same length")
    if negative_label == positive_label:
        raise ValueError("positive and negative labels must differ")
    if groups is not None and len(groups) != len(actual):
        raise ValueError("group values must have the same length as labels")

    allowed = {negative_label, positive_label}
    unknown_actual = sorted(set(actual) - allowed)
    unknown_predicted = sorted(set(predicted) - allowed)
    if unknown_actual:
        raise ValueError(f"unexpected actual label(s): {unknown_actual}")
    if unknown_predicted:
        raise ValueError(f"unexpected predicted label(s): {unknown_predicted}")

    report = _confusion_metrics(actual, predicted, negative_label, positive_label)
    report["threshold"] = (
        {"operator": "score >= threshold is an alert", "value": threshold}
        if threshold is not None
        else {"value": None, "reason": "predicted labels supplied; no score threshold"}
    )

    if scores is not None:
        if len(scores) != len(actual):
            raise ValueError("scores and labels must have the same length")
        if threshold is None or not math.isfinite(threshold):
            raise ValueError("a finite threshold is required when scores are supplied")
        if any(not math.isfinite(score) for score in scores):
            raise ValueError("all scores must be finite numbers")
        threshold_predictions = [
            positive_label if score >= threshold else negative_label for score in scores
        ]
        if list(predicted) != threshold_predictions:
            raise ValueError("predictions do not match the supplied scores and threshold")
        report["ranking_metrics"] = {
            "roc_auc": _roc_auc(actual, scores, positive_label),
            "pr_auc_average_precision": _average_precision(
                actual, scores, positive_label
            ),
        }
        report["threshold"]["source"] = "explicit CLI value; not selected by this script"
    elif threshold is not None:
        raise ValueError("threshold is only valid when scores are supplied")

    if groups is not None:
        grouped: dict[str, list[int]] = {}
        for index, group in enumerate(groups):
            if not group:
                raise ValueError("group values must be non-empty")
            grouped.setdefault(group, []).append(index)
        report["by_group"] = {
            group: _confusion_metrics(
                [actual[index] for index in indexes],
                [predicted[index] for index in indexes],
                negative_label,
                positive_label,
            )
            for group, indexes in sorted(grouped.items())
        }

    return report


def evaluate_csv(
    input_path: Path,
    actual_column: str,
    negative_label: str,
    positive_label: str,
    prediction_column: str | None = None,
    score_column: str | None = None,
    threshold: float | None = None,
    group_column: str | None = None,
) -> dict:
    if (prediction_column is None) == (score_column is None):
        raise ValueError("provide exactly one of prediction_column or score_column")
    if score_column is not None and threshold is None:
        raise ValueError("a threshold is required with score_column")
    if prediction_column is not None and threshold is not None:
        raise ValueError("threshold cannot be used with prediction_column")

    actual: list[str] = []
    predicted: list[str] = []
    scores: list[float] | None = [] if score_column is not None else None
    groups: list[str] | None = [] if group_column is not None else None

    with input_path.open(newline="", encoding="utf-8-sig") as input_file:
        reader = csv.DictReader(input_file)
        if reader.fieldnames is None:
            raise ValueError("input CSV must have a header row")
        if len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise ValueError("input CSV contains duplicate column names")
        required_columns = {actual_column}
        if prediction_column:
            required_columns.add(prediction_column)
        if score_column:
            required_columns.add(score_column)
        if group_column:
            required_columns.add(group_column)
        missing_columns = sorted(required_columns - set(reader.fieldnames))
        if missing_columns:
            raise ValueError(f"missing CSV column(s): {missing_columns}")

        for line_number, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(
                    f"line {line_number}: row has more fields than the header"
                )
            missing_values = [
                column for column, value in row.items() if column is not None and value is None
            ]
            if missing_values:
                raise ValueError(
                    f"line {line_number}: missing value(s) for {missing_values}"
                )

            truth = row.get(actual_column, "").strip()
            if not truth:
                raise ValueError(f"line {line_number}: empty actual label")
            actual.append(truth)

            if prediction_column:
                prediction = row.get(prediction_column, "").strip()
                if not prediction:
                    raise ValueError(f"line {line_number}: empty prediction")
                predicted.append(prediction)
            else:
                raw_score = row.get(score_column or "", "").strip()
                try:
                    score = float(raw_score)
                except ValueError as error:
                    raise ValueError(
                        f"line {line_number}: score must be a number"
                    ) from error
                if not math.isfinite(score):
                    raise ValueError(f"line {line_number}: score must be finite")
                assert scores is not None
                scores.append(score)
                assert threshold is not None
                predicted.append(
                    positive_label if score >= threshold else negative_label
                )

            if group_column:
                group = row.get(group_column, "").strip()
                if not group:
                    raise ValueError(f"line {line_number}: empty group value")
                assert groups is not None
                groups.append(group)

    report = calculate_metrics(
        actual,
        predicted,
        negative_label=negative_label,
        positive_label=positive_label,
        scores=scores,
        threshold=threshold,
        groups=groups,
    )
    report["input_file"] = str(input_path)
    report["input_columns"] = {
        "actual": actual_column,
        "prediction": prediction_column,
        "score": score_column,
        "group": group_column,
    }
    return report


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Calculate binary alert metrics from a held-out CSV file."
    )
    parser.add_argument("--input", required=True, type=Path, help="held-out test CSV")
    parser.add_argument("--actual-column", required=True, help="column with true labels")
    predictions = parser.add_mutually_exclusive_group(required=True)
    predictions.add_argument(
        "--prediction-column", help="column with binary predicted labels"
    )
    predictions.add_argument(
        "--score-column",
        help="numeric anomaly score column; higher means more anomalous",
    )
    parser.add_argument(
        "--negative-label", default="0", help="negative/benign label (default: 0)"
    )
    parser.add_argument(
        "--positive-label", default="1", help="positive/attack label (default: 1)"
    )
    parser.add_argument(
        "--threshold",
        type=float,
        help="required with --score-column; alert when score >= threshold",
    )
    parser.add_argument(
        "--group-column",
        help="optional scenario or group column for separate per-group metrics",
    )
    parser.add_argument(
        "--output", required=True, type=Path, help="path to save the JSON metrics report"
    )
    return parser


def main() -> int:
    parser = _build_parser()
    args = parser.parse_args()
    try:
        input_path = args.input.resolve()
        output_path = args.output.resolve()
        if input_path == output_path:
            raise ValueError("output path must differ from input CSV path")
        report = evaluate_csv(
            input_path=input_path,
            actual_column=args.actual_column,
            negative_label=args.negative_label,
            positive_label=args.positive_label,
            prediction_column=args.prediction_column,
            score_column=args.score_column,
            threshold=args.threshold,
            group_column=args.group_column,
        )
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(report, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
    except (OSError, ValueError) as error:
        parser.error(str(error))

    print(f"Metrics report saved to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
