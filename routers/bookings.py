from fastapi import APIRouter, HTTPException

from sqlalchemy import select
from sqlalchemy.orm import Session

from database import engine
from models import BookingDB

from data import bookings, get_court_or_404, get_court_or_404, is_slot_taken
from schemas import Booking, BookingCreate

router = APIRouter(prefix="/bookings", tags=["bookings"])

@router.post("", response_model=Booking, status_code=201)
def create_booking(data: BookingCreate) -> BookingDB:
    with Session(engine) as session:
        court = get_court_or_404(session, data.court_id)
        if is_slot_taken(session, data):
            raise HTTPException(status_code=409, detail="This slot is already booked")
        booking = BookingDB(
            **data.model_dump(),
            total_price=court.price_per_hour * data.duration,
        )
        session.add(booking)
        session.commit()
        session.refresh(booking)
        return booking


@router.get("", response_model=list[Booking])
def list_bookings() -> list[BookingDB]:
    with Session(engine) as session:
        return list(session.scalars(select(BookingDB).order_by(BookingDB.id)))