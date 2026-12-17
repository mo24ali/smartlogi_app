from app.modules.livreurs.models import Livreur
from app.modules.livreurs.schemas import LivreurListResponse, LivreurResponse


def to_livreur_response(livreur: Livreur) -> LivreurResponse:
    return LivreurResponse(
        id=livreur.id,
        nom=livreur.nom,
        prenom=livreur.prenom,
        telephone=livreur.telephone,
        vehicule=livreur.vehicule,
        id_zone=livreur.id_zone,
    )


def to_livreur_list_response(
    livreurs: list[Livreur],
    total: int,
    page: int,
    size: int,
) -> LivreurListResponse:
    pages = (total + size - 1) // size if total > 0 else 0
    return LivreurListResponse(
        items=[to_livreur_response(livreur) for livreur in livreurs],
        total=total,
        page=page,
        size=size,
        pages=pages,
    )