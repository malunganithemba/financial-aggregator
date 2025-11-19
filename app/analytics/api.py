from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.analytics.service import AnalyticsService
from app.shared.database import get_db
from app.shared.security import verify_api_key

router = APIRouter(prefix="/api/v1/analytics", tags=["Analytics"])


@router.get("/spending-by-category")
def get_spending_by_category(
    source_ids: Optional[List[str]] = Query(None),
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
    _: dict = Depends(verify_api_key),
):
    service = AnalyticsService(db)
    return service.spending_by_category(source_ids, days)


@router.get("/spending-by-source")
def get_spending_by_source(
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
    _: dict = Depends(verify_api_key),
):
    service = AnalyticsService(db)
    return service.spending_by_source(days)


@router.get("/monthly-summary")
def get_monthly_summary(
    months: int = Query(6, ge=1, le=24),
    db: Session = Depends(get_db),
    _: dict = Depends(verify_api_key),
):
    service = AnalyticsService(db)
    return service.monthly_summary(months)
