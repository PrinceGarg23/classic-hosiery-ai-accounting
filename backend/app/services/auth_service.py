"""Authentication business rules: login, user creation, token identity."""

import jwt
from sqlalchemy.orm import Session

from app.core.constants import AuditAction, AuditEntity, UserRole
from app.core.exceptions import ConflictError, DomainError, NotFoundError, ValidationError
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import (
    LoginRequest,
    PasswordReset,
    TokenResponse,
    UserCreate,
    UserRead,
    UserUpdate,
)
from app.services.audit_service import record_audit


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

    def create_user(self, payload: UserCreate, actor: User | None = None) -> User:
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
        record_audit(
            self.db,
            actor,
            AuditAction.CREATED,
            AuditEntity.USER,
            user.id,
            f"User created: {user.email} ({user.role.value})",
        )
        self.db.commit()
        self.db.refresh(user)
        return user

    def _active_admin_count(self) -> int:
        return sum(1 for u in self.list_users() if u.role == UserRole.ADMIN and u.is_active)

    def update_user(self, user_id: int, payload: UserUpdate, actor: User) -> User:
        """Admin edits name/role/active flag, with lock-out guards."""
        user = self.users.get_by_id(user_id)
        if user is None:
            raise NotFoundError(f"User {user_id} not found")
        changes = payload.model_dump(exclude_unset=True)
        deactivating = changes.get("is_active") is False and user.is_active
        demoting = (
            "role" in changes and changes["role"] != UserRole.ADMIN and user.role == UserRole.ADMIN
        )
        if user.id == actor.id and (deactivating or demoting):
            raise ValidationError("You cannot deactivate or demote your own account.")
        if (
            (deactivating or demoting)
            and user.role == UserRole.ADMIN
            and self._active_admin_count() <= 1
        ):
            raise ValidationError("Cannot remove the last active administrator.")
        for field, value in changes.items():
            setattr(user, field, value)
        record_audit(
            self.db,
            actor,
            AuditAction.UPDATED,
            AuditEntity.USER,
            user.id,
            f"User updated: {user.email} ({', '.join(sorted(changes)) or 'no changes'})",
        )
        self.db.commit()
        self.db.refresh(user)
        return user

    def reset_password(self, user_id: int, payload: PasswordReset, actor: User) -> User:
        """Admin sets a new password for a user."""
        user = self.users.get_by_id(user_id)
        if user is None:
            raise NotFoundError(f"User {user_id} not found")
        user.hashed_password = hash_password(payload.new_password)
        record_audit(
            self.db,
            actor,
            AuditAction.PASSWORD_RESET,
            AuditEntity.USER,
            user.id,
            f"Password reset for {user.email}",
        )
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
