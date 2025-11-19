from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Index, Integer, String

from app.shared.database import Base


class NormalisedTransaction(Base):
    __tablename__ = "normalised_transactions"

    id = Column(Integer, primary_key=True)
    raw_transaction_id = Column(Integer, ForeignKey("raw_transactions.id"), unique=True)
    date = Column(DateTime, nullable=False, index=True)
    amount = Column(Float, nullable=False)
    description = Column(String)
    merchant = Column(String, index=True)
    source_type = Column(String, nullable=False, index=True)
    source_id = Column(String, nullable=False, index=True)
    normalized_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index("ix_norm_date_amount", "date", "amount"),
        Index("ix_norm_source_date", "source_type", "date"),
    )
