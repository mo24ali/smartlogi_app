from sqlalchemy.orm import Session

from app.core.dependencies import ForbiddenException
from app.core.exceptions import BusinessRuleException, NotFoundException
from app.modules.auth.models import UserRole, Utilisateur
from app.core.logging import get_logger
from app.modules.colis._mapper import (
    to_colis_list_response,
    to_colis_response,
    to_historique_response,
)
from app.modules.colis.enums import PrioriteColis, StatutColis
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import (
    ColisAssignLivreurRequest,
    ColisCreate,
    ColisListResponse,
    ColisResponse,
    ColisStatusUpdateRequest,
    ColisUpdate,
    HistoriqueLivraisonResponse,
)

logger = get_logger(__name__)

ALLOWED_TRANSITIONS: dict[StatutColis, set[StatutColis]] = {
    StatutColis.CREE: {StatutColis.COLLECTE},
    StatutColis.COLLECTE: {StatutColis.EN_STOCK},
    StatutColis.EN_STOCK: {StatutColis.EN_TRANSIT},
    StatutColis.EN_TRANSIT: {StatutColis.LIVRE},
    StatutColis.LIVRE: set(),
}


class ColisService:
    def __init__(self, db: Session) -> None:
        self.repo = ColisRepository(db)

    def _validate_zone_and_driver(self, zone_id: int, livreur_id: int | None) -> None:
        if not self.repo.zone_exists(zone_id):
            raise NotFoundException(f"Zone {zone_id} introuvable")

        if livreur_id is not None:
            livreur = self.repo.get_livreur_by_id(livreur_id)
            if livreur is None:
                raise NotFoundException(f"Livreur {livreur_id} introuvable")
            if livreur.id_zone != zone_id:
                raise BusinessRuleException(
                    f"Le livreur {livreur_id} (zone {livreur.id_zone}) ne correspond pas a la zone {zone_id} du colis"
                )

    def _check_owner(self, colis, user: Utilisateur) -> None:
        if user.role == UserRole.CLIENT_EXPEDITEUR and user.client_expediteur_id != colis.idclientexpediteur:
            raise ForbiddenException()
        if user.role == UserRole.LIVREUR and (user.livreur_id is None or user.livreur_id != colis.idlivreur):
            raise ForbiddenException()

    def create_colis(self, payload: ColisCreate, current_user: Utilisateur | None = None) -> ColisResponse:
        if current_user and current_user.role == UserRole.CLIENT_EXPEDITEUR:
            if current_user.client_expediteur_id is None:
                raise ForbiddenException()
            payload.idclientexpediteur = current_user.client_expediteur_id
        if not self.repo.expediteur_exists(payload.idclientexpediteur):
            raise NotFoundException(
                f"Client expediteur {payload.idclientexpediteur} introuvable"
            )
        if not self.repo.destinataire_exists(payload.iddestinataire):
            raise NotFoundException(f"Destinataire {payload.iddestinataire} introuvable")

        self._validate_zone_and_driver(payload.idzone, payload.idlivreur)

        colis = self.repo.create_with_history(
            description=payload.description.strip(),
            poids=payload.poids,
            priorite=payload.priorite,
            villedestination=payload.villedestination.strip(),
            idclientexpediteur=payload.idclientexpediteur,
            iddestinataire=payload.iddestinataire,
            idzone=payload.idzone,
            idlivreur=payload.idlivreur,
            cheminpreuvelivraison=(
                payload.cheminpreuvelivraison.strip()
                if payload.cheminpreuvelivraison is not None
                else None
            ),
            commentaire=(
                payload.commentaire_initial.strip()
                if payload.commentaire_initial is not None
                else None
            ),
        )
        logger.info(
            "Colis cree avec historique : id=%s statut=%s idzone=%s idlivreur=%s",
            colis.id,
            colis.statut.value,
            colis.idzone,
            colis.idlivreur,
        )
        return to_colis_response(colis)

    def get_colis(self, colis_id: int, current_user: Utilisateur | None = None) -> ColisResponse:
        colis = self.repo.get_by_id(colis_id)
        if colis is None:
            raise NotFoundException(f"Colis {colis_id} introuvable")
        if current_user:
            self._check_owner(colis, current_user)
        return to_colis_response(colis)

    def list_colis(
        self,
        page: int = 1,
        size: int = 20,
        statut: StatutColis | None = None,
        idzone: int | None = None,
        villedestination: str | None = None,
        priorite: PrioriteColis | None = None,
        search: str | None = None,
        sort_by: str = "id",
        sort_dir: str = "desc",
        current_user: Utilisateur | None = None,
    ) -> ColisListResponse:
        items, total = self.repo.list_paginated(
            page=page,
            size=size,
            statut=statut,
            idzone=idzone,
            villedestination=villedestination,
            priorite=priorite,
            search=search,
            sort_by=sort_by,
            sort_dir=sort_dir,
            owner_client_id=(current_user.client_expediteur_id if current_user and current_user.role == UserRole.CLIENT_EXPEDITEUR else None),
            assigned_livreur_id=(current_user.livreur_id if current_user and current_user.role == UserRole.LIVREUR else None),
        )
        return to_colis_list_response(items=items, total=total, page=page, size=size)

    def update_colis(self, colis_id: int, payload: ColisUpdate, current_user: Utilisateur | None = None) -> ColisResponse:
        colis = self.repo.get_by_id(colis_id)
        if colis is None:
            raise NotFoundException(f"Colis {colis_id} introuvable")
        if current_user:
            self._check_owner(colis, current_user)

        updated = self.repo.update_metadata(
            colis=colis,
            description=payload.description.strip() if payload.description is not None else None,
            poids=payload.poids,
            priorite=payload.priorite,
            villedestination=(
                payload.villedestination.strip()
                if payload.villedestination is not None
                else None
            ),
            cheminpreuvelivraison=(
                payload.cheminpreuvelivraison.strip()
                if payload.cheminpreuvelivraison is not None
                else None
            ),
        )
        logger.info("Colis mis a jour : id=%s", updated.id)
        return to_colis_response(updated)

    def assign_livreur(
        self,
        colis_id: int,
        payload: ColisAssignLivreurRequest,
    ) -> ColisResponse:
        colis = self.repo.get_by_id(colis_id)
        if colis is None:
            raise NotFoundException(f"Colis {colis_id} introuvable")

        self._validate_zone_and_driver(colis.idzone, payload.idlivreur)

        updated = self.repo.assign_livreur(colis=colis, livreur_id=payload.idlivreur)
        logger.info(
            "Livreur affecte au colis : colis_id=%s livreur_id=%s idzone=%s",
            updated.id,
            updated.idlivreur,
            updated.idzone,
        )
        return to_colis_response(updated)

    def update_status(
        self,
        colis_id: int,
        payload: ColisStatusUpdateRequest,
        current_user: Utilisateur | None = None,
    ) -> ColisResponse:
        colis = self.repo.get_by_id(colis_id)
        if colis is None:
            raise NotFoundException(f"Colis {colis_id} introuvable")
        if current_user:
            self._check_owner(colis, current_user)

        allowed_next = ALLOWED_TRANSITIONS.get(colis.statut, set())
        if payload.statut not in allowed_next:
            raise BusinessRuleException(
                f"Transition de statut invalide : '{colis.statut.value}' -> '{payload.statut.value}'"
            )

        previous_statut = colis.statut.value if hasattr(colis.statut, "value") else colis.statut
        updated = self.repo.update_status_with_history(
            colis=colis,
            new_statut=payload.statut,
            commentaire=payload.commentaire.strip() if payload.commentaire is not None else None,
            cheminpreuvelivraison=(
                payload.cheminpreuvelivraison.strip()
                if payload.cheminpreuvelivraison is not None
                else None
            ),
        )
        new_statut = updated.statut.value if hasattr(updated.statut, "value") else updated.statut
        logger.info(
            "Transition statut colis : colis_id=%s ancien=%s nouveau=%s",
            updated.id,
            #previous_statut.value,
            #updated.statut.value,
            previous_statut,
            new_statut,
        )
        return to_colis_response(updated)

    def get_historique(self, colis_id: int, current_user: Utilisateur | None = None) -> list[HistoriqueLivraisonResponse]:
        colis = self.repo.get_by_id(colis_id)
        if colis is None:
            raise NotFoundException(f"Colis {colis_id} introuvable")
        if current_user:
            self._check_owner(colis, current_user)
        items = self.repo.get_historique(colis_id)
        return [to_historique_response(item) for item in items]

    def delete_colis(self, colis_id: int) -> None:
        colis = self.repo.get_by_id(colis_id)
        if colis is None:
            raise NotFoundException(f"Colis {colis_id} introuvable")
        self.repo.delete(colis)
        logger.info("Colis supprime : id=%s", colis_id)
