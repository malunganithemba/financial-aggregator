from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Index, Integer, String

from app.shared.database import Base


class CategorisedTransaction(Base):
    __tablename__ = "categorised_transactions"

    id = Column(Integer, primary_key=True)
    normalized_transaction_id = Column(
        Integer, ForeignKey("normalised_transactions.id"), unique=True
    )
    date = Column(DateTime, nullable=False, index=True)
    amount = Column(Float, nullable=False)
    description = Column(String)
    merchant = Column(String, index=True)
    source_type = Column(String, nullable=False, index=True)
    source_id = Column(String, nullable=False, index=True)
    category = Column(String, nullable=False, index=True)
    categorized_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (
        Index("ix_cat_source_date", "source_id", "date"),
        Index("ix_cat_category_date", "category", "date"),
    )
