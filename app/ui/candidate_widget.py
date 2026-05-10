"""AI-powered candidate management widget."""
import shutil
from pathlib import Path
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QFormLayout,
    QComboBox, QLineEdit, QTextEdit, QDoubleSpinBox,
    QMessageBox, QHeaderView, QFileDialog, QProgressBar,
    QSplitter, QFrame
)
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from app.database import get_session
from app.models.candidate import Candidate
from app.services import candidate_service as cs, ai_service
from app.utils.helpers import status_color, save_uploaded_file
from app.utils.pdf_parser import extract_resume_text


class ScoringWorker(QThread):
    """Background thread for AI scoring to avoid blocking UI."""
    finished = pyqtSignal(int, float, str)   # candidate_id, score, summary
    error = pyqtSignal(str)

    def __init__(self, candidate_id: int, resume_text: str, position: str):
        super().__init__()
        self.candidate_id = candidate_id
        self.resume_text = resume_text
        self.position = position

    def run(self):
        try:
            result = ai_service.score_candidate(self.resume_text, self.position)
            session = get_session()
            try:
                c = session.get(Candidate, self.candidate_id)
                c.ai_score = result.get("score", 0)
                c.ai_summary = result.get("summary", "")
                if result.get("recommendation") == "shortlist":
                    c.is_shortlisted = True
                session.commit()
            finally:
                session.close()
            self.finished.emit(self.candidate_id, result.get("score", 0), result.get("summary", ""))
        except Exception as e:
            self.error.emit(str(e))


class CandidateWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()
        self.load_data()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        hdr = QHBoxLayout()
        title = QLabel("Candidate Management (AI Recruitment)")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setObjectName("section_title")
        hdr.addWidget(title)
        hdr.addStretch()

        btn_add = QPushButton("+ Add Candidate")
        btn_add.setObjectName("btn_primary")
        btn_add.clicked.connect(self._add_candidate)

        btn_upload = QPushButton("Upload Resume")
        btn_upload.setObjectName("btn_success")
        btn_upload.clicked.connect(self._upload_resume)

        btn_score_all = QPushButton("AI Score All")
        btn_score_all.clicked.connect(self._score_all)

        btn_refresh = QPushButton("Refresh")
        btn_refresh.clicked.connect(self.load_data)

        for b in [btn_add, btn_upload, btn_score_all, btn_refresh]:
            hdr.addWidget(b)
        layout.addLayout(hdr)

        # Filter bar
        fbar = QHBoxLayout()
        self.pos_filter = QLineEdit()
        self.pos_filter.setPlaceholderText("Filter by position…")
        self.pos_filter.textChanged.connect(self.load_data)

        self.status_filter = QComboBox()
        self.status_filter.addItems(["All", "applied", "shortlisted", "interviewed", "hired", "rejected"])
        self.status_filter.currentIndexChanged.connect(self.load_data)

        self.shortlist_only = QPushButton("Shortlisted Only")
        self.shortlist_only.setCheckable(True)
        self.shortlist_only.toggled.connect(self.load_data)

        fbar.addWidget(QLabel("Position:"))
        fbar.addWidget(self.pos_filter)
        fbar.addWidget(QLabel("Status:"))
        fbar.addWidget(self.status_filter)
        fbar.addWidget(self.shortlist_only)
        fbar.addStretch()
        layout.addLayout(fbar)

        # AI scoring progress
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        self.progress.setRange(0, 0)
        self.progress.setFixedHeight(6)
        layout.addWidget(self.progress)

        # Splitter: table + detail panel
        splitter = QSplitter(Qt.Orientation.Horizontal)

        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels([
            "Name", "Position", "Skills", "Exp (yrs)", "AI Score", "Status", "Shortlisted"
        ])
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.itemSelectionChanged.connect(
            lambda: self._show_detail(self.table.currentRow())
        )
        splitter.addWidget(self.table)

        # Detail panel
        self.detail_panel = QFrame()
        self.detail_panel.setObjectName("stat_card")
        self.detail_panel.setMinimumWidth(280)
        self.detail_layout = QVBoxLayout(self.detail_panel)
        self.detail_layout.setContentsMargins(14, 14, 14, 14)
        self.detail_title = QLabel("Select a candidate")
        self.detail_title.setFont(QFont("Segoe UI", 12, QFont.Weight.Bold))
        self.detail_body = QTextEdit()
        self.detail_body.setReadOnly(True)
        self.detail_body.setStyleSheet("background: transparent; border: none;")
        self.detail_layout.addWidget(self.detail_title)
        self.detail_layout.addWidget(self.detail_body)

        btn_shortlist = QPushButton("Toggle Shortlist")
        btn_shortlist.setObjectName("btn_primary")
        btn_shortlist.clicked.connect(self._toggle_shortlist)
        btn_score = QPushButton("AI Score Now")
        btn_score.setObjectName("btn_success")
        btn_score.clicked.connect(self._score_selected)
        self.detail_layout.addWidget(btn_score)
        self.detail_layout.addWidget(btn_shortlist)

        splitter.addWidget(self.detail_panel)
        splitter.setSizes([600, 280])
        layout.addWidget(splitter)

        # Action bar
        abar = QHBoxLayout()
        btn_edit = QPushButton("Edit Candidate")
        btn_edit.setObjectName("btn_primary")
        btn_edit.clicked.connect(self._edit_candidate)
        btn_change_status = QComboBox()
        btn_change_status.addItems(["Change Status…", "shortlisted", "interviewed", "hired", "rejected"])
        btn_change_status.currentIndexChanged.connect(self._change_status)
        abar.addWidget(btn_edit)
        abar.addWidget(btn_change_status)
        abar.addStretch()
        layout.addLayout(abar)

        self._status_cb = btn_change_status

    def load_data(self):
        session = get_session()
        try:
            candidates = cs.get_all_candidates(session)
            pos = self.pos_filter.text().lower()
            status_f = self.status_filter.currentText()
            shortlist_only = self.shortlist_only.isChecked()

            if pos:
                candidates = [c for c in candidates if pos in c.position_applied.lower()]
            if status_f != "All":
                candidates = [c for c in candidates if c.status == status_f]
            if shortlist_only:
                candidates = [c for c in candidates if c.is_shortlisted]

            self.table.setRowCount(0)
            self._candidate_ids = []
            for c in candidates:
                row = self.table.rowCount()
                self.table.insertRow(row)
                self._candidate_ids.append(c.id)
                score_color = "#22c55e" if c.ai_score >= 70 else "#f59e0b" if c.ai_score >= 50 else "#ef4444"
                for col, (val, clr) in enumerate([
                    (c.full_name, None),
                    (c.position_applied, None),
                    (c.skills[:35] if c.skills else "—", None),
                    (str(c.experience_years), None),
                    (f"{c.ai_score:.1f}", score_color),
                    (c.status.title(), status_color(c.status)),
                    ("Yes" if c.is_shortlisted else "No",
                     "#22c55e" if c.is_shortlisted else "#64748b"),
                ]):
                    item = QTableWidgetItem(str(val))
                    if clr:
                        item.setForeground(QColor(clr))
                    self.table.setItem(row, col, item)
        finally:
            session.close()

    def _selected_candidate_id(self):
        row = self.table.currentRow()
        if row < 0 or row >= len(self._candidate_ids):
            return None
        return self._candidate_ids[row]

    def _show_detail(self, row: int):
        if row < 0 or row >= len(self._candidate_ids):
            return
        candidate_id = self._candidate_ids[row]
        session = get_session()
        try:
            c = session.get(Candidate, candidate_id)
            self.detail_title.setText(c.full_name)
            text = (
                f"<b>Position:</b> {c.position_applied}<br>"
                f"<b>Email:</b> {c.email}<br>"
                f"<b>Phone:</b> {c.phone}<br>"
                f"<b>Experience:</b> {c.experience_years} years<br>"
                f"<b>Education:</b> {c.education}<br>"
                f"<b>Skills:</b> {c.skills}<br>"
                f"<b>AI Score:</b> {c.ai_score:.1f}/100<br>"
                f"<b>Status:</b> {c.status}<br><br>"
                f"<b>AI Summary:</b><br>{c.ai_summary or '<i>Not scored yet</i>'}<br>"
                f"<br><b>Notes:</b><br>{c.notes}"
            )
            self.detail_body.setHtml(text)
        finally:
            session.close()

    def _score_selected(self):
        c_id = self._selected_candidate_id()
        if not c_id:
            return
        session = get_session()
        try:
            c = session.get(Candidate, c_id)
            if not c.resume_text:
                QMessageBox.warning(self, "No Resume", "Please upload a resume first.")
                return
            resume_text = c.resume_text
            position = c.position_applied
        finally:
            session.close()

        self.progress.setVisible(True)
        self._worker = ScoringWorker(c_id, resume_text, position)
        self._worker.finished.connect(self._on_scored)
        self._worker.error.connect(lambda e: (
            QMessageBox.critical(self, "AI Error", e),
            self.progress.setVisible(False)
        ))
        self._worker.start()

    def _on_scored(self, c_id: int, score: float, summary: str):
        self.progress.setVisible(False)
        QMessageBox.information(self, "AI Scoring Complete",
            f"Score: {score:.1f}/100\n\n{summary[:200]}")
        self.load_data()

    def _score_all(self):
        session = get_session()
        try:
            candidates = cs.get_all_candidates(session)
            unscored = [c for c in candidates if c.resume_text and c.ai_score == 0]
        finally:
            session.close()

        if not unscored:
            QMessageBox.information(self, "AI Scoring", "No unscored candidates with resumes found.")
            return

        reply = QMessageBox.question(self, "Confirm",
            f"Score {len(unscored)} candidates with AI? This uses the Claude API.")
        if reply != QMessageBox.StandardButton.Yes:
            return

        self.progress.setVisible(True)
        for c in unscored:
            session = get_session()
            try:
                cs.score_and_update(session, c.id)
            finally:
                session.close()
        self.progress.setVisible(False)
        QMessageBox.information(self, "Done", f"Scored {len(unscored)} candidates.")
        self.load_data()

    def _toggle_shortlist(self):
        c_id = self._selected_candidate_id()
        if not c_id:
            return
        session = get_session()
        try:
            c = session.get(Candidate, c_id)
            c.is_shortlisted = not c.is_shortlisted
            c.status = "shortlisted" if c.is_shortlisted else "applied"
            session.commit()
            self.load_data()
        finally:
            session.close()

    def _change_status(self, idx: int):
        if idx == 0:
            return
        new_status = self._status_cb.currentText()
        c_id = self._selected_candidate_id()
        if not c_id:
            return
        session = get_session()
        try:
            c = session.get(Candidate, c_id)
            c.status = new_status
            session.commit()
            self.load_data()
        finally:
            session.close()
        self._status_cb.setCurrentIndex(0)

    def _upload_resume(self):
        c_id = self._selected_candidate_id()
        if not c_id:
            QMessageBox.warning(self, "No Selection", "Select a candidate first.")
            return
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Resume", "", "Resume Files (*.pdf *.docx *.doc *.txt)"
        )
        if not path:
            return
        try:
            saved_path = save_uploaded_file(path, "resumes")
            text = extract_resume_text(saved_path)
            session = get_session()
            try:
                c = session.get(Candidate, c_id)
                c.resume_path = saved_path
                c.resume_text = text
                session.commit()
                QMessageBox.information(self, "Uploaded",
                    f"Resume uploaded and parsed ({len(text)} chars extracted).")
                self._show_detail(self.table.currentRow())
            finally:
                session.close()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def _add_candidate(self):
        dlg = CandidateDialog(self)
        if dlg.exec():
            self.load_data()

    def _edit_candidate(self):
        c_id = self._selected_candidate_id()
        if c_id:
            dlg = CandidateDialog(self, candidate_id=c_id)
            if dlg.exec():
                self.load_data()


class CandidateDialog(QDialog):
    def __init__(self, parent=None, candidate_id: int = None):
        super().__init__(parent)
        self.candidate_id = candidate_id
        self.setWindowTitle("Edit Candidate" if candidate_id else "Add Candidate")
        self.setMinimumWidth(460)
        self._build_ui()
        if candidate_id:
            self._load(candidate_id)

    def _build_ui(self):
        layout = QFormLayout(self)
        layout.setSpacing(10)

        self.first_name = QLineEdit()
        self.last_name = QLineEdit()
        self.email = QLineEdit()
        self.phone = QLineEdit()
        self.position = QLineEdit()
        self.position.setPlaceholderText("e.g. Receptionist, Housekeeper, Manager")
        self.skills = QLineEdit()
        self.skills.setPlaceholderText("Comma-separated: Python, Communication, Hospitality")
        self.experience = QDoubleSpinBox()
        self.experience.setRange(0, 50)
        self.experience.setSuffix(" years")
        self.education = QLineEdit()
        self.notes = QTextEdit()
        self.notes.setMaximumHeight(70)

        layout.addRow("First Name:", self.first_name)
        layout.addRow("Last Name:", self.last_name)
        layout.addRow("Email:", self.email)
        layout.addRow("Phone:", self.phone)
        layout.addRow("Position Applied:", self.position)
        layout.addRow("Skills:", self.skills)
        layout.addRow("Experience:", self.experience)
        layout.addRow("Education:", self.education)
        layout.addRow("Notes:", self.notes)

        from PyQt6.QtWidgets import QDialogButtonBox
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        buttons.accepted.connect(self._save)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def _load(self, c_id: int):
        session = get_session()
        try:
            c = session.get(Candidate, c_id)
            self.first_name.setText(c.first_name)
            self.last_name.setText(c.last_name)
            self.email.setText(c.email)
            self.phone.setText(c.phone)
            self.position.setText(c.position_applied)
            self.skills.setText(c.skills)
            self.experience.setValue(c.experience_years)
            self.education.setText(c.education)
            self.notes.setPlainText(c.notes)
        finally:
            session.close()

    def _save(self):
        if not all([self.first_name.text(), self.last_name.text(),
                    self.email.text(), self.position.text()]):
            QMessageBox.warning(self, "Required", "Please fill all required fields.")
            return
        session = get_session()
        try:
            if self.candidate_id:
                cs.update_candidate(session, self.candidate_id,
                    first_name=self.first_name.text(), last_name=self.last_name.text(),
                    email=self.email.text(), phone=self.phone.text(),
                    position_applied=self.position.text(), skills=self.skills.text(),
                    experience_years=self.experience.value(), education=self.education.text(),
                    notes=self.notes.toPlainText(),
                )
            else:
                cs.add_candidate(session,
                    first_name=self.first_name.text(), last_name=self.last_name.text(),
                    email=self.email.text(), phone=self.phone.text(),
                    position_applied=self.position.text(), skills=self.skills.text(),
                    experience_years=self.experience.value(), education=self.education.text(),
                    notes=self.notes.toPlainText(),
                )
            QMessageBox.information(self, "Success", "Candidate saved!")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        finally:
            session.close()
