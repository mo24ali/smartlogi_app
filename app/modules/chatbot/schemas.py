from typing import Any

from pydantic import BaseModel, Field


class ChatMessageRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: str | None = Field(default=None, max_length=120)
    colis_id: int | None = Field(default=None, gt=0)
    context: dict[str, Any] | None = None


class ChatMessageResponse(BaseModel):
    reply: str
    session_id: str | None = None
    provider: str = "serviq"
    metadata: dict[str, Any] = Field(default_factory=dict)