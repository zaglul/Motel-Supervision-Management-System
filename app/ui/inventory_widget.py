"""Inventory & supplies management widget."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout,
    QComboBox, QSpinBox, QDoubleSpinBox, QLineEdit, QTextEdit,
    QMessageBox, QHeaderView
)
from PyQt6.QtGui import QFont, QColor
from app.database import get_session
from app.models.inventory import InventoryItem
from app.services import inventory_service as inv
from app.utils.helpers import format_currency


class InventoryWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self.load_data()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        hdr = QHBoxLayout()
        title = QLabel("Inventory & Supplies")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setObjectName("section_title")
        hdr.addWidget(title)
        hdr.addStretch()

        btn_add = QPushButton("+ Add Item")
        btn_add.setObjectName("btn_primary")
        btn_add.clicked.connect(self._add_item)
        btn_refresh = QPushButton("Refresh")
        btn_refresh.clicked.connect(self.load_data)
        hdr.addWidget(btn_add)
        hdr.addWidget(btn_refresh)
        layout.addLayout(hdr)

        # Low stock banner
        self.low_stock_lbl = QLabel()
        self.low_stock_lbl.setStyleSheet("color: #f59e0b; font-weight: bold;")
        layout.addWidget(self.low_stock_lbl)

        # Category filter
        fbar = QHBoxLayout()
        self.cat_filter = QComboBox()
        self.cat_filter.addItems([
            "All", "Linen", "Toiletry", "Cleaning", "F&B", "Maintenance", "Office"
        ])
        self.cat_filter.currentIndexChanged.connect(self.load_data)
        fbar.addWidget(QLabel("Category:"))
        fbar.addWidget(self.cat_filter)
        fbar.addStretch()
        layout.addLayout(fbar)

        self.table = QTableWidget(0, 8)
        self.table.setHorizontalHeaderLabels([
            "Name", "Category", "Qty", "Unit", "Min Qty", "Cost/Unit", "Supplier", "Location"
        ])
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)

        abar = QHBoxLayout()
        btn_restock = QPushButton("Restock")
        btn_restock.setObjectName("btn_success")
        btn_restock.clicked.connect(self._restock)
        btn_use = QPushButton("Use Stock")
        btn_use.clicked.connect(self._use_stock)
        btn_edit = QPushButton("Edit Item")
        btn_edit.setObjectName("btn_primary")
        btn_edit.clicked.connect(self._edit_item)
        abar.addWidget(btn_restock)
        abar.addWidget(btn_use)
        abar.addWidget(btn_edit)
        abar.addStretch()
        layout.addLayout(abar)

    def load_data(self):
        session = get_session()
        try:
            items = inv.get_all_items(session)
            cat = self.cat_filter.currentText()
            if cat != "All":
                items = [i for i in items if i.category == cat]

            low = [i for i in items if i.needs_reorder]
            self.low_stock_lbl.setText(
                f"⚠ {len(low)} items below minimum stock level" if low else ""
            )

            self.table.setRowCount(0)
            self._item_ids = []
            for item in items:
                row = self.table.rowCount()
                self.table.insertRow(row)
                self._item_ids.append(item.id)
                for col, val in enumerate([
                    item.name, item.category, str(item.quantity), item.unit,
                    str(item.min_quantity), format_currency(float(item.cost_per_unit)),
                    item.supplier, item.location,
                ]):
                    tbl_item = QTableWidgetItem(str(val))
                    if col == 2 and item.needs_reorder:
                        tbl_item.setForeground(QColor("#ef4444"))
                    self.table.setItem(row, col, tbl_item)
        finally:
            session.close()

    def _selected_item_id(self):
        row = self.table.currentRow()
        if row < 0 or row >= len(self._item_ids):
            return None
        return self._item_ids[row]

    def _restock(self):
        item_id = self._selected_item_id()
        if not item_id:
            QMessageBox.warning(self, "No Selection", "Select an item first.")
            return
        from PyQt6.QtWidgets import QInputDialog
        qty, ok = QInputDialog.getInt(self, "Restock", "Quantity to add:", 1, 1, 10000)
        if ok:
            session = get_session()
            try:
                inv.restock_item(session, item_id, qty)
                self.load_data()
            finally:
                session.close()

    def _use_stock(self):
        item_id = self._selected_item_id()
        if not item_id:
            QMessageBox.warning(self, "No Selection", "Select an item first.")
            return
        from PyQt6.QtWidgets import QInputDialog
        qty, ok = QInputDialog.getInt(self, "Use Stock", "Quantity used:", 1, 1, 10000)
        if ok:
            session = get_session()
            try:
                inv.use_item(session, item_id, qty)
                self.load_data()
            finally:
                session.close()

    def _add_item(self):
        dlg = InventoryItemDialog(self)
        if dlg.exec():
            self.load_data()

    def _edit_item(self):
        item_id = self._selected_item_id()
        if item_id:
            dlg = InventoryItemDialog(self, item_id=item_id)
            if dlg.exec():
                self.load_data()


class InventoryItemDialog(QDialog):
    def __init__(self, parent=None, item_id: int = None):
        super().__init__(parent)
        self.item_id = item_id
        self.setWindowTitle("Edit Item" if item_id else "Add Inventory Item")
        self.setMinimumWidth(400)
        self._build_ui()
        if item_id:
            self._load(item_id)

    def _build_ui(self):
        layout = QFormLayout(self)
        layout.setSpacing(10)

        self.name = QLineEdit()
        self.category = QComboBox()
        self.category.addItems(["Linen", "Toiletry", "Cleaning", "F&B", "Maintenance", "Office"])
        self.quantity = QSpinBox()
        self.quantity.setRange(0, 100000)
        self.unit = QComboBox()
        self.unit.setEditable(True)
        self.unit.addItems(["pcs", "kg", "litre", "box", "roll", "pair", "set"])
        self.min_qty = QSpinBox()
        self.min_qty.setRange(0, 10000)
        self.min_qty.setValue(5)
        self.cost = QDoubleSpinBox()
        self.cost.setRange(0, 999999)
        self.cost.setPrefix("$ ")
        self.supplier = QLineEdit()
        self.location = QLineEdit()

        layout.addRow("Name:", self.name)
        layout.addRow("Category:", self.category)
        layout.addRow("Quantity:", self.quantity)
        layout.addRow("Unit:", self.unit)
        layout.addRow("Min Quantity:", self.min_qty)
        layout.addRow("Cost Per Unit:", self.cost)
        layout.addRow("Supplier:", self.supplier)
        layout.addRow("Location:", self.location)

        from PyQt6.QtWidgets import QDialogButtonBox
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def _load(self, item_id: int):
        session = get_session()
        try:
            item = session.get(InventoryItem, item_id)
            self.name.setText(item.name)
            idx = self.category.findText(item.category)
            if idx >= 0:
                self.category.setCurrentIndex(idx)
            self.quantity.setValue(item.quantity)
            self.unit.setCurrentText(item.unit)
            self.min_qty.setValue(item.min_quantity)
            self.cost.setValue(float(item.cost_per_unit))
            self.supplier.setText(item.supplier)
            self.location.setText(item.location)
        finally:
            session.close()

    def _save(self):
        if not self.name.text():
            QMessageBox.warning(self, "Required", "Item name is required.")
            return
        session = get_session()
        try:
            if self.item_id:
                inv.update_item(session, self.item_id,
                    name=self.name.text(), category=self.category.currentText(),
                    quantity=self.quantity.value(), unit=self.unit.currentText(),
                    min_quantity=self.min_qty.value(), cost_per_unit=self.cost.value(),
                    supplier=self.supplier.text(), location=self.location.text())
            else:
                inv.add_item(session, self.name.text(), self.category.currentText(),
                    self.quantity.value(), self.unit.currentText(),
                    self.min_qty.value(), self.cost.value(),
                    self.supplier.text(), self.location.text())
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        finally:
            session.close()
