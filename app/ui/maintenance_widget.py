"""Equipment maintenance tracking widget."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout,
    QComboBox, QDoubleSpinBox, QLineEdit, QTextEdit,
    QMessageBox, QHeaderView, QDateEdit
)
from PyQt6.QtCore import QDate
from PyQt6.QtGui import QFont, QColor
from app.database import get_session
from app.models.staff import Staff
from app.services import maintenance_service as ms
from app.utils.helpers import status_color, format_date, format_currency


class MaintenanceWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self.load_data()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        hdr = QHBoxLayout()
        title = QLabel("Maintenance")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setObjectName("section_title")
        hdr.addWidget(title)
        hdr.addStretch()

        btn_add = QPushButton("+ Report Issue")
        btn_add.setObjectName("btn_primary")
        btn_add.clicked.connect(self._add_task)
        btn_refresh = QPushButton("Refresh")
        btn_refresh.clicked.connect(self.load_data)
        hdr.addWidget(btn_add)
        hdr.addWidget(btn_refresh)
        layout.addLayout(hdr)

        fbar = QHBoxLayout()
        self.filter_cb = QComboBox()
        self.filter_cb.addItems(["All Open", "All", "open", "in_progress", "completed", "deferred"])
        self.filter_cb.currentIndexChanged.connect(self.load_data)
        fbar.addWidget(QLabel("Filter:"))
        fbar.addWidget(self.filter_cb)
        fbar.addStretch()
        layout.addLayout(fbar)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels([
            "Equipment", "Location", "Priority", "Assigned To", "Scheduled", "Status", "Cost"
        ])
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.doubleClicked.connect(self._edit_task)
        layout.addWidget(self.table)

        abar = QHBoxLayout()
        for label, status in [
            ("Start", "in_progress"), ("Complete", "completed"), ("Defer", "deferred")
        ]:
            btn = QPushButton(label)
            btn.clicked.connect(lambda _, s=status: self._update_status(s))
            abar.addWidget(btn)
        btn_edit = QPushButton("Edit / Update")
        btn_edit.setObjectName("btn_primary")
        btn_edit.clicked.connect(self._edit_task)
        abar.addWidget(btn_edit)
        abar.addStretch()
        layout.addLayout(abar)

    def load_data(self):
        session = get_session()
        try:
            f = self.filter_cb.currentText()
            if f == "All Open":
                tasks = ms.get_open_tasks(session)
            else:
                tasks = ms.get_all_tasks(session)
                if f not in ("All", "All Open"):
                    tasks = [t for t in tasks if t.status == f]

            self.table.setRowCount(0)
            self._task_ids = []
            for t in tasks:
                row = self.table.rowCount()
                self.table.insertRow(row)
                self._task_ids.append(t.id)
                staff_name = t.staff.full_name if t.staff else "Unassigned"
                for col, val in enumerate([
                    t.equipment_name, t.equipment_location,
                    t.priority.title(), staff_name,
                    format_date(t.scheduled_date),
                    t.status.replace("_", " ").title(),
                    format_currency(float(t.cost)),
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
            QMessageBox.warning(self, "No Selection", "Select a task first.")
            return
        session = get_session()
        try:
            ms.update_task(session, task_id, status=new_status)
            self.load_data()
        finally:
            session.close()

    def _add_task(self):
        dlg = MaintenanceTaskDialog(self)
        if dlg.exec():
            self.load_data()

    def _edit_task(self):
        task_id = self._selected_task_id()
        if task_id:
            dlg = MaintenanceTaskDialog(self, task_id=task_id)
            if dlg.exec():
                self.load_data()


class MaintenanceTaskDialog(QDialog):
    def __init__(self, parent=None, task_id: int = None):
        super().__init__(parent)
        self.task_id = task_id
        self.setWindowTitle("Edit Task" if task_id else "Report Maintenance Issue")
        self.setMinimumWidth(440)
        self._build_ui()
        if task_id:
            self._load(task_id)

    def _build_ui(self):
        layout = QFormLayout(self)
        layout.setSpacing(10)

        session = get_session()
        try:
            staff = session.query(Staff).filter(Staff.is_active == True).all()
        finally:
            session.close()

        self.equipment = QLineEdit()
        self.equipment.setPlaceholderText("e.g. HVAC Unit, Elevator, Pool Pump")
        self.location = QLineEdit()
        self.location.setPlaceholderText("e.g. Floor 2, Room 201, Basement")
        self.issue = QTextEdit()
        self.issue.setMaximumHeight(80)
        self.priority = QComboBox()
        self.priority.addItems(["low", "normal", "high", "urgent"])
        self.priority.setCurrentText("normal")
        self.staff_cb = QComboBox()
        self.staff_cb.addItem("Unassigned", None)
        for s in staff:
            self.staff_cb.addItem(s.full_name, s.id)
        self.scheduled = QDateEdit(QDate.currentDate())
        self.scheduled.setCalendarPopup(True)
        self.cost = QDoubleSpinBox()
        self.cost.setRange(0, 999999)
        self.cost.setPrefix("$ ")
        self.resolution = QTextEdit()
        self.resolution.setMaximumHeight(60)

        layout.addRow("Equipment:", self.equipment)
        layout.addRow("Location:", self.location)
        layout.addRow("Issue:", self.issue)
        layout.addRow("Priority:", self.priority)
        layout.addRow("Assign To:", self.staff_cb)
        layout.addRow("Scheduled Date:", self.scheduled)
        layout.addRow("Cost:", self.cost)
        layout.addRow("Resolution Notes:", self.resolution)

        from PyQt6.QtWidgets import QDialogButtonBox
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def _load(self, task_id: int):
        from app.models.maintenance import MaintenanceTask
        session = get_session()
        try:
            t = session.get(MaintenanceTask, task_id)
            self.equipment.setText(t.equipment_name)
            self.location.setText(t.equipment_location)
            self.issue.setPlainText(t.issue_description)
            idx = self.priority.findText(t.priority)
            if idx >= 0:
                self.priority.setCurrentIndex(idx)
            for i in range(self.staff_cb.count()):
                if self.staff_cb.itemData(i) == t.staff_id:
                    self.staff_cb.setCurrentIndex(i)
            if t.scheduled_date:
                self.scheduled.setDate(QDate(t.scheduled_date.year, t.scheduled_date.month, t.scheduled_date.day))
            self.cost.setValue(float(t.cost))
            self.resolution.setPlainText(t.resolution_notes)
        finally:
            session.close()

    def _save(self):
        if not self.equipment.text() or not self.issue.toPlainText():
            QMessageBox.warning(self, "Required", "Equipment and issue are required.")
            return
        session = get_session()
        try:
            if self.task_id:
                ms.update_task(session, self.task_id,
                    equipment_name=self.equipment.text(),
                    equipment_location=self.location.text(),
                    issue_description=self.issue.toPlainText(),
                    priority=self.priority.currentText(),
                    staff_id=self.staff_cb.currentData(),
                    scheduled_date=self.scheduled.date().toPyDate(),
                    cost=self.cost.value(),
                    resolution_notes=self.resolution.toPlainText(),
                )
            else:
                ms.create_task(session,
                    equipment_name=self.equipment.text(),
                    issue_description=self.issue.toPlainText(),
                    priority=self.priority.currentText(),
                    equipment_location=self.location.text(),
                    staff_id=self.staff_cb.currentData(),
                    scheduled_date=self.scheduled.date().toPyDate(),
                )
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        finally:
            session.close()
