"""API and deterministic rule tests using isolated temporary databases."""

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
    response = client.post(
        "/api/events",
        headers={"X-API-Key": "test-token"},
        json=make_event(event_type),
    )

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
    ],
)
def test_missing_required_field_is_rejected(client, field, value):
    payload = make_event()
    payload[field] = value
    response = client.post(
        "/api/events",
        headers={"X-API-Key": "test-token"},
        json=payload,
    )
    assert response.status_code == 400
    assert field in response.json["fields"]


@pytest.mark.parametrize("metadata", [None, [], "invalid"])
def test_malformed_metadata_is_rejected(client, metadata):
    payload = make_event()
    payload["metadata"] = metadata
    response = client.post(
        "/api/events",
        headers={"X-API-Key": "test-token"},
        json=payload,
    )
    assert response.status_code == 400


def test_non_simulator_source_is_rejected(client):
    payload = make_event()
    payload["source"] = "device"
    response = client.post(
        "/api/events",
        headers={"X-API-Key": "test-token"},
        json=payload,
    )
    assert response.status_code == 400


def test_unauthorized_simulation_is_rejected(client):
    payload = make_event()
    payload["metadata"]["authorized"] = False
    response = client.post(
        "/api/events",
        headers={"X-API-Key": "test-token"},
        json=payload,
    )
    assert response.status_code == 400


def test_legacy_anomaly_event_name_is_not_supported(client):
    response = client.post(
        "/api/events",
        headers={"X-API-Key": "test-token"},
        json=make_event("network.anomaly"),
    )
    assert response.status_code == 422


def test_unknown_event_is_rejected(client):
    response = client.post(
        "/api/events",
        headers={"X-API-Key": "test-token"},
        json=make_event("unknown"),
    )
    assert response.status_code == 422


def test_accepted_event_is_saved_and_listed(client):
    response = client.post(
        "/api/events",
        headers={"X-API-Key": "test-token"},
        json=make_event(),
    )
    assert response.status_code == 202
    assert response.json["detection"]["technique"] == "T1110"

    listed = client.get("/api/events", headers={"X-API-Key": "test-token"})
    assert listed.status_code == 200
    assert listed.json["events"][0]["event_id"] == "test-1"
    assert listed.json["events"][0]["rule_id"] == "KD-AUTH-001"


def test_non_json_request_is_rejected(client):
    response = client.post(
        "/api/events",
        headers={"X-API-Key": "test-token"},
        data="not-json",
        content_type="text/plain",
    )
    assert response.status_code == 400
