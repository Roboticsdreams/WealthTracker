from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.api.v1.auth import get_current_user
from app.models.user import User
from app.crud import dashboard as dashboard_crud
from app.schemas.dashboard import DashboardSummary, CategorySpending, RecentTransaction

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary", response_model=DashboardSummary)
async def get_dashboard_summary(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get dashboard summary including balance, income, expenses."""
    summary = await dashboard_crud.get_dashboard_summary(db, current_user.id)
    return summary


@router.get("/spending", response_model=List[CategorySpending])
async def get_category_spending(
    limit: int = 5,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get top spending categories for current month."""
    spending = await dashboard_crud.get_category_spending(db, current_user.id, limit)
    return spending


@router.get("/recent-transactions", response_model=List[RecentTransaction])
async def get_recent_transactions(
    limit: int = 10,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get recent transactions."""
    transactions = await dashboard_crud.get_recent_transactions(db, current_user.id, limit)
    return transactions
