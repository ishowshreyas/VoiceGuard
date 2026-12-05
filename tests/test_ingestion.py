
from fastapi.testclient import TestClient

from src.main import create_app


def test_call_ingestion_and_duplicate_detection(tmp_path):

    database_url = f"sqlite:///{tmp_path / 'test.db'}"

    app = create_app(database_url)
    client = TestClient(app)

    payload = {
        "call_id": "33333333-3333-4333-8333-333333333333",
        "agent_id": "agent_001",
        "session_id": "session_001",
        "started_at": "2026-12-05T10:00:00Z",
        "ended_at": "2026-12-05T10:01:00Z",
        "transcript": [
            {
                "role": "agent",
                "text": "I guarantee you a 20% return.",
                "timestamp": "2026-12-05T10:00:30Z"
            }
        ]
    }

    # First submission
    first_response = client.post("/v1/calls", json=payload)

    assert first_response.status_code == 201
    assert first_response.json()["status"] == "accepted"

    # Submit the exact same call again
    second_response = client.post("/v1/calls", json=payload)

    assert second_response.status_code == 200
    assert second_response.json()["status"] == "already_processed"

    conflicting_payload = payload.copy()

    conflicting_payload["transcript"] = [
        {
            "role": "agent",
            "text": "You cannot lose money.",
            "timestamp": "2026-12-05T10:00:30Z"
        }
    ]

    third_response = client.post(
        "/v1/calls",
        json=conflicting_payload
    )

    assert third_response.status_code == 409
    # Verify that only one audit finding was stored
    findings_response = client.get(
        "/v1/calls/33333333-3333-4333-8333-333333333333/findings"
    )

    assert findings_response.status_code == 200
    assert findings_response.json()["total_findings"] == 1


def test_rejects_call_ending_before_start(tmp_path):
    app = create_app(f"sqlite:///{tmp_path / 'invalid1.db'}")
    client = TestClient(app)

    payload = {
        "call_id": "44444444-4444-4444-8444-444444444444",
        "agent_id": "agent_001",
        "session_id": "session_001",
        "started_at": "2026-12-05T10:01:00Z",
        "ended_at": "2026-12-05T10:00:00Z",
        "transcript": [
            {
                "role": "agent",
                "text": "Hello.",
                "timestamp": "2026-12-05T10:00:30Z"
            }
        ]
    }

    response = client.post("/v1/calls", json=payload)

    assert response.status_code == 422


def test_rejects_turn_outside_call_duration(tmp_path):
    app = create_app(f"sqlite:///{tmp_path / 'invalid2.db'}")
    client = TestClient(app)

    payload = {
        "call_id": "55555555-5555-4555-8555-555555555555",
        "agent_id": "agent_001",
        "session_id": "session_001",
        "started_at": "2026-12-05T10:00:00Z",
        "ended_at": "2026-12-05T10:01:00Z",
        "transcript": [
            {
                "role": "agent",
                "text": "Hello.",
                "timestamp": "2026-12-05T10:02:00Z"
            }
        ]
    }

    response = client.post("/v1/calls", json=payload)

    assert response.status_code == 422


def test_rejects_non_chronological_transcript(tmp_path):
    app = create_app(f"sqlite:///{tmp_path / 'invalid3.db'}")
    client = TestClient(app)

    payload = {
        "call_id": "66666666-6666-4666-8666-666666666666",
        "agent_id": "agent_001",
        "session_id": "session_001",
        "started_at": "2026-12-05T10:00:00Z",
        "ended_at": "2026-12-05T10:01:00Z",
        "transcript": [
            {
                "role": "agent",
                "text": "Second statement.",
                "timestamp": "2026-12-05T10:00:40Z"
            },
            {
                "role": "customer",
                "text": "First statement.",
                "timestamp": "2026-12-05T10:00:20Z"
            }
        ]
    }

    response = client.post("/v1/calls", json=payload)

    assert response.status_code == 422
