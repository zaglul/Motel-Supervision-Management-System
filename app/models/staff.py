"""Staff model – motel employees."""
from sqlalchemy import Column, Integer, String, Numeric, DateTime, Boolean, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Staff(Base):
    __tablename__ = "staff"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(200), unique=True, nullable=False)
    phone = Column(String(20), nullable=False)
    role = Column(String(100), nullable=False)           # Manager, Receptionist, Housekeeper, Maintenance, Laundry
    department = Column(String(100), default="")
    shift = Column(String(20), default="day")            # day, evening, night
    salary = Column(Numeric(10, 2), default=0)
    hire_date = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    address = Column(Text, default="")
    emergency_contact = Column(String(200), default="")
    notes = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    housekeeping_tasks = relationship("HousekeepingTask", back_populates="staff")
    maintenance_tasks = relationship("MaintenanceTask", back_populates="staff")

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def __repr__(self):
        return f"<Staff {self.full_name} – {self.role}>"
