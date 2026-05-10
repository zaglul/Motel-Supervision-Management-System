"""Payment processing and billing logic."""
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.payment import Payment
from app.models.reservation import Reservation


def record_payment(
    session: Session,
    reservation_id: int,
    amount: float,
    payment_method: str,
    payment_type: str = "full",
    transaction_id: str = "",
    notes: str = "",
) -> Payment:
    """Record a payment against a reservation."""
    payment = Payment(
        reservation_id=reservation_id,
        amount=amount,
        payment_method=payment_method,
        payment_type=payment_type,
        transaction_id=transaction_id,
        status="completed",
        notes=notes,
        paid_at=datetime.now(timezone.utc),
    )
    session.add(payment)
    session.commit()
    session.refresh(payment)
    return payment


def get_payments_for_reservation(session: Session, reservation_id: int) -> list[Payment]:
    return (
        session.query(Payment)
        .filter(Payment.reservation_id == reservation_id)
        .order_by(Payment.paid_at.desc())
        .all()
    )


def get_all_payments(session: Session) -> list[Payment]:
    return session.query(Payment).order_by(Payment.paid_at.desc()).all()


def get_balance_due(session: Session, reservation_id: int) -> float:
    """Calculate unpaid balance for a reservation."""
    reservation = session.get(Reservation, reservation_id)
    paid = sum(
        float(p.amount)
        for p in get_payments_for_reservation(session, reservation_id)
        if p.status == "completed" and p.payment_type != "refund"
    )
    return max(0, float(reservation.total_amount) - paid)


def get_revenue_summary(session: Session) -> dict:
    """Aggregate revenue stats for the dashboard."""
    from sqlalchemy import func
    from datetime import date

    today = date.today()
    total = session.query(func.sum(Payment.amount)).filter(Payment.status == "completed").scalar() or 0
    today_total = (
        session.query(func.sum(Payment.amount))
        .filter(Payment.status == "completed", func.date(Payment.paid_at) == today)
        .scalar()
        or 0
    )
    return {
        "total_revenue": float(total),
        "today_revenue": float(today_total),
        "total_transactions": session.query(Payment).filter(Payment.status == "completed").count(),
    }
