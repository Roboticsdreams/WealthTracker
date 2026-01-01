from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import create_async_engine
from app.core.config import settings
from app.api.v1 import api_router
from app.models.user import Base
# Import all models to register them with Base.metadata
from app.models.account import Account
from app.models.category import Category
from app.models.transaction import Transaction


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables on startup."""
    database_url = str(settings.SQLALCHEMY_DATABASE_URI).replace(
        "postgresql://", "postgresql+asyncpg://"
    )
    engine = create_async_engine(database_url, echo=True)
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    await engine.dispose()
    print("Database tables created/verified successfully!")
    
    yield  # App runs here
    
    # Cleanup on shutdown (if needed)


app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# Enable CORS for all origins (development mode)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins in development
    allow_credentials=False,  # Must be False when using wildcard origins
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/")
def root():
    return {"message": "Welcome to WealthTracker API"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
