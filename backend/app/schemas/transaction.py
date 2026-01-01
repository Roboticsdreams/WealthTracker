from typing import Optional, List, Dict, Any
from decimal import Decimal
from datetime import datetime
from pydantic import BaseModel
from uuid import UUID
from app.models.transaction import TransactionType, TransactionStatus


class TransactionBase(BaseModel):
    amount: Decimal
    transaction_type: TransactionType
    transaction_date: datetime
    description: Optional[str] = None
    notes: Optional[str] = None
    payee: Optional[str] = None
    tags: List[str] = []


class TransactionCreate(TransactionBase):
    account_id: UUID
    category_id: Optional[UUID] = None
    transfer_account_id: Optional[UUID] = None  # For transfers


class TransactionUpdate(BaseModel):
    amount: Optional[Decimal] = None
    transaction_type: Optional[TransactionType] = None
    transaction_date: Optional[datetime] = None
    account_id: Optional[UUID] = None
    category_id: Optional[UUID] = None
    description: Optional[str] = None
    notes: Optional[str] = None
    payee: Optional[str] = None
    status: Optional[TransactionStatus] = None
    tags: Optional[List[str]] = None


class TransactionResponse(TransactionBase):
    id: UUID
    user_id: UUID
    account_id: UUID
    category_id: Optional[UUID]
    status: TransactionStatus
    is_recurring: bool
    transfer_account_id: Optional[UUID]
    created_at: datetime

    class Config:
        from_attributes = True


class TransactionWithDetails(TransactionResponse):
    account_name: Optional[str] = None
    category_name: Optional[str] = None
    transfer_account_name: Optional[str] = None
