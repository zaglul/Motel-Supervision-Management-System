"""
Unit tests for service layer.
Uses SQLite in-memory database for isolation.
Run: python -m pytest tests/ -v
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import pytest
from datetime import date, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models.room import Room
from app.models.guest import Guest
from app.models.staff import Staff
from app.models.inventory import InventoryItem
from app.models.candidate import Candidate


@pytest.fixture(scope="module")
def engine():
    eng = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(eng)
    return eng


@pytest.fixture(scope="module")
def db_session(engine):
    """Module-scoped session; services commit within it — we clean up at end."""
    Session = sessionmaker(bind=engine)
    s = Session()
    yield s
    s.close()


# ── Reservation service ──

def test_create_reservation(db_session):
    from app.services.reservation_service import create_reservation
    room = Room(room_number="RSVC01", room_type="Single",
                price_per_night=100.00, status="available")
    guest = Guest(first_name="Test", last_name="Guest1",
                  email="tg1@test.com", phone="111")
    db_session.add_all([room, guest])
    db_session.flush()

    today = date.today()
    res = create_reservation(db_session, guest.id, room.id,
                             today, today + timedelta(days=3))
    assert res.id is not None
    assert res.status == "confirmed"
    assert res.nights == 3
    assert float(res.total_amount) == 300.00


def test_checkin_checkout(db_session):
    from app.services.reservation_service import (
        create_reservation, checkin_reservation, checkout_reservation
    )
    room = Room(room_number="RSVC02", room_type="Double",
                price_per_night=120.00, status="available")
    guest = Guest(first_name="Test", last_name="Guest2",
                  email="tg2@test.com", phone="222")
    db_session.add_all([room, guest])
    db_session.flush()

    today = date.today()
    res = create_reservation(db_session, guest.id, room.id,
                             today, today + timedelta(days=2))
    res = checkin_reservation(db_session, res.id)
    assert res.status == "checked_in"

    r = db_session.get(Room, room.id)
    assert r.status == "occupied"

    res = checkout_reservation(db_session, res.id)
    assert res.status == "checked_out"

    r = db_session.get(Room, room.id)
    assert r.status == "cleaning"


def test_cancel_reservation(db_session):
    from app.services.reservation_service import create_reservation, cancel_reservation
    room = Room(room_number="RSVC03", room_type="Single",
                price_per_night=80.00, status="available")
    guest = Guest(first_name="Test", last_name="Guest3",
                  email="tg3@test.com", phone="333")
    db_session.add_all([room, guest])
    db_session.flush()

    today = date.today()
    res = create_reservation(db_session, guest.id, room.id,
                             today + timedelta(days=1), today + timedelta(days=3))
    cancelled = cancel_reservation(db_session, res.id)
    assert cancelled.status == "cancelled"


# ── Payment service ──

def test_record_payment_and_balance(db_session):
    from app.services.reservation_service import create_reservation
    from app.services.payment_service import record_payment, get_balance_due
    room = Room(room_number="PSVC01", room_type="Single",
                price_per_night=100.00, status="available")
    guest = Guest(first_name="Pay", last_name="Test",
                  email="pay@test.com", phone="444")
    db_session.add_all([room, guest])
    db_session.flush()

    today = date.today()
    res = create_reservation(db_session, guest.id, room.id,
                             today, today + timedelta(days=1))
    p = record_payment(db_session, res.id, 50.0, "cash", "deposit")
    assert p.id is not None
    assert p.status == "completed"
    balance = get_balance_due(db_session, res.id)
    assert balance == 50.0   # $100 total − $50 paid


# ── Inventory service ──

def test_restock_and_use(db_session):
    from app.services.inventory_service import add_item, restock_item, use_item
    item = add_item(db_session, "Test Soap", "Toiletry", 10, "pcs", min_quantity=5)
    assert item.quantity == 10
    item = restock_item(db_session, item.id, 20)
    assert item.quantity == 30
    item = use_item(db_session, item.id, 5)
    assert item.quantity == 25


def test_low_stock_detection(db_session):
    from app.services.inventory_service import add_item, get_low_stock_items
    add_item(db_session, "Low Cleaner", "Cleaning", 2, "litre", min_quantity=10)
    low = get_low_stock_items(db_session)
    assert any(i.name == "Low Cleaner" for i in low)


# ── Housekeeping service ──

def test_create_and_complete_housekeeping_task(db_session):
    from app.services.housekeeping_service import create_task, update_task_status
    room = Room(room_number="HSVC01", room_type="Single",
                price_per_night=90.00, status="cleaning")
    staff = Staff(first_name="Hk", last_name="Test",
                  email="hk@test.com", phone="555", role="Housekeeper")
    db_session.add_all([room, staff])
    db_session.flush()

    task = create_task(db_session, room.id, "checkout_cleaning",
                       date.today(), staff_id=staff.id, priority="high")
    assert task.status == "pending"

    task = update_task_status(db_session, task.id, "completed")
    assert task.status == "completed"
    r = db_session.get(Room, room.id)
    assert r.status == "available"


# ── Candidate service ──

def test_add_and_update_candidate(db_session):
    from app.services.candidate_service import add_candidate, update_candidate
    c = add_candidate(db_session,
        first_name="Tom", last_name="Tester",
        email="tom.tester@test.com",
        position_applied="Maintenance",
    )
    assert c.id is not None
    c = update_candidate(db_session, c.id, skills="Plumbing, Electrical")
    assert c.skills == "Plumbing, Electrical"


def test_reservation_number_format(db_session):
    from app.services.reservation_service import create_reservation
    room = Room(room_number="NFMT01", room_type="Single",
                price_per_night=90.00, status="available")
    guest = Guest(first_name="Num", last_name="Format",
                  email="numfmt@test.com", phone="666")
    db_session.add_all([room, guest])
    db_session.flush()

    today = date.today()
    res = create_reservation(db_session, guest.id, room.id,
                             today, today + timedelta(days=1))
    assert res.reservation_number.startswith("RES-")
    assert len(res.reservation_number) == 10
