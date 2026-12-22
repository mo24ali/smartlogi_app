from sqlalchemy.orm import Session

from app.core.exceptions import ConflictException, UnauthorizedException
from app.modules.auth.models import UserRole, Utilisateur
from app.modules.auth.repository import AuthRepository
from app.modules.auth.schemas import LoginRequest, RegisterRequest, TokenResponse
from app.modules.auth.security import create_access_token, hash_password, verify_password
from app.modules.clients.models import ClientExpediteur


class AuthService:
    def __init__(self, db: Session, auth_repo: AuthRepository | None=None) -> None:
        self.db = db
        self.auth_repo = auth_repo or AuthRepository(db)

    def register_expediteur(self, payload: RegisterRequest) -> Utilisateur:
        if self.auth_repo.get_by_email(payload.email) is not None:
            raise ConflictException("Une compte avec cet email exist deja")


        expediteur = ClientExpediteur(
            nom=payload.nom,
            prenom=payload.prenom,
            email=payload.email,
            telephone=payload.telephone,
            adresse=payload.adresse,
        )
        self.db.add(expediteur)
        self.db.flush()

        user = self.auth_repo.create_user(
            email=payload.email,
            password_hash=hash_password(payload.password),
            role=UserRole.CLIENT_EXPEDITEUR,
            client_expediteur_id=expediteur.id,
            is_active=True,
        )

        self.db.commit()
        self.db.refresh(user)
        return user

    def login(self, payload: LoginRequest) -> TokenResponse:
        user = self.auth_repo.get_by_email(payload.email)
        if user is None or not verify_password(payload.password, user.password_hash):
            raise UnauthorizedException("Email ou mot de passe invalide")

        if not user.is_active:
            raise UnauthorizedException("Compte est desactive")

        token = create_access_token(
            user_id=user.id,
            role=user.role.value,
        )

        return TokenResponse(access_token=token)
