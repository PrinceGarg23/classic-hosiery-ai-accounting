"""Business settings data access (singleton row)."""

from app.core.constants import SETTINGS_SINGLETON_ID
from app.models.settings import BusinessSettings
from app.repositories.base import BaseRepository


class SettingsRepository(BaseRepository[BusinessSettings]):
    """Fetch the single business-profile row, if it exists yet."""

    model = BusinessSettings

    def get_singleton(self) -> BusinessSettings | None:
        """The settings row, or None before first initialisation."""
        return self.db.get(BusinessSettings, SETTINGS_SINGLETON_ID)
