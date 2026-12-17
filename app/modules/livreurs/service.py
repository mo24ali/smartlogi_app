from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, NotFoundException
from app.core.logging import get_logger
from app.modules.livreurs._mapper import to_livreur_list_response, to_livreur_response
from app.modules.livreurs.repository import LivreurRepository
from app.modules.livreurs.schemas import (
    LivreurCreate,
    LivreurListResponse,
    LivreurResponse,
    LivreurUpdate,
)

logger = get_logger(__name__)


class LivreurService:
    def __init__(self, db: Session) -> None:
        self.repo = LivreurRepository(db)

    def create_livreur(self, payload: LivreurCreate) -> LivreurResponse:
        if not self.repo.zone_exists(payload.id_zone):
            raise NotFoundException(f"Zone {payload.id_zone} introuvable")

        livreur = self.repo.create(
            nom=payload.nom.strip(),
            prenom=payload.prenom.strip(),
            telephone=payload.telephone.strip(),
            vehicule=payload.vehicule.strip(),
            id_zone=payload.id_zone,
        )
        logger.info("Livreur cree : id=%s id_zone=%s", livreur.id, livreur.id_zone)
        return to_livreur_response(livreur)

    def get_livreur(self, livreur_id: int) -> LivreurResponse:
        livreur = self.repo.get_by_id(livreur_id)
        if livreur is None:
            raise NotFoundException(f"Livreur {livreur_id} introuvable")
        return to_livreur_response(livreur)

    def list_livreurs(
        self,
        page: int = 1,
        size: int = 20,
        id_zone: int | None = None,
        search: str | None = None,
        sort_by: str = "id",
        sort_dir: str = "asc",
    ) -> LivreurListResponse:
        items, total = self.repo.list_paginated(
            page=page,
            size=size,
            id_zone=id_zone,
            search=search,
            sort_by=sort_by,
            sort_dir=sort_dir,
        )
        return to_livreur_list_response(livreurs=items, total=total, page=page, size=size)

    def update_livreur(self, livreur_id: int, payload: LivreurUpdate) -> LivreurResponse:
        livreur = self.repo.get_by_id(livreur_id)
        if livreur is None:
            raise NotFoundException(f"Livreur {livreur_id} introuvable")

        if payload.id_zone is not None and not self.repo.zone_exists(payload.id_zone):
            raise NotFoundException(f"Zone {payload.id_zone} introuvable")

        updated = self.repo.update(
            livreur=livreur,
            nom=payload.nom.strip() if payload.nom is not None else None,
            prenom=payload.prenom.strip() if payload.prenom is not None else None,
            telephone=payload.telephone.strip() if payload.telephone is not None else None,
            vehicule=payload.vehicule.strip() if payload.vehicule is not None else None,
            id_zone=payload.id_zone,
        )
        logger.info("Livreur mis a jour : id=%s", updated.id)
        return to_livreur_response(updated)

    def delete_livreur(self, livreur_id: int) -> None:
        livreur = self.repo.get_by_id(livreur_id)
        if livreur is None:
            raise NotFoundException(f"Livreur {livreur_id} introuvable")

        if self.repo.has_linked_colis(livreur_id):
            raise ConflictException(
                f"Impossible de supprimer le livreur {livreur_id} : des colis lui sont affectes"
            )

        self.repo.delete(livreur)
        logger.info("Livreur supprime : id=%s", livreur_id)