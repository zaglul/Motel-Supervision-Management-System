"""AI Chatbot widget powered by Anthropic Claude."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTextEdit, QLineEdit, QFrame, QScrollArea
)
from PyQt6.QtGui import QFont, QColor
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from app.services import ai_service


class ChatWorker(QThread):
    """Background thread for Claude API calls to keep UI responsive."""
    response_ready = pyqtSignal(str)
    error_occurred = pyqtSignal(str)

    def __init__(self, messages: list):
        super().__init__()
        self.messages = messages

    def run(self):
        try:
            reply = ai_service.chat(self.messages)
            self.response_ready.emit(reply)
        except Exception as e:
            self.error_occurred.emit(str(e))


class AIChatbotWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._conversation: list[dict] = []
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(14)

        hdr = QHBoxLayout()
        title = QLabel("AI Chatbot Assistant")
        title.setFont(QFont("Segoe UI", 18, QFont.Weight.Bold))
        title.setObjectName("section_title")
        hdr.addWidget(title)
        hdr.addStretch()

        btn_clear = QPushButton("Clear Chat")
        btn_clear.clicked.connect(self._clear_chat)
        hdr.addWidget(btn_clear)
        layout.addLayout(hdr)

        info = QLabel("Powered by Claude claude-sonnet-4-6 | Ask anything about motel operations, bookings, HR, or reports.")
        info.setStyleSheet("color: #94a3b8; font-size: 12px;")
        layout.addWidget(info)

        # Chat display
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setStyleSheet(
            "background-color: #1e293b; border: 1px solid #334155; border-radius: 8px;"
            "padding: 12px; font-size: 13px; line-height: 1.6;"
        )
        layout.addWidget(self.chat_display, stretch=1)

        # Input row
        input_row = QHBoxLayout()
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Ask Claude anything about your motel…")
        self.input_field.setFixedHeight(40)
        self.input_field.returnPressed.connect(self._send_message)

        self.send_btn = QPushButton("Send")
        self.send_btn.setObjectName("btn_primary")
        self.send_btn.setFixedWidth(80)
        self.send_btn.setFixedHeight(40)
        self.send_btn.clicked.connect(self._send_message)

        input_row.addWidget(self.input_field)
        input_row.addWidget(self.send_btn)
        layout.addLayout(input_row)

        # Starter prompts
        starters = [
            "How do I handle a walk-in guest?",
            "What's the best way to manage housekeeping schedules?",
            "How can I improve guest satisfaction scores?",
            "Explain the shortlisting process for candidates.",
        ]
        starter_row = QHBoxLayout()
        for prompt in starters:
            btn = QPushButton(prompt)
            btn.setStyleSheet(
                "font-size: 11px; padding: 4px 8px; background-color: #334155;"
                "border: 1px solid #475569; border-radius: 4px; color: #94a3b8;"
            )
            btn.clicked.connect(lambda _, p=prompt: self._quick_prompt(p))
            starter_row.addWidget(btn)
        layout.addLayout(starter_row)

        # Welcome message
        self._append_message("assistant",
            "Hello! I'm your AI motel management assistant powered by Claude. "
            "I can help with reservations, billing, housekeeping, HR, inventory, and more. "
            "What would you like to know?"
        )

    def _quick_prompt(self, prompt: str):
        self.input_field.setText(prompt)
        self._send_message()

    def _send_message(self):
        user_text = self.input_field.text().strip()
        if not user_text:
            return

        self._append_message("user", user_text)
        self._conversation.append({"role": "user", "content": user_text})
        self.input_field.clear()
        self.send_btn.setEnabled(False)
        self.send_btn.setText("…")

        self._worker = ChatWorker(list(self._conversation))
        self._worker.response_ready.connect(self._on_response)
        self._worker.error_occurred.connect(self._on_error)
        self._worker.start()

    def _on_response(self, text: str):
        self._conversation.append({"role": "assistant", "content": text})
        self._append_message("assistant", text)
        self.send_btn.setEnabled(True)
        self.send_btn.setText("Send")

    def _on_error(self, error: str):
        self._append_message("system", f"Error: {error}")
        self.send_btn.setEnabled(True)
        self.send_btn.setText("Send")

    def _append_message(self, role: str, text: str):
        color_map = {
            "user": "#3b82f6",
            "assistant": "#22c55e",
            "system": "#ef4444",
        }
        label_map = {"user": "You", "assistant": "Claude", "system": "System"}
        color = color_map.get(role, "#94a3b8")
        label = label_map.get(role, role.title())

        cursor = self.chat_display.textCursor()
        cursor.movePosition(cursor.MoveOperation.End)
        self.chat_display.setTextCursor(cursor)

        self.chat_display.append(
            f'<span style="color:{color}; font-weight:bold;">{label}:</span> '
            f'<span style="color:#f8fafc;">{text}</span><br>'
        )
        # Scroll to bottom
        sb = self.chat_display.verticalScrollBar()
        sb.setValue(sb.maximum())

    def _clear_chat(self):
        self._conversation.clear()
        self.chat_display.clear()
        self._append_message("assistant", "Chat cleared. How can I help you?")
