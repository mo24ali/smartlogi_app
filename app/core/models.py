# app/core/models.py
from app.core.database import Base
from app.modules.clients.models import ClientExpediteur, Destinataire
from app.modules.colis.models import Colis, HistoriqueLivraison
from app.modules.livreurs.models import Livreur
from app.modules.zones.models import Zone

__all__ = [
    "Base",
    "Zone",
    "ClientExpediteur",
    "Destinataire",
    "Livreur",
    "Colis",
    "HistoriqueLivraison",
]