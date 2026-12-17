from pydantic import BaseModel, ConfigDict, Field


class LivreurCreate(BaseModel):
    nom: str = Field(..., min_length=2, max_length=100)
    prenom: str = Field(..., min_length=2, max_length=100)
    telephone: str = Field(..., min_length=6, max_length=30)
    vehicule: str = Field(..., min_length=2, max_length=80)
    id_zone: int = Field(..., gt=0)


class LivreurUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=2, max_length=100)
    prenom: str | None = Field(default=None, min_length=2, max_length=100)
    telephone: str | None = Field(default=None, min_length=6, max_length=30)
    vehicule: str | None = Field(default=None, min_length=2, max_length=80)
    id_zone: int | None = Field(default=None, gt=0)


class LivreurResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nom: str
    prenom: str
    telephone: str
    vehicule: str
    id_zone: int


class LivreurListResponse(BaseModel):
    items: list[LivreurResponse]
    total: int
    page: int
    size: int
    pages: int