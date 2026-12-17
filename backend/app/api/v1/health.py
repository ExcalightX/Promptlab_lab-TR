from fastapi import APIRouter

router = APIRouter(tags=["sistem"])


@router.get("/health", summary="Servis sağlık kontrolü")
def health() -> dict[str, str]:
    """Yalnızca servisin ayakta olduğunu bildirir; iç ayar veya sürüm bilgisi sızdırmaz."""
    return {"status": "ok"}
