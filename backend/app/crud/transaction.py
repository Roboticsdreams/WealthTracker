from typing import Optional, List
from uuid import UUID
from datetime import datetime, timedelta
from decimal import Decimal
from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.transaction import Transaction, TransactionType, TransactionStatus
from app.models.account import Account
from app.schemas.transaction import TransactionCreate, TransactionUpdate


async def get_transaction(db: AsyncSession, transaction_id: UUID) -> Optional[Transaction]:
    result = await db.execute(
        select(Transaction).where(
            Transaction.id == transaction_id,
            Transaction.deleted_at == None
        )
    )
    return result.scalar_one_or_none()


async def get_transactions_by_user(
    db: AsyncSession,
    user_id: UUID,
    account_id: Optional[UUID] = None,
    category_id: Optional[UUID] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    transaction_type: Optional[TransactionType] = None,
    limit: int = 50,
    offset: int = 0
) -> List[Transaction]:
    query = select(Transaction).where(
        Transaction.user_id == user_id,
        Transaction.deleted_at == None
    )
    
    if account_id:
        query = query.where(Transaction.account_id == account_id)
    if category_id:
        query = query.where(Transaction.category_id == category_id)
    if start_date:
        query = query.where(Transaction.transaction_date >= start_date)
    if end_date:
        query = query.where(Transaction.transaction_date <= end_date)
    if transaction_type:
        query = query.where(Transaction.transaction_type == transaction_type)
    
    query = query.order_by(Transaction.transaction_date.desc()).limit(limit).offset(offset)
    result = await db.execute(query)
    return result.scalars().all()


async def create_transaction(db: AsyncSession, user_id: UUID, txn_in: TransactionCreate) -> Transaction:
    db_txn = Transaction(
        user_id=user_id,
        **txn_in.model_dump()
    )
    db.add(db_txn)
    
    # Update account balance
    account = await db.get(Account, txn_in.account_id)
    if account:
        if txn_in.transaction_type == TransactionType.INCOME:
            account.balance += txn_in.amount
        elif txn_in.transaction_type == TransactionType.EXPENSE:
            account.balance -= txn_in.amount
        elif txn_in.transaction_type == TransactionType.TRANSFER and txn_in.transfer_account_id:
            account.balance -= txn_in.amount
            transfer_account = await db.get(Account, txn_in.transfer_account_id)
            if transfer_account:
                transfer_account.balance += txn_in.amount
    
    await db.commit()
    await db.refresh(db_txn)
    return db_txn


async def update_transaction(db: AsyncSession, txn: Transaction, txn_in: TransactionUpdate) -> Transaction:
    # Reverse old balance change
    account = await db.get(Account, txn.account_id)
    if account:
        if txn.transaction_type == TransactionType.INCOME:
            account.balance -= txn.amount
        elif txn.transaction_type == TransactionType.EXPENSE:
            account.balance += txn.amount
    
    # Apply updates
    update_data = txn_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(txn, field, value)
    
    # Apply new balance change
    if account:
        if txn.transaction_type == TransactionType.INCOME:
            account.balance += txn.amount
        elif txn.transaction_type == TransactionType.EXPENSE:
            account.balance -= txn.amount
    
    db.add(txn)
    await db.commit()
    await db.refresh(txn)
    return txn


async def delete_transaction(db: AsyncSession, txn: Transaction) -> None:
    # Reverse balance change
    account = await db.get(Account, txn.account_id)
    if account:
        if txn.transaction_type == TransactionType.INCOME:
            account.balance -= txn.amount
        elif txn.transaction_type == TransactionType.EXPENSE:
            account.balance += txn.amount
    
    # Soft delete
    txn.deleted_at = datetime.utcnow()
    db.add(txn)
    await db.commit()


async def get_monthly_summary(db: AsyncSession, user_id: UUID, year: int, month: int) -> dict:
    start_date = datetime(year, month, 1)
    if month == 12:
        end_date = datetime(year + 1, 1, 1)
    else:
        end_date = datetime(year, month + 1, 1)
    
    result = await db.execute(
        select(
            Transaction.transaction_type,
            func.sum(Transaction.amount).label("total")
        ).where(
            Transaction.user_id == user_id,
            Transaction.transaction_date >= start_date,
            Transaction.transaction_date < end_date,
            Transaction.deleted_at == None
        ).group_by(Transaction.transaction_type)
    )
    
    summary = {"income": Decimal("0"), "expense": Decimal("0")}
    for row in result:
        if row.transaction_type == TransactionType.INCOME:
            summary["income"] = row.total or Decimal("0")
        elif row.transaction_type == TransactionType.EXPENSE:
            summary["expense"] = row.total or Decimal("0")
    
    summary["net"] = summary["income"] - summary["expense"]
    return summary
