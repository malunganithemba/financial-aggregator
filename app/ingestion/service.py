import logging

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.ingestion.models import RawTransaction

logger = logging.getLogger(__name__)


class IngestionService:
    def __init__(self, db: Session):
        self.db = db

    def ingest(
        self, source_type: str, source_id: str, external_id: str, raw_data: dict
    ):
        try:
            transaction = RawTransaction(
                source_type=source_type,
                source_id=source_id,
                external_id=external_id,
                raw_data=raw_data,
                status="pending",
            )

            self.db.add(transaction)
            self.db.commit()
            self.db.refresh(transaction)

            logger.info(
                f"Ingested transaction {transaction.id} from {source_type}/{source_id}"
            )
            return {"status": "ingested", "id": transaction.id}

        except IntegrityError:
            self.db.rollback()
            existing = (
                self.db.query(RawTransaction)
                .filter_by(
                    source_type=source_type,
                    source_id=source_id,
                    external_id=external_id,
                )
                .first()
            )
            logger.info(f"Duplicate transaction: {external_id}")
            return {"status": "duplicate", "id": existing.id if existing else None}
