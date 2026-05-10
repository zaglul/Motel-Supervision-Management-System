"""Inventory and stock management."""
from datetime import datetime, timezone
from sqlalchemy.orm import Session
from app.models.inventory import InventoryItem


def add_item(
    session: Session,
    name: str,
    category: str,
    quantity: int,
    unit: str,
    min_quantity: int = 5,
    cost_per_unit: float = 0,
    supplier: str = "",
    location: str = "",
) -> InventoryItem:
    item = InventoryItem(
        name=name,
        category=category,
        quantity=quantity,
        unit=unit,
        min_quantity=min_quantity,
        cost_per_unit=cost_per_unit,
        supplier=supplier,
        location=location,
    )
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


def restock_item(session: Session, item_id: int, quantity_added: int) -> InventoryItem:
    item = session.get(InventoryItem, item_id)
    item.quantity += quantity_added
    item.last_restocked = datetime.now(timezone.utc)
    session.commit()
    return item


def use_item(session: Session, item_id: int, quantity_used: int) -> InventoryItem:
    item = session.get(InventoryItem, item_id)
    item.quantity = max(0, item.quantity - quantity_used)
    session.commit()
    return item


def get_low_stock_items(session: Session) -> list[InventoryItem]:
    items = session.query(InventoryItem).all()
    return [i for i in items if i.needs_reorder]


def get_all_items(session: Session) -> list[InventoryItem]:
    return session.query(InventoryItem).order_by(InventoryItem.category, InventoryItem.name).all()


def update_item(session: Session, item_id: int, **kwargs) -> InventoryItem:
    item = session.get(InventoryItem, item_id)
    for key, value in kwargs.items():
        if hasattr(item, key):
            setattr(item, key, value)
    session.commit()
    return item
