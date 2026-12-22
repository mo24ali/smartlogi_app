# app/modules/clients/models.py
from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.modules.colis.models import Colis
    from app.modules.auth.models import Utilisateur


class ClientExpediteur(Base):
    __tablename__ = "clients_expediteurs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    nom: Mapped[str] = mapped_column(String(100), nullable=False)
    prenom: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    telephone: Mapped[str] = mapped_column(String(30), nullable=False)
    adresse: Mapped[str] = mapped_column(String(255), nullable=False)

    colis: Mapped[list["Colis"]] = relationship(back_populates="client_expediteur")
    utilisateur: Mapped["Utilisateur | None"] = relationship(
        "Utilisateur", back_populates="client_expediteur", uselist=False
    )

class Destinataire(Base):
    __tablename__ = "destinataires"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    nom: Mapped[str] = mapped_column(String(100), nullable=False)
    prenom: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    telephone: Mapped[str] = mapped_column(String(30), nullable=False)
    adresse: Mapped[str] = mapped_column(String(255), nullable=False)

    colis: Mapped[list["Colis"]] = relationship(back_populates="destinataire")
