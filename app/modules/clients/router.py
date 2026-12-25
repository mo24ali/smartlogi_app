from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_roles
from app.modules.auth.models import UserRole
from app.modules.clients.schemas import (
    ClientExpediteurCreate,
    ClientExpediteurListResponse,
    ClientExpediteurResponse,
    ClientExpediteurUpdate,
    DestinataireCreate,
    DestinataireListResponse,
    DestinataireResponse,
    DestinataireUpdate,
)
from app.modules.clients.service import ClientService

router = APIRouter(
    prefix="/clients",
    tags=["Clients"],
    dependencies=[Depends(require_roles(UserRole.GESTIONAIRE))],
)


def get_client_service(db: Session = Depends(get_db)) -> ClientService:
    return ClientService(db)


# --- Expediteurs ---


@router.post(
    "/expediteurs",
    response_model=ClientExpediteurResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_expediteur(
    payload: ClientExpediteurCreate,
    service: ClientService = Depends(get_client_service),
) -> ClientExpediteurResponse:
    return service.create_expediteur(payload)


@router.get("/expediteurs", response_model=ClientExpediteurListResponse)
def list_expediteurs(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None),
    sort_by: str = Query(default="id", pattern="^(id|nom|prenom|email)$"),
    sort_dir: str = Query(default="asc", pattern="^(asc|desc)$"),
    service: ClientService = Depends(get_client_service),
) -> ClientExpediteurListResponse:
    return service.list_expediteurs(
        page=page,
        size=size,
        search=search,
        sort_by=sort_by,
        sort_dir=sort_dir,
    )


@router.get("/expediteurs/{client_id}", response_model=ClientExpediteurResponse)
def get_expediteur(
    client_id: int,
    service: ClientService = Depends(get_client_service),
) -> ClientExpediteurResponse:
    return service.get_expediteur(client_id)


@router.patch("/expediteurs/{client_id}", response_model=ClientExpediteurResponse)
def update_expediteur(
    client_id: int,
    payload: ClientExpediteurUpdate,
    service: ClientService = Depends(get_client_service),
) -> ClientExpediteurResponse:
    return service.update_expediteur(client_id, payload)


@router.delete("/expediteurs/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_expediteur(
    client_id: int,
    service: ClientService = Depends(get_client_service),
) -> None:
    service.delete_expediteur(client_id)


# --- Destinataires ---


@router.post(
    "/destinataires",
    response_model=DestinataireResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_destinataire(
    payload: DestinataireCreate,
    service: ClientService = Depends(get_client_service),
) -> DestinataireResponse:
    return service.create_destinataire(payload)


@router.get("/destinataires", response_model=DestinataireListResponse)
def list_destinataires(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None),
    sort_by: str = Query(default="id", pattern="^(id|nom|prenom|email)$"),
    sort_dir: str = Query(default="asc", pattern="^(asc|desc)$"),
    service: ClientService = Depends(get_client_service),
) -> DestinataireListResponse:
    return service.list_destinataires(
        page=page,
        size=size,
        search=search,
        sort_by=sort_by,
        sort_dir=sort_dir,
    )


@router.get("/destinataires/{destinataire_id}", response_model=DestinataireResponse)
def get_destinataire(
    destinataire_id: int,
    service: ClientService = Depends(get_client_service),
) -> DestinataireResponse:
    return service.get_destinataire(destinataire_id)


@router.patch("/destinataires/{destinataire_id}", response_model=DestinataireResponse)
def update_destinataire(
    destinataire_id: int,
    payload: DestinataireUpdate,
    service: ClientService = Depends(get_client_service),
) -> DestinataireResponse:
    return service.update_destinataire(destinataire_id, payload)


@router.delete("/destinataires/{destinataire_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_destinataire(
    destinataire_id: int,
    service: ClientService = Depends(get_client_service),
) -> None:
    service.delete_destinataire(destinataire_id)
