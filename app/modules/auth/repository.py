from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.auth.models import UserRole, Utilisateur


class AuthRepository:
    def __init__(self, db: Session) -> None:
        self.db = db
    def get_by_email(self, email: str) -> Utilisateur | None:
        stmt = select(Utilisateur).where(Utilisateur.email == email)
        return self.db.scalar(stmt)

    def get_by_id(self, user_id: int) -> Utilisateur | None:
        stmt = select(Utilisateur).where(Utilisateur.id == user_id)
        return self.db.scalar(stmt)

    def create_user(
            self,
            *,
            email: str,
            password_hash: str,
            role: UserRole,
            client_expediteur_id: int | None = None,
            livreur_id: int | None = None,
            is_active: bool=True,
    ) -> Utilisateur:
        user = Utilisateur(
            email=email,
            password_hash=password_hash,
            role=role,
            client_expediteur_id=client_expediteur_id,
            livreur_id=livreur_id,
            is_active=is_active,
        )
        self.db.add(user)
        self.db.flush()
        return user