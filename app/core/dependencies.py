from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import jwt
from sqlalchemy.orm import Session

from app.core.database import get_db  # adjust to your DB session dependency
from app.core.exceptions import AppException, UnauthorizedException
from app.modules.auth.models import UserRole, Utilisateur
from app.modules.auth.repository import AuthRepository
from app.modules.auth.security import decode_access_token

bearer_scheme = HTTPBearer(auto_error=False)


class ForbiddenException(AppException):
    def __init__(self, message: str = "Droits insuffisants") -> None:
        super().__init__(message=message, code="FORBIDDEN", status_code=403)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> Utilisateur:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise UnauthorizedException("Token manquant ou invalide")

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError) as exc:
        raise UnauthorizedException("Token expire ou invalide") from exc

    user = AuthRepository(db).get_by_id(user_id)
    if user is None or not user.is_active:
        raise UnauthorizedException("Utilisateur introuvable ou inactif")
    return user


def require_roles(*allowed_roles: UserRole):
    def _checker(current_user: Utilisateur = Depends(get_current_user)) -> Utilisateur:
        if current_user.role not in allowed_roles:
            raise ForbiddenException()
        return current_user

    return _checker