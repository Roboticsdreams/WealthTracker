from fastapi import APIRouter
from app.api.v1 import auth
from app.api.v1 import accounts
from app.api.v1 import categories
from app.api.v1 import transactions
from app.api.v1 import dashboard

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(dashboard.router)
api_router.include_router(accounts.router)
api_router.include_router(categories.router)
api_router.include_router(transactions.router)
