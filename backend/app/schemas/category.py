from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel
from uuid import UUID
from app.models.category import CategoryType


class CategoryBase(BaseModel):
    name: str
    category_type: CategoryType = CategoryType.EXPENSE
    parent_id: Optional[UUID] = None
    icon: Optional[str] = None
    color: Optional[str] = None


class CategoryCreate(CategoryBase):
    pass


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    category_type: Optional[CategoryType] = None
    parent_id: Optional[UUID] = None
    icon: Optional[str] = None
    color: Optional[str] = None
    is_active: Optional[bool] = None


class CategoryResponse(CategoryBase):
    id: UUID
    user_id: UUID
    is_active: bool
    is_system: bool
    created_at: datetime

    class Config:
        from_attributes = True


class CategoryWithChildren(CategoryResponse):
    subcategories: List["CategoryWithChildren"] = []

    class Config:
        from_attributes = True
