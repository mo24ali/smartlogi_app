from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import Session

from app.modules.colis.models import Colis
from app.modules.livreurs.models import Livreur
from app.modules.zones.models import Zone


class ZoneRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, zone_id: int) -> Zone | None:
        stmt = select(Zone).where(Zone.id == zone_id)
        return self.db.scalar(stmt)

    def list_paginated(
        self,
        page: int,
        size: int,
        search: str | None = None,
        sort_by: str = "id",
        sort_dir: str = "asc",
    ) -> tuple[list[Zone], int]:
        allowed_sort_columns = {
            "id": Zone.id,
            "nom": Zone.nom,
            "code_postal": Zone.code_postal,
        }
        column = allowed_sort_columns.get(sort_by, Zone.id)
        order_clause = desc(column) if sort_dir.lower() == "desc" else asc(column)

        stmt = select(Zone)
        if search and search.strip():
            pattern = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(
                    Zone.nom.ilike(pattern),
                    Zone.code_postal.ilike(pattern),
                )
            )

        total_stmt = select(func.count()).select_from(stmt.subquery())
        total = self.db.scalar(total_stmt) or 0

        items_stmt = stmt.order_by(order_clause).offset((page - 1) * size).limit(size)
        items = list(self.db.scalars(items_stmt).all())
        return items, total

    def create(self, nom: str, code_postal: str) -> Zone:
        zone = Zone(nom=nom, code_postal=code_postal)
        self.db.add(zone)
        self.db.commit()
        self.db.refresh(zone)
        return zone

    def update(
        self,
        zone: Zone,
        nom: str | None = None,
        code_postal: str | None = None,
    ) -> Zone:
        if nom is not None:
            zone.nom = nom
        if code_postal is not None:
            zone.code_postal = code_postal
        self.db.commit()
        self.db.refresh(zone)
        return zone

    def delete(self, zone: Zone) -> None:
        self.db.delete(zone)
        self.db.commit()

    def has_linked_records(self, zone_id: int) -> bool:
        livreurs_count = self.db.scalar(
            select(func.count()).select_from(Livreur).where(Livreur.id_zone == zone_id)
        ) or 0
        colis_count = self.db.scalar(
            select(func.count()).select_from(Colis).where(Colis.idzone == zone_id)
        ) or 0
        return (livreurs_count + colis_count) > 0
