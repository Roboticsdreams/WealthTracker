from datetime import datetime
from decimal import Decimal
from enum import Enum
from sqlalchemy import Column, String, Boolean, DateTime, Numeric, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.models.user import Base
import uuid


class AccountType(str, Enum):
    BANK = "bank"
    CASH = "cash"
    CREDIT_CARD = "credit_card"
    INVESTMENT = "investment"
    WALLET = "wallet"


class Account(Base):
    __tablename__ = "accounts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False)
    account_type = Column(SQLEnum(AccountType), default=AccountType.BANK)
    balance = Column(Numeric(15, 2), default=Decimal("0.00"))
    currency_code = Column(String(3), default="INR")
    institution = Column(String(100), nullable=True)  # Bank name
    account_number = Column(String(50), nullable=True)  # Last 4 digits
    color = Column(String(7), nullable=True)  # Hex color for UI
    icon = Column(String(50), nullable=True)
    is_active = Column(Boolean, default=True)
    is_excluded_from_totals = Column(Boolean, default=False)
    credit_limit = Column(Numeric(15, 2), nullable=True)  # For credit cards
    due_date = Column(DateTime, nullable=True)  # For credit cards
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    transactions = relationship("Transaction", back_populates="account", foreign_keys="[Transaction.account_id]")

    def __repr__(self):
        return f"<Account {self.name}>"
