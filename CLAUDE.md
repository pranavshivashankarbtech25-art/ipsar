# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

IPRAS (International Passenger Risk Assessment System) is a Flask + MySQL semester project using raw SQL (no ORM). It manages passenger records, travel history, and computes risk scores based on security violations and travel to high-risk countries.

## Setup

Two virtual environments exist: `venv/` (Windows) and `.venv/` (Linux). On Linux, use `.venv`:

```bash
# Create the database (drops and recreates ipras_db)
.venv/bin/python setup_database.py

# Populate with fake data
.venv/bin/python seed_data.py

# Run the dev server
.venv/bin/python app.py
# or
.venv/bin/flask run
```

App runs at `http://127.0.0.1:5000`.

## Database Credentials

Configured via environment variables or `config.py` directly:

```bash
export MYSQL_USER=root
export MYSQL_PASSWORD=root      # default in config.py
export MYSQL_DATABASE=ipras_db
```

`setup_database.py` connects without a database (no `database` key) to run `database/schema.sql`. `config.py` connects with `ipras_db` selected.

## Architecture

All application logic lives in [app.py](app.py). There are no blueprints or modules beyond `config.py`.

**Database helpers** (`app.py:68–96`):
- `fetch_one(query, params)` — returns one dict row
- `fetch_all(query, params)` — returns list of dict rows
- `execute_query(query, params)` — commits and returns `lastrowid`

Every route opens and closes its own connection via `get_db_connection()` from `config.py`. The `add_passenger` and `update_passenger` routes manage their own connection directly to wrap multi-statement logic in a single transaction with rollback on error.

**`PASSENGER_JOIN`** (`app.py:129–161`) is a module-level SQL string that LEFT JOINs `Passenger → Passport → Visa → RiskAssessment`. It is reused across search, detail, list, and API routes by string concatenation.

**Risk scoring** (`app.py:18–36`):
- Score = `violations×0.2 + suspicious×0.2 + overstays×0.2 + risky_countries×0.1`, capped at 1.0
- Labels: Low (≤0.3), Medium (≤0.6), High (≤0.8), Critical (>0.8)
- Travel eligibility: Allowed if score < 0.7, else Restricted
- `refresh_risk_assessment(passenger_id)` recalculates from `SecurityCheck` and `TravelHistory` and upserts `RiskAssessment` via `ON DUPLICATE KEY UPDATE`

**Schema** (`database/schema.sql`):
- `Passenger` ←1:1→ `Passport`, `Visa`, `RiskAssessment`
- `Passenger` ←1:many→ `SecurityCheck`, `TravelHistory`
- `TravelHistory` references `Flight` (ON DELETE RESTRICT — flights cannot be deleted while referenced)
- `RiskCountry` is a standalone lookup table; risk country matching uses `LOWER()` on both sides

**Templates** use Jinja2 with `base.html` as the layout. `results.html` doubles as both the search results page and the single-passenger detail view (gated by `detail_view=True`).

**`before_request` hook** (`app.py:119–126`) runs once per process to add the `profile_image` column to `Passenger` if it doesn't exist (migration shim).

## Key Routes

| Route | Purpose |
|---|---|
| `GET /` | Dashboard with stats and top-5 risk passengers |
| `GET/POST /search` | Name search (LIKE, case-insensitive, limit 20) |
| `GET /passenger/<id>` | Single passenger detail view |
| `GET /passengers` | Paginated list (50/page) |
| `GET/POST /add` | Add passenger + passport + visa + optional flight in one transaction |
| `GET/POST /update/<id>` | Update passenger, passport, visa |
| `POST /delete/<id>` | Hard delete (cascades via FK) |
| `GET /api/passengers` | JSON list (last 50) |
| `GET /api/autocomplete?q=` | AJAX name suggestions (limit 8) |
| `GET /debug/passengers` | Last 20 raw passenger rows |
| `GET /debug/full` | Last 20 passengers joined with risk data |
