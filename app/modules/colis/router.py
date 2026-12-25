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
from app.modules.auth.models import UserRole
from app.core.dependencies import get_current_user, require_roles
from app.modules.auth.models import Utilisateur
from app.modules.colis.service import ColisService
from datetime import datetime
from pydantic import BaseModel
router = APIRouter(prefix="/colis", tags=["Colis"])
public_router = APIRouter(tags=["Public tracking"])



class PublicColisStatusResponse(BaseModel):
    id: int
    statut: str
    ville_destination: str
    updated_at: datetime


def get_colis_service(db: Session = Depends(get_db)) -> ColisService:
    return ColisService(db)


@public_router.get("/public/colis/{colis_id}/statut", response_model=PublicColisStatusResponse)
def get_public_colis_status(
    colis_id: int,
    service: ColisService = Depends(get_colis_service),
) -> PublicColisStatusResponse:
    colis = service.repo.get_by_id(colis_id)
    if colis is None:
        from app.core.exceptions import NotFoundException
        raise NotFoundException(f"Colis {colis_id} introuvable")
    statut = colis.statut.value if hasattr(colis.statut, "value") else colis.statut
    return PublicColisStatusResponse(
        id=colis.id,
        statut=statut,
        ville_destination=colis.villedestination,
        updated_at=colis.updated_at,
    )


@router.post(
    "",
    response_model=ColisResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.GESTIONAIRE, UserRole.CLIENT_EXPEDITEUR))],
)
def create_colis(
    payload: ColisCreate,
    service: ColisService = Depends(get_colis_service),
    current_user: Utilisateur = Depends(get_current_user),
) -> ColisResponse:
    return service.create_colis(payload, current_user)


@router.get("", response_model=ColisListResponse,dependencies=[Depends(require_roles(UserRole.GESTIONAIRE, UserRole.LIVREUR, UserRole.CLIENT_EXPEDITEUR))])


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
    current_user: Utilisateur = Depends(get_current_user),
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
        current_user=current_user,
    )


@router.get(
    "/{colis_id}",
    response_model=ColisResponse,
    dependencies=[Depends(require_roles(UserRole.GESTIONAIRE, UserRole.LIVREUR, UserRole.CLIENT_EXPEDITEUR))],
)
def get_colis(
    colis_id: int,
    service: ColisService = Depends(get_colis_service),
    current_user: Utilisateur = Depends(get_current_user),
) -> ColisResponse:
    return service.get_colis(colis_id, current_user)


@router.patch(
    "/{colis_id}",
    response_model=ColisResponse,
    dependencies=[Depends(require_roles(UserRole.GESTIONAIRE, UserRole.CLIENT_EXPEDITEUR))],
)
def update_colis(
    colis_id: int,
    payload: ColisUpdate,
    service: ColisService = Depends(get_colis_service),
    current_user: Utilisateur = Depends(get_current_user),
) -> ColisResponse:
    return service.update_colis(colis_id, payload, current_user)


@router.patch(
    "/{colis_id}/livreur",
    response_model=ColisResponse,
    dependencies=[Depends(require_roles(UserRole.GESTIONAIRE))],
)
@router.patch(
    "/{colis_id}/assign",
    response_model=ColisResponse,
    dependencies=[Depends(require_roles(UserRole.GESTIONAIRE))],
)
def assign_livreur(
    colis_id: int,
    payload: ColisAssignLivreurRequest,
    service: ColisService = Depends(get_colis_service),
) -> ColisResponse:
    return service.assign_livreur(colis_id, payload)


@router.patch(
    "/{colis_id}/statut",
    response_model=ColisResponse,
    dependencies=[Depends(require_roles(UserRole.GESTIONAIRE, UserRole.LIVREUR))],
)
def update_status(
    colis_id: int,
    payload: ColisStatusUpdateRequest,
    service: ColisService = Depends(get_colis_service),
    current_user: Utilisateur = Depends(get_current_user),
) -> ColisResponse:
    return service.update_status(colis_id, payload, current_user)


@router.get(
    "/{colis_id}/historique",
    response_model=list[HistoriqueLivraisonResponse],
    dependencies=[Depends(require_roles(UserRole.GESTIONAIRE, UserRole.LIVREUR, UserRole.CLIENT_EXPEDITEUR))],
)
def get_historique(
    colis_id: int,
    service: ColisService = Depends(get_colis_service),
    current_user: Utilisateur = Depends(get_current_user),
) -> list[HistoriqueLivraisonResponse]:
    return service.get_historique(colis_id, current_user)


@router.delete(
    "/{colis_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_roles(UserRole.GESTIONAIRE))],
)
def delete_colis(
    colis_id: int,
    service: ColisService = Depends(get_colis_service),
) -> None:
    service.delete_colis(colis_id)
