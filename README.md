# AI Applicant – Motel Management System

A full-featured **localhost desktop application** for motel management, built with Python 3.11, PyQt6, PostgreSQL, SQLAlchemy, Alembic, ReportLab, and the **Anthropic Claude API**.

---

## Features

### Motel Operations
| Module | Capabilities |
|---|---|
| **Dashboard** | Live room status, today's arrivals/departures, revenue summary, low-stock alerts |
| **Reservations** | Create/cancel reservations, walk-in check-in, check-in/check-out processing |
| **Payments** | Record payments (cash/card/transfer), balance tracking, revenue reports |
| **Staff** | Full CRUD for staff, role/shift assignment, active/inactive toggle |
| **Housekeeping** | Task scheduling, priority assignment, real-time status updates, auto room release |
| **Laundry** | Per-room linen tracking through wash cycle (dirty → wash → clean → returned) |
| **Inventory** | Stock management with low-stock alerts, restock/use tracking |
| **Maintenance** | Equipment issue tracking, priority escalation, cost logging |
| **Reports** | PDF generation for reservations, revenue, maintenance, and shortlist |

### AI Features (Claude API)
| Feature | Description |
|---|---|
| **AI Chatbot** | Claude-powered assistant for motel operations, HR, and policy queries |
| **Resume Parser** | Extract text from PDF and DOCX resumes automatically |
| **Candidate Scoring** | AI scores applicants 0–100 with strengths/gaps summary |
| **Auto Shortlisting** | Candidates scoring high get auto-flagged for shortlist |
| **Shortlist PDF** | Professional AI-annotated PDF report for recruiting teams |

---

## Project Structure

```
ai_applicant_motel/
├── main.py                     # App entry point
├── requirements.txt
├── .env.example                # Copy to .env and fill in secrets
├── alembic.ini                 # Alembic configuration
├── alembic/
│   ├── env.py                  # Migration environment
│   ├── script.py.mako
│   └── versions/
│       └── 001_initial_schema.py
├── app/
│   ├── config.py               # Settings from .env
│   ├── database.py             # SQLAlchemy engine & session
│   ├── models/                 # ORM models (one file per table)
│   │   ├── room.py
│   │   ├── guest.py
│   │   ├── reservation.py
│   │   ├── payment.py
│   │   ├── staff.py
│   │   ├── housekeeping.py
│   │   ├── laundry.py
│   │   ├── inventory.py
│   │   ├── maintenance.py
│   │   └── candidate.py
│   ├── services/               # Business logic layer
│   │   ├── reservation_service.py
│   │   ├── payment_service.py
│   │   ├── housekeeping_service.py
│   │   ├── inventory_service.py
│   │   ├── maintenance_service.py
│   │   ├── report_service.py   # ReportLab PDF generation
│   │   ├── ai_service.py       # Anthropic Claude API calls
│   │   └── candidate_service.py
│   ├── ui/                     # PyQt6 widgets
│   │   ├── main_window.py      # Sidebar nav + stacked pages
│   │   ├── styles.py           # Global dark stylesheet
│   │   ├── dashboard.py
│   │   ├── reservation_widget.py
│   │   ├── payment_widget.py
│   │   ├── staff_widget.py
│   │   ├── housekeeping_widget.py
│   │   ├── laundry_widget.py
│   │   ├── inventory_widget.py
│   │   ├── maintenance_widget.py
│   │   ├── reports_widget.py
│   │   ├── ai_chatbot_widget.py
│   │   └── candidate_widget.py
│   └── utils/
│       ├── pdf_parser.py       # PyMuPDF + python-docx extraction
│       ├── report_generator.py
│       └── helpers.py
├── scripts/
│   ├── setup_db.py             # Create tables without Alembic
│   └── seed_data.py            # Load demo data
├── reports/                    # Generated PDF reports (auto-created)
└── uploads/                    # Uploaded resumes (auto-created)
```

---

## Setup Instructions

### Prerequisites
- Python 3.11+
- PostgreSQL 14+ running locally
- PyCharm (recommended) or any Python IDE
- Git

---

### Step 1 — Clone / Open the Project

```bash
cd C:\Users\jaglu\ai_applicant_motel
# or open the folder in PyCharm
```

### Step 2 — Create a Virtual Environment

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS/Linux
source .venv/bin/activate
```

### Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Configure Environment Variables

```bash
# Copy the example file
copy .env.example .env   # Windows
cp .env.example .env      # macOS/Linux
```

Open `.env` and fill in:

```env
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/motel_db
ANTHROPIC_API_KEY=sk-ant-YOUR_KEY_HERE
```

Get your Anthropic API key at: https://console.anthropic.com

### Step 5 — Create the PostgreSQL Database

```sql
-- In psql or pgAdmin:
CREATE DATABASE motel_db;
```

### Step 6 — Run Database Migrations

**Option A — Using Alembic (recommended):**
```bash
alembic upgrade head
```

**Option B — Direct table creation:**
```bash
python scripts/setup_db.py
```

### Step 7 — Load Demo Data

```bash
python scripts/seed_data.py
```

This creates:
- 10 rooms (various types and statuses)
- 5 demo guests with reservations
- 5 staff members
- Inventory items (3 with low stock for alert testing)
- 3 maintenance tasks
- 5 job candidates

### Step 8 — Run the Application

```bash
python main.py
```

---

## PyCharm Configuration

1. Open `ai_applicant_motel/` as the project root
2. **File → Settings → Project → Python Interpreter** → Add `.venv`
3. Set `main.py` as the run configuration script
4. Set **Working Directory** to the project root
5. Add environment variables in the run config (or use the `.env` file)

---

## AI Features Usage

### Chatbot
- Navigate to **AI Chatbot** tab
- Type questions about motel operations, policies, schedules, or HR
- Use quick-prompt buttons for common queries

### Candidate Scoring
1. Go to **Candidates** tab
2. Click **+ Add Candidate** → fill in details
3. Select the candidate → **Upload Resume** (PDF/DOCX)
4. Click **AI Score Now** — Claude analyses and scores the resume
5. Or click **AI Score All** to batch-score all unscored candidates
6. Shortlisted candidates appear highlighted; generate a PDF via **Reports**

---

## Database Schema Overview

```
rooms ──< reservations >── guests
              │
              └──< payments

staff ──< housekeeping_tasks >── rooms
staff ──< maintenance_tasks

rooms ──< laundry_items

inventory_items   (standalone)
candidates        (standalone)
```

---

## Generating Reports

Go to **Reports** tab and click any **Generate PDF** button.
PDFs are saved to `reports/` folder and opened automatically.

| Report | Contents |
|---|---|
| Reservations | All bookings with status, dates, totals |
| Revenue | All payments, daily/total summary |
| Shortlist | AI-scored candidates with summaries |
| Maintenance | Equipment issues, assignments, costs |

---

## Tech Stack

| Layer | Technology |
|---|---|
| UI | PyQt6 6.7 |
| ORM | SQLAlchemy 2.0 |
| Migrations | Alembic |
| Database | PostgreSQL 14+ |
| AI | Anthropic Claude claude-sonnet-4-6 |
| PDF Generation | ReportLab |
| Resume Parsing | PyMuPDF + python-docx |
| Env Config | python-dotenv |

---

## GitHub Submission Checklist

- [x] Clean modular architecture (models / services / ui / utils)
- [x] `.gitignore` excludes `.env`, uploads, reports, `__pycache__`
- [x] Commented code throughout
- [x] `requirements.txt` with pinned versions
- [x] `.env.example` (no secrets committed)
- [x] Alembic migrations
- [x] Seed data script
- [x] README with full setup instructions
# Motel-Supervision-Management-System
