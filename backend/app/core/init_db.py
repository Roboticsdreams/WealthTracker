"""
Database initialization module.
Creates all tables on startup if they don't exist.
"""
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from app.models.user import Base
from app.models.account import Account
from app.models.category import Category
from app.models.transaction import Transaction
from app.core.config import settings


async def create_tables():
    """Create all database tables."""
    database_url = str(settings.SQLALCHEMY_DATABASE_URI).replace(
        "postgresql://", "postgresql+asyncpg://"
    )
    engine = create_async_engine(database_url, echo=True)
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    await engine.dispose()
    print("Database tables created successfully!")


if __name__ == "__main__":
    asyncio.run(create_tables())
