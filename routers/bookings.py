from fastapi import APIRouter, BackgroundTasks, HTTPException
from sqlalchemy import select

from data import get_court_or_404, is_slot_taken
from database import SessionDep
from emails import send_booking_confirmation
from models import BookingDB
from schemas import Booking, BookingCreate
from security import CurrentUser

router = APIRouter(prefix="/bookings", tags=["bookings"])


@router.post("", response_model=Booking, status_code=201)
def create_booking(
    data: BookingCreate,
    session: SessionDep,
    current_user: CurrentUser,
    backeground_tasks: BackgroundTasks,
) -> BookingDB:
    court = get_court_or_404(session, data.court_id)
    if is_slot_taken(session, data):
        raise HTTPException(status_code=409, detail="This slot is already booked")
    booking = BookingDB(
        **data.model_dump(),
        user_id=current_user.id,
        total_price=court.price_per_hour * data.duration,
    )
    session.add(booking)
    session.commit()
    session.refresh(booking)
    backeground_tasks.add_task(
        send_booking_confirmation, current_user.email, booking.id
    )
    return booking


@router.get("", response_model=list[Booking])
def list_bookings(session: SessionDep, current_user: CurrentUser) -> list[BookingDB]:
    statement = (
        select(BookingDB)
        .where(BookingDB.user_id == current_user.id)
        .order_by(BookingDB.id)
    )
    return list(session.scalars(statement))
