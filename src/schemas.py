import uuid

from fastapi_users import schemas
from pydantic import BaseModel, ConfigDict
from datetime import datetime


# ── User schemas (FastAPI Users) ─────────────────────────────────────

class UserRead(schemas.BaseUser[uuid.UUID]):
    """Returned when reading a user profile."""
    pass


class UserCreate(schemas.BaseUserCreate):
    """Accepted when registering a new user."""
    pass


class UserUpdate(schemas.BaseUserUpdate):
    """Accepted when updating user profile."""
    pass


# ── Post schemas ─────────────────────────────────────────────────────

class PostResponse(BaseModel):
    id: str
    caption: str | None
    image_url: str | None
    media_type: str | None
    file_name: str | None
    created_at: datetime
    owner_id: uuid.UUID | None = None

    model_config = ConfigDict(from_attributes=True)


class PostUpdate(BaseModel):
    caption: str | None = None
