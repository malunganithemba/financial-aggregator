from datetime import datetime

from sqlalchemy import JSON, Column, DateTime, Index, Integer, String

from app.shared.database import Base


class RawTransaction(Base):
    __tablename__ = "raw_transactions"

    id = Column(Integer, primary_key=True)
    source_type = Column(String, nullable=False, index=True)
    source_id = Column(String, nullable=False, index=True)
    external_id = Column(String, nullable=False)
    raw_data = Column(JSON, nullable=False)
    status = Column(String, default="pending", index=True)
    ingested_at = Column(DateTime, default=datetime.utcnow, index=True)

    __table_args__ = (
        Index("ix_raw_unique", "source_type", "source_id", "external_id", unique=True),
        Index("ix_raw_status_ingested", "status", "ingested_at"),
    )
