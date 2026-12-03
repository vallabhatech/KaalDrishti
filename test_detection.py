"""Tests for the synthetic scenario selector and rule output contract."""

from detection import RULES, detect, detection_record
from main import SCENARIOS, build_event


def test_simulator_event_contains_only_documented_schema_fields():
    event = build_event("auth.bruteforce", "synthetic")

    assert set(event) == {
        "event_id",
        "client",
        "event_type",
        "message",
        "source",
        "metadata",
    }
    assert event["event_type"] == "auth.bruteforce"
    assert event["source"] == "simulator"
    assert event["metadata"] == {"lab": True, "authorized": True}
    assert set(event["metadata"]) == {"lab", "authorized"}


def test_supported_scenarios_are_exactly_the_configured_rule_selectors():
    scenario_types = {event_type for event_type, _ in SCENARIOS}

    assert scenario_types == set(RULES)


def test_rule_output_has_explanation_and_severity_but_no_model_score():
    detection = detect({"event_type": "auth.bruteforce", "message": "ignored"})
    assert detection == RULES["auth.bruteforce"]

    record = detection_record(detection)
    assert record == {
        "rule_id": "KD-AUTH-001",
        "title": "Authentication brute-force scenario",
        "severity": "high",
        "technique": "T1110",
        "reason": "Synthetic authentication-failure scenario matched its configured rule.",
    }
    assert "score" not in record
    assert "confidence" not in record
    assert "probability" not in record


def test_unknown_or_missing_scenario_has_no_rule_output():
    assert detect({"event_type": "not-a-scenario"}) is None
    assert detect({}) is None


def test_rule_selection_uses_exact_event_type_without_message_inference():
    assert detect(
        {
            "event_type": "ordinary.event",
            "message": "Synthetic repeated authentication-failure scenario.",
        }
    ) is None
