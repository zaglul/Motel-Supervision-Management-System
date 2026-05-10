"""Housekeeping task model – room cleaning and maintenance assignments."""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Date
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class HousekeepingTask(Base):
    __tablename__ = "housekeeping_tasks"

    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, ForeignKey("rooms.id"), nullable=False)
    staff_id = Column(Integer, ForeignKey("staff.id"), nullable=True)
    task_type = Column(String(50), nullable=False)       # checkout_cleaning, daily_refresh, deep_clean, inspection
    status = Column(String(20), default="pending")       # pending, in_progress, completed, skipped
    priority = Column(String(10), default="normal")      # low, normal, high, urgent
    scheduled_date = Column(Date, nullable=False)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    notes = Column(Text, default="")
    checklist = Column(Text, default="")                 # JSON-like checklist items
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    room = relationship("Room", back_populates="housekeeping_tasks")
    staff = relationship("Staff", back_populates="housekeeping_tasks")

    def __repr__(self):
        return f"<HousekeepingTask Room {self.room_id} – {self.task_type} – {self.status}>"
