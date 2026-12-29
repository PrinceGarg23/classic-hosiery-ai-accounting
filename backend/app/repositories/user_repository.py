"""User data access."""

from sqlalchemy import select

from app.models.user import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """Queries for login users."""

    model = User

    def get_by_email(self, email: str) -> User | None:
        """Fetch a user by normalised (lowercase) email."""
        stmt = select(User).where(User.email == email.strip().lower())
        return self.db.scalars(stmt).first()
