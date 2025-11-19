import logging

from app.ingestion.models import RawTransaction
from app.normalisation.extractors import extract_transaction
from app.normalisation.models import NormalisedTransaction
from app.shared.database import SessionLocal
from app.shared.tasks import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(
    name="app.normalisation.worker.normalise_transaction", bind=True, max_retries=3
)
def normalise_transaction(self, raw_transaction_id: int):
    db = SessionLocal()

    try:
        raw = db.query(RawTransaction).get(raw_transaction_id)
        if not raw:
            logger.error(f"Raw transaction {raw_transaction_id} not found")
            return {"error": "not found"}

        exists = (
            db.query(NormalisedTransaction)
            .filter_by(raw_transaction_id=raw_transaction_id)
            .first()
        )
        if exists:
            return {"status": "already normalised"}

        normalised_data = extract_transaction(raw.source_type, raw.raw_data)

        normalised = NormalisedTransaction(
            raw_transaction_id=raw.id,
            date=normalised_data["date"],
            amount=normalised_data["amount"],
            description=normalised_data["description"],
            merchant=normalised_data["merchant"],
            source_type=raw.source_type,
            source_id=raw.source_id,
        )

        db.add(normalised)
        raw.status = "normalised"
        db.commit()
        db.refresh(normalised)

        celery_app.send_task(
            "app.categorisation.worker.categorise_transaction", args=[normalised.id]
        )

        logger.info(f"Normalised transaction {raw_transaction_id}")
        return {"status": "normalised", "id": normalised.id}

    except Exception as e:
        db.rollback()
        logger.error(f"Error normalising {raw_transaction_id}: {e}")
        raise self.retry(exc=e, countdown=60)
    finally:
        db.close()
