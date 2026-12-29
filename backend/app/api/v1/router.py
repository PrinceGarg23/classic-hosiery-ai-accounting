"""Aggregates all v1 routers under one prefix.

Everything except health and login requires a bearer JWT
(``get_current_user``); role-specific guards live on individual routes.
"""

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.api.v1 import (
    assistant,
    audit,
    auth,
    dashboard,
    data,
    entries,
    health,
    items,
    parties,
    reports,
    settings,
)

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])

protected = [Depends(get_current_user)]
api_router.include_router(
    parties.router, prefix="/parties", tags=["parties"], dependencies=protected
)
api_router.include_router(items.router, prefix="/items", tags=["items"], dependencies=protected)
api_router.include_router(
    entries.router, prefix="/entries", tags=["entries"], dependencies=protected
)
api_router.include_router(
    dashboard.router, prefix="/dashboard", tags=["dashboard"], dependencies=protected
)
api_router.include_router(
    assistant.router, prefix="/assistant", tags=["assistant"], dependencies=protected
)

api_router.include_router(
    reports.router, prefix="/reports", tags=["reports"], dependencies=protected
)
api_router.include_router(data.router, prefix="/data", tags=["data"])
api_router.include_router(
    settings.router, prefix="/settings", tags=["settings"], dependencies=protected
)
api_router.include_router(audit.router, prefix="/audit", tags=["audit"], dependencies=protected)
