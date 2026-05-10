"""Central configuration loaded from .env file."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
load_dotenv(Path(__file__).parent.parent / ".env")

APP_NAME = "AI Applicant – Motel Management System"
APP_VERSION = "1.0.0"

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:password@localhost:5432/motel_db"
)

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

APP_DEBUG = os.getenv("APP_DEBUG", "False").lower() == "true"

# Directories
BASE_DIR = Path(__file__).parent.parent
REPORTS_DIR = BASE_DIR / "reports"
UPLOADS_DIR = BASE_DIR / "uploads"

# Ensure output directories exist
REPORTS_DIR.mkdir(exist_ok=True)
UPLOADS_DIR.mkdir(exist_ok=True)
