from typing import List
from uuid import UUID
from decimal import Decimal
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.account import Account
from app.models.transaction import Transaction, TransactionType
from app.models.category import Category
from datetime import datetime, timedelta


async def get_dashboard_summary(db: AsyncSession, user_id: UUID) -> dict:
    """Get dashboard summary data for a user."""
    # Get total balance from all active accounts
    balance_result = await db.execute(
        select(func.sum(Account.balance)).where(
            Account.user_id == user_id,
            Account.is_active == True,
            Account.is_excluded_from_totals == False
        )
    )
    total_balance = balance_result.scalar() or Decimal("0")
    
    # Get account count
    account_count_result = await db.execute(
        select(func.count(Account.id)).where(
            Account.user_id == user_id,
            Account.is_active == True
        )
    )
    account_count = account_count_result.scalar() or 0
    
    # Get income and expenses for current month
    now = datetime.utcnow()
    month_start = datetime(now.year, now.month, 1)
    
    income_result = await db.execute(
        select(func.sum(Transaction.amount)).where(
            Transaction.user_id == user_id,
            Transaction.transaction_type == TransactionType.INCOME,
            Transaction.transaction_date >= month_start,
            Transaction.deleted_at == None
        )
    )
    total_income = income_result.scalar() or Decimal("0")
    
    expense_result = await db.execute(
        select(func.sum(Transaction.amount)).where(
            Transaction.user_id == user_id,
            Transaction.transaction_type == TransactionType.EXPENSE,
            Transaction.transaction_date >= month_start,
            Transaction.deleted_at == None
        )
    )
    total_expenses = expense_result.scalar() or Decimal("0")
    
    # Get transaction count
    txn_count_result = await db.execute(
        select(func.count(Transaction.id)).where(
            Transaction.user_id == user_id,
            Transaction.deleted_at == None
        )
    )
    transaction_count = txn_count_result.scalar() or 0
    
    return {
        "total_balance": total_balance,
        "total_income": total_income,
        "total_expenses": total_expenses,
        "account_count": account_count,
        "transaction_count": transaction_count
    }


async def get_category_spending(db: AsyncSession, user_id: UUID, limit: int = 5) -> List[dict]:
    """Get top spending categories for current month."""
    now = datetime.utcnow()
    month_start = datetime(now.year, now.month, 1)
    
    result = await db.execute(
        select(
            Category.id,
            Category.name,
            Category.color,
            func.sum(Transaction.amount).label("total")
        )
        .join(Transaction, Transaction.category_id == Category.id)
        .where(
            Transaction.user_id == user_id,
            Transaction.transaction_type == TransactionType.EXPENSE,
            Transaction.transaction_date >= month_start,
            Transaction.deleted_at == None
        )
        .group_by(Category.id, Category.name, Category.color)
        .order_by(func.sum(Transaction.amount).desc())
        .limit(limit)
    )
    
    categories = []
    total_spending = Decimal("0")
    rows = result.all()
    
    # Calculate total spending for percentage
    for row in rows:
        total_spending += row.total or Decimal("0")
    
    for row in rows:
        amount = row.total or Decimal("0")
        percentage = float(amount / total_spending * 100) if total_spending > 0 else 0
        categories.append({
            "category_id": str(row.id),
            "category_name": row.name,
            "amount": amount,
            "percentage": percentage / 100,  # Convert to 0-1 range
            "color": row.color
        })
    
    return categories


async def get_recent_transactions(db: AsyncSession, user_id: UUID, limit: int = 10) -> List[dict]:
    """Get recent transactions with category info."""
    result = await db.execute(
        select(Transaction, Category.name.label("category_name"), Category.icon)
        .outerjoin(Category, Transaction.category_id == Category.id)
        .where(
            Transaction.user_id == user_id,
            Transaction.deleted_at == None
        )
        .order_by(Transaction.transaction_date.desc())
        .limit(limit)
    )
    
    transactions = []
    for row in result:
        txn = row.Transaction
        transactions.append({
            "id": str(txn.id),
            "description": txn.description or txn.payee or "Transaction",
            "category_name": row.category_name or "Uncategorized",
            "amount": txn.amount,
            "transaction_date": txn.transaction_date.isoformat(),
            "transaction_type": txn.transaction_type.value,
            "icon": row.icon
        })
    
    return transactions
