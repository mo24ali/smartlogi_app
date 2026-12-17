from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.modules.colis.enums import PrioriteColis, StatutColis


class ColisCreate(BaseModel):
    description: str = Field(..., min_length=2, max_length=255)
    poids: float = Field(..., gt=0)
    priorite: PrioriteColis = Field(default=PrioriteColis.NORMALE)
    villedestination: str = Field(..., min_length=2, max_length=120)
    idclientexpediteur: int = Field(..., gt=0)
    iddestinataire: int = Field(..., gt=0)
    idzone: int = Field(..., gt=0)
    idlivreur: int | None = Field(default=None, gt=0)
    cheminpreuvelivraison: str | None = Field(default=None, max_length=500)
    commentaire_initial: str | None = Field(default=None, max_length=1000)


class ColisUpdate(BaseModel):
    description: str | None = Field(default=None, min_length=2, max_length=255)
    poids: float | None = Field(default=None, gt=0)
    priorite: PrioriteColis | None = None
    villedestination: str | None = Field(default=None, min_length=2, max_length=120)
    cheminpreuvelivraison: str | None = Field(default=None, max_length=500)


class ColisAssignLivreurRequest(BaseModel):
    idlivreur: int = Field(..., gt=0)
    commentaire: str | None = Field(default=None, max_length=1000)


class ColisStatusUpdateRequest(BaseModel):
    statut: StatutColis
    commentaire: str | None = Field(default=None, max_length=1000)
    cheminpreuvelivraison: str | None = Field(default=None, max_length=500)


class HistoriqueLivraisonResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    idcolis: int
    statut: StatutColis
    datechangement: datetime
    commentaire: str | None


class ColisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    description: str
    poids: float
    statut: StatutColis
    priorite: PrioriteColis
    villedestination: str
    idlivreur: int | None
    idclientexpediteur: int
    iddestinataire: int
    idzone: int
    cheminpreuvelivraison: str | None
    date_creation: datetime
    historiques: list[HistoriqueLivraisonResponse] = []


class ColisListResponse(BaseModel):
    items: list[ColisResponse]
    total: int
    page: int
    size: int
    pages: int