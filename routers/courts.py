from typing import Annotated

from fastapi import APIRouter, Path, Query

from data import courts, get_court_or_404
from schemas import Court, Sport

router = APIRouter(prefix="/courts", tags=["courts"])

@router.get("", response_model=list[Court])
def list_courts(
    sport: Sport | None = None,
    indoor: bool | None = None,
    max_price: Annotated[float | None, Query(gt=0)] = None,
    limit: Annotated[int, Query(ge=1, le=50)] = 10,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[dict]:
    result = courts
    if sport is not None:
        result = [c for c in result if c["sport"] == sport]
    if indoor is not None:
        result = [c for c in result if c["indoor"] == indoor]
    if max_price is not None:
        result = [c for c in result if c["price_per_hour"] <= max_price]
    return result[offset : offset + limit]

@router.get("/{court_id}", response_model=Court)
def get_court(court_id: Annotated[int, Path(gt=0)]) -> dict :
    return get_court_or_404(court_id)

@router.get("/{court_id}/quote")
def get_quote(
    court_id: Annotated[int, Path(gt=0)],
    hours: Annotated[int, Query(ge=1, le=4)],
) -> dict:
    court = get_court_or_404(court_id)
    return {"court": court["name"], "hours": hours, "total": court["price_per_hour"] * hours}
