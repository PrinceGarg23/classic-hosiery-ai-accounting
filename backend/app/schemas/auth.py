"""Auth request/response schemas. Passwords never appear in responses."""

from pydantic import BaseModel, EmailStr, Field

from app.core.constants import PASSWORD_MIN_LENGTH, TOKEN_TYPE_BEARER, UserRole
from app.schemas.common import ORMModel


class LoginRequest(BaseModel):
    """Email + password login payload."""

    email: EmailStr
    password: str = Field(min_length=1, max_length=256)


class UserCreate(BaseModel):
    """Admin-only payload for creating a login user."""

    email: EmailStr
    full_name: str = Field(min_length=1, max_length=200)
    password: str = Field(min_length=PASSWORD_MIN_LENGTH, max_length=256)
    role: UserRole = UserRole.STAFF


class UserRead(ORMModel):
    """Public user shape (no password material)."""

    id: int
    email: str
    full_name: str
    role: UserRole
    is_active: bool


class UserUpdate(BaseModel):
    """Admin-only partial update: name, role, active flag."""

    full_name: str | None = Field(default=None, min_length=1, max_length=200)
    role: UserRole | None = None
    is_active: bool | None = None


class PasswordReset(BaseModel):
    """Admin sets a new password for a user (never echoed back)."""

    new_password: str = Field(min_length=PASSWORD_MIN_LENGTH, max_length=256)


class TokenResponse(BaseModel):
    """JWT returned on successful login."""

    access_token: str
    token_type: str = TOKEN_TYPE_BEARER
    user: UserRead
