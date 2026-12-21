from sqlalchemy.orm import Session
from app.core.exceptions import ConflictException, NotFoundException
from app.core.logging import get_logger
from app.modules.zones._mapper import to_zone_list_response, to_zone_response
from app.modules.zones.models import Zone
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.schemas import ZoneCreate, ZoneUpdate, ZoneListResponse, ZoneResponse

logger = get_logger(__name__)


class ZoneService:
    def __init__(self, db: Session):
        self.repo = ZoneRepository(db)

    def create_zone(self, payload: ZoneCreate) -> ZoneResponse:
        zone = self.repo.create(
            nom=payload.nom.strip(),
            code_postal=payload.code_postal.strip(),
        )
        logger.info("Zone creee : id=%s nom=%s cp=%s", zone.id, zone.nom, zone.code_postal)
        return to_zone_response(zone)

    def get_zone(self, zone_id: int) -> ZoneResponse:
        zone = self.repo.get_by_id(zone_id)
        if zone is None:
            raise NotFoundException(f"Zone {zone_id} introuvable")
        return to_zone_response(zone)

    def list_zones(
        self,
        page: int = 1,
        size: int = 20,
        search: str | None = None,
        sort_by: str = "id",
        sort_dir: str = "asc",
    ) -> ZoneListResponse:
        zones, total = self.repo.list_paginated(
            page=page,
            size=size,
            search=search,
            sort_by=sort_by,
            sort_dir=sort_dir,
        )
        return to_zone_list_response(zones=zones, total=total, page=page, size=size)

    def update_zone(self, zone_id: int, payload: ZoneUpdate) -> ZoneResponse:
        zone = self.repo.get_by_id(zone_id)
        if zone is None:
            raise NotFoundException(f"Zone {zone_id} introuvable")

        updated = self.repo.update(
            zone=zone,
            nom=payload.nom.strip() if payload.nom is not None else None,
            code_postal=payload.code_postal.strip() if payload.code_postal is not None else None
        )

        logger.info("Zone mise a jour : id=%s", updated.id)
        return to_zone_response(updated)


    def delete_zone(self, zone_id: int) -> None:
        zone = self.repo.get_by_id(zone_id)
        if zone is None:
            raise NotFoundException(f"Zone {zone_id} introuvable")

        if self.repo.has_linked_records(zone_id):
            raise ConflictException(
                f"Impossible de supprimer la zone {zone_id} : des livreurs ou colis y sont rattaches"
            )

        self.repo.delete(zone)
        logger.info("Zone supprimee : id=%s", zone_id)