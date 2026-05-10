@echo off
REM ============================================================
REM  Motel Management System – One-Click Setup (Windows)
REM ============================================================

echo.
echo === Motel Management System Setup ===
echo.

REM 1. Create virtual environment
if not exist ".venv" (
    echo [1/5] Creating virtual environment...
    python -m venv .venv
) else (
    echo [1/5] Virtual environment already exists – skipping.
)

REM 2. Activate venv
call .venv\Scripts\activate.bat

REM 3. Install dependencies
echo [2/5] Installing Python dependencies...
pip install -r requirements.txt --quiet

REM 4. Copy .env if missing
if not exist ".env" (
    echo [3/5] Creating .env from .env.example...
    copy .env.example .env
    echo       ^> IMPORTANT: Edit .env and set your PostgreSQL password and ANTHROPIC_API_KEY
) else (
    echo [3/5] .env already exists – skipping copy.
)

REM 5. Create DB tables
echo [4/5] Setting up database tables...
python scripts\setup_db.py

REM 6. Seed demo data
echo [5/5] Loading demo data...
python scripts\seed_data.py

echo.
echo ============================================================
echo   Setup complete!
echo   Run the application with:  run.bat
echo ============================================================
echo.
pause
