from typing import Optional, List
from decimal import Decimal
from datetime import datetime
from pydantic import BaseModel
from uuid import UUID
from app.models.account import AccountType


class AccountBase(BaseModel):
    name: str
    account_type: AccountType = AccountType.BANK
    currency_code: str = "USD"
    institution: Optional[str] = None
    account_number: Optional[str] = None
    color: Optional[str] = None
    icon: Optional[str] = None
    credit_limit: Optional[Decimal] = None


class AccountCreate(AccountBase):
    balance: Decimal = Decimal("0.00")


class AccountUpdate(BaseModel):
    name: Optional[str] = None
    account_type: Optional[AccountType] = None
    balance: Optional[Decimal] = None
    currency_code: Optional[str] = None
    institution: Optional[str] = None
    color: Optional[str] = None
    icon: Optional[str] = None
    is_active: Optional[bool] = None
    is_excluded_from_totals: Optional[bool] = None
    credit_limit: Optional[Decimal] = None


class AccountResponse(AccountBase):
    id: UUID
    user_id: UUID
    balance: Decimal
    is_active: bool
    is_excluded_from_totals: bool
    created_at: datetime

    class Config:
        from_attributes = True
