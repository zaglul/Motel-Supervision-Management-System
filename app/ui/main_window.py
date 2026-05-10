"""Main application window with sidebar navigation."""
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QPushButton, QLabel, QFrame, QStackedWidget, QSizePolicy
)
from PyQt6.QtGui import QFont, QIcon
from PyQt6.QtCore import Qt, QSize

from app.config import APP_NAME, APP_VERSION
from app.ui.dashboard import DashboardWidget
from app.ui.reservation_widget import ReservationWidget
from app.ui.payment_widget import PaymentWidget
from app.ui.staff_widget import StaffWidget
from app.ui.housekeeping_widget import HousekeepingWidget
from app.ui.laundry_widget import LaundryWidget
from app.ui.inventory_widget import InventoryWidget
from app.ui.maintenance_widget import MaintenanceWidget
from app.ui.reports_widget import ReportsWidget
from app.ui.ai_chatbot_widget import AIChatbotWidget
from app.ui.candidate_widget import CandidateWidget


NAV_ITEMS = [
    ("Dashboard",       "dashboard"),
    ("Reservations",    "reservations"),
    ("Payments",        "payments"),
    ("Staff",           "staff"),
    ("Housekeeping",    "housekeeping"),
    ("Laundry",         "laundry"),
    ("Inventory",       "inventory"),
    ("Maintenance",     "maintenance"),
    ("Reports",         "reports"),
    ("AI Chatbot",      "chatbot"),
    ("Candidates",      "candidates"),
]


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        self.setMinimumSize(1280, 780)
        self._build_ui()
        self._nav_buttons[0].setChecked(True)

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Sidebar ──
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(210)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(10, 16, 10, 16)
        sidebar_layout.setSpacing(4)

        # Logo / app name
        logo_lbl = QLabel(APP_NAME)
        logo_lbl.setWordWrap(True)
        logo_lbl.setFont(QFont("Segoe UI", 11, QFont.Weight.Bold))
        logo_lbl.setStyleSheet("color: #1a56db; padding: 6px 8px 12px 8px;")
        logo_lbl.setAlignment(Qt.AlignmentFlag.AlignLeft)
        sidebar_layout.addWidget(logo_lbl)

        divider = QFrame()
        divider.setFrameShape(QFrame.Shape.HLine)
        divider.setStyleSheet("color: #334155;")
        sidebar_layout.addWidget(divider)
        sidebar_layout.addSpacing(8)

        # Navigation buttons
        self._nav_buttons: list[QPushButton] = []
        self.stack = QStackedWidget()

        widgets = [
            DashboardWidget,
            ReservationWidget,
            PaymentWidget,
            StaffWidget,
            HousekeepingWidget,
            LaundryWidget,
            InventoryWidget,
            MaintenanceWidget,
            ReportsWidget,
            AIChatbotWidget,
            CandidateWidget,
        ]

        for idx, ((label, _key), WidgetClass) in enumerate(zip(NAV_ITEMS, widgets)):
            btn = QPushButton(label)
            btn.setObjectName("nav_btn")
            btn.setCheckable(True)
            btn.setAutoExclusive(True)
            btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            btn.setFixedHeight(40)
            btn.clicked.connect(lambda _, i=idx: self._switch_page(i))
            sidebar_layout.addWidget(btn)
            self._nav_buttons.append(btn)
            self.stack.addWidget(WidgetClass())

        sidebar_layout.addStretch()

        # Version label at bottom of sidebar
        ver_lbl = QLabel(f"v{APP_VERSION}")
        ver_lbl.setStyleSheet("color: #475569; font-size: 11px; padding: 4px 8px;")
        sidebar_layout.addWidget(ver_lbl)

        root.addWidget(sidebar)

        # ── Main content area ──
        content_frame = QFrame()
        content_frame.setStyleSheet("background-color: #0f172a;")
        content_layout = QVBoxLayout(content_frame)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.addWidget(self.stack)
        root.addWidget(content_frame, stretch=1)

    def _switch_page(self, index: int):
        self.stack.setCurrentIndex(index)
        self._nav_buttons[index].setChecked(True)
