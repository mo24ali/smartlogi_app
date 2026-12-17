from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.colis.enums import PrioriteColis, StatutColis
from app.modules.colis.schemas import (
    ColisAssignLivreurRequest,
    ColisCreate,
    ColisListResponse,
    ColisResponse,
    ColisStatusUpdateRequest,
    ColisUpdate,
    HistoriqueLivraisonResponse,
)
from app.modules.colis.service import ColisService

router = APIRouter(prefix="/colis", tags=["Colis"])


def get_colis_service(db: Session = Depends(get_db)) -> ColisService:
    return ColisService(db)


@router.post("", response_model=ColisResponse, status_code=status.HTTP_201_CREATED)
def create_colis(
    payload: ColisCreate,
    service: ColisService = Depends(get_colis_service),
) -> ColisResponse:
    return service.create_colis(payload)


@router.get("", response_model=ColisListResponse)
def list_colis(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    statut: StatutColis | None = Query(default=None),
    idzone: int | None = Query(default=None, gt=0),
    villedestination: str | None = Query(default=None),
    priorite: PrioriteColis | None = Query(default=None),
    search: str | None = Query(default=None),
    sort_by: str = Query(
        default="id",
        pattern="^(id|poids|statut|priorite|villedestination|idzone|date_creation)$",
    ),
    sort_dir: str = Query(default="desc", pattern="^(asc|desc)$"),
    service: ColisService = Depends(get_colis_service),
) -> ColisListResponse:
    return service.list_colis(
        page=page,
        size=size,
        statut=statut,
        idzone=idzone,
        villedestination=villedestination,
        priorite=priorite,
        search=search,
        sort_by=sort_by,
        sort_dir=sort_dir,
    )


@router.get("/{colis_id}", response_model=ColisResponse)
def get_colis(
    colis_id: int,
    service: ColisService = Depends(get_colis_service),
) -> ColisResponse:
    return service.get_colis(colis_id)


@router.patch("/{colis_id}", response_model=ColisResponse)
def update_colis(
    colis_id: int,
    payload: ColisUpdate,
    service: ColisService = Depends(get_colis_service),
) -> ColisResponse:
    return service.update_colis(colis_id, payload)


@router.patch("/{colis_id}/livreur", response_model=ColisResponse)
def assign_livreur(
    colis_id: int,
    payload: ColisAssignLivreurRequest,
    service: ColisService = Depends(get_colis_service),
) -> ColisResponse:
    return service.assign_livreur(colis_id, payload)


@router.patch("/{colis_id}/statut", response_model=ColisResponse)
def update_status(
    colis_id: int,
    payload: ColisStatusUpdateRequest,
    service: ColisService = Depends(get_colis_service),
) -> ColisResponse:
    return service.update_status(colis_id, payload)


@router.get("/{colis_id}/historique", response_model=list[HistoriqueLivraisonResponse])
def get_historique(
    colis_id: int,
    service: ColisService = Depends(get_colis_service),
) -> list[HistoriqueLivraisonResponse]:
    return service.get_historique(colis_id)


@router.delete("/{colis_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_colis(
    colis_id: int,
    service: ColisService = Depends(get_colis_service),
) -> None:
    service.delete_colis(colis_id)