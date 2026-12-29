"""Auth endpoints: login, current user, admin user management."""

from fastapi import APIRouter, Depends, status

from app.api.deps import get_auth_service, get_current_user, require_admin
from app.models.user import User
from app.schemas.auth import (
    LoginRequest,
    PasswordReset,
    TokenResponse,
    UserCreate,
    UserRead,
    UserUpdate,
)
from app.services.auth_service import AuthService

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, service: AuthService = Depends(get_auth_service)) -> TokenResponse:
    """Exchange email + password for a bearer JWT."""
    return service.login(payload)


@router.get("/me", response_model=UserRead)
def me(user: User = Depends(get_current_user)) -> User:
    """The currently authenticated user."""
    return user


@router.post("/users", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user(
    payload: UserCreate,
    admin: User = Depends(require_admin),
    service: AuthService = Depends(get_auth_service),
) -> User:
    """Create a login user (admin only)."""
    return service.create_user(payload, actor=admin)


@router.patch("/users/{user_id}", response_model=UserRead)
def update_user(
    user_id: int,
    payload: UserUpdate,
    admin: User = Depends(require_admin),
    service: AuthService = Depends(get_auth_service),
) -> User:
    """Edit name/role or deactivate a user (admin only)."""
    return service.update_user(user_id, payload, actor=admin)


@router.post("/users/{user_id}/password", response_model=UserRead)
def reset_user_password(
    user_id: int,
    payload: PasswordReset,
    admin: User = Depends(require_admin),
    service: AuthService = Depends(get_auth_service),
) -> User:
    """Set a new password for a user (admin only)."""
    return service.reset_password(user_id, payload, actor=admin)


@router.get(
    "/users",
    response_model=list[UserRead],
    dependencies=[Depends(require_admin)],
)
def list_users(service: AuthService = Depends(get_auth_service)) -> list[User]:
    """List login users (admin only)."""
    return service.list_users()
