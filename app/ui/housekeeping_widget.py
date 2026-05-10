"""Housekeeping task tracking widget."""
from datetime import date
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout,
    QComboBox, QDateEdit, QTextEdit, QMessageBox, QHeaderView
)
from PyQt6.QtCore import QDate
from PyQt6.QtGui import QFont, QColor
from app.database import get_session
from app.models.staff import Staff
from app.models.room import Room
from app.services import housekeeping_service as hs
from app.utils.helpers import status_color, format_date


class HousekeepingWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self.load_data()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        hdr = QHBoxLayout()
        title = QLabel("Housekeeping")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setObjectName("section_title")
        hdr.addWidget(title)
        hdr.addStretch()

        btn_add = QPushButton("+ New Task")
        btn_add.setObjectName("btn_primary")
        btn_add.clicked.connect(self._add_task)
        btn_refresh = QPushButton("Refresh")
        btn_refresh.clicked.connect(self.load_data)
        hdr.addWidget(btn_add)
        hdr.addWidget(btn_refresh)
        layout.addLayout(hdr)

        # Filter
        fbar = QHBoxLayout()
        self.filter_cb = QComboBox()
        self.filter_cb.addItems(["All", "Today", "pending", "in_progress", "completed"])
        self.filter_cb.currentIndexChanged.connect(self.load_data)
        fbar.addWidget(QLabel("Filter:"))
        fbar.addWidget(self.filter_cb)
        fbar.addStretch()
        layout.addLayout(fbar)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels([
            "Room", "Task Type", "Priority", "Assigned To", "Date", "Status", "Notes"
        ])
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)

        abar = QHBoxLayout()
        for label, status, obj in [
            ("Start Task", "in_progress", "btn_primary"),
            ("Complete Task", "completed", "btn_success"),
            ("Skip Task", "skipped", "btn_danger"),
        ]:
            btn = QPushButton(label)
            btn.setObjectName(obj)
            btn.clicked.connect(lambda _, s=status: self._update_status(s))
            abar.addWidget(btn)
        abar.addStretch()
        layout.addLayout(abar)

    def load_data(self):
        session = get_session()
        try:
            f = self.filter_cb.currentText()
            if f == "Today":
                tasks = hs.get_todays_tasks(session)
            else:
                tasks = hs.get_all_tasks(session)
                if f not in ("All", "Today"):
                    tasks = [t for t in tasks if t.status == f]

            self.table.setRowCount(0)
            self._task_ids = []
            for t in tasks:
                row = self.table.rowCount()
                self.table.insertRow(row)
                self._task_ids.append(t.id)
                staff_name = t.staff.full_name if t.staff else "Unassigned"
                room_num = t.room.room_number if t.room else "—"
                for col, val in enumerate([
                    room_num,
                    t.task_type.replace("_", " ").title(),
                    t.priority.title(),
                    staff_name,
                    format_date(t.scheduled_date),
                    t.status.replace("_", " ").title(),
                    t.notes[:40] if t.notes else "",
                ]):
                    item = QTableWidgetItem(str(val))
                    if col == 5:
                        item.setForeground(QColor(status_color(t.status)))
                    self.table.setItem(row, col, item)
        finally:
            session.close()

    def _selected_task_id(self):
        row = self.table.currentRow()
        if row < 0 or row >= len(self._task_ids):
            return None
        return self._task_ids[row]

    def _update_status(self, new_status: str):
        task_id = self._selected_task_id()
        if not task_id:
            QMessageBox.warning(self, "No Selection", "Please select a task first.")
            return
        session = get_session()
        try:
            hs.update_task_status(session, task_id, new_status)
            self.load_data()
        finally:
            session.close()

    def _add_task(self):
        dlg = HousekeepingTaskDialog(self)
        if dlg.exec():
            self.load_data()


class HousekeepingTaskDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("New Housekeeping Task")
        self.setMinimumWidth(400)
        self._build_ui()

    def _build_ui(self):
        layout = QFormLayout(self)
        layout.setSpacing(10)

        session = get_session()
        try:
            rooms = session.query(Room).all()
            staff = session.query(Staff).filter(
                Staff.is_active == True,
                Staff.role.in_(["Housekeeper", "Manager"])
            ).all()
        finally:
            session.close()

        self.room_cb = QComboBox()
        for r in rooms:
            self.room_cb.addItem(f"{r.room_number} – {r.room_type}", r.id)

        self.task_cb = QComboBox()
        self.task_cb.addItems(["checkout_cleaning", "daily_refresh", "deep_clean", "inspection", "turndown"])

        self.priority_cb = QComboBox()
        self.priority_cb.addItems(["low", "normal", "high", "urgent"])

        self.staff_cb = QComboBox()
        self.staff_cb.addItem("Unassigned", None)
        for s in staff:
            self.staff_cb.addItem(s.full_name, s.id)

        self.date = QDateEdit(QDate.currentDate())
        self.date.setCalendarPopup(True)

        self.notes = QTextEdit()
        self.notes.setMaximumHeight(70)

        layout.addRow("Room:", self.room_cb)
        layout.addRow("Task Type:", self.task_cb)
        layout.addRow("Priority:", self.priority_cb)
        layout.addRow("Assign To:", self.staff_cb)
        layout.addRow("Scheduled Date:", self.date)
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
            hs.create_task(
                session,
                room_id=self.room_cb.currentData(),
                task_type=self.task_cb.currentText(),
                scheduled_date=self.date.date().toPyDate(),
                staff_id=self.staff_cb.currentData(),
                priority=self.priority_cb.currentText(),
                notes=self.notes.toPlainText(),
            )
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        finally:
            session.close()
