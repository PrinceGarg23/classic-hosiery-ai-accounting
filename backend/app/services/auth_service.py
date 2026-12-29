"""Authentication business rules: login, user creation, token identity."""

import jwt
from sqlalchemy.orm import Session

from app.core.exceptions import ConflictError, DomainError
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, TokenResponse, UserCreate, UserRead


class AuthenticationError(DomainError):
    """Bad credentials or invalid/expired token."""

    status_code = 401


class AuthService:
    """Login + user administration."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.users = UserRepository(db)

    def login(self, payload: LoginRequest) -> TokenResponse:
        """Verify credentials and issue a JWT. Same error either way."""
        user = self.users.get_by_email(payload.email)
        if (
            user is None
            or not user.is_active
            or not verify_password(payload.password, user.hashed_password)
        ):
            raise AuthenticationError("Invalid email or password.")
        token = create_access_token(subject=str(user.id), role=user.role.value)
        return TokenResponse(access_token=token, user=UserRead.model_validate(user))

    def create_user(self, payload: UserCreate) -> User:
        """Create a user (admin route enforces who may call this)."""
        email = payload.email.strip().lower()
        if self.users.get_by_email(email) is not None:
            raise ConflictError(f"A user with email {email} already exists.")
        user = User(
            email=email,
            full_name=payload.full_name,
            hashed_password=hash_password(payload.password),
            role=payload.role,
            is_active=True,
        )
        self.users.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def list_users(self) -> list[User]:
        """All login users, oldest first."""
        return self.users.list(skip=0, limit=200)

    def user_from_token(self, token: str) -> User:
        """Resolve a bearer token to its active user or raise 401."""
        try:
            payload = decode_access_token(token)
            user_id = int(payload["sub"])
        except (jwt.PyJWTError, KeyError, TypeError, ValueError) as exc:
            raise AuthenticationError("Invalid or expired token.") from exc
        user = self.users.get_by_id(user_id)
        if user is None or not user.is_active:
            raise AuthenticationError("Invalid or expired token.")
        return user
