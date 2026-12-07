from typing import Annotated, Literal
from datetime import date

from fastapi import FastAPI, HTTPException, Path, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator


app = FastAPI(title="Reservation API")

@app.exception_handler(Exception)
async def unexpected_error_handler(request: Request, exc: Exception) -> JSONResponse:
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})

Sport = Literal["tennis", "padel", "badminton"]

class BookingCreate(BaseModel):
    court_id: int = Field(gt=0)
    day: date
    start_hour: int = Field(ge=8, le=21)
    duration: int = Field(ge=1, le=4)
    customer_name: str = Field(min_length=2, max_length=50)
    
    @field_validator("day")
    @classmethod
    def day_not_in_past(cls, value: date) -> date:
        if value < date.today():
            raise ValueError("La date ne peut pas être dans le passé")
        return value
    
class Booking(BookingCreate):
    id: int
    total_price: float

class Court(BaseModel):
    id: int
    name: str
    sport: Sport
    surface: str
    price_per_hour: float
    indoor: bool


courts: list[dict] = [
    {"id": 1, "name": "Court central", "sport": "tennis", "surface": "terre battue", "price_per_hour": 20.0, "indoor": False, "padlock_code": "4821"},
    {"id": 2, "name": "Court 2", "sport": "tennis", "surface": "dur", "price_per_hour": 15.0, "indoor": False, "padlock_code": "1234"},
    {"id": 3, "name": "Court couvert", "sport": "tennis", "surface": "dur", "price_per_hour": 25.0, "indoor": True, "padlock_code": "4567"},
    {"id": 4, "name": "Padel 1", "sport": "padel", "surface": "gazon synthétique", "price_per_hour": 30.0, "indoor": True, "padlock_code": "5678"},
    {"id": 5, "name": "Padel 2", "sport": "padel", "surface": "gazon synthétique", "price_per_hour": 28.0, "indoor": False, "padlock_code": "6789"},
    {"id": 6, "name": "Padel panoramique", "sport": "padel", "surface": "gazon synthétique", "price_per_hour": 36.0, "indoor": True, "padlock_code": "7890"},
    {"id": 7, "name": "Badminton A", "sport": "badminton", "surface": "parquet", "price_per_hour": 12.5, "indoor": True, "padlock_code": "8901"},
    {"id": 8, "name": "Badminton B", "sport": "badminton", "surface": "parquet", "price_per_hour": 12.5, "indoor": True, "padlock_code": "9012"},
]


def find_court(court_id: int) -> dict | None:
    for court in courts:
        if court["id"] == court_id:
            return court
    return None

def get_court_or_404(court_id: int) -> dict:
    court = find_court(court_id)
    if court is None:
        raise HTTPException(status_code=404, detail="Court not found")
    return court

def is_slot_taken(data: BookingCreate) -> bool:
    new_end = data.start_hour + data.duration
    for booking in bookings:
        same_court_and_day = booking["court_id"] == data.court_id and booking["day"] == data.day
        existing_end = booking["start_hour"] + booking["duration"]
        overlaps = data.start_hour < existing_end and booking["start_hour"] < new_end
        if same_court_and_day and overlaps:
            return True
    return False


@app.get("/")
def home() -> dict:
    return {"message": "Bienvenue sur l'API de réservation"}


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/courts", response_model=list[Court])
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


@app.get("/courts/{court_id}", response_model=Court)
def get_court(court_id: Annotated[int, Path(gt=0)]) -> dict :
    return get_court_or_404(court_id)


@app.get("/courts/{court_id}/quote")
def get_quote(
    court_id: Annotated[int, Path(gt=0)],
    hours: Annotated[int, Query(ge=1, le=4)],
) -> dict:
    court = get_court_or_404(court_id)
    return {"court": court["name"], "hours": hours, "total": court["price_per_hour"] * hours}


@app.get("/bookings", response_model=list[Booking])
def list_bookings() -> list[dict]:
    return bookings

bookings: list[dict] = []

@app.post("/bookings", response_model= Booking, status_code=201)
def create_booking(data: BookingCreate) -> dict:
    court = get_court_or_404(data.court_id)
    if is_slot_taken(data):
        raise HTTPException(status_code=409, detail="This slot is already booked")
    booking = {
        **data.model_dump(),
        "id": len(bookings) + 1,
        "total_price": court["price_per_hour"] * data.duration,
    }
    bookings.append(booking)
    return booking