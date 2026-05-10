"""Dashboard widget – overview stats and quick-action tiles."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QGridLayout,
    QScrollArea, QPushButton, QTableWidget, QTableWidgetItem, QSizePolicy
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont
from app.database import get_session
from app.models.room import Room
from app.models.reservation import Reservation
from app.services.payment_service import get_revenue_summary
from app.services.reservation_service import get_todays_arrivals, get_todays_departures
from app.services.inventory_service import get_low_stock_items
from app.utils.helpers import format_currency


def _stat_card(title: str, value: str, color: str = "#1a56db") -> QFrame:
    card = QFrame()
    card.setObjectName("stat_card")
    card.setFixedHeight(110)
    layout = QVBoxLayout(card)
    layout.setContentsMargins(16, 12, 16, 12)

    lbl_title = QLabel(title)
    lbl_title.setObjectName("card_title")

    lbl_value = QLabel(value)
    lbl_value.setObjectName("card_value")
    lbl_value.setStyleSheet(f"color: {color};")
    lbl_value.setFont(QFont("Segoe UI", 22, QFont.Weight.Bold))

    layout.addWidget(lbl_title)
    layout.addWidget(lbl_value)
    return card


class DashboardWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self.refresh()
        # Auto-refresh every 60 seconds
        self._timer = QTimer(self)
        self._timer.timeout.connect(self.refresh)
        self._timer.start(60_000)

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(20)

        title = QLabel("Dashboard")
        title.setObjectName("section_title")
        title.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        root.addWidget(title)

        # ── Stat cards row ──
        self.grid = QGridLayout()
        self.grid.setSpacing(14)
        root.addLayout(self.grid)

        # Placeholders – filled in refresh()
        self._cards: dict[str, QLabel] = {}
        card_defs = [
            ("total_rooms", "Total Rooms", "#3b82f6"),
            ("available", "Available", "#22c55e"),
            ("occupied", "Occupied", "#ef4444"),
            ("cleaning", "Cleaning", "#f59e0b"),
            ("arrivals", "Today's Arrivals", "#8b5cf6"),
            ("departures", "Today's Departures", "#06b6d4"),
            ("revenue_today", "Revenue Today", "#22c55e"),
            ("low_stock", "Low Stock Items", "#f59e0b"),
        ]
        for idx, (key, label, color) in enumerate(card_defs):
            card = _stat_card(label, "—", color)
            # Keep reference to the value label for updates
            self._cards[key] = card.findChildren(QLabel)[1]
            self.grid.addWidget(card, idx // 4, idx % 4)

        # ── Today's arrivals table ──
        arrivals_lbl = QLabel("Today's Arrivals")
        arrivals_lbl.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        root.addWidget(arrivals_lbl)

        self.arrivals_table = self._make_table(
            ["Res #", "Guest", "Room", "Check-in", "Adults", "Source"]
        )
        root.addWidget(self.arrivals_table)

        # ── Low stock alert ──
        stock_lbl = QLabel("Low Stock Alerts")
        stock_lbl.setFont(QFont("Segoe UI", 14, QFont.Weight.Bold))
        root.addWidget(stock_lbl)

        self.stock_table = self._make_table(["Item", "Category", "Qty", "Min Qty", "Unit"])
        self.stock_table.setMaximumHeight(160)
        root.addWidget(self.stock_table)

        root.addStretch()

    def _make_table(self, headers: list[str]) -> QTableWidget:
        tbl = QTableWidget(0, len(headers))
        tbl.setHorizontalHeaderLabels(headers)
        tbl.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        tbl.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        tbl.setAlternatingRowColors(True)
        tbl.horizontalHeader().setStretchLastSection(True)
        tbl.verticalHeader().setVisible(False)
        tbl.setMaximumHeight(220)
        return tbl

    def refresh(self):
        session = get_session()
        try:
            rooms = session.query(Room).all()
            by_status = {s: 0 for s in ["available", "occupied", "cleaning", "maintenance"]}
            for r in rooms:
                by_status[r.status] = by_status.get(r.status, 0) + 1

            revenue = get_revenue_summary(session)
            arrivals = get_todays_arrivals(session)
            low_stock = get_low_stock_items(session)

            self._cards["total_rooms"].setText(str(len(rooms)))
            self._cards["available"].setText(str(by_status["available"]))
            self._cards["occupied"].setText(str(by_status["occupied"]))
            self._cards["cleaning"].setText(str(by_status["cleaning"]))
            self._cards["arrivals"].setText(str(len(arrivals)))
            self._cards["departures"].setText(str(len(get_todays_departures(session))))
            self._cards["revenue_today"].setText(format_currency(revenue["today_revenue"]))
            self._cards["low_stock"].setText(str(len(low_stock)))

            # Arrivals table
            self.arrivals_table.setRowCount(0)
            for r in arrivals:
                row = self.arrivals_table.rowCount()
                self.arrivals_table.insertRow(row)
                for col, val in enumerate([
                    r.reservation_number,
                    r.guest.full_name if r.guest else "—",
                    r.room.room_number if r.room else "—",
                    str(r.check_in_date),
                    str(r.adults),
                    r.booking_source,
                ]):
                    self.arrivals_table.setItem(row, col, QTableWidgetItem(str(val)))

            # Low stock table
            self.stock_table.setRowCount(0)
            for item in low_stock:
                row = self.stock_table.rowCount()
                self.stock_table.insertRow(row)
                for col, val in enumerate([
                    item.name, item.category, str(item.quantity),
                    str(item.min_quantity), item.unit
                ]):
                    self.stock_table.setItem(row, col, QTableWidgetItem(val))
        finally:
            session.close()
