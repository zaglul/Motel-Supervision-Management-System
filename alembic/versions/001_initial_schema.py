"""Initial database schema

Revision ID: 001
Revises:
Create Date: 2025-01-01 00:00:00
"""
from alembic import op
import sqlalchemy as sa

revision = "001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "rooms",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("room_number", sa.String(10), unique=True, nullable=False),
        sa.Column("room_type", sa.String(50), nullable=False),
        sa.Column("floor", sa.Integer, default=1),
        sa.Column("price_per_night", sa.Numeric(10, 2), nullable=False),
        sa.Column("status", sa.String(20), default="available"),
        sa.Column("is_smoking", sa.Boolean, default=False),
        sa.Column("max_occupancy", sa.Integer, default=2),
        sa.Column("description", sa.String(500), default=""),
        sa.Column("amenities", sa.String(500), default=""),
        sa.Column("created_at", sa.DateTime),
        sa.Column("updated_at", sa.DateTime),
    )

    op.create_table(
        "guests",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("first_name", sa.String(100), nullable=False),
        sa.Column("last_name", sa.String(100), nullable=False),
        sa.Column("email", sa.String(200), unique=True, nullable=False),
        sa.Column("phone", sa.String(20), nullable=False),
        sa.Column("id_proof_type", sa.String(50), default=""),
        sa.Column("id_proof_number", sa.String(100), default=""),
        sa.Column("address", sa.Text, default=""),
        sa.Column("city", sa.String(100), default=""),
        sa.Column("country", sa.String(100), default=""),
        sa.Column("notes", sa.Text, default=""),
        sa.Column("created_at", sa.DateTime),
        sa.Column("updated_at", sa.DateTime),
    )

    op.create_table(
        "staff",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("first_name", sa.String(100), nullable=False),
        sa.Column("last_name", sa.String(100), nullable=False),
        sa.Column("email", sa.String(200), unique=True, nullable=False),
        sa.Column("phone", sa.String(20), nullable=False),
        sa.Column("role", sa.String(100), nullable=False),
        sa.Column("department", sa.String(100), default=""),
        sa.Column("shift", sa.String(20), default="day"),
        sa.Column("salary", sa.Numeric(10, 2), default=0),
        sa.Column("hire_date", sa.DateTime),
        sa.Column("is_active", sa.Boolean, default=True),
        sa.Column("address", sa.Text, default=""),
        sa.Column("emergency_contact", sa.String(200), default=""),
        sa.Column("notes", sa.Text, default=""),
        sa.Column("created_at", sa.DateTime),
        sa.Column("updated_at", sa.DateTime),
    )

    op.create_table(
        "reservations",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("reservation_number", sa.String(20), unique=True, nullable=False),
        sa.Column("guest_id", sa.Integer, sa.ForeignKey("guests.id"), nullable=False),
        sa.Column("room_id", sa.Integer, sa.ForeignKey("rooms.id"), nullable=False),
        sa.Column("check_in_date", sa.Date, nullable=False),
        sa.Column("check_out_date", sa.Date, nullable=False),
        sa.Column("actual_check_in", sa.DateTime),
        sa.Column("actual_check_out", sa.DateTime),
        sa.Column("adults", sa.Integer, default=1),
        sa.Column("children", sa.Integer, default=0),
        sa.Column("status", sa.String(20), default="confirmed"),
        sa.Column("booking_source", sa.String(50), default="direct"),
        sa.Column("special_requests", sa.Text, default=""),
        sa.Column("total_amount", sa.Numeric(10, 2), default=0),
        sa.Column("notes", sa.Text, default=""),
        sa.Column("created_at", sa.DateTime),
        sa.Column("updated_at", sa.DateTime),
    )

    op.create_table(
        "payments",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("reservation_id", sa.Integer, sa.ForeignKey("reservations.id"), nullable=False),
        sa.Column("amount", sa.Numeric(10, 2), nullable=False),
        sa.Column("payment_method", sa.String(50), nullable=False),
        sa.Column("payment_type", sa.String(50), default="full"),
        sa.Column("transaction_id", sa.String(100), default=""),
        sa.Column("status", sa.String(20), default="completed"),
        sa.Column("notes", sa.Text, default=""),
        sa.Column("paid_at", sa.DateTime),
        sa.Column("created_at", sa.DateTime),
    )

    op.create_table(
        "housekeeping_tasks",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("room_id", sa.Integer, sa.ForeignKey("rooms.id"), nullable=False),
        sa.Column("staff_id", sa.Integer, sa.ForeignKey("staff.id")),
        sa.Column("task_type", sa.String(50), nullable=False),
        sa.Column("status", sa.String(20), default="pending"),
        sa.Column("priority", sa.String(10), default="normal"),
        sa.Column("scheduled_date", sa.Date, nullable=False),
        sa.Column("started_at", sa.DateTime),
        sa.Column("completed_at", sa.DateTime),
        sa.Column("notes", sa.Text, default=""),
        sa.Column("checklist", sa.Text, default=""),
        sa.Column("created_at", sa.DateTime),
    )

    op.create_table(
        "laundry_items",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("room_id", sa.Integer, sa.ForeignKey("rooms.id")),
        sa.Column("item_name", sa.String(100), nullable=False),
        sa.Column("quantity", sa.Integer, default=1),
        sa.Column("status", sa.String(20), default="dirty"),
        sa.Column("laundry_date", sa.Date),
        sa.Column("returned_date", sa.Date),
        sa.Column("notes", sa.Text, default=""),
        sa.Column("created_at", sa.DateTime),
        sa.Column("updated_at", sa.DateTime),
    )

    op.create_table(
        "inventory_items",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("category", sa.String(100), nullable=False),
        sa.Column("quantity", sa.Integer, default=0),
        sa.Column("unit", sa.String(30), default="pcs"),
        sa.Column("min_quantity", sa.Integer, default=5),
        sa.Column("cost_per_unit", sa.Numeric(10, 2), default=0),
        sa.Column("supplier", sa.String(200), default=""),
        sa.Column("location", sa.String(100), default=""),
        sa.Column("notes", sa.Text, default=""),
        sa.Column("last_restocked", sa.DateTime),
        sa.Column("created_at", sa.DateTime),
        sa.Column("updated_at", sa.DateTime),
    )

    op.create_table(
        "maintenance_tasks",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("equipment_name", sa.String(200), nullable=False),
        sa.Column("equipment_location", sa.String(200), default=""),
        sa.Column("issue_description", sa.Text, nullable=False),
        sa.Column("priority", sa.String(10), default="normal"),
        sa.Column("status", sa.String(20), default="open"),
        sa.Column("staff_id", sa.Integer, sa.ForeignKey("staff.id")),
        sa.Column("scheduled_date", sa.Date),
        sa.Column("completed_date", sa.Date),
        sa.Column("cost", sa.Numeric(10, 2), default=0),
        sa.Column("parts_used", sa.Text, default=""),
        sa.Column("resolution_notes", sa.Text, default=""),
        sa.Column("next_service_date", sa.Date),
        sa.Column("created_at", sa.DateTime),
        sa.Column("updated_at", sa.DateTime),
    )

    op.create_table(
        "candidates",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("first_name", sa.String(100), nullable=False),
        sa.Column("last_name", sa.String(100), nullable=False),
        sa.Column("email", sa.String(200), unique=True, nullable=False),
        sa.Column("phone", sa.String(20), default=""),
        sa.Column("position_applied", sa.String(200), nullable=False),
        sa.Column("resume_path", sa.String(500), default=""),
        sa.Column("resume_text", sa.Text, default=""),
        sa.Column("skills", sa.Text, default=""),
        sa.Column("experience_years", sa.Float, default=0),
        sa.Column("education", sa.String(500), default=""),
        sa.Column("ai_score", sa.Float, default=0),
        sa.Column("ai_summary", sa.Text, default=""),
        sa.Column("status", sa.String(30), default="applied"),
        sa.Column("is_shortlisted", sa.Boolean, default=False),
        sa.Column("interview_date", sa.DateTime),
        sa.Column("notes", sa.Text, default=""),
        sa.Column("applied_at", sa.DateTime),
        sa.Column("updated_at", sa.DateTime),
    )


def downgrade() -> None:
    for table in reversed([
        "candidates", "maintenance_tasks", "inventory_items",
        "laundry_items", "housekeeping_tasks", "payments",
        "reservations", "staff", "guests", "rooms"
    ]):
        op.drop_table(table)
