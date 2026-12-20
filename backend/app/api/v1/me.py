from fastapi import APIRouter

from app.api.deps import CurrentUser, DbSession
from app.schemas.auth import UserPublic
from app.services.auth import current_user_public

router = APIRouter(tags=["kimlik"])


@router.get("/me", response_model=UserPublic)
def read_me(user: CurrentUser, session: DbSession) -> UserPublic:
    return current_user_public(session, user)
