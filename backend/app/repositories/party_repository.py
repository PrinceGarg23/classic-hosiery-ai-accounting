"""Party queries."""

from sqlalchemy import select

from app.core.constants import PartyType
from app.models.party import Party
from app.repositories.base import BaseRepository


class PartyRepository(BaseRepository[Party]):
    """Data access for parties."""

    model = Party

    def get_by_gstin(self, gstin: str) -> Party | None:
        """Fetch a party by GSTIN (unique when present)."""
        return self.db.scalar(select(Party).where(Party.gstin == gstin))

    def list_by_type(self, party_type: PartyType, skip: int, limit: int) -> list[Party]:
        """List parties of one type (customers / suppliers / both)."""
        stmt = (
            select(Party)
            .where(Party.party_type.in_([party_type, PartyType.BOTH]))
            .order_by(Party.id)
            .offset(skip)
            .limit(limit)
        )
        return list(self.db.scalars(stmt))
