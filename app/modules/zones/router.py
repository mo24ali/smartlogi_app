from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import require_roles
from app.modules.auth.models import UserRole
from app.modules.zones.schemas import ZoneCreate, ZoneUpdate, ZoneListResponse, ZoneResponse
from app.modules.zones.service import ZoneService

router = APIRouter(
    prefix="/zones",
    tags=["Zones"],
    dependencies=[Depends(require_roles(UserRole.GESTIONAIRE))],
)

def get_zone_service(db: Session = Depends(get_db)) -> ZoneService:
    return ZoneService(db)


@router.post("", response_model=ZoneResponse, status_code=status.HTTP_201_CREATED)
def create_zone(
    payload: ZoneCreate,
    service: ZoneService = Depends(get_zone_service),
) -> ZoneResponse:
    return service.create_zone(payload)


@router.get("", response_model=ZoneListResponse)
def list_zones(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None),
    sort_by: str = Query(default="id", pattern="^(id|nom|code_postal)$"),
    sort_dir: str = Query(default="asc", pattern="^(asc|desc)$"),
    service: ZoneService = Depends(get_zone_service),
) -> ZoneListResponse:
    return service.list_zones(
        page=page,
        size=size,
        search=search,
        sort_by=sort_by,
        sort_dir=sort_dir,
    )


@router.get("/{zone_id}", response_model=ZoneResponse)
def get_zone(
    zone_id: int,
    service: ZoneService = Depends(get_zone_service),
) -> ZoneResponse:
    return service.get_zone(zone_id)

@router.patch("/{zone_id}", response_model=ZoneResponse)
def update_zone(
    zone_id: int,
    payload: ZoneUpdate,
    service: ZoneService = Depends(get_zone_service),
) -> ZoneResponse:
    return service.update_zone(zone_id, payload)


@router.delete("/{zone_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_zone(
    zone_id: int,
    service: ZoneService = Depends(get_zone_service),
) -> None:
    service.delete_zone(zone_id)
