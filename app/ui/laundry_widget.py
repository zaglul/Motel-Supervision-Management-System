"""Laundry & linen tracking widget."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout,
    QComboBox, QSpinBox, QTextEdit, QMessageBox, QHeaderView, QDateEdit
)
from PyQt6.QtCore import QDate
from PyQt6.QtGui import QFont, QColor
from app.database import get_session
from app.models.laundry import LaundryItem
from app.models.room import Room
from app.utils.helpers import status_color, format_date


class LaundryWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self.load_data()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        hdr = QHBoxLayout()
        title = QLabel("Laundry & Linen")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setObjectName("section_title")
        hdr.addWidget(title)
        hdr.addStretch()

        btn_add = QPushButton("+ Add Items")
        btn_add.setObjectName("btn_primary")
        btn_add.clicked.connect(self._add_item)
        btn_refresh = QPushButton("Refresh")
        btn_refresh.clicked.connect(self.load_data)
        hdr.addWidget(btn_add)
        hdr.addWidget(btn_refresh)
        layout.addLayout(hdr)

        self.filter_cb = QComboBox()
        self.filter_cb.addItems(["All", "dirty", "in_wash", "clean", "returned", "damaged"])
        self.filter_cb.currentIndexChanged.connect(self.load_data)
        fbar = QHBoxLayout()
        fbar.addWidget(QLabel("Status:"))
        fbar.addWidget(self.filter_cb)
        fbar.addStretch()
        layout.addLayout(fbar)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels([
            "Item", "Room", "Qty", "Laundry Date", "Status", "Notes"
        ])
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)

        abar = QHBoxLayout()
        for label, status in [("Send to Wash", "in_wash"), ("Mark Clean", "clean"),
                               ("Mark Returned", "returned"), ("Mark Damaged", "damaged")]:
            btn = QPushButton(label)
            btn.clicked.connect(lambda _, s=status: self._update_status(s))
            abar.addWidget(btn)
        abar.addStretch()
        layout.addLayout(abar)

    def load_data(self):
        session = get_session()
        try:
            items = session.query(LaundryItem).order_by(LaundryItem.laundry_date.desc()).all()
            f = self.filter_cb.currentText()
            if f != "All":
                items = [i for i in items if i.status == f]

            self.table.setRowCount(0)
            self._item_ids = []
            for item in items:
                row = self.table.rowCount()
                self.table.insertRow(row)
                self._item_ids.append(item.id)
                room = item.room.room_number if item.room else "—"
                for col, val in enumerate([
                    item.item_name.replace("_", " ").title(), room,
                    str(item.quantity), format_date(item.laundry_date),
                    item.status.replace("_", " ").title(), item.notes[:40],
                ]):
                    i = QTableWidgetItem(str(val))
                    if col == 4:
                        i.setForeground(QColor(status_color(item.status)))
                    self.table.setItem(row, col, i)
        finally:
            session.close()

    def _selected_item_id(self):
        row = self.table.currentRow()
        if row < 0 or row >= len(self._item_ids):
            return None
        return self._item_ids[row]

    def _update_status(self, new_status: str):
        item_id = self._selected_item_id()
        if not item_id:
            QMessageBox.warning(self, "No Selection", "Select a laundry item first.")
            return
        session = get_session()
        try:
            item = session.get(LaundryItem, item_id)
            item.status = new_status
            if new_status == "returned":
                from datetime import date
                item.returned_date = date.today()
            session.commit()
            self.load_data()
        finally:
            session.close()

    def _add_item(self):
        dlg = LaundryItemDialog(self)
        if dlg.exec():
            self.load_data()


class LaundryItemDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Laundry Items")
        self.setMinimumWidth(380)
        self._build_ui()

    def _build_ui(self):
        layout = QFormLayout(self)
        layout.setSpacing(10)

        session = get_session()
        try:
            rooms = session.query(Room).all()
        finally:
            session.close()

        self.item_cb = QComboBox()
        self.item_cb.setEditable(True)
        self.item_cb.addItems([
            "bed_sheet", "pillow_case", "duvet_cover", "towel",
            "bath_mat", "bathrobe", "face_cloth", "curtain"
        ])

        self.room_cb = QComboBox()
        self.room_cb.addItem("No specific room", None)
        for r in rooms:
            self.room_cb.addItem(r.room_number, r.id)

        self.qty = QSpinBox()
        self.qty.setRange(1, 100)

        self.date = QDateEdit(QDate.currentDate())
        self.date.setCalendarPopup(True)

        self.notes = QTextEdit()
        self.notes.setMaximumHeight(60)

        layout.addRow("Item:", self.item_cb)
        layout.addRow("Room:", self.room_cb)
        layout.addRow("Quantity:", self.qty)
        layout.addRow("Date:", self.date)
        layout.addRow("Notes:", self.notes)

        from PyQt6.QtWidgets import QDialogButtonBox
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def _save(self):
        session = get_session()
        try:
            item = LaundryItem(
                item_name=self.item_cb.currentText(),
                room_id=self.room_cb.currentData(),
                quantity=self.qty.value(),
                laundry_date=self.date.date().toPyDate(),
                notes=self.notes.toPlainText(),
                status="dirty",
            )
            session.add(item)
            session.commit()
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        finally:
            session.close()
