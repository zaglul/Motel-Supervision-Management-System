"""
Quick database setup script.
Creates all tables directly (alternative to running Alembic migrations).
Run:  python scripts/setup_db.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.database import init_db

if __name__ == "__main__":
    print("Creating database tables…")
    init_db()
    print("Done. All tables created.")
