"""General-purpose helper utilities."""
import shutil
from pathlib import Path
from datetime import datetime
from app.config import UPLOADS_DIR


def save_uploaded_file(source_path: str, subfolder: str = "resumes") -> str:
    """Copy an uploaded file to the uploads directory and return new path."""
    src = Path(source_path)
    dest_dir = UPLOADS_DIR / subfolder
    dest_dir.mkdir(parents=True, exist_ok=True)
    # Timestamp-prefix to avoid collisions
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_")
    dest = dest_dir / (timestamp + src.name)
    shutil.copy2(src, dest)
    return str(dest)


def format_currency(amount: float) -> str:
    return f"${amount:,.2f}"


def format_date(d) -> str:
    if d is None:
        return "—"
    if isinstance(d, str):
        return d
    return d.strftime("%Y-%m-%d")


def format_datetime(dt) -> str:
    if dt is None:
        return "—"
    return dt.strftime("%Y-%m-%d %H:%M")


def status_color(status: str) -> str:
    """Map status strings to hex colour codes for UI display."""
    mapping = {
        "available": "#22c55e",
        "occupied": "#ef4444",
        "cleaning": "#f59e0b",
        "maintenance": "#8b5cf6",
        "confirmed": "#3b82f6",
        "checked_in": "#22c55e",
        "checked_out": "#64748b",
        "cancelled": "#ef4444",
        "completed": "#22c55e",
        "pending": "#f59e0b",
        "in_progress": "#3b82f6",
        "open": "#ef4444",
        "shortlisted": "#22c55e",
        "hired": "#16a34a",
        "rejected": "#ef4444",
        "applied": "#3b82f6",
    }
    return mapping.get(status.lower(), "#64748b")
