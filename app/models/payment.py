"""Payment model – records each financial transaction."""
from sqlalchemy import Column, Integer, String, Numeric, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    reservation_id = Column(Integer, ForeignKey("reservations.id"), nullable=False)
    amount = Column(Numeric(10, 2), nullable=False)
    payment_method = Column(String(50), nullable=False)  # cash, card, bank_transfer, online
    payment_type = Column(String(50), default="full")    # deposit, partial, full, refund
    transaction_id = Column(String(100), default="")
    status = Column(String(20), default="completed")     # pending, completed, failed, refunded
    notes = Column(Text, default="")
    paid_at = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    reservation = relationship("Reservation", back_populates="payments")

    def __repr__(self):
        return f"<Payment ${self.amount} via {self.payment_method} – {self.status}>"
