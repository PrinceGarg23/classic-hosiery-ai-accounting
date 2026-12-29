"""Aggregates all v1 routers under one prefix."""

from fastapi import APIRouter

from app.api.v1 import assistant, dashboard, entries, health, items, parties

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(parties.router, prefix="/parties", tags=["parties"])
api_router.include_router(items.router, prefix="/items", tags=["items"])
api_router.include_router(entries.router, prefix="/entries", tags=["entries"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
api_router.include_router(assistant.router, prefix="/assistant", tags=["assistant"])
