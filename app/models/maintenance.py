"""Maintenance task model – equipment and facility maintenance tracking."""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Date, Numeric
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class MaintenanceTask(Base):
    __tablename__ = "maintenance_tasks"

    id = Column(Integer, primary_key=True, index=True)
    equipment_name = Column(String(200), nullable=False)
    equipment_location = Column(String(200), default="")
    issue_description = Column(Text, nullable=False)
    priority = Column(String(10), default="normal")      # low, normal, high, urgent
    status = Column(String(20), default="open")          # open, in_progress, completed, deferred, cancelled
    staff_id = Column(Integer, ForeignKey("staff.id"), nullable=True)
    scheduled_date = Column(Date, nullable=True)
    completed_date = Column(Date, nullable=True)
    cost = Column(Numeric(10, 2), default=0)
    parts_used = Column(Text, default="")
    resolution_notes = Column(Text, default="")
    next_service_date = Column(Date, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    staff = relationship("Staff", back_populates="maintenance_tasks")

    def __repr__(self):
        return f"<MaintenanceTask {self.equipment_name} – {self.status}>"
