from sqlalchemy import select
from sqlalchemy.orm import Session

from models import BookingDB
from models import CourtDB
from database import engine

from fastapi import HTTPException

from schemas import BookingCreate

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

bookings: list[dict] = []

# def find_court(court_id: int) -> dict | None:
#     for court in courts:
#         if court["id"] == court_id:
#             return court
#     return None

def get_court_or_404(session: Session, court_id: int) -> CourtDB:
    court = session.get(CourtDB, court_id)
    if court is None:
        raise HTTPException(status_code=404, detail="Court not found")
    return court

def is_slot_taken(session: Session, data: BookingCreate) -> bool:
    new_end = data.start_hour + data.duration
    statement = (
        select(BookingDB.id)
        .where(BookingDB.court_id == data.court_id)
        .where(BookingDB.day == data.day)
        .where(BookingDB.start_hour < new_end)
        .where(data.start_hour < BookingDB.start_hour + BookingDB.duration)
        .limit(1)
    )
    return session.scalar(statement) is not None
