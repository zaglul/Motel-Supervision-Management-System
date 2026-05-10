"""Reservation management widget – list, create, modify reservations."""
from datetime import date
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout,
    QLineEdit, QComboBox, QDateEdit, QSpinBox, QTextEdit,
    QMessageBox, QHeaderView, QFrame, QDoubleSpinBox
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont
from app.database import get_session
from app.models.guest import Guest
from app.models.room import Room
from app.models.reservation import Reservation
from app.services import reservation_service as rs
from app.utils.helpers import format_currency, format_date, status_color


class ReservationWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self.load_data()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        # Header
        hdr = QHBoxLayout()
        title = QLabel("Reservations")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setObjectName("section_title")
        hdr.addWidget(title)
        hdr.addStretch()

        btn_walkin = QPushButton("+ Walk-in")
        btn_walkin.setObjectName("btn_success")
        btn_walkin.clicked.connect(self._add_walkin)

        btn_new = QPushButton("+ New Reservation")
        btn_new.setObjectName("btn_primary")
        btn_new.clicked.connect(self._new_reservation)

        btn_refresh = QPushButton("Refresh")
        btn_refresh.clicked.connect(self.load_data)

        hdr.addWidget(btn_walkin)
        hdr.addWidget(btn_new)
        hdr.addWidget(btn_refresh)
        layout.addLayout(hdr)

        # Filter bar
        fbar = QHBoxLayout()
        self.filter_status = QComboBox()
        self.filter_status.addItems(["All", "confirmed", "checked_in", "checked_out", "cancelled", "walk_in"])
        self.filter_status.currentIndexChanged.connect(self.load_data)
        fbar.addWidget(QLabel("Status:"))
        fbar.addWidget(self.filter_status)
        fbar.addStretch()
        layout.addLayout(fbar)

        # Table
        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels([
            "Res #", "Guest", "Room", "Check-in", "Check-out", "Nights", "Total", "Status"
        ])
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.doubleClicked.connect(self._view_details)
        layout.addWidget(self.table)

        # Action buttons
        abar = QHBoxLayout()
        btn_checkin = QPushButton("Check-in Selected")
        btn_checkin.setObjectName("btn_success")
        btn_checkin.clicked.connect(self._checkin)

        btn_checkout = QPushButton("Check-out Selected")
        btn_checkout.clicked.connect(self._checkout)

        btn_cancel = QPushButton("Cancel Selected")
        btn_cancel.setObjectName("btn_danger")
        btn_cancel.clicked.connect(self._cancel)

        abar.addWidget(btn_checkin)
        abar.addWidget(btn_checkout)
        abar.addWidget(btn_cancel)
        abar.addStretch()
        layout.addLayout(abar)

    def load_data(self):
        session = get_session()
        try:
            status_filter = self.filter_status.currentText()
            reservations = rs.get_all_reservations(session)
            if status_filter != "All":
                reservations = [r for r in reservations if r.status == status_filter]

            self.table.setRowCount(0)
            self._res_ids = []
            for r in reservations:
                row = self.table.rowCount()
                self.table.insertRow(row)
                self._res_ids.append(r.id)
                vals = [
                    r.reservation_number,
                    r.guest.full_name if r.guest else "—",
                    r.room.room_number if r.room else "—",
                    format_date(r.check_in_date),
                    format_date(r.check_out_date),
                    str(r.nights),
                    format_currency(float(r.total_amount)),
                    r.status.replace("_", " ").title(),
                ]
                for col, val in enumerate(vals):
                    item = QTableWidgetItem(str(val))
                    if col == 7:
                        item.setForeground(
                            __import__("PyQt6.QtGui", fromlist=["QColor"]).QColor(status_color(r.status))
                        )
                    self.table.setItem(row, col, item)
        finally:
            session.close()

    def _selected_res_id(self) -> int | None:
        row = self.table.currentRow()
        if row < 0 or row >= len(self._res_ids):
            return None
        return self._res_ids[row]

    def _checkin(self):
        res_id = self._selected_res_id()
        if not res_id:
            QMessageBox.warning(self, "No Selection", "Please select a reservation first.")
            return
        session = get_session()
        try:
            r = session.get(Reservation, res_id)
            if r.status != "confirmed":
                QMessageBox.warning(self, "Invalid", f"Cannot check-in a reservation with status '{r.status}'.")
                return
            rs.checkin_reservation(session, res_id)
            QMessageBox.information(self, "Success", "Guest checked in successfully!")
            self.load_data()
        finally:
            session.close()

    def _checkout(self):
        res_id = self._selected_res_id()
        if not res_id:
            QMessageBox.warning(self, "No Selection", "Please select a reservation first.")
            return
        session = get_session()
        try:
            r = session.get(Reservation, res_id)
            if r.status != "checked_in":
                QMessageBox.warning(self, "Invalid", f"Cannot check-out a reservation with status '{r.status}'.")
                return
            rs.checkout_reservation(session, res_id)
            QMessageBox.information(self, "Success", "Guest checked out. Room queued for cleaning.")
            self.load_data()
        finally:
            session.close()

    def _cancel(self):
        res_id = self._selected_res_id()
        if not res_id:
            return
        reply = QMessageBox.question(self, "Confirm", "Cancel this reservation?")
        if reply == QMessageBox.StandardButton.Yes:
            session = get_session()
            try:
                rs.cancel_reservation(session, res_id)
                self.load_data()
            finally:
                session.close()

    def _new_reservation(self):
        dlg = ReservationDialog(self)
        if dlg.exec():
            self.load_data()

    def _add_walkin(self):
        dlg = WalkInDialog(self)
        if dlg.exec():
            self.load_data()

    def _view_details(self):
        res_id = self._selected_res_id()
        if res_id:
            dlg = ReservationDialog(self, res_id=res_id, readonly=True)
            dlg.exec()


class ReservationDialog(QDialog):
    """Create a new reservation."""
    def __init__(self, parent=None, res_id: int = None, readonly: bool = False):
        super().__init__(parent)
        self.res_id = res_id
        self.readonly = readonly
        self.setWindowTitle("Reservation Details" if readonly else "New Reservation")
        self.setMinimumWidth(500)
        self._build_ui()
        if res_id:
            self._load_reservation(res_id)

    def _build_ui(self):
        layout = QFormLayout(self)
        layout.setSpacing(10)

        session = get_session()
        try:
            guests = session.query(Guest).all()
            rooms = session.query(Room).filter(Room.status != "maintenance").all()
        finally:
            session.close()

        self.guest_cb = QComboBox()
        self.guest_cb.addItem("— Select Guest —", 0)
        for g in guests:
            self.guest_cb.addItem(f"{g.full_name} ({g.email})", g.id)

        self.room_cb = QComboBox()
        self.room_cb.addItem("— Select Room —", 0)
        for r in rooms:
            self.room_cb.addItem(f"{r.room_number} – {r.room_type} (${r.price_per_night}/night)", r.id)

        self.checkin = QDateEdit(QDate.currentDate())
        self.checkin.setCalendarPopup(True)
        self.checkout = QDateEdit(QDate.currentDate().addDays(1))
        self.checkout.setCalendarPopup(True)

        self.adults = QSpinBox()
        self.adults.setRange(1, 10)
        self.children = QSpinBox()
        self.children.setRange(0, 10)

        self.source_cb = QComboBox()
        self.source_cb.addItems(["direct", "online", "phone", "walk_in"])

        self.special_req = QTextEdit()
        self.special_req.setMaximumHeight(80)

        layout.addRow("Guest:", self.guest_cb)
        layout.addRow("Room:", self.room_cb)
        layout.addRow("Check-in:", self.checkin)
        layout.addRow("Check-out:", self.checkout)
        layout.addRow("Adults:", self.adults)
        layout.addRow("Children:", self.children)
        layout.addRow("Booking Source:", self.source_cb)
        layout.addRow("Special Requests:", self.special_req)

        if not self.readonly:
            from PyQt6.QtWidgets import QDialogButtonBox
            buttons = QDialogButtonBox(
                QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
            )
            buttons.accepted.connect(self._save)
            buttons.rejected.connect(self.reject)
            layout.addRow(buttons)

        if self.readonly:
            for w in [self.guest_cb, self.room_cb, self.checkin, self.checkout,
                      self.adults, self.children, self.source_cb, self.special_req]:
                w.setEnabled(False)

    def _load_reservation(self, res_id: int):
        session = get_session()
        try:
            r = session.get(Reservation, res_id)
            if not r:
                return
            # Set combo box selections
            for i in range(self.guest_cb.count()):
                if self.guest_cb.itemData(i) == r.guest_id:
                    self.guest_cb.setCurrentIndex(i)
            for i in range(self.room_cb.count()):
                if self.room_cb.itemData(i) == r.room_id:
                    self.room_cb.setCurrentIndex(i)
            self.checkin.setDate(QDate(r.check_in_date.year, r.check_in_date.month, r.check_in_date.day))
            self.checkout.setDate(QDate(r.check_out_date.year, r.check_out_date.month, r.check_out_date.day))
            self.adults.setValue(r.adults)
            self.children.setValue(r.children)
            idx = self.source_cb.findText(r.booking_source)
            if idx >= 0:
                self.source_cb.setCurrentIndex(idx)
            self.special_req.setPlainText(r.special_requests)
        finally:
            session.close()

    def _save(self):
        guest_id = self.guest_cb.currentData()
        room_id = self.room_cb.currentData()
        if not guest_id or not room_id:
            QMessageBox.warning(self, "Required", "Please select a guest and a room.")
            return
        ci = self.checkin.date().toPyDate()
        co = self.checkout.date().toPyDate()
        if co <= ci:
            QMessageBox.warning(self, "Invalid Dates", "Check-out must be after check-in.")
            return
        session = get_session()
        try:
            rs.create_reservation(
                session, guest_id, room_id, ci, co,
                adults=self.adults.value(),
                children=self.children.value(),
                booking_source=self.source_cb.currentText(),
                special_requests=self.special_req.toPlainText(),
            )
            QMessageBox.information(self, "Success", "Reservation created!")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        finally:
            session.close()


class WalkInDialog(QDialog):
    """Quick walk-in check-in form."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Walk-in Check-in")
        self.setMinimumWidth(460)
        self._build_ui()

    def _build_ui(self):
        layout = QFormLayout(self)
        layout.setSpacing(10)

        self.first_name = QLineEdit()
        self.last_name = QLineEdit()
        self.email = QLineEdit()
        self.phone = QLineEdit()

        session = get_session()
        try:
            rooms = session.query(Room).filter(Room.status == "available").all()
        finally:
            session.close()

        self.room_cb = QComboBox()
        for r in rooms:
            self.room_cb.addItem(f"{r.room_number} – {r.room_type} (${r.price_per_night}/night)", r.id)

        self.checkout_date = QDateEdit(QDate.currentDate().addDays(1))
        self.checkout_date.setCalendarPopup(True)
        self.adults = QSpinBox()
        self.adults.setRange(1, 10)

        layout.addRow("First Name:", self.first_name)
        layout.addRow("Last Name:", self.last_name)
        layout.addRow("Email:", self.email)
        layout.addRow("Phone:", self.phone)
        layout.addRow("Room:", self.room_cb)
        layout.addRow("Check-out Date:", self.checkout_date)
        layout.addRow("Adults:", self.adults)

        from PyQt6.QtWidgets import QDialogButtonBox
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def _save(self):
        if not all([self.first_name.text(), self.last_name.text(),
                    self.email.text(), self.phone.text()]):
            QMessageBox.warning(self, "Required", "Please fill all guest fields.")
            return
        room_id = self.room_cb.currentData()
        if not room_id:
            QMessageBox.warning(self, "Required", "Please select a room.")
            return
        session = get_session()
        try:
            # Create guest
            from app.services.reservation_service import create_walkin
            guest = Guest(
                first_name=self.first_name.text(),
                last_name=self.last_name.text(),
                email=self.email.text(),
                phone=self.phone.text(),
            )
            session.add(guest)
            session.flush()
            co = self.checkout_date.date().toPyDate()
            create_walkin(session, guest.id, room_id, co, self.adults.value())
            QMessageBox.information(self, "Success", "Walk-in guest checked in!")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        finally:
            session.close()
