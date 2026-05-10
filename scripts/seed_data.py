"""
Seed the database with sample demo data.
Run:  python scripts/seed_data.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from datetime import date, datetime, timedelta
from app.database import get_session, init_db
from app.models.room import Room
from app.models.guest import Guest
from app.models.staff import Staff
from app.models.inventory import InventoryItem
from app.models.maintenance import MaintenanceTask
from app.models.candidate import Candidate
from app.services.reservation_service import create_reservation
from app.services.payment_service import record_payment
from app.services.housekeeping_service import create_task as create_hk_task
from app.models.laundry import LaundryItem


def seed():
    print("Initializing database…")
    init_db()
    session = get_session()

    # Skip seeding entirely if data already exists
    if session.query(Room).count() > 0:
        print("Database already has data — skipping seed.")
        session.close()
        return

    print("Seeding rooms…")
    rooms_data = [
        ("101", "Single", 1, 79.00, "available"),
        ("102", "Single", 1, 79.00, "occupied"),
        ("103", "Double", 1, 119.00, "available"),
        ("104", "Double", 1, 119.00, "cleaning"),
        ("201", "Deluxe", 2, 159.00, "available"),
        ("202", "Deluxe", 2, 159.00, "available"),
        ("203", "Suite",  2, 229.00, "available"),
        ("204", "Suite",  2, 229.00, "maintenance"),
        ("301", "Double", 3, 129.00, "available"),
        ("302", "Single", 3, 89.00,  "available"),
    ]
    rooms = []
    for num, rtype, floor, price, status in rooms_data:
        r = Room(
            room_number=num, room_type=rtype, floor=floor,
            price_per_night=price, status=status,
            amenities="WiFi, TV, AC, Mini-bar" if rtype == "Suite" else "WiFi, TV, AC",
        )
        session.add(r)
        rooms.append(r)
    session.flush()

    print("Seeding guests…")
    guests_data = [
        ("Alice", "Johnson", "alice@example.com", "+1-555-0101", "New York, USA"),
        ("Bob", "Williams", "bob@example.com", "+1-555-0102", "London, UK"),
        ("Carol", "Smith", "carol@example.com", "+1-555-0103", "Toronto, Canada"),
        ("David", "Brown", "david@example.com", "+1-555-0104", "Sydney, Australia"),
        ("Eva", "Martinez", "eva@example.com", "+1-555-0105", "Madrid, Spain"),
    ]
    guests = []
    for fn, ln, email, phone, address in guests_data:
        g = Guest(first_name=fn, last_name=ln, email=email, phone=phone, address=address)
        session.add(g)
        guests.append(g)
    session.flush()

    print("Seeding staff…")
    staff_data = [
        ("James", "Carter", "james@motel.com", "+1-555-1001", "Manager", "day", 65000),
        ("Mary", "Evans", "mary@motel.com", "+1-555-1002", "Receptionist", "day", 38000),
        ("Tom", "Davis", "tom@motel.com", "+1-555-1003", "Housekeeper", "day", 32000),
        ("Sue", "Wilson", "sue@motel.com", "+1-555-1004", "Housekeeper", "evening", 32000),
        ("Mike", "Taylor", "mike@motel.com", "+1-555-1005", "Maintenance", "day", 40000),
    ]
    staff_members = []
    for fn, ln, email, phone, role, shift, salary in staff_data:
        s = Staff(first_name=fn, last_name=ln, email=email, phone=phone,
                  role=role, shift=shift, salary=salary, is_active=True)
        session.add(s)
        staff_members.append(s)
    session.flush()

    print("Seeding reservations & payments…")
    today = date.today()
    res1 = create_reservation(session, guests[0].id, rooms[0].id,
        today, today + timedelta(days=3), adults=1, booking_source="online")
    record_payment(session, res1.id, float(res1.total_amount), "card", "full")

    res2 = create_reservation(session, guests[1].id, rooms[2].id,
        today - timedelta(days=1), today + timedelta(days=2), adults=2, booking_source="direct")
    from app.services.reservation_service import checkin_reservation
    checkin_reservation(session, res2.id)
    record_payment(session, res2.id, float(res2.total_amount) * 0.5, "cash", "deposit")

    res3 = create_reservation(session, guests[2].id, rooms[4].id,
        today + timedelta(days=2), today + timedelta(days=5), adults=2, children=1)

    print("Seeding housekeeping tasks…")
    create_hk_task(session, rooms[3].id, "checkout_cleaning", today,
                   staff_id=staff_members[2].id, priority="high")
    create_hk_task(session, rooms[1].id, "daily_refresh", today,
                   staff_id=staff_members[3].id, priority="normal")

    print("Seeding inventory…")
    inventory_data = [
        ("Bed Sheets (King)", "Linen", 50, "pcs", 10, 8.50),
        ("Pillow Cases", "Linen", 120, "pcs", 20, 3.00),
        ("Bath Towels", "Linen", 80, "pcs", 15, 6.00),
        ("Shampoo (250ml)", "Toiletry", 200, "pcs", 30, 1.50),
        ("Body Wash (250ml)", "Toiletry", 3, "pcs", 30, 1.75),   # Low stock!
        ("Toilet Paper Roll", "Toiletry", 300, "roll", 50, 0.50),
        ("All-Purpose Cleaner", "Cleaning", 4, "litre", 10, 4.00),  # Low stock!
        ("Trash Bags (50-pack)", "Cleaning", 25, "box", 5, 6.00),
        ("Coffee Sachets", "F&B", 500, "pcs", 100, 0.25),
        ("Tea Bags", "F&B", 2, "box", 10, 3.50),                  # Low stock!
    ]
    for name, cat, qty, unit, min_qty, cost in inventory_data:
        item = InventoryItem(name=name, category=cat, quantity=qty, unit=unit,
                             min_quantity=min_qty, cost_per_unit=cost)
        session.add(item)

    print("Seeding maintenance tasks…")
    mt1 = MaintenanceTask(
        equipment_name="HVAC Unit Room 204",
        equipment_location="Room 204, Floor 2",
        issue_description="Compressor making loud noise and not cooling properly.",
        priority="high", status="open",
        staff_id=staff_members[4].id,
        scheduled_date=today,
    )
    mt2 = MaintenanceTask(
        equipment_name="Elevator",
        equipment_location="Lobby",
        issue_description="Elevator doors taking too long to close.",
        priority="normal", status="in_progress",
        staff_id=staff_members[4].id,
        scheduled_date=today + timedelta(days=1),
    )
    mt3 = MaintenanceTask(
        equipment_name="Swimming Pool Pump",
        equipment_location="Outdoor Pool",
        issue_description="Annual service and filter replacement.",
        priority="low", status="completed",
        completed_date=today - timedelta(days=3),
        cost=350.00,
    )
    session.add_all([mt1, mt2, mt3])

    print("Seeding candidates…")
    candidates_data = [
        ("Sarah", "Lee", "sarah.lee@email.com", "+1-555-2001", "Receptionist",
         "Customer Service, Communication, MS Office, Hospitality", 3, "Bachelor in Hospitality"),
        ("John", "Patel", "john.patel@email.com", "+1-555-2002", "Manager",
         "Leadership, Operations, Budget Management, Staff Training", 8, "MBA in Hotel Management"),
        ("Lisa", "Chen", "lisa.chen@email.com", "+1-555-2003", "Housekeeper",
         "Cleaning, Time Management, Attention to Detail", 2, "High School Diploma"),
        ("Ahmed", "Hassan", "ahmed.hassan@email.com", "+1-555-2004", "Maintenance",
         "Electrical, Plumbing, HVAC, Troubleshooting", 5, "Vocational Certificate"),
        ("Maria", "Rodriguez", "maria.r@email.com", "+1-555-2005", "Receptionist",
         "Bilingual Spanish/English, Customer Service, PMS Software", 4, "Associate in Business"),
    ]
    for fn, ln, email, phone, pos, skills, exp, edu in candidates_data:
        c = Candidate(
            first_name=fn, last_name=ln, email=email, phone=phone,
            position_applied=pos, skills=skills, experience_years=exp,
            education=edu, status="applied",
            resume_text=f"{fn} {ln}\n{email}\n{phone}\n\nPosition: {pos}\n\nSkills: {skills}\n\nExperience: {exp} years\n\nEducation: {edu}",
        )
        session.add(c)

    session.commit()
    session.close()
    print("\nSeed data loaded successfully!")
    print("Rooms: 10 | Guests: 5 | Staff: 5 | Reservations: 3 | Candidates: 5")
    print("Low stock items: 3 (to test dashboard alerts)")
    print("Maintenance tasks: 3 (open, in_progress, completed)")


if __name__ == "__main__":
    seed()
