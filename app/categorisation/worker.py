import logging

from app.categorisation.models import CategorisedTransaction
from app.categorisation.rules import categorise
from app.normalisation.models import NormalisedTransaction
from app.shared.database import SessionLocal
from app.shared.tasks import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(
    name="app.categorisation.worker.categorise_transaction", bind=True, max_retries=3
)
def categorise_transaction(self, normalised_transaction_id: int):
    db = SessionLocal()

    try:
        normalised = db.query(NormalisedTransaction).get(normalised_transaction_id)
        if not normalised:
            logger.error(
                f"Normalised transaction {normalised_transaction_id} not found"
            )
            return {"error": "not found"}

        exists = (
            db.query(CategorisedTransaction)
            .filter_by(normalized_transaction_id=normalised_transaction_id)
            .first()
        )
        if exists:
            return {"status": "already categorised"}

        category = categorise(
            normalised.merchant, normalised.description, normalised.source_type
        )

        categorised = CategorisedTransaction(
            normalized_transaction_id=normalised.id,
            date=normalised.date,
            amount=normalised.amount,
            description=normalised.description,
            merchant=normalised.merchant,
            source_type=normalised.source_type,
            source_id=normalised.source_id,
            category=category,
        )

        db.add(categorised)
        db.commit()

        logger.info(
            f"Categorised transaction {normalised_transaction_id} as {category}"
        )
        return {"status": "categorised", "id": categorised.id}

    except Exception as e:
        db.rollback()
        logger.error(f"Error categorising {normalised_transaction_id}: {e}")
        raise self.retry(exc=e, countdown=60)
    finally:
        db.close()
