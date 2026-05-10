"""Business logic for reservations, check-in, check-out, and walk-ins."""
import random
import string
from datetime import date, datetime, timezone
from sqlalchemy.orm import Session
from app.models.reservation import Reservation
from app.models.room import Room
from app.models.guest import Guest


def generate_reservation_number() -> str:
    """Create a unique 8-char alphanumeric reservation ID."""
    return "RES-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=6))


def get_available_rooms(session: Session, check_in: date, check_out: date) -> list[Room]:
    """Return rooms with no overlapping confirmed/checked_in reservations."""
    booked_room_ids = (
        session.query(Reservation.room_id)
        .filter(
            Reservation.status.in_(["confirmed", "checked_in"]),
            Reservation.check_in_date < check_out,
            Reservation.check_out_date > check_in,
        )
        .subquery()
    )
    return (
        session.query(Room)
        .filter(
            Room.status.notin_(["maintenance"]),
            Room.id.notin_(booked_room_ids),
        )
        .all()
    )


def create_reservation(
    session: Session,
    guest_id: int,
    room_id: int,
    check_in: date,
    check_out: date,
    adults: int = 1,
    children: int = 0,
    booking_source: str = "direct",
    special_requests: str = "",
) -> Reservation:
    """Create and persist a new reservation; calculate total amount."""
    room = session.get(Room, room_id)
    nights = (check_out - check_in).days
    total = float(room.price_per_night) * nights

    reservation = Reservation(
        reservation_number=generate_reservation_number(),
        guest_id=guest_id,
        room_id=room_id,
        check_in_date=check_in,
        check_out_date=check_out,
        adults=adults,
        children=children,
        status="confirmed",
        booking_source=booking_source,
        special_requests=special_requests,
        total_amount=total,
    )
    session.add(reservation)
    session.commit()
    session.refresh(reservation)
    return reservation


def create_walkin(
    session: Session,
    guest_id: int,
    room_id: int,
    check_out: date,
    adults: int = 1,
) -> Reservation:
    """Shortcut: walk-in guests check in immediately today."""
    reservation = create_reservation(
        session, guest_id, room_id, date.today(), check_out, adults,
        booking_source="walk_in"
    )
    return checkin_reservation(session, reservation.id)


def checkin_reservation(session: Session, reservation_id: int) -> Reservation:
    """Mark reservation as checked_in and update room status."""
    res = session.get(Reservation, reservation_id)
    res.status = "checked_in"
    res.actual_check_in = datetime.now(timezone.utc)
    room = session.get(Room, res.room_id)
    room.status = "occupied"
    session.commit()
    session.refresh(res)
    return res


def checkout_reservation(session: Session, reservation_id: int) -> Reservation:
    """Mark reservation as checked_out and set room to cleaning queue."""
    res = session.get(Reservation, reservation_id)
    res.status = "checked_out"
    res.actual_check_out = datetime.now(timezone.utc)
    room = session.get(Room, res.room_id)
    room.status = "cleaning"
    session.commit()
    session.refresh(res)
    return res


def cancel_reservation(session: Session, reservation_id: int) -> Reservation:
    res = session.get(Reservation, reservation_id)
    res.status = "cancelled"
    session.commit()
    return res


def get_all_reservations(session: Session) -> list[Reservation]:
    return session.query(Reservation).order_by(Reservation.created_at.desc()).all()


def get_todays_arrivals(session: Session) -> list[Reservation]:
    return (
        session.query(Reservation)
        .filter(
            Reservation.check_in_date == date.today(),
            Reservation.status == "confirmed",
        )
        .all()
    )


def get_todays_departures(session: Session) -> list[Reservation]:
    return (
        session.query(Reservation)
        .filter(
            Reservation.check_out_date == date.today(),
            Reservation.status == "checked_in",
        )
        .all()
    )
