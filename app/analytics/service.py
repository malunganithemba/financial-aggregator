from datetime import datetime, timedelta
from typing import List, Optional

from sqlalchemy import case, func
from sqlalchemy.orm import Session

from app.categorisation.models import CategorisedTransaction


class AnalyticsService:
    def __init__(self, db: Session):
        self.db = db

    def spending_by_category(
        self, source_ids: Optional[List[str]] = None, days: int = 30
    ):
        start_date = datetime.utcnow() - timedelta(days=days)

        query = self.db.query(
            CategorisedTransaction.category,
            func.sum(CategorisedTransaction.amount).label("total"),
            func.count(CategorisedTransaction.id).label("count"),
        ).filter(
            CategorisedTransaction.date >= start_date, CategorisedTransaction.amount < 0
        )

        if source_ids:
            query = query.filter(CategorisedTransaction.source_id.in_(source_ids))

        results = query.group_by(CategorisedTransaction.category).all()

        return [
            {
                "category": result.category,
                "total_spent": abs(round(result.total, 2)),
                "transaction_count": result.count,
            }
            for result in results
        ]

    def spending_by_source(self, days: int = 30):
        start_date = datetime.utcnow() - timedelta(days=days)

        results = (
            self.db.query(
                CategorisedTransaction.source_type,
                CategorisedTransaction.source_id,
                func.sum(CategorisedTransaction.amount).label("total"),
                func.count(CategorisedTransaction.id).label("count"),
            )
            .filter(CategorisedTransaction.date >= start_date)
            .group_by(
                CategorisedTransaction.source_type, CategorisedTransaction.source_id
            )
            .all()
        )

        return [
            {
                "source_type": result.source_type,
                "source_id": result.source_id,
                "net_flow": round(result.total, 2),
                "transaction_count": result.count,
            }
            for result in results
        ]

    def monthly_summary(self, months: int = 6):
        start_date = datetime.utcnow() - timedelta(days=months * 30)

        results = (
            self.db.query(
                func.date_trunc("month", CategorisedTransaction.date).label("month"),
                func.sum(
                    case(
                        (
                            CategorisedTransaction.amount > 0,
                            CategorisedTransaction.amount,
                        ),
                        else_=0,
                    )
                ).label("income"),
                func.sum(
                    case(
                        (
                            CategorisedTransaction.amount < 0,
                            CategorisedTransaction.amount,
                        ),
                        else_=0,
                    )
                ).label("expenses"),
            )
            .filter(CategorisedTransaction.date >= start_date)
            .group_by("month")
            .order_by("month")
            .all()
        )

        return [
            {
                "month": result.month.strftime("%Y-%m"),
                "income": round(result.income, 2),
                "expenses": abs(round(result.expenses, 2)),
                "net": round(result.income + result.expenses, 2),
            }
            for result in results
        ]
