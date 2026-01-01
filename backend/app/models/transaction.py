from datetime import datetime
from decimal import Decimal
from enum import Enum
from sqlalchemy import Column, String, Boolean, DateTime, Numeric, ForeignKey, Text, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.models.user import Base
import uuid


class TransactionType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"
    TRANSFER = "transfer"


class TransactionStatus(str, Enum):
    PENDING = "pending"
    CLEARED = "cleared"
    RECONCILED = "reconciled"
    VOID = "void"


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    account_id = Column(UUID(as_uuid=True), ForeignKey("accounts.id"), nullable=False)
    category_id = Column(UUID(as_uuid=True), ForeignKey("categories.id"), nullable=True)
    
    # Transaction details
    amount = Column(Numeric(15, 2), nullable=False)
    transaction_type = Column(SQLEnum(TransactionType), nullable=False)
    transaction_date = Column(DateTime, nullable=False, index=True)
    description = Column(String(255), nullable=True)
    notes = Column(Text, nullable=True)
    payee = Column(String(100), nullable=True)
    
    # Status and metadata
    status = Column(SQLEnum(TransactionStatus), default=TransactionStatus.CLEARED)
    is_recurring = Column(Boolean, default=False)
    recurring_id = Column(UUID(as_uuid=True), nullable=True)  # Link to recurring transaction
    
    # Transfer support
    transfer_account_id = Column(UUID(as_uuid=True), ForeignKey("accounts.id"), nullable=True)
    transfer_transaction_id = Column(UUID(as_uuid=True), nullable=True)  # Linked transfer
    
    # Tags and attachments stored as JSON
    tags = Column(JSONB, default=list)
    extra_data = Column(JSONB, default=dict)  # Split details, custom fields
    
    # Audit
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at = Column(DateTime, nullable=True)  # Soft delete

    # Relationships
    account = relationship("Account", foreign_keys=[account_id], back_populates="transactions")
    category = relationship("Category", back_populates="transactions")
    transfer_account = relationship("Account", foreign_keys=[transfer_account_id])

    def __repr__(self):
        return f"<Transaction {self.amount} - {self.description}>"
