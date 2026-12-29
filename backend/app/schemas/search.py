"""Global search response schemas."""

from pydantic import BaseModel


class SearchHit(BaseModel):
    """One search result; ``kind`` tells the UI which view to open."""

    kind: str  # party | item | entry | expense
    id: int
    title: str
    subtitle: str


class GlobalSearchResult(BaseModel):
    """Grouped hits across parties, products, invoices and expenses."""

    query: str
    parties: list[SearchHit]
    items: list[SearchHit]
    entries: list[SearchHit]
    expenses: list[SearchHit]
