from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, NotFoundException
from app.core.logging import get_logger
from app.modules.clients._mapper import (
    to_destinataire_list_response,
    to_destinataire_response,
    to_expediteur_list_response,
    to_expediteur_response,
)
from app.modules.clients.repository import ClientRepository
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

logger = get_logger(__name__)


class ClientService:
    def __init__(self, db: Session) -> None:
        self.repo = ClientRepository(db)

    # --- ClientExpediteur ---

    def create_expediteur(self, payload: ClientExpediteurCreate) -> ClientExpediteurResponse:
        normalized_email = str(payload.email).strip().lower()
        if self.repo.get_expediteur_by_email(normalized_email) is not None:
            raise ConflictException(f"Un client expediteur avec l'email {normalized_email} existe deja")

        client = self.repo.create_expediteur(
            nom=payload.nom.strip(),
            prenom=payload.prenom.strip(),
            email=normalized_email,
            telephone=payload.telephone.strip(),
            adresse=payload.adresse.strip(),
        )
        logger.info("Client expediteur cree : id=%s email=%s", client.id, client.email)
        return to_expediteur_response(client)

    def get_expediteur(self, client_id: int) -> ClientExpediteurResponse:
        client = self.repo.get_expediteur_by_id(client_id)
        if client is None:
            raise NotFoundException(f"Client expediteur {client_id} introuvable")
        return to_expediteur_response(client)

    def list_expediteurs(
        self,
        page: int = 1,
        size: int = 20,
        search: str | None = None,
        sort_by: str = "id",
        sort_dir: str = "asc",
    ) -> ClientExpediteurListResponse:
        items, total = self.repo.list_expediteurs_paginated(
            page=page,
            size=size,
            search=search,
            sort_by=sort_by,
            sort_dir=sort_dir,
        )
        return to_expediteur_list_response(clients=items, total=total, page=page, size=size)

    def update_expediteur(
        self,
        client_id: int,
        payload: ClientExpediteurUpdate,
    ) -> ClientExpediteurResponse:
        client = self.repo.get_expediteur_by_id(client_id)
        if client is None:
            raise NotFoundException(f"Client expediteur {client_id} introuvable")

        normalized_email: str | None = None
        if payload.email is not None:
            normalized_email = str(payload.email).strip().lower()
            existing = self.repo.get_expediteur_by_email(normalized_email)
            if existing is not None and existing.id != client_id:
                raise ConflictException(
                    f"Un autre client expediteur utilise deja l'email {normalized_email}"
                )

        updated = self.repo.update_expediteur(
            client=client,
            nom=payload.nom.strip() if payload.nom is not None else None,
            prenom=payload.prenom.strip() if payload.prenom is not None else None,
            email=normalized_email,
            telephone=payload.telephone.strip() if payload.telephone is not None else None,
            adresse=payload.adresse.strip() if payload.adresse is not None else None,
        )
        logger.info("Client expediteur mis a jour : id=%s", updated.id)
        return to_expediteur_response(updated)

    def delete_expediteur(self, client_id: int) -> None:
        client = self.repo.get_expediteur_by_id(client_id)
        if client is None:
            raise NotFoundException(f"Client expediteur {client_id} introuvable")

        if self.repo.has_linked_expediteur_colis(client_id):
            raise ConflictException(
                f"Impossible de supprimer le client expediteur {client_id} : des colis y sont rattaches"
            )

        self.repo.delete_expediteur(client)
        logger.info("Client expediteur supprime : id=%s", client_id)

    # --- Destinataire ---

    def create_destinataire(self, payload: DestinataireCreate) -> DestinataireResponse:
        destinataire = self.repo.create_destinataire(
            nom=payload.nom.strip(),
            prenom=payload.prenom.strip(),
            email=str(payload.email).strip().lower(),
            telephone=payload.telephone.strip(),
            adresse=payload.adresse.strip(),
        )
        logger.info("Destinataire cree : id=%s", destinataire.id)
        return to_destinataire_response(destinataire)

    def get_destinataire(self, destinataire_id: int) -> DestinataireResponse:
        destinataire = self.repo.get_destinataire_by_id(destinataire_id)
        if destinataire is None:
            raise NotFoundException(f"Destinataire {destinataire_id} introuvable")
        return to_destinataire_response(destinataire)

    def list_destinataires(
        self,
        page: int = 1,
        size: int = 20,
        search: str | None = None,
        sort_by: str = "id",
        sort_dir: str = "asc",
    ) -> DestinataireListResponse:
        items, total = self.repo.list_destinataires_paginated(
            page=page,
            size=size,
            search=search,
            sort_by=sort_by,
            sort_dir=sort_dir,
        )
        return to_destinataire_list_response(
            destinataires=items,
            total=total,
            page=page,
            size=size,
        )

    def update_destinataire(
        self,
        destinataire_id: int,
        payload: DestinataireUpdate,
    ) -> DestinataireResponse:
        destinataire = self.repo.get_destinataire_by_id(destinataire_id)
        if destinataire is None:
            raise NotFoundException(f"Destinataire {destinataire_id} introuvable")

        updated = self.repo.update_destinataire(
            destinataire=destinataire,
            nom=payload.nom.strip() if payload.nom is not None else None,
            prenom=payload.prenom.strip() if payload.prenom is not None else None,
            email=str(payload.email).strip().lower() if payload.email is not None else None,
            telephone=payload.telephone.strip() if payload.telephone is not None else None,
            adresse=payload.adresse.strip() if payload.adresse is not None else None,
        )
        logger.info("Destinataire mis a jour : id=%s", updated.id)
        return to_destinataire_response(updated)

    def delete_destinataire(self, destinataire_id: int) -> None:
        destinataire = self.repo.get_destinataire_by_id(destinataire_id)
        if destinataire is None:
            raise NotFoundException(f"Destinataire {destinataire_id} introuvable")

        if self.repo.has_linked_destinataire_colis(destinataire_id):
            raise ConflictException(
                f"Impossible de supprimer le destinataire {destinataire_id} : des colis y sont rattaches"
            )

        self.repo.delete_destinataire(destinataire)
        logger.info("Destinataire supprime : id=%s", destinataire_id)