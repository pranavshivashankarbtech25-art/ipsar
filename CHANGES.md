Here's a summary of what was added and where each feature lives:

| Feature | Where | What it does |
|---|---|---|
| **Views** | [database/schema.sql](database/schema.sql) | `v_passenger_profile` (the big JOIN), `v_high_risk_passengers` (filtered), `v_dashboard_stats` (aggregation) |
| **Triggers** | [database/triggers.sql](database/triggers.sql) | Init RA on Passenger insert; full risk recalc on SecurityCheck insert; risky-country update on TravelHistory insert |
| **START TRANSACTION** | [app.py:262, app.py:330](app.py) | Explicit in both `add_passenger` and `update_passenger` |
| **SAVEPOINT** | [app.py:298](app.py) | `SAVEPOINT flight_insert` — flight failure rolls back only that section, passenger still commits |
| **Alerts page** | [/alerts](app.py) → [alerts.html](templates/alerts.html) | Reads directly from `v_high_risk_passengers`, linked in the nav |

One important note for re-running the app against an existing database: run `setup_database.py` again to create the views and triggers. If you already have seeded data, also drop and recreate the DB first so there are no leftover RiskAssessment rows from the old seed.
