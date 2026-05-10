"""Global stylesheet and colour palette for the application."""

PALETTE = {
    "bg_dark": "#0f172a",
    "bg_panel": "#1e293b",
    "bg_card": "#334155",
    "accent": "#1a56db",
    "accent_hover": "#1d4ed8",
    "success": "#22c55e",
    "warning": "#f59e0b",
    "danger": "#ef4444",
    "text_primary": "#f8fafc",
    "text_secondary": "#94a3b8",
    "border": "#475569",
}

APP_STYLESHEET = """
QMainWindow, QDialog {
    background-color: #0f172a;
}

QWidget {
    background-color: #0f172a;
    color: #f8fafc;
    font-family: 'Segoe UI', 'Arial', sans-serif;
    font-size: 13px;
}

/* ─── Sidebar ─── */
QFrame#sidebar {
    background-color: #1e293b;
    border-right: 1px solid #334155;
}

/* ─── Nav Buttons ─── */
QPushButton#nav_btn {
    background-color: transparent;
    color: #94a3b8;
    border: none;
    border-radius: 8px;
    padding: 10px 16px;
    text-align: left;
    font-size: 13px;
    font-weight: 500;
}
QPushButton#nav_btn:hover {
    background-color: #334155;
    color: #f8fafc;
}
QPushButton#nav_btn:checked {
    background-color: #1a56db;
    color: #ffffff;
}

/* ─── Primary Button ─── */
QPushButton#btn_primary {
    background-color: #1a56db;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 8px 18px;
    font-weight: 600;
}
QPushButton#btn_primary:hover { background-color: #1d4ed8; }
QPushButton#btn_primary:pressed { background-color: #1e40af; }

/* ─── Danger Button ─── */
QPushButton#btn_danger {
    background-color: #ef4444;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 8px 18px;
    font-weight: 600;
}
QPushButton#btn_danger:hover { background-color: #dc2626; }

/* ─── Success Button ─── */
QPushButton#btn_success {
    background-color: #22c55e;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 8px 18px;
    font-weight: 600;
}
QPushButton#btn_success:hover { background-color: #16a34a; }

/* ─── Secondary Button ─── */
QPushButton {
    background-color: #334155;
    color: #f8fafc;
    border: 1px solid #475569;
    border-radius: 6px;
    padding: 7px 14px;
}
QPushButton:hover { background-color: #475569; }

/* ─── Table ─── */
QTableWidget {
    background-color: #1e293b;
    alternate-background-color: #263548;
    gridline-color: #334155;
    border: 1px solid #334155;
    border-radius: 6px;
    selection-background-color: #1a56db;
}
QTableWidget::item { padding: 6px; color: #f8fafc; }
QHeaderView::section {
    background-color: #0f172a;
    color: #94a3b8;
    padding: 8px;
    border: none;
    border-bottom: 2px solid #1a56db;
    font-weight: 600;
}

/* ─── Inputs ─── */
QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox, QDoubleSpinBox {
    background-color: #1e293b;
    border: 1px solid #475569;
    border-radius: 5px;
    padding: 6px 10px;
    color: #f8fafc;
}
QLineEdit:focus, QTextEdit:focus { border-color: #1a56db; }

QComboBox {
    background-color: #1e293b;
    border: 1px solid #475569;
    border-radius: 5px;
    padding: 6px 10px;
    color: #f8fafc;
}
QComboBox QAbstractItemView {
    background-color: #1e293b;
    selection-background-color: #1a56db;
    color: #f8fafc;
}

QDateEdit {
    background-color: #1e293b;
    border: 1px solid #475569;
    border-radius: 5px;
    padding: 6px 10px;
    color: #f8fafc;
}
QDateEdit::drop-down { border: none; }

/* ─── Labels ─── */
QLabel#section_title {
    font-size: 18px;
    font-weight: 700;
    color: #f8fafc;
    padding: 4px 0;
}
QLabel#card_title {
    font-size: 13px;
    font-weight: 600;
    color: #94a3b8;
}
QLabel#card_value {
    font-size: 26px;
    font-weight: 700;
    color: #f8fafc;
}

/* ─── Cards ─── */
QFrame#stat_card {
    background-color: #1e293b;
    border: 1px solid #334155;
    border-radius: 10px;
}

/* ─── Scrollbar ─── */
QScrollBar:vertical {
    background: #1e293b;
    width: 8px;
    border-radius: 4px;
}
QScrollBar::handle:vertical {
    background: #475569;
    border-radius: 4px;
    min-height: 20px;
}

/* ─── GroupBox ─── */
QGroupBox {
    border: 1px solid #334155;
    border-radius: 8px;
    margin-top: 12px;
    padding: 10px;
    font-weight: 600;
    color: #94a3b8;
}
QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 8px;
    color: #1a56db;
}

/* ─── Tab Widget ─── */
QTabWidget::pane { border: 1px solid #334155; }
QTabBar::tab {
    background: #1e293b;
    color: #94a3b8;
    padding: 8px 16px;
    border-bottom: 2px solid transparent;
}
QTabBar::tab:selected {
    color: #1a56db;
    border-bottom: 2px solid #1a56db;
}

/* ─── Splitter ─── */
QSplitter::handle { background-color: #334155; }

/* ─── Progress Bar ─── */
QProgressBar {
    background-color: #334155;
    border-radius: 4px;
    text-align: center;
    color: white;
    height: 14px;
}
QProgressBar::chunk {
    background-color: #1a56db;
    border-radius: 4px;
}
"""
