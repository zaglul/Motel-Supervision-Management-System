@echo off
REM ============================================================
REM  Motel Management System – Launch Script (Windows)
REM ============================================================

if not exist ".venv" (
    echo Virtual environment not found. Please run setup.bat first.
    pause
    exit /b 1
)

call .venv\Scripts\activate.bat
echo Starting Motel Management System...
python main.py
