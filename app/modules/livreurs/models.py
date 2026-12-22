# app/modules/livreurs/models.py
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.modules.colis.models import Colis
    from app.modules.zones.models import Zone
    from app.modules.auth.models import Utilisateur



class Livreur(Base):
    __tablename__ = "livreurs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    nom: Mapped[str] = mapped_column(String(100), nullable=False)
    prenom: Mapped[str] = mapped_column(String(100), nullable=False)
    telephone: Mapped[str] = mapped_column(String(30), nullable=False)
    vehicule: Mapped[str] = mapped_column(String(80), nullable=False)
    id_zone: Mapped[int] = mapped_column(
        ForeignKey("zones.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    zone: Mapped["Zone"] = relationship(back_populates="livreurs")
    colis: Mapped[list["Colis"]] = relationship(back_populates="livreur")
    utilisateur: Mapped["Utilisateur | None"] = relationship(
        "Utilisateur", back_populates="livreur", uselist=False
    )