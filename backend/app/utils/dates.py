"""Date helpers shared by dashboard and assistant queries."""

from datetime import date


def month_start(today: date | None = None) -> date:
    """First day of the current (or given) month."""
    reference = today or date.today()
    return reference.replace(day=1)
