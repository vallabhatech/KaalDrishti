"""API and deterministic rule tests using isolated temporary databases."""

from datetime import datetime

import pytest

import server
from detection import RULES
from storage import EventStore


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setattr(server, "API_TOKEN", "test-token")
    monkeypatch.setattr(server, "store", EventStore(str(tmp_path / "events.db")))
    return server.app.test_client()


def make_event(event_type="auth.bruteforce"):
    return {
        "event_id": "test-1",
        "client": "pytest",
        "event_type": event_type,
        "message": "synthetic test event",
        "source": "simulator",
        "metadata": {"lab": True, "authorized": True},
    }


def post_event(client, payload):
    return client.post(
        "/api/events",
        headers={"X-API-Key": "test-token"},
        json=payload,
    )


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "ok"


def test_api_requires_authentication(client):
    response = client.post("/api/events", json=make_event())
    assert response.status_code == 401


def test_event_list_requires_authentication(client):
    response = client.get("/api/events")
    assert response.status_code == 401


@pytest.mark.parametrize("event_type", sorted(RULES))
def test_each_synthetic_scenario_matches_its_configured_rule(client, event_type):
    response = post_event(client, make_event(event_type))

    assert response.status_code == 202
    assert response.json["detection"]["rule_id"] == RULES[event_type].rule_id
    assert response.json["detection"]["severity"] == RULES[event_type].severity
    assert response.json["detection"]["reason"] == RULES[event_type].reason
    assert "confidence" not in response.json["detection"]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("event_id", ""),
        ("client", ""),
        ("event_type", ""),
        ("message", ""),
        ("source", ""),
        ("event_id", 7),
        ("client", []),
        ("event_type", None),
        ("message", {"text": "not a string"}),
        ("source", True),
    ],
)
def test_required_fields_must_be_non_empty_strings(client, field, value):
    payload = make_event()
    payload[field] = value
    response = post_event(client, payload)
    assert response.status_code == 400
    assert field in response.json["fields"]


@pytest.mark.parametrize("metadata", [None, [], "invalid", {}])
def test_malformed_or_incomplete_metadata_is_rejected(client, metadata):
    payload = make_event()
    payload["metadata"] = metadata
    response = post_event(client, payload)
    assert response.status_code == 400


def test_non_simulator_source_is_rejected(client):
    payload = make_event()
    payload["source"] = "device"
    response = post_event(client, payload)
    assert response.status_code == 400


@pytest.mark.parametrize("field", ["lab", "authorized"])
@pytest.mark.parametrize("value", [False, "true", 1, None])
def test_metadata_markers_must_be_true_booleans(client, field, value):
    payload = make_event()
    payload["metadata"][field] = value
    response = post_event(client, payload)
    assert response.status_code == 400


def test_unauthorized_simulation_is_rejected(client):
    payload = make_event()
    payload["metadata"]["authorized"] = False
    response = post_event(client, payload)
    assert response.status_code == 400


@pytest.mark.parametrize(
    ("payload_field", "value"),
    [
        ("host", "endpoint-01"),
        ("destination_category", "external"),
        ("event_rate", 10),
    ],
)
def test_undocumented_top_level_fields_are_rejected(client, payload_field, value):
    payload = make_event()
    payload[payload_field] = value
    response = post_event(client, payload)
    assert response.status_code == 400
    assert response.json["fields"] == [payload_field]


def test_undocumented_metadata_fields_are_rejected(client):
    payload = make_event()
    payload["metadata"]["process_category"] = "shell"
    response = post_event(client, payload)
    assert response.status_code == 400
    assert response.json["fields"] == ["process_category"]


def test_legacy_anomaly_event_name_is_not_supported(client):
    response = post_event(client, make_event("network.anomaly"))
    assert response.status_code == 422


def test_unknown_event_is_rejected(client):
    response = post_event(client, make_event("unknown"))
    assert response.status_code == 422


def test_accepted_event_is_saved_and_listed(client):
    response = post_event(client, make_event())
    assert response.status_code == 202
    assert response.json["detection"]["technique"] == "T1110"
    assert response.json["event_type"] == "auth.bruteforce"
    assert response.json["detection"]["rule_id"] == "KD-AUTH-001"
    assert response.json["detection"]["reason"] == RULES["auth.bruteforce"].reason
    received_at = datetime.fromisoformat(response.json["received_at"])
    assert received_at.tzinfo is not None

    listed = client.get("/api/events", headers={"X-API-Key": "test-token"})
    assert listed.status_code == 200
    alert = listed.json["events"][0]
    assert alert["event_id"] == "test-1"
    assert alert["rule_id"] == "KD-AUTH-001"
    assert alert["reason"] == RULES["auth.bruteforce"].reason
    assert alert["received_at"] == response.json["received_at"]


def test_non_json_request_is_rejected(client):
    response = client.post(
        "/api/events",
        headers={"X-API-Key": "test-token"},
        data="not-json",
        content_type="text/plain",
    )
    assert response.status_code == 400
