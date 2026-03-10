from pydantic import BaseModel, ConfigDict
from datetime import datetime


class PostResponse(BaseModel):
    id: str
    caption: str | None
    image_url: str | None
    media_type: str | None
    file_name: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PostUpdate(BaseModel):
    caption: str | None = None
