from pydantic import BaseModel, ConfigDict, Field

class ZoneCreate(BaseModel):
    nom: str = Field(..., min_length=2, max_length=120)
    code_postal: str = Field(..., min_length=2, max_length=20)


class ZoneUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=2, max_length=120)
    code_postal: str | None = Field(default=None, min_length=2, max_length=20)


class ZoneResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nom: str
    code_postal: str


class ZoneListResponse(BaseModel):
    items: list[ZoneResponse]
    total: int
    page: int
    size: int
    pages: int