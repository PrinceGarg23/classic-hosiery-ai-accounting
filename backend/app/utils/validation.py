"""Reusable validators (GSTIN, state code) shared by schemas and services."""

import re

from app.core.constants import GSTIN_PATTERN, STATE_CODE_LENGTH

_GSTIN_RE = re.compile(GSTIN_PATTERN)


def is_valid_gstin(gstin: str) -> bool:
    """Return True if ``gstin`` matches the standard 15-character format."""
    return bool(_GSTIN_RE.match(gstin.strip().upper()))


def normalise_gstin(gstin: str | None) -> str | None:
    """Upper-case/trim a GSTIN; empty becomes ``None``."""
    if gstin is None:
        return None
    cleaned = gstin.strip().upper()
    return cleaned or None


def is_valid_state_code(state_code: str) -> bool:
    """Return True for a two-digit GST state code, e.g. ``"07"``."""
    return len(state_code) == STATE_CODE_LENGTH and state_code.isdigit()
