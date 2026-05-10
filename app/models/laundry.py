"""Laundry item model – tracks linen and laundry items per room."""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Date
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class LaundryItem(Base):
    __tablename__ = "laundry_items"

    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(Integer, ForeignKey("rooms.id"), nullable=True)
    item_name = Column(String(100), nullable=False)      # bed_sheet, pillow_case, towel, bathrobe, etc.
    quantity = Column(Integer, default=1)
    status = Column(String(20), default="dirty")         # dirty, in_wash, clean, returned, damaged
    laundry_date = Column(Date, default=datetime.utcnow)
    returned_date = Column(Date, nullable=True)
    notes = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    room = relationship("Room", back_populates="laundry_items")

    def __repr__(self):
        return f"<LaundryItem {self.item_name} x{self.quantity} – {self.status}>"
