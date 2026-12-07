from fastapi import APIRouter, HTTPException

from data import bookings, get_court_or_404, get_court_or_404, is_slot_taken
from schemas import Booking, BookingCreate

router = APIRouter(prefix="/bookings", tags=["bookings"])


@router.get("", response_model=list[Booking])
def list_bookings() -> list[dict]:
    return bookings

@router.post("", response_model= Booking, status_code=201)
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