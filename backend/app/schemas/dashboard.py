from decimal import Decimal
from typing import Optional
from pydantic import BaseModel


class DashboardSummary(BaseModel):
    total_balance: Decimal
    total_income: Decimal
    total_expenses: Decimal
    account_count: int
    transaction_count: int


class CategorySpending(BaseModel):
    category_id: str
    category_name: str
    amount: Decimal
    percentage: float
    color: Optional[str] = None


class RecentTransaction(BaseModel):
    id: str
    description: str
    category_name: str
    amount: Decimal
    transaction_date: str
    transaction_type: str
    icon: Optional[str] = None
