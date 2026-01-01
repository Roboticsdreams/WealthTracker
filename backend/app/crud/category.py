from typing import Optional, List
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.category import Category
from app.schemas.category import CategoryCreate, CategoryUpdate


async def get_category(db: AsyncSession, category_id: UUID) -> Optional[Category]:
    result = await db.execute(select(Category).where(Category.id == category_id))
    return result.scalar_one_or_none()


async def get_categories_by_user(db: AsyncSession, user_id: UUID, include_inactive: bool = False) -> List[Category]:
    query = select(Category).where(Category.user_id == user_id)
    if not include_inactive:
        query = query.where(Category.is_active == True)
    query = query.order_by(Category.name)
    result = await db.execute(query)
    return result.scalars().all()


async def get_root_categories(db: AsyncSession, user_id: UUID) -> List[Category]:
    query = select(Category).where(
        Category.user_id == user_id,
        Category.parent_id == None,
        Category.is_active == True
    ).order_by(Category.name)
    result = await db.execute(query)
    return result.scalars().all()


async def create_category(db: AsyncSession, user_id: UUID, category_in: CategoryCreate) -> Category:
    db_category = Category(
        user_id=user_id,
        **category_in.model_dump()
    )
    db.add(db_category)
    await db.commit()
    await db.refresh(db_category)
    return db_category


async def update_category(db: AsyncSession, category: Category, category_in: CategoryUpdate) -> Category:
    update_data = category_in.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(category, field, value)
    db.add(category)
    await db.commit()
    await db.refresh(category)
    return category


async def delete_category(db: AsyncSession, category: Category) -> None:
    category.is_active = False
    db.add(category)
    await db.commit()


async def create_default_categories(db: AsyncSession, user_id: UUID) -> List[Category]:
    """Create default expense and income categories for a new user."""
    default_categories = [
        # Income
        {"name": "Salary", "category_type": "income", "icon": "work", "color": "#4CAF50"},
        {"name": "Freelance", "category_type": "income", "icon": "laptop", "color": "#8BC34A"},
        {"name": "Investments", "category_type": "income", "icon": "trending_up", "color": "#009688"},
        # Expenses
        {"name": "Food & Dining", "category_type": "expense", "icon": "restaurant", "color": "#FF5722"},
        {"name": "Transportation", "category_type": "expense", "icon": "directions_car", "color": "#2196F3"},
        {"name": "Shopping", "category_type": "expense", "icon": "shopping_bag", "color": "#E91E63"},
        {"name": "Bills & Utilities", "category_type": "expense", "icon": "receipt", "color": "#9C27B0"},
        {"name": "Entertainment", "category_type": "expense", "icon": "movie", "color": "#FF9800"},
        {"name": "Health", "category_type": "expense", "icon": "medical_services", "color": "#F44336"},
        {"name": "Education", "category_type": "expense", "icon": "school", "color": "#3F51B5"},
    ]
    
    created = []
    for cat_data in default_categories:
        category = Category(user_id=user_id, is_system=True, **cat_data)
        db.add(category)
        created.append(category)
    
    await db.commit()
    return created
