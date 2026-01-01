from typing import Optional, List
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.account import Account
from app.schemas.account import AccountCreate, AccountUpdate


async def get_account(db: AsyncSession, account_id: UUID) -> Optional[Account]:
    result = await db.execute(select(Account).where(Account.id == account_id))
    return result.scalar_one_or_none()


async def get_accounts_by_user(db: AsyncSession, user_id: UUID, include_inactive: bool = False) -> List[Account]:
    query = select(Account).where(Account.user_id == user_id)
    if not include_inactive:
        query = query.where(Account.is_active == True)
    query = query.order_by(Account.name)
    result = await db.execute(query)
    return result.scalars().all()


async def create_account(db: AsyncSession, user_id: UUID, account_in: AccountCreate) -> Account:
    db_account = Account(
        user_id=user_id,
        **account_in.model_dump()
    )
    db.add(db_account)
    await db.commit()
    await db.refresh(db_account)
    return db_account


async def update_account(db: AsyncSession, account: Account, account_in: AccountUpdate) -> Account:
    update_data = account_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(account, field, value)
    db.add(account)
    await db.commit()
    await db.refresh(account)
    return account


async def delete_account(db: AsyncSession, account: Account) -> None:
    account.is_active = False
    db.add(account)
    await db.commit()
