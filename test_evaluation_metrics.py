"""Tests for the held-out binary alert metrics evaluator."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from scripts.evaluate_metrics import calculate_metrics, evaluate_csv


def test_binary_metrics_include_counts_denominators_and_confusion_matrix():
    report = calculate_metrics(
        actual=["0", "0", "1", "1"],
        predicted=["0", "1", "1", "0"],
    )

    assert report["test_set_size"] == 4
    assert report["alert_counts"]["false_positive"] == 1
    assert report["confusion_matrix"]["matrix"] == [[1, 1], [1, 1]]
    assert report["metrics"]["false_positive_rate"] == {
        "value": 0.5,
        "percent": 50.0,
        "numerator": 1,
        "denominator": 2,
    }
    assert report["metrics"]["precision"]["denominator"] == 2
    assert report["metrics"]["recall"]["denominator"] == 2
    assert report["metrics"]["f1"]["value"] == 0.5
    assert "ranking_metrics" not in report


def test_threshold_boundary_and_expected_alert_counts():
    report = calculate_metrics(
        actual=["0", "0", "1"],
        predicted=["0", "1", "1"],
        scores=[0.49, 0.50, 0.51],
        threshold=0.50,
    )

    assert report["threshold"]["operator"] == "score >= threshold is an alert"
    assert report["confusion_matrix"]["matrix"] == [[1, 1], [0, 1]]
    assert report["confusion_matrix"]["counts"] == {
        "true_negative": 1,
        "false_positive": 1,
        "false_negative": 0,
        "true_positive": 1,
    }
    assert report["metrics"]["false_positive_rate"]["value"] == 0.5
    assert report["metrics"]["precision"]["value"] == 0.5
    assert report["metrics"]["recall"]["value"] == 1.0
    assert report["metrics"]["f1"]["value"] == pytest.approx(2 / 3)


def test_score_threshold_and_ranking_metrics_are_computed():
    scores = [0.1, 0.7, 0.8, 0.3]
    predicted = ["0", "1", "1", "0"]
    report = calculate_metrics(
        actual=["0", "0", "1", "1"],
        predicted=predicted,
        scores=scores,
        threshold=0.5,
    )

    assert report["threshold"]["value"] == 0.5
    assert report["threshold"]["source"] == "explicit CLI value; not selected by this script"
    assert report["ranking_metrics"]["roc_auc"]["value"] == pytest.approx(0.75)
    assert report["ranking_metrics"]["pr_auc_average_precision"]["value"] == pytest.approx(
        5 / 6
    )


def test_auc_treats_tied_scores_as_ties():
    report = calculate_metrics(
        actual=["0", "1"],
        predicted=["1", "1"],
        scores=[0.5, 0.5],
        threshold=0.5,
    )

    assert report["ranking_metrics"]["roc_auc"]["value"] == pytest.approx(0.5)
    assert report["ranking_metrics"]["pr_auc_average_precision"]["value"] == pytest.approx(
        0.5
    )


def test_auc_is_unavailable_when_test_set_contains_only_one_class():
    report = calculate_metrics(
        actual=["1", "1"],
        predicted=["1", "0"],
        scores=[0.9, 0.1],
        threshold=0.5,
    )

    assert report["ranking_metrics"]["roc_auc"]["value"] is None
    assert report["ranking_metrics"]["pr_auc_average_precision"]["value"] is None
    assert report["metrics"]["false_positive_rate"]["value"] is None


def test_zero_alerts_has_undefined_precision_and_zero_recall_and_f1():
    report = calculate_metrics(
        actual=["0", "1"],
        predicted=["0", "0"],
    )

    assert report["alert_counts"]["alerts"] == 0
    assert report["metrics"]["precision"]["value"] is None
    assert report["metrics"]["recall"]["value"] == 0
    assert report["metrics"]["f1"]["value"] == 0


def test_group_breakdown_reports_per_scenario_support():
    report = calculate_metrics(
        actual=["0", "1", "0", "1"],
        predicted=["0", "0", "1", "1"],
        groups=["login", "login", "network", "network"],
    )

    assert report["by_group"]["login"]["test_set_size"] == 2
    assert report["by_group"]["login"]["confusion_matrix"]["counts"] == {
        "true_negative": 1,
        "false_positive": 0,
        "false_negative": 1,
        "true_positive": 0,
    }
    assert report["by_group"]["network"]["metrics"]["false_positive_rate"]["value"] == 1


def test_invalid_labels_and_inconsistent_threshold_predictions_are_rejected():
    with pytest.raises(ValueError, match="unexpected actual label"):
        calculate_metrics(actual=["attack"], predicted=["1"])

    with pytest.raises(ValueError, match="do not match"):
        calculate_metrics(
            actual=["0", "1"],
            predicted=["0", "0"],
            scores=[0.2, 0.8],
            threshold=0.5,
        )


@pytest.mark.parametrize(
    ("content", "message"),
    [
        ("", "header row"),
        ("truth,prediction\n1,1\n0\n", "line 3.*missing value"),
        ("truth,prediction\n,0\n", "line 2: empty actual label"),
        ("truth,prediction\n1,\n", "line 2: empty prediction"),
        ("truth,prediction\n1,1,extra\n", "line 2.*more fields"),
        ("truth,truth,prediction\n1,1,1\n", "duplicate column"),
        ("truth,prediction\nmaybe,1\n", "unexpected actual label"),
    ],
)
def test_invalid_csv_shapes_and_values_are_rejected(tmp_path, content, message):
    input_csv = tmp_path / "bad.csv"
    input_csv.write_text(content, encoding="utf-8")

    with pytest.raises(ValueError, match=message):
        evaluate_csv(
            input_path=input_csv,
            actual_column="truth",
            negative_label="0",
            positive_label="1",
            prediction_column="prediction",
        )


@pytest.mark.parametrize("raw_score", ["", "nope", "nan", "inf", "-inf"])
def test_missing_invalid_or_non_finite_score_is_rejected(tmp_path, raw_score):
    input_csv = tmp_path / "scores.csv"
    input_csv.write_text(f"truth,score\n1,{raw_score}\n", encoding="utf-8")

    expected = "score must be finite" if raw_score in {"nan", "inf", "-inf"} else "score must be a number"
    with pytest.raises(ValueError, match=expected):
        evaluate_csv(
            input_path=input_csv,
            actual_column="truth",
            negative_label="0",
            positive_label="1",
            score_column="score",
            threshold=0.5,
        )


def test_score_input_requires_an_explicit_threshold(tmp_path):
    input_csv = tmp_path / "scores.csv"
    input_csv.write_text("truth,score\n1,0.9\n", encoding="utf-8")

    with pytest.raises(ValueError, match="threshold is required"):
        evaluate_csv(
            input_path=input_csv,
            actual_column="truth",
            negative_label="0",
            positive_label="1",
            score_column="score",
        )


def test_empty_group_is_rejected(tmp_path):
    input_csv = tmp_path / "groups.csv"
    input_csv.write_text("truth,prediction,group\n1,1, \n", encoding="utf-8")

    with pytest.raises(ValueError, match="empty group"):
        evaluate_csv(
            input_path=input_csv,
            actual_column="truth",
            negative_label="0",
            positive_label="1",
            prediction_column="prediction",
            group_column="group",
        )


def test_cli_saves_report_to_json(tmp_path):
    input_csv = tmp_path / "heldout.csv"
    output_json = tmp_path / "reports" / "metrics.json"
    input_csv.write_text(
        "truth,score,scenario\n0,0.1,login\n0,0.7,login\n1,0.8,network\n1,0.3,network\n",
        encoding="utf-8",
    )

    subprocess.run(
        [
            sys.executable,
            str(Path(__file__).parent / "scripts" / "evaluate_metrics.py"),
            "--input",
            str(input_csv),
            "--actual-column",
            "truth",
            "--score-column",
            "score",
            "--threshold",
            "0.5",
            "--group-column",
            "scenario",
            "--output",
            str(output_json),
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    report = json.loads(output_json.read_text(encoding="utf-8"))
    assert report["test_set_size"] == 4
    assert report["confusion_matrix"]["counts"]["false_positive"] == 1
    assert set(report["by_group"]) == {"login", "network"}


def test_short_csv_row_fails_with_line_number(tmp_path):
    input_csv = tmp_path / "bad.csv"
    input_csv.write_text("truth,prediction\n1,1\n0\n", encoding="utf-8")

    with pytest.raises(ValueError, match="line 3.*missing value"):
        evaluate_csv(
            input_path=input_csv,
            actual_column="truth",
            negative_label="0",
            positive_label="1",
            prediction_column="prediction",
        )
