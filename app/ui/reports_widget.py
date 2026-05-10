"""Reports & administration dashboard widget."""
import subprocess
import sys
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QGridLayout, QMessageBox, QFileDialog
)
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt
from app.database import get_session
from app.services import report_service, payment_service as ps, reservation_service as rs
from app.services.candidate_service import get_shortlisted


class ReportsWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(20)

        title = QLabel("Reports & Administration")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setObjectName("section_title")
        layout.addWidget(title)

        subtitle = QLabel("Generate PDF reports for reservations, revenue, staff, maintenance and recruitment.")
        subtitle.setStyleSheet("color: #94a3b8;")
        layout.addWidget(subtitle)

        grid = QGridLayout()
        grid.setSpacing(16)

        reports = [
            ("Reservations Report", "All reservations with status and totals.", self._gen_reservations),
            ("Revenue Report", "All payments and income summary.", self._gen_revenue),
            ("Shortlist Report", "AI-scored shortlisted candidates.", self._gen_shortlist),
            ("Maintenance Report", "Open and completed maintenance tasks.", self._gen_maintenance),
        ]

        for idx, (title_text, desc, handler) in enumerate(reports):
            card = self._report_card(title_text, desc, handler)
            grid.addWidget(card, idx // 2, idx % 2)

        layout.addLayout(grid)
        layout.addStretch()

    def _report_card(self, title: str, description: str, handler) -> QFrame:
        card = QFrame()
        card.setObjectName("stat_card")
        card.setFixedHeight(160)

        vlayout = QVBoxLayout(card)
        vlayout.setContentsMargins(20, 16, 20, 16)
        vlayout.setSpacing(8)

        lbl_title = QLabel(title)
        lbl_title.setFont(QFont("Segoe UI", 13, QFont.Weight.Bold))
        lbl_title.setStyleSheet("color: #f8fafc;")

        lbl_desc = QLabel(description)
        lbl_desc.setStyleSheet("color: #94a3b8; font-size: 12px;")
        lbl_desc.setWordWrap(True)

        btn = QPushButton("Generate PDF")
        btn.setObjectName("btn_primary")
        btn.setFixedWidth(140)
        btn.clicked.connect(handler)

        vlayout.addWidget(lbl_title)
        vlayout.addWidget(lbl_desc)
        vlayout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignLeft)

        return card

    def _open_file(self, path):
        """Open generated PDF with the default viewer."""
        try:
            if sys.platform == "win32":
                import os
                os.startfile(str(path))
            else:
                subprocess.run(["xdg-open", str(path)])
        except Exception:
            pass

    def _gen_reservations(self):
        session = get_session()
        try:
            reservations = rs.get_all_reservations(session)
            path = report_service.generate_reservations_report(reservations)
            QMessageBox.information(self, "Report Generated",
                f"Saved to:\n{path}\n\nOpening now...")
            self._open_file(path)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        finally:
            session.close()

    def _gen_revenue(self):
        session = get_session()
        try:
            payments = ps.get_all_payments(session)
            path = report_service.generate_revenue_report(payments)
            QMessageBox.information(self, "Report Generated", f"Saved to:\n{path}")
            self._open_file(path)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        finally:
            session.close()

    def _gen_shortlist(self):
        session = get_session()
        try:
            candidates = get_shortlisted(session)
            if not candidates:
                QMessageBox.information(self, "No Data", "No shortlisted candidates found.")
                return
            path = report_service.generate_shortlist_report(candidates)
            QMessageBox.information(self, "Report Generated", f"Saved to:\n{path}")
            self._open_file(path)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        finally:
            session.close()

    def _gen_maintenance(self):
        from app.services.maintenance_service import get_all_tasks
        session = get_session()
        try:
            tasks = get_all_tasks(session)
            path = report_service.generate_maintenance_report(tasks)
            QMessageBox.information(self, "Report Generated", f"Saved to:\n{path}")
            self._open_file(path)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        finally:
            session.close()
