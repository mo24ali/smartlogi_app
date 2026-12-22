import enum
from datetime import datetime, timezone


from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String
from sqlalchemy.orm import relationship, Mapped, mapped_column

from app.core.database import Base

class UserRole(str, enum.Enum):
    GESTIONAIRE = "GESTIONAIRE"
    LIVREUR = "LIVREUR"
    CLIENT_EXPEDITEUR = "CLIENT_EXPEDITEUR"


class Utilisateur(Base):
    __tablename__ = "utilisateurs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="userrole"), nullable=False
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    livreur_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey(
            "livreurs.id",
            ondelete="SET NULL"
        ),
        nullable=True,
        unique=True
    )
    client_expediteur_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("clients_expediteurs.id", ondelete="SET NULL"),
        nullable=True,
        unique=True,
    )

    livreur = relationship(
        "Livreur",
        back_populates="utilisateur",
        uselist=False)
    client_expediteur = relationship(
        "ClientExpediteur",
        back_populates="utilisateur",
        uselist=False
    )
