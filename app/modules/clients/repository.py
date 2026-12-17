from sqlalchemy import asc, desc, func, or_, select
from sqlalchemy.orm import Session

from app.modules.clients.models import ClientExpediteur, Destinataire
from app.modules.colis.models import Colis


class ClientRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    # --- ClientExpediteur ---

    def get_expediteur_by_id(self, client_id: int) -> ClientExpediteur | None:
        stmt = select(ClientExpediteur).where(ClientExpediteur.id == client_id)
        return self.db.scalar(stmt)

    def get_expediteur_by_email(self, email: str) -> ClientExpediteur | None:
        stmt = select(ClientExpediteur).where(func.lower(ClientExpediteur.email) == email.lower())
        return self.db.scalar(stmt)

    def list_expediteurs_paginated(
        self,
        page: int,
        size: int,
        search: str | None = None,
        sort_by: str = "id",
        sort_dir: str = "asc",
    ) -> tuple[list[ClientExpediteur], int]:
        allowed_sort_columns = {
            "id": ClientExpediteur.id,
            "nom": ClientExpediteur.nom,
            "prenom": ClientExpediteur.prenom,
            "email": ClientExpediteur.email,
        }
        column = allowed_sort_columns.get(sort_by, ClientExpediteur.id)
        order_clause = desc(column) if sort_dir.lower() == "desc" else asc(column)

        stmt = select(ClientExpediteur)
        if search and search.strip():
            pattern = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(
                    ClientExpediteur.nom.ilike(pattern),
                    ClientExpediteur.prenom.ilike(pattern),
                    ClientExpediteur.email.ilike(pattern),
                    ClientExpediteur.telephone.ilike(pattern),
                    ClientExpediteur.adresse.ilike(pattern),
                )
            )

        total_stmt = select(func.count()).select_from(stmt.subquery())
        total = self.db.scalar(total_stmt) or 0

        items_stmt = stmt.order_by(order_clause).offset((page - 1) * size).limit(size)
        items = list(self.db.scalars(items_stmt).all())
        return items, total

    def create_expediteur(
        self,
        nom: str,
        prenom: str,
        email: str,
        telephone: str,
        adresse: str,
    ) -> ClientExpediteur:
        client = ClientExpediteur(
            nom=nom,
            prenom=prenom,
            email=email,
            telephone=telephone,
            adresse=adresse,
        )
        self.db.add(client)
        self.db.commit()
        self.db.refresh(client)
        return client

    def update_expediteur(
        self,
        client: ClientExpediteur,
        nom: str | None = None,
        prenom: str | None = None,
        email: str | None = None,
        telephone: str | None = None,
        adresse: str | None = None,
    ) -> ClientExpediteur:
        if nom is not None:
            client.nom = nom
        if prenom is not None:
            client.prenom = prenom
        if email is not None:
            client.email = email
        if telephone is not None:
            client.telephone = telephone
        if adresse is not None:
            client.adresse = adresse
        self.db.commit()
        self.db.refresh(client)
        return client

    def delete_expediteur(self, client: ClientExpediteur) -> None:
        self.db.delete(client)
        self.db.commit()

    def has_linked_expediteur_colis(self, client_id: int) -> bool:
        count = self.db.scalar(
            select(func.count()).select_from(Colis).where(Colis.idclientexpediteur == client_id)
        ) or 0
        return count > 0

    # --- Destinataire ---

    def get_destinataire_by_id(self, destinataire_id: int) -> Destinataire | None:
        stmt = select(Destinataire).where(Destinataire.id == destinataire_id)
        return self.db.scalar(stmt)

    def list_destinataires_paginated(
        self,
        page: int,
        size: int,
        search: str | None = None,
        sort_by: str = "id",
        sort_dir: str = "asc",
    ) -> tuple[list[Destinataire], int]:
        allowed_sort_columns = {
            "id": Destinataire.id,
            "nom": Destinataire.nom,
            "prenom": Destinataire.prenom,
            "email": Destinataire.email,
        }
        column = allowed_sort_columns.get(sort_by, Destinataire.id)
        order_clause = desc(column) if sort_dir.lower() == "desc" else asc(column)

        stmt = select(Destinataire)
        if search and search.strip():
            pattern = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(
                    Destinataire.nom.ilike(pattern),
                    Destinataire.prenom.ilike(pattern),
                    Destinataire.email.ilike(pattern),
                    Destinataire.telephone.ilike(pattern),
                    Destinataire.adresse.ilike(pattern),
                )
            )

        total_stmt = select(func.count()).select_from(stmt.subquery())
        total = self.db.scalar(total_stmt) or 0

        items_stmt = stmt.order_by(order_clause).offset((page - 1) * size).limit(size)
        items = list(self.db.scalars(items_stmt).all())
        return items, total

    def create_destinataire(
        self,
        nom: str,
        prenom: str,
        email: str,
        telephone: str,
        adresse: str,
    ) -> Destinataire:
        destinataire = Destinataire(
            nom=nom,
            prenom=prenom,
            email=email,
            telephone=telephone,
            adresse=adresse,
        )
        self.db.add(destinataire)
        self.db.commit()
        self.db.refresh(destinataire)
        return destinataire

    def update_destinataire(
        self,
        destinataire: Destinataire,
        nom: str | None = None,
        prenom: str | None = None,
        email: str | None = None,
        telephone: str | None = None,
        adresse: str | None = None,
    ) -> Destinataire:
        if nom is not None:
            destinataire.nom = nom
        if prenom is not None:
            destinataire.prenom = prenom
        if email is not None:
            destinataire.email = email
        if telephone is not None:
            destinataire.telephone = telephone
        if adresse is not None:
            destinataire.adresse = adresse
        self.db.commit()
        self.db.refresh(destinataire)
        return destinataire

    def delete_destinataire(self, destinataire: Destinataire) -> None:
        self.db.delete(destinataire)
        self.db.commit()

    def has_linked_destinataire_colis(self, destinataire_id: int) -> bool:
        count = self.db.scalar(
            select(func.count()).select_from(Colis).where(Colis.iddestinataire == destinataire_id)
        ) or 0
        return count > 0