import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.ingestion.service import IngestionService

client = TestClient(app)

from unittest.mock import patch

@patch("app.ingestion.api.celery_app.send_task")
def test_ingest_transaction(mock_celery, monkeypatch):
    monkeypatch.setattr(
        IngestionService,
        "ingest",
        lambda self, st, sid, eid, rd: {"status": "ingested", "id": 1}
    )

    sample_transaction = {
        "source_type": "credit_card",
        "source_id": "31afda7c-ab9a-4d19-a4f2-h9bda41f2979",
        "external_id": "b579ade6-bfd8-400a-a68f-aef3c3d67580",
        "raw_data": {
            "posted_date": "2025-11-18",
            "amount": "65.09",
            "description": "Uber ride to the airport",
            "merchant": "Uber South Africa"
        }
    }

    response = client.post("/api/v1/ingestion/ingest", json=sample_transaction, headers={"x-api-key": "test_key_12345"})
    assert response.status_code == 201

@patch("app.ingestion.api.celery_app.send_task")
def test_ingest_batch(mock_celery, monkeypatch):
    def ingest_side_effect(self, source_type, source_id, external_id, raw_data):
        return {"status": "ingested", "id": source_id}

    monkeypatch.setattr(IngestionService, "ingest", ingest_side_effect)

    sample_transactions = [
        {
            "source_type": "credit_card",
            "source_id": "31afda7c-ab9a-4d19-a4f2-h9bda41f2939",
            "external_id": "tx_001",
            "raw_data": {
                "posted_date": "2025-11-18",
                "amount": "65.09",
                "description": "Uber ride",
                "merchant": "Uber South Africa"
            }
        },
        {
            "source_type": "savings",
            "source_id": "acc_456",
            "external_id": "tx_002",
            "raw_data": {
                "posted_date": "2025-11-18",
                "amount": "150.00",
                "description": "Salary",
                "merchant": "Employer Inc"
            }
        }
    ]

    response = client.post(
        "/api/v1/ingestion/ingest/batch",
        json=sample_transactions,
        headers={"x-api-key": "test_key_12345"}
    )

    assert response.status_code == 201
    data = response.json()
    assert data["ingested"] == 2
    assert data["duplicates"] == 0


@patch("app.ingestion.api.celery_app.send_task")
def test_duplicate_transaction():
    # First ingestion
    client.post(
        "/api/v1/ingestion/ingest",
        json={
            "source_type": "credit_card",
            "source_id": "card-123",
            "external_id": "txn-002",
            "raw_data": {"posted_date": "2025-11-18", "amount": 100.00, "merchant": "Test"}
        },
        headers={"X-API-Key": "test_key_12345"}
    )

    # Duplicate
    response = client.post(
        "/api/v1/ingestion/ingest",
        json={
            "source_type": "credit_card",
            "source_id": "card-123",
            "external_id": "txn-002",
            "raw_data": {"posted_date": "2025-11-18", "amount": 100.00, "merchant": "Test"}
        },
        headers={"X-API-Key": "test_key_12345"}
    )
    assert response.json()["status"] == "duplicate"