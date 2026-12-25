from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.modules.auth.models import UserRole
from app.modules.livreurs.schemas import (
    LivreurCreate,
    LivreurListResponse,
    LivreurResponse,
    LivreurUpdate,
)
from app.modules.livreurs.service import LivreurService

router = APIRouter(
    prefix="/livreurs",
    tags=["Livreurs"],
    dependencies=[Depends(require_roles(UserRole.GESTIONAIRE))],
)


def get_livreur_service(db: Session = Depends(get_db)) -> LivreurService:
    return LivreurService(db)


@router.post("", response_model=LivreurResponse, status_code=status.HTTP_201_CREATED)
def create_livreur(
    payload: LivreurCreate,
    service: LivreurService = Depends(get_livreur_service),
) -> LivreurResponse:
    return service.create_livreur(payload)


@router.get("", response_model=LivreurListResponse)
def list_livreurs(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    id_zone: int | None = Query(default=None, gt=0),
    search: str | None = Query(default=None),
    sort_by: str = Query(default="id", pattern="^(id|nom|prenom|vehicule|id_zone)$"),
    sort_dir: str = Query(default="asc", pattern="^(asc|desc)$"),
    service: LivreurService = Depends(get_livreur_service),
) -> LivreurListResponse:
    return service.list_livreurs(
        page=page,
        size=size,
        id_zone=id_zone,
        search=search,
        sort_by=sort_by,
        sort_dir=sort_dir,
    )


@router.get("/{livreur_id}", response_model=LivreurResponse)
def get_livreur(
    livreur_id: int,
    service: LivreurService = Depends(get_livreur_service),
) -> LivreurResponse:
    return service.get_livreur(livreur_id)


@router.patch("/{livreur_id}", response_model=LivreurResponse)
def update_livreur(
    livreur_id: int,
    payload: LivreurUpdate,
    service: LivreurService = Depends(get_livreur_service),
) -> LivreurResponse:
    return service.update_livreur(livreur_id, payload)


@router.delete("/{livreur_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_livreur(
    livreur_id: int,
    service: LivreurService = Depends(get_livreur_service),
) -> None:
    service.delete_livreur(livreur_id)
