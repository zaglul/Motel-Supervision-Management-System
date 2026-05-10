"""Room model – represents a physical motel room."""
from sqlalchemy import Column, Integer, String, Numeric, Boolean, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    room_number = Column(String(10), unique=True, nullable=False)
    room_type = Column(String(50), nullable=False)      # Single, Double, Suite, Deluxe
    floor = Column(Integer, default=1)
    price_per_night = Column(Numeric(10, 2), nullable=False)
    status = Column(String(20), default="available")    # available, occupied, maintenance, cleaning
    is_smoking = Column(Boolean, default=False)
    max_occupancy = Column(Integer, default=2)
    description = Column(String(500), default="")
    amenities = Column(String(500), default="")         # comma-separated list
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    reservations = relationship("Reservation", back_populates="room")
    housekeeping_tasks = relationship("HousekeepingTask", back_populates="room")
    laundry_items = relationship("LaundryItem", back_populates="room")

    def __repr__(self):
        return f"<Room {self.room_number} ({self.room_type}) – {self.status}>"
