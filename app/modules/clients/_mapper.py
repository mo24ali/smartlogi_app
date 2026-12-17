from app.modules.clients.models import ClientExpediteur, Destinataire
from app.modules.clients.schemas import (
    ClientExpediteurListResponse,
    ClientExpediteurResponse,
    DestinataireListResponse,
    DestinataireResponse,
)


def to_expediteur_response(client: ClientExpediteur) -> ClientExpediteurResponse:
    return ClientExpediteurResponse(
        id=client.id,
        nom=client.nom,
        prenom=client.prenom,
        email=client.email,
        telephone=client.telephone,
        adresse=client.adresse,
    )


def to_expediteur_list_response(
    clients: list[ClientExpediteur],
    total: int,
    page: int,
    size: int,
) -> ClientExpediteurListResponse:
    pages = (total + size - 1) // size if total > 0 else 0
    return ClientExpediteurListResponse(
        items=[to_expediteur_response(client) for client in clients],
        total=total,
        page=page,
        size=size,
        pages=pages,
    )


def to_destinataire_response(destinataire: Destinataire) -> DestinataireResponse:
    return DestinataireResponse(
        id=destinataire.id,
        nom=destinataire.nom,
        prenom=destinataire.prenom,
        email=destinataire.email,
        telephone=destinataire.telephone,
        adresse=destinataire.adresse,
    )


def to_destinataire_list_response(
    destinataires: list[Destinataire],
    total: int,
    page: int,
    size: int,
) -> DestinataireListResponse:
    pages = (total + size - 1) // size if total > 0 else 0
    return DestinataireListResponse(
        items=[to_destinataire_response(item) for item in destinataires],
        total=total,
        page=page,
        size=size,
        pages=pages,
    )