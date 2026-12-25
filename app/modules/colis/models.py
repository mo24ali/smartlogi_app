# app/modules/colis/models.py
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, Enum, Float, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.modules.colis.enums import PrioriteColis, StatutColis

if TYPE_CHECKING:
    from app.modules.clients.models import ClientExpediteur, Destinataire
    from app.modules.livreurs.models import Livreur
    from app.modules.zones.models import Zone


class Colis(Base):
    __tablename__ = "colis"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    description: Mapped[str] = mapped_column(String(255), nullable=False)
    poids: Mapped[float] = mapped_column(Float, nullable=False)
    statut: Mapped[StatutColis] = mapped_column(
        Enum(StatutColis, name="statut_colis_enum"),
        default=StatutColis.CREE,
        nullable=False,
        index=True,
    )
    priorite: Mapped[PrioriteColis] = mapped_column(
        Enum(PrioriteColis, name="priorite_colis_enum"),
        default=PrioriteColis.NORMALE,
        nullable=False,
        index=True,
    )
    villedestination: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    idlivreur: Mapped[int | None] = mapped_column(
        ForeignKey("livreurs.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    idclientexpediteur: Mapped[int] = mapped_column(
        ForeignKey("clients_expediteurs.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    iddestinataire: Mapped[int] = mapped_column(
        ForeignKey("destinataires.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    idzone: Mapped[int] = mapped_column(
        ForeignKey("zones.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    cheminpreuvelivraison: Mapped[str | None] = mapped_column(String(500), nullable=True)
    date_creation: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    zone: Mapped["Zone"] = relationship(back_populates="colis")
    livreur: Mapped["Livreur | None"] = relationship(back_populates="colis")
    client_expediteur: Mapped["ClientExpediteur"] = relationship(back_populates="colis")
    destinataire: Mapped["Destinataire"] = relationship(back_populates="colis")
    historiques: Mapped[list["HistoriqueLivraison"]] = relationship(
        back_populates="colis",
        cascade="all, delete-orphan",
        order_by="HistoriqueLivraison.datechangement.asc()",
    )


class HistoriqueLivraison(Base):
    __tablename__ = "historiques_livraison"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    idcolis: Mapped[int] = mapped_column(
        ForeignKey("colis.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    statut: Mapped[StatutColis] = mapped_column(
        Enum(StatutColis, name="statut_colis_enum", create_type=False),
        nullable=False,
    )
    datechangement: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    commentaire: Mapped[str | None] = mapped_column(Text, nullable=True)

    colis: Mapped["Colis"] = relationship(back_populates="historiques")
