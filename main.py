"""
AI Applicant - Motel Management System
Entry point for the desktop application.

Usage:
    python main.py
"""
import sys
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont, QPixmap
from PyQt6.QtWidgets import QApplication, QMessageBox, QSplashScreen

from app.config import APP_NAME
from app.database import init_db
from app.ui.main_window import MainWindow
from app.ui.styles import APP_STYLESHEET


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setStyleSheet(APP_STYLESHEET)

    # Splash screen
    splash_pix = QPixmap(600, 300)
    splash_pix.fill(QColor("#0f172a"))
    splash = QSplashScreen(splash_pix)
    splash.setFont(QFont("Segoe UI", 14))
    splash.showMessage(
        f"Loading {APP_NAME}...",
        Qt.AlignmentFlag.AlignBottom | Qt.AlignmentFlag.AlignHCenter,
        QColor("#1a56db"),
    )
    splash.show()
    app.processEvents()

    # Initialize DB (creates tables if not exist)
    try:
        init_db()
    except Exception as e:
        msg = QMessageBox()
        msg.setWindowTitle("Database Error")
        msg.setIcon(QMessageBox.Icon.Critical)
        msg.setText(
            f"Could not connect to the database.\n\n{e}\n\n"
            "Please check your .env file and ensure PostgreSQL is running."
        )
        msg.exec()
        sys.exit(1)

    window = MainWindow()
    window.show()
    splash.finish(window)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
