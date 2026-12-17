from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ClientExpediteurCreate(BaseModel):
    nom: str = Field(..., min_length=2, max_length=100)
    prenom: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    telephone: str = Field(..., min_length=6, max_length=30)
    adresse: str = Field(..., min_length=3, max_length=255)


class ClientExpediteurUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=2, max_length=100)
    prenom: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    telephone: str | None = Field(default=None, min_length=6, max_length=30)
    adresse: str | None = Field(default=None, min_length=3, max_length=255)


class ClientExpediteurResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nom: str
    prenom: str
    email: EmailStr
    telephone: str
    adresse: str


class ClientExpediteurListResponse(BaseModel):
    items: list[ClientExpediteurResponse]
    total: int
    page: int
    size: int
    pages: int


class DestinataireCreate(BaseModel):
    nom: str = Field(..., min_length=2, max_length=100)
    prenom: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    telephone: str = Field(..., min_length=6, max_length=30)
    adresse: str = Field(..., min_length=3, max_length=255)


class DestinataireUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=2, max_length=100)
    prenom: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    telephone: str | None = Field(default=None, min_length=6, max_length=30)
    adresse: str | None = Field(default=None, min_length=3, max_length=255)


class DestinataireResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nom: str
    prenom: str
    email: EmailStr
    telephone: str
    adresse: str


class DestinataireListResponse(BaseModel):
    items: list[DestinataireResponse]
    total: int
    page: int
    size: int
    pages: int