"""Party business rules."""

from sqlalchemy.orm import Session

from app.core.constants import AuditAction, AuditEntity, PartyType
from app.core.exceptions import ConflictError, NotFoundError
from app.models.party import Party
from app.models.user import User
from app.repositories.party_repository import PartyRepository
from app.schemas.party import PartyCreate, PartyUpdate
from app.services.audit_service import record_audit


class PartyService:
    """Create/read/update/delete parties with GSTIN uniqueness enforced."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.parties = PartyRepository(db)

    def create_party(self, payload: PartyCreate, actor: User | None = None) -> Party:
        """Create a party; duplicate GSTIN is a conflict."""
        if payload.gstin and self.parties.get_by_gstin(payload.gstin):
            raise ConflictError(f"A party with GSTIN {payload.gstin} already exists")
        party = self.parties.add(Party(**payload.model_dump()))
        record_audit(
            self.db,
            actor,
            AuditAction.CREATED,
            AuditEntity.PARTY,
            party.id,
            f"Party created: {party.name}",
        )
        self.db.commit()
        self.db.refresh(party)
        return party

    def get_party(self, party_id: int) -> Party:
        """Fetch one party or raise ``NotFoundError``."""
        party = self.parties.get_by_id(party_id)
        if party is None:
            raise NotFoundError(f"Party {party_id} not found")
        return party

    def list_parties(self, party_type: PartyType | None, skip: int, limit: int) -> list[Party]:
        """List parties, optionally filtered by type."""
        if party_type is not None:
            return self.parties.list_by_type(party_type, skip, limit)
        return self.parties.list(skip, limit)

    def update_party(self, party_id: int, payload: PartyUpdate, actor: User | None = None) -> Party:
        """Apply a partial update."""
        party = self.get_party(party_id)
        changes = payload.model_dump(exclude_unset=True)
        new_gstin = changes.get("gstin")
        if new_gstin and new_gstin != party.gstin:
            existing = self.parties.get_by_gstin(new_gstin)
            if existing is not None and existing.id != party.id:
                raise ConflictError(f"A party with GSTIN {new_gstin} already exists")
        for field, value in changes.items():
            setattr(party, field, value)
        record_audit(
            self.db,
            actor,
            AuditAction.UPDATED,
            AuditEntity.PARTY,
            party.id,
            f"Party updated: {party.name}",
        )
        self.db.commit()
        self.db.refresh(party)
        return party

    def delete_party(self, party_id: int, actor: User | None = None) -> None:
        """Delete a party."""
        party = self.get_party(party_id)
        record_audit(
            self.db,
            actor,
            AuditAction.DELETED,
            AuditEntity.PARTY,
            party.id,
            f"Party deleted: {party.name}",
        )
        self.parties.delete(party)
        self.db.commit()
