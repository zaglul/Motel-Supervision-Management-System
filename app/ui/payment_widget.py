"""Payment & billing management widget."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout,
    QComboBox, QDoubleSpinBox, QLineEdit, QTextEdit,
    QMessageBox, QHeaderView
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QColor
from app.database import get_session
from app.models.payment import Payment
from app.models.reservation import Reservation
from app.services import payment_service as ps
from app.utils.helpers import format_currency, format_datetime


class PaymentWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self.load_data()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        hdr = QHBoxLayout()
        title = QLabel("Payments & Billing")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setObjectName("section_title")
        hdr.addWidget(title)
        hdr.addStretch()

        btn_add = QPushButton("+ Record Payment")
        btn_add.setObjectName("btn_primary")
        btn_add.clicked.connect(self._add_payment)

        btn_refresh = QPushButton("Refresh")
        btn_refresh.clicked.connect(self.load_data)

        hdr.addWidget(btn_add)
        hdr.addWidget(btn_refresh)
        layout.addLayout(hdr)

        # Summary row
        self.lbl_total = QLabel("Total Revenue: —")
        self.lbl_total.setStyleSheet("color: #22c55e; font-size: 15px; font-weight: bold;")
        self.lbl_today = QLabel("Today: —")
        self.lbl_today.setStyleSheet("color: #3b82f6; font-size: 14px; font-weight: bold;")

        srow = QHBoxLayout()
        srow.addWidget(self.lbl_total)
        srow.addWidget(self.lbl_today)
        srow.addStretch()
        layout.addLayout(srow)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels([
            "Date", "Reservation", "Guest", "Method", "Type", "Status", "Amount"
        ])
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)

    def load_data(self):
        session = get_session()
        try:
            payments = ps.get_all_payments(session)
            revenue = ps.get_revenue_summary(session)

            self.lbl_total.setText(f"Total Revenue: {format_currency(revenue['total_revenue'])}")
            self.lbl_today.setText(f"Today: {format_currency(revenue['today_revenue'])}")

            self.table.setRowCount(0)
            self._payment_ids = []
            for p in payments:
                row = self.table.rowCount()
                self.table.insertRow(row)
                self._payment_ids.append(p.id)
                guest_name = p.reservation.guest.full_name if (p.reservation and p.reservation.guest) else "—"
                res_num = p.reservation.reservation_number if p.reservation else "—"
                for col, val in enumerate([
                    format_datetime(p.paid_at), res_num, guest_name,
                    p.payment_method.title(), p.payment_type.title(),
                    p.status.title(), format_currency(float(p.amount)),
                ]):
                    item = QTableWidgetItem(str(val))
                    if col == 5:
                        color = "#22c55e" if p.status == "completed" else "#ef4444"
                        item.setForeground(QColor(color))
                    self.table.setItem(row, col, item)
        finally:
            session.close()

    def _add_payment(self):
        dlg = PaymentDialog(self)
        if dlg.exec():
            self.load_data()


class PaymentDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Record Payment")
        self.setMinimumWidth(420)
        self._build_ui()

    def _build_ui(self):
        layout = QFormLayout(self)
        layout.setSpacing(10)

        session = get_session()
        try:
            reservations = session.query(Reservation).filter(
                Reservation.status.in_(["confirmed", "checked_in"])
            ).all()
        finally:
            session.close()

        self.res_cb = QComboBox()
        self.res_cb.addItem("— Select Reservation —", 0)
        for r in reservations:
            guest = r.guest.full_name if r.guest else "Unknown"
            self.res_cb.addItem(f"{r.reservation_number} – {guest}", r.id)
        self.res_cb.currentIndexChanged.connect(self._update_balance)

        self.lbl_balance = QLabel("Balance due: —")
        self.lbl_balance.setStyleSheet("color: #f59e0b; font-weight: bold;")

        self.amount = QDoubleSpinBox()
        self.amount.setRange(0.01, 999999.99)
        self.amount.setPrefix("$ ")
        self.amount.setDecimals(2)

        self.method_cb = QComboBox()
        self.method_cb.addItems(["cash", "card", "bank_transfer", "online"])

        self.type_cb = QComboBox()
        self.type_cb.addItems(["full", "deposit", "partial", "refund"])

        self.txn_id = QLineEdit()
        self.txn_id.setPlaceholderText("Transaction / reference ID (optional)")

        self.notes = QTextEdit()
        self.notes.setMaximumHeight(70)

        layout.addRow("Reservation:", self.res_cb)
        layout.addRow("", self.lbl_balance)
        layout.addRow("Amount:", self.amount)
        layout.addRow("Payment Method:", self.method_cb)
        layout.addRow("Payment Type:", self.type_cb)
        layout.addRow("Transaction ID:", self.txn_id)
        layout.addRow("Notes:", self.notes)

        from PyQt6.QtWidgets import QDialogButtonBox
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def _update_balance(self):
        res_id = self.res_cb.currentData()
        if not res_id:
            self.lbl_balance.setText("Balance due: —")
            return
        session = get_session()
        try:
            balance = ps.get_balance_due(session, res_id)
            self.lbl_balance.setText(f"Balance due: {format_currency(balance)}")
            self.amount.setValue(balance)
        finally:
            session.close()

    def _save(self):
        res_id = self.res_cb.currentData()
        if not res_id:
            QMessageBox.warning(self, "Required", "Please select a reservation.")
            return
        session = get_session()
        try:
            ps.record_payment(
                session, res_id,
                amount=self.amount.value(),
                payment_method=self.method_cb.currentText(),
                payment_type=self.type_cb.currentText(),
                transaction_id=self.txn_id.text(),
                notes=self.notes.toPlainText(),
            )
            QMessageBox.information(self, "Success", "Payment recorded!")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        finally:
            session.close()
