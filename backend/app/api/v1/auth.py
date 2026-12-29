"""Auth endpoints: login, current user, admin user management."""

from fastapi import APIRouter, Depends, status

from app.api.deps import get_auth_service, get_current_user, require_roles
from app.core.constants import UserRole
from app.models.user import User
from app.schemas.auth import LoginRequest, TokenResponse, UserCreate, UserRead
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


@router.post(
    "/users",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
def create_user(payload: UserCreate, service: AuthService = Depends(get_auth_service)) -> User:
    """Create a login user (admin only)."""
    return service.create_user(payload)


@router.get(
    "/users",
    response_model=list[UserRead],
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)
def list_users(service: AuthService = Depends(get_auth_service)) -> list[User]:
    """List login users (admin only)."""
    return service.list_users()
