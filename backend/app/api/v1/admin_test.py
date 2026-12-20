"""Yalnızca APP_ENV=test iken bağlanan yönetici ucu (GS-04)."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import require_role
from app.models import Kullanici

router = APIRouter(tags=["test"])
AdminUser = Annotated[Kullanici, Depends(require_role("Yönetici"))]


@router.get("/admin/ping")
def admin_ping(_user: AdminUser) -> dict[str, str]:
    return {"status": "ok"}
