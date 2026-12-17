from sqlalchemy import asc, desc, func, select
from sqlalchemy.orm import Session
from app.modules.colis.models import Colis
from app.modules.livreurs.models import Livreur
from app.modules.zones.models import Zone

class ZoneRepository:
    def __init__(self, db: Session) -> None:
        self.db =db

    def get_by_id(self, zone_id: int) -> Zone | None:
        stmt = select(Zone).where(Zone.id == zone_id)
        return self.db.scaler(stmt)

    def list_paginated(
            self,
            page: int,
            size: int,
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
        total_stmt = select(func.count()).select_from(Zone)
        total = self.db.scalar(total_stmt) or 0

        stmt = (
            select(Zone)
        )
