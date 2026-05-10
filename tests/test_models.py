"""
Unit tests for ORM models.
Requires a live PostgreSQL database (see .env).
Run: python -m pytest tests/ -v
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import pytest
from datetime import date
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models.room import Room
from app.models.guest import Guest
from app.models.reservation import Reservation
from app.models.staff import Staff
from app.models.inventory import InventoryItem
from app.models.candidate import Candidate


@pytest.fixture(scope="module")
def engine():
    """Use an in-memory SQLite engine for fast, isolated tests."""
    eng = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(eng)
    return eng


@pytest.fixture
def session(engine):
    Session = sessionmaker(bind=engine)
    s = Session()
    yield s
    s.rollback()
    s.close()


# ── Room model ──

def test_room_creation(session):
    room = Room(room_number="TEST01", room_type="Single",
                price_per_night=79.00, status="available")
    session.add(room)
    session.flush()
    assert room.id is not None
    assert room.room_number == "TEST01"
    assert room.status == "available"


def test_room_repr(session):
    room = Room(room_number="TEST02", room_type="Double", price_per_night=99.00)
    session.add(room)
    session.flush()
    assert "TEST02" in repr(room)


# ── Guest model ──

def test_guest_full_name(session):
    guest = Guest(first_name="Jane", last_name="Doe",
                  email="jane.test@example.com", phone="+1-555-0000")
    session.add(guest)
    session.flush()
    assert guest.full_name == "Jane Doe"


def test_guest_unique_email(session):
    g1 = Guest(first_name="A", last_name="B", email="unique@test.com", phone="123")
    g2 = Guest(first_name="C", last_name="D", email="unique@test.com", phone="456")
    session.add(g1)
    session.flush()
    session.add(g2)
    with pytest.raises(Exception):
        session.flush()
    session.rollback()


# ── Reservation model ──

def test_reservation_nights(session):
    room = Room(room_number="RES01", room_type="Double", price_per_night=120.00)
    guest = Guest(first_name="Bob", last_name="Test",
                  email="bob.res@test.com", phone="000")
    session.add_all([room, guest])
    session.flush()

    res = Reservation(
        reservation_number="RES-001",
        guest_id=guest.id,
        room_id=room.id,
        check_in_date=date(2026, 6, 1),
        check_out_date=date(2026, 6, 5),
    )
    session.add(res)
    session.flush()
    assert res.nights == 4


# ── Staff model ──

def test_staff_full_name(session):
    s = Staff(first_name="Maria", last_name="Garcia",
              email="maria.test@motel.com", phone="999", role="Receptionist")
    session.add(s)
    session.flush()
    assert s.full_name == "Maria Garcia"
    assert s.is_active is True


# ── Inventory model ──

def test_inventory_needs_reorder(session):
    item = InventoryItem(name="Test Item", category="Cleaning",
                         quantity=3, unit="pcs", min_quantity=10)
    session.add(item)
    session.flush()
    assert item.needs_reorder is True


def test_inventory_no_reorder(session):
    item = InventoryItem(name="Well Stocked", category="Linen",
                         quantity=50, unit="pcs", min_quantity=10)
    session.add(item)
    session.flush()
    assert item.needs_reorder is False


# ── Candidate model ──

def test_candidate_ai_scoring_fields(session):
    c = Candidate(
        first_name="Alice", last_name="Applicant",
        email="alice.app@test.com", position_applied="Receptionist",
    )
    session.add(c)
    session.flush()
    assert c.ai_score == 0
    assert c.is_shortlisted is False
    assert c.status == "applied"
    assert c.full_name == "Alice Applicant"
