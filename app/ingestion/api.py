import logging
from typing import Any, Dict

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session

from app.ingestion.service import IngestionService
from app.shared.database import get_db
from app.shared.security import verify_api_key
from app.shared.tasks import celery_app

router = APIRouter(prefix="/api/v1/ingestion", tags=["Ingestion"])
logger = logging.getLogger(__name__)


# For now we will ingest data via API, in future we could also include kafka streams etc
class IngestRequest(BaseModel):
    source_type: str = Field(..., description="savings, credit_card, rewards, etc.")
    source_id: str = Field(..., description="Unique account identifier")
    external_id: str = Field(..., description="Transaction ID from source")
    raw_data: Dict[str, Any] = Field(..., description="Raw transaction data")

    @field_validator("source_type")
    def validate_source_type(cls, value):
        allowed = ["savings", "checking", "credit_card", "rewards", "investment"]
        if value not in allowed:
            raise ValueError(f"source_type must be one of: {allowed}")
        return value


@router.post("/ingest", status_code=201)
async def ingest_transaction(
    request: IngestRequest,
    db: Session = Depends(get_db),
    _: dict = Depends(verify_api_key),
):
    service = IngestionService(db)
    result = service.ingest(
        request.source_type, request.source_id, request.external_id, request.raw_data
    )

    if result["status"] == "ingested":
        celery_app.send_task(
            "app.normalisation.worker.normalise_transaction", args=[result["id"]]
        )
        logger.info(f"Triggered normalisation for transaction {result['id']}")

    return result


@router.post("/ingest/batch", status_code=201)
async def ingest_batch(
    transactions: list[IngestRequest],
    db: Session = Depends(get_db),
    _: dict = Depends(verify_api_key),
):
    service = IngestionService(db)
    results = {"ingested": 0, "duplicates": 0}

    for transaction in transactions:
        result = service.ingest(
            transaction.source_type,
            transaction.source_id,
            transaction.external_id,
            transaction.raw_data,
        )
        if result["status"] == "ingested":
            results["ingested"] += 1
            celery_app.send_task(
                "app.normalisation.worker.normalise_transaction", args=[result["id"]]
            )
        else:
            results["duplicates"] += 1

    return results
