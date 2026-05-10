"""Inventory item model – supplies and stock tracking."""
from sqlalchemy import Column, Integer, String, Numeric, DateTime, Text
from datetime import datetime
from app.database import Base


class InventoryItem(Base):
    __tablename__ = "inventory_items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    category = Column(String(100), nullable=False)       # Linen, Toiletry, Cleaning, F&B, Maintenance, Office
    quantity = Column(Integer, default=0)
    unit = Column(String(30), default="pcs")             # pcs, kg, litre, box, roll
    min_quantity = Column(Integer, default=5)            # Trigger reorder below this
    cost_per_unit = Column(Numeric(10, 2), default=0)
    supplier = Column(String(200), default="")
    location = Column(String(100), default="")           # storage room / shelf
    notes = Column(Text, default="")
    last_restocked = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @property
    def needs_reorder(self):
        return self.quantity <= self.min_quantity

    def __repr__(self):
        return f"<InventoryItem {self.name} – {self.quantity} {self.unit}>"
