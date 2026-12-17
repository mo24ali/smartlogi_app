from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import Session

from app.modules.colis.models import Colis
from app.modules.livreurs.models import Livreur
from app.modules.zones.models import Zone


class LivreurRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, livreur_id: int) -> Livreur | None:
        stmt = select(Livreur).where(Livreur.id == livreur_id)
        return self.db.scalar(stmt)

    def zone_exists(self, zone_id: int) -> bool:
        stmt = select(func.count()).select_from(Zone).where(Zone.id == zone_id)
        return (self.db.scalar(stmt) or 0) > 0

    def list_paginated(
        self,
        page: int,
        size: int,
        id_zone: int | None = None,
        search: str | None = None,
        sort_by: str = "id",
        sort_dir: str = "asc",
    ) -> tuple[list[Livreur], int]:
        allowed_sort_columns = {
            "id": Livreur.id,
            "nom": Livreur.nom,
            "prenom": Livreur.prenom,
            "vehicule": Livreur.vehicule,
            "id_zone": Livreur.id_zone,
        }
        column = allowed_sort_columns.get(sort_by, Livreur.id)
        order_clause = desc(column) if sort_dir.lower() == "desc" else asc(column)

        stmt = select(Livreur)
        if id_zone is not None:
            stmt = stmt.where(Livreur.id_zone == id_zone)

        if search and search.strip():
            pattern = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(
                    Livreur.nom.ilike(pattern),
                    Livreur.prenom.ilike(pattern),
                    Livreur.telephone.ilike(pattern),
                    Livreur.vehicule.ilike(pattern),
                )
            )

        total_stmt = select(func.count()).select_from(stmt.subquery())
        total = self.db.scalar(total_stmt) or 0

        items_stmt = stmt.order_by(order_clause).offset((page - 1) * size).limit(size)
        items = list(self.db.scalars(items_stmt).all())
        return items, total

    def create(
        self,
        nom: str,
        prenom: str,
        telephone: str,
        vehicule: str,
        id_zone: int,
    ) -> Livreur:
        livreur = Livreur(
            nom=nom,
            prenom=prenom,
            telephone=telephone,
            vehicule=vehicule,
            id_zone=id_zone,
        )
        self.db.add(livreur)
        self.db.commit()
        self.db.refresh(livreur)
        return livreur

    def update(
        self,
        livreur: Livreur,
        nom: str | None = None,
        prenom: str | None = None,
        telephone: str | None = None,
        vehicule: str | None = None,
        id_zone: int | None = None,
    ) -> Livreur:
        if nom is not None:
            livreur.nom = nom
        if prenom is not None:
            livreur.prenom = prenom
        if telephone is not None:
            livreur.telephone = telephone
        if vehicule is not None:
            livreur.vehicule = vehicule
        if id_zone is not None:
            livreur.id_zone = id_zone
        self.db.commit()
        self.db.refresh(livreur)
        return livreur

    def delete(self, livreur: Livreur) -> None:
        self.db.delete(livreur)
        self.db.commit()

    def has_linked_colis(self, livreur_id: int) -> bool:
        count = self.db.scalar(
            select(func.count()).select_from(Colis).where(Colis.idlivreur == livreur_id)
        ) or 0
        return count > 0