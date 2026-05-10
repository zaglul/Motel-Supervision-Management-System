"""Staff management widget."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout,
    QLineEdit, QComboBox, QDoubleSpinBox, QTextEdit,
    QMessageBox, QHeaderView, QCheckBox, QDateEdit
)
from PyQt6.QtCore import QDate
from PyQt6.QtGui import QFont, QColor
from app.database import get_session
from app.models.staff import Staff
from app.utils.helpers import format_currency


class StaffWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self.load_data()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        hdr = QHBoxLayout()
        title = QLabel("Staff Management")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setObjectName("section_title")
        hdr.addWidget(title)
        hdr.addStretch()

        btn_add = QPushButton("+ Add Staff")
        btn_add.setObjectName("btn_primary")
        btn_add.clicked.connect(self._add_staff)

        btn_refresh = QPushButton("Refresh")
        btn_refresh.clicked.connect(self.load_data)

        hdr.addWidget(btn_add)
        hdr.addWidget(btn_refresh)
        layout.addLayout(hdr)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels([
            "Name", "Role", "Department", "Shift", "Email", "Phone", "Status"
        ])
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.doubleClicked.connect(self._edit_staff)
        layout.addWidget(self.table)

        abar = QHBoxLayout()
        btn_edit = QPushButton("Edit Selected")
        btn_edit.setObjectName("btn_primary")
        btn_edit.clicked.connect(self._edit_staff)
        btn_deactivate = QPushButton("Toggle Active")
        btn_deactivate.clicked.connect(self._toggle_active)
        abar.addWidget(btn_edit)
        abar.addWidget(btn_deactivate)
        abar.addStretch()
        layout.addLayout(abar)

    def load_data(self):
        session = get_session()
        try:
            staff_list = session.query(Staff).order_by(Staff.role).all()
            self.table.setRowCount(0)
            self._staff_ids = []
            for s in staff_list:
                row = self.table.rowCount()
                self.table.insertRow(row)
                self._staff_ids.append(s.id)
                status_text = "Active" if s.is_active else "Inactive"
                for col, val in enumerate([
                    s.full_name, s.role, s.department, s.shift.title(),
                    s.email, s.phone, status_text,
                ]):
                    item = QTableWidgetItem(str(val))
                    if col == 6:
                        item.setForeground(QColor("#22c55e" if s.is_active else "#ef4444"))
                    self.table.setItem(row, col, item)
        finally:
            session.close()

    def _selected_staff_id(self):
        row = self.table.currentRow()
        if row < 0 or row >= len(self._staff_ids):
            return None
        return self._staff_ids[row]

    def _add_staff(self):
        dlg = StaffDialog(self)
        if dlg.exec():
            self.load_data()

    def _edit_staff(self):
        staff_id = self._selected_staff_id()
        if staff_id:
            dlg = StaffDialog(self, staff_id=staff_id)
            if dlg.exec():
                self.load_data()

    def _toggle_active(self):
        staff_id = self._selected_staff_id()
        if not staff_id:
            return
        session = get_session()
        try:
            s = session.get(Staff, staff_id)
            s.is_active = not s.is_active
            session.commit()
            self.load_data()
        finally:
            session.close()


class StaffDialog(QDialog):
    def __init__(self, parent=None, staff_id: int = None):
        super().__init__(parent)
        self.staff_id = staff_id
        self.setWindowTitle("Edit Staff" if staff_id else "Add Staff")
        self.setMinimumWidth(440)
        self._build_ui()
        if staff_id:
            self._load(staff_id)

    def _build_ui(self):
        layout = QFormLayout(self)
        layout.setSpacing(10)

        self.first_name = QLineEdit()
        self.last_name = QLineEdit()
        self.email = QLineEdit()
        self.phone = QLineEdit()
        self.role = QComboBox()
        self.role.addItems([
            "Manager", "Receptionist", "Housekeeper",
            "Maintenance", "Laundry", "Security", "Chef", "Waiter"
        ])
        self.department = QLineEdit()
        self.shift = QComboBox()
        self.shift.addItems(["day", "evening", "night"])
        self.salary = QDoubleSpinBox()
        self.salary.setRange(0, 999999)
        self.salary.setPrefix("$ ")
        self.address = QTextEdit()
        self.address.setMaximumHeight(60)
        self.emergency_contact = QLineEdit()
        self.is_active = QCheckBox("Active")
        self.is_active.setChecked(True)

        layout.addRow("First Name:", self.first_name)
        layout.addRow("Last Name:", self.last_name)
        layout.addRow("Email:", self.email)
        layout.addRow("Phone:", self.phone)
        layout.addRow("Role:", self.role)
        layout.addRow("Department:", self.department)
        layout.addRow("Shift:", self.shift)
        layout.addRow("Salary:", self.salary)
        layout.addRow("Address:", self.address)
        layout.addRow("Emergency Contact:", self.emergency_contact)
        layout.addRow("", self.is_active)

        from PyQt6.QtWidgets import QDialogButtonBox
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def _load(self, staff_id: int):
        session = get_session()
        try:
            s = session.get(Staff, staff_id)
            self.first_name.setText(s.first_name)
            self.last_name.setText(s.last_name)
            self.email.setText(s.email)
            self.phone.setText(s.phone)
            idx = self.role.findText(s.role)
            if idx >= 0:
                self.role.setCurrentIndex(idx)
            self.department.setText(s.department)
            idx = self.shift.findText(s.shift)
            if idx >= 0:
                self.shift.setCurrentIndex(idx)
            self.salary.setValue(float(s.salary))
            self.address.setPlainText(s.address)
            self.emergency_contact.setText(s.emergency_contact)
            self.is_active.setChecked(s.is_active)
        finally:
            session.close()

    def _save(self):
        if not all([self.first_name.text(), self.last_name.text(),
                    self.email.text(), self.phone.text()]):
            QMessageBox.warning(self, "Required", "Please fill all required fields.")
            return
        session = get_session()
        try:
            if self.staff_id:
                s = session.get(Staff, self.staff_id)
            else:
                s = Staff()
                session.add(s)
            s.first_name = self.first_name.text()
            s.last_name = self.last_name.text()
            s.email = self.email.text()
            s.phone = self.phone.text()
            s.role = self.role.currentText()
            s.department = self.department.text()
            s.shift = self.shift.currentText()
            s.salary = self.salary.value()
            s.address = self.address.toPlainText()
            s.emergency_contact = self.emergency_contact.text()
            s.is_active = self.is_active.isChecked()
            session.commit()
            QMessageBox.information(self, "Success", "Staff saved!")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        finally:
            session.close()
