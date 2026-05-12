# International Passenger Risk Assessment System

Simple Flask + MySQL DBMS semester project using raw SQL.

## Setup

1. Install Python packages:

```bash
venv\Scripts\python.exe -m pip install -r requirements.txt
```

2. Create the MySQL database:

```bash
venv\Scripts\python.exe setup_database.py
```

3. Update database credentials if needed. The project defaults to:

```text
MYSQL_USER=root
MYSQL_PASSWORD=
MYSQL_DATABASE=ipras_db
```

If your MySQL root account has a password, set it in the VS Code terminal before running Flask:

```powershell
$env:MYSQL_USER="root"
$env:MYSQL_PASSWORD="your_password"
$env:MYSQL_DATABASE="ipras_db"
```

Or edit `config.py` directly for local testing.

4. Generate sample data:

```bash
venv\Scripts\python.exe seed_data.py
```

5. Run the Flask app:

```bash
venv\Scripts\python.exe app.py
```

Open `http://127.0.0.1:5000`.

Useful routes:

- `/` search dashboard
- `/passengers` view all passengers, 50 per page
- `/api/passengers` JSON passenger list
- `/api/autocomplete?q=john` AJAX autocomplete data

## Tables

- `Passenger`
- `Passport`
- `Visa`
- `Flight`
- `TravelHistory`
- `RiskCountry`
- `SecurityCheck`
- `RiskAssessment`

The schema uses primary keys, foreign keys, one-to-one passenger passport/visa/risk rows, and one-to-many travel/security records.
