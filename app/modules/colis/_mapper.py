from app.modules.colis.models import Colis, HistoriqueLivraison
from app.modules.colis.schemas import (
    ColisListResponse,
    ColisResponse,
    HistoriqueLivraisonResponse,
)


def to_historique_response(item: HistoriqueLivraison) -> HistoriqueLivraisonResponse:
    return HistoriqueLivraisonResponse(
        id=item.id,
        idcolis=item.idcolis,
        statut=item.statut,
        datechangement=item.datechangement,
        commentaire=item.commentaire,
    )


def to_colis_response(colis: Colis) -> ColisResponse:
    return ColisResponse(
        id=colis.id,
        description=colis.description,
        poids=colis.poids,
        statut=colis.statut,
        priorite=colis.priorite,
        villedestination=colis.villedestination,
        idlivreur=colis.idlivreur,
        idclientexpediteur=colis.idclientexpediteur,
        iddestinataire=colis.iddestinataire,
        idzone=colis.idzone,
        cheminpreuvelivraison=colis.cheminpreuvelivraison,
        date_creation=colis.date_creation,
        historiques=[to_historique_response(h) for h in (colis.historiques or [])],
    )


def to_colis_list_response(
    items: list[Colis],
    total: int,
    page: int,
    size: int,
) -> ColisListResponse:
    pages = (total + size - 1) // size if total > 0 else 0
    return ColisListResponse(
        items=[to_colis_response(colis) for colis in items],
        total=total,
        page=page,
        size=size,
        pages=pages,
    )