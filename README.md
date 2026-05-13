# International Passenger Risk Assessment System

Simple Flask + MySQL DBMS semester project demonstrating SQL features.

## Setup

1. Install Python packages:

```bash
pip install -r requirements.txt
```

2. Create the database (drops and recreates `ipras_db`, creates all tables, views, and triggers):

```bash
mysql -u root -p < database/setup_database.sql
```

3. Update database credentials if needed. The project defaults to:

```text
MYSQL_HOST=localhost
MYSQL_USER=ipras_user
MYSQL_PASSWORD=password
MYSQL_DATABASE=ipras_db
```

`ipras_user` is created automatically by `setup_database.sql`. Override via environment variables if your setup differs:

```bash
# Linux / macOS
export MYSQL_USER=ipras_user MYSQL_PASSWORD=password

# Windows (PowerShell)
$env:MYSQL_USER="ipras_user"; $env:MYSQL_PASSWORD="password"
```

4. Generate sample data:

```bash
python seed_data.py
```

5. Run the Flask app:

```bash
python app.py
```

Open `http://127.0.0.1:5000`.

## Routes

| Path | Description |
|---|---|
| `/` | Search dashboard with stats and top-risk passengers |
| `/passengers` | All passengers, paginated 50 per page |
| `/alerts` | High-risk watchlist (High / Critical only) |
| `/add` | Add a new passenger |
| `/api/passengers` | JSON passenger list |
| `/api/autocomplete?q=` | AJAX name suggestions |

## Database objects

**Tables:** `Passenger`, `Passport`, `Visa`, `Flight`, `TravelHistory`, `RiskCountry`, `SecurityCheck`, `RiskAssessment`

**Views:** `v_passenger_profile` (full JOIN), `v_high_risk_passengers` (filtered), `v_dashboard_stats` (aggregation)

**Triggers:** `trg_init_risk_assessment`, `trg_refresh_risk_on_security_check`, `trg_update_risk_on_travel`

The schema uses primary keys, foreign keys, one-to-one passenger→passport/visa/risk rows, and one-to-many travel/security records.
