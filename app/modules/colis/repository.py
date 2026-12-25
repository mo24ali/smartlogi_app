from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.modules.clients.models import ClientExpediteur, Destinataire
from app.modules.colis.enums import PrioriteColis, StatutColis
from app.modules.colis.models import Colis, HistoriqueLivraison
from app.modules.livreurs.models import Livreur
from app.modules.zones.models import Zone


class ColisRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_id(self, colis_id: int) -> Colis | None:
        stmt = (
            select(Colis)
            .options(selectinload(Colis.historiques))
            .where(Colis.id == colis_id)
        )
        return self.db.scalar(stmt)

    def zone_exists(self, zone_id: int) -> bool:
        stmt = select(func.count()).select_from(Zone).where(Zone.id == zone_id)
        return (self.db.scalar(stmt) or 0) > 0

    def expediteur_exists(self, client_id: int) -> bool:
        stmt = (
            select(func.count())
            .select_from(ClientExpediteur)
            .where(ClientExpediteur.id == client_id)
        )
        return (self.db.scalar(stmt) or 0) > 0

    def destinataire_exists(self, destinataire_id: int) -> bool:
        stmt = (
            select(func.count())
            .select_from(Destinataire)
            .where(Destinataire.id == destinataire_id)
        )
        return (self.db.scalar(stmt) or 0) > 0

    def get_livreur_by_id(self, livreur_id: int) -> Livreur | None:
        stmt = select(Livreur).where(Livreur.id == livreur_id)
        return self.db.scalar(stmt)

    def list_paginated(
        self,
        page: int,
        size: int,
        statut: StatutColis | None = None,
        idzone: int | None = None,
        villedestination: str | None = None,
        priorite: PrioriteColis | None = None,
        search: str | None = None,
        sort_by: str = "id",
        sort_dir: str = "desc",
        owner_client_id: int | None = None,
        assigned_livreur_id: int | None = None,
    ) -> tuple[list[Colis], int]:
        allowed_sort_columns = {
            "id": Colis.id,
            "poids": Colis.poids,
            "statut": Colis.statut,
            "priorite": Colis.priorite,
            "villedestination": Colis.villedestination,
            "idzone": Colis.idzone,
            "date_creation": Colis.date_creation,
        }
        column = allowed_sort_columns.get(sort_by, Colis.id)
        order_clause = desc(column) if sort_dir.lower() == "desc" else asc(column)

        stmt = select(Colis).options(selectinload(Colis.historiques))

        if owner_client_id is not None:
            stmt = stmt.where(Colis.idclientexpediteur == owner_client_id)
        if assigned_livreur_id is not None:
            stmt = stmt.where(Colis.idlivreur == assigned_livreur_id)

        if statut is not None:
            stmt = stmt.where(Colis.statut == statut)
        if idzone is not None:
            stmt = stmt.where(Colis.idzone == idzone)
        if villedestination and villedestination.strip():
            stmt = stmt.where(Colis.villedestination.ilike(f"%{villedestination.strip()}%"))
        if priorite is not None:
            stmt = stmt.where(Colis.priorite == priorite)

        if search and search.strip():
            pattern = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(
                    Colis.description.ilike(pattern),
                    Colis.villedestination.ilike(pattern),
                )
            )

        total_stmt = select(func.count()).select_from(stmt.subquery())
        total = self.db.scalar(total_stmt) or 0

        items_stmt = stmt.order_by(order_clause).offset((page - 1) * size).limit(size)
        items = list(self.db.scalars(items_stmt).all())
        return items, total

    def create_with_history(
        self,
        description: str,
        poids: float,
        priorite: PrioriteColis,
        villedestination: str,
        idclientexpediteur: int,
        iddestinataire: int,
        idzone: int,
        idlivreur: int | None = None,
        cheminpreuvelivraison: str | None = None,
        commentaire: str | None = None,
    ) -> Colis:
        try:
            colis = Colis(
                description=description,
                poids=poids,
                statut=StatutColis.CREE,
                priorite=priorite,
                villedestination=villedestination,
                idclientexpediteur=idclientexpediteur,
                iddestinataire=iddestinataire,
                idzone=idzone,
                idlivreur=idlivreur,
                cheminpreuvelivraison=cheminpreuvelivraison,
            )
            self.db.add(colis)
            self.db.flush()

            historique = HistoriqueLivraison(
                idcolis=colis.id,
                statut=StatutColis.CREE,
                commentaire=commentaire or "Colis cree dans le systeme",
            )
            self.db.add(historique)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        created = self.get_by_id(colis.id)
        return created if created is not None else colis

    def update_metadata(
        self,
        colis: Colis,
        description: str | None = None,
        poids: float | None = None,
        priorite: PrioriteColis | None = None,
        villedestination: str | None = None,
        cheminpreuvelivraison: str | None = None,
    ) -> Colis:
        if description is not None:
            colis.description = description
        if poids is not None:
            colis.poids = poids
        if priorite is not None:
            colis.priorite = priorite
        if villedestination is not None:
            colis.villedestination = villedestination
        if cheminpreuvelivraison is not None:
            colis.cheminpreuvelivraison = cheminpreuvelivraison

        self.db.commit()
        refreshed = self.get_by_id(colis.id)
        return refreshed if refreshed is not None else colis

    def assign_livreur(self, colis: Colis, livreur_id: int) -> Colis:
        colis.idlivreur = livreur_id
        self.db.commit()
        refreshed = self.get_by_id(colis.id)
        return refreshed if refreshed is not None else colis

    def update_status_with_history(
        self,
        colis: Colis,
        new_statut: StatutColis,
        commentaire: str | None = None,
        cheminpreuvelivraison: str | None = None,
    ) -> Colis:
        try:
            colis.statut = new_statut
            if cheminpreuvelivraison is not None:
                colis.cheminpreuvelivraison = cheminpreuvelivraison

            historique = HistoriqueLivraison(
                idcolis=colis.id,
                statut=new_statut,
                commentaire=commentaire or f"Transition vers le statut '{new_statut.value}'",
            )
            self.db.add(historique)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        refreshed = self.get_by_id(colis.id)
        return refreshed if refreshed is not None else colis

    def get_historique(self, colis_id: int) -> list[HistoriqueLivraison]:
        stmt = (
            select(HistoriqueLivraison)
            .where(HistoriqueLivraison.idcolis == colis_id)
            .order_by(HistoriqueLivraison.datechangement.asc(), HistoriqueLivraison.id.asc())
        )
        return list(self.db.scalars(stmt).all())

    def delete(self, colis: Colis) -> None:
        self.db.delete(colis)
        self.db.commit()
