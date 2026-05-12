from datetime import date

from flask import Flask, flash, jsonify, redirect, render_template, request, url_for
from mysql.connector import Error

from config import get_db_connection

app = Flask(__name__)
app.secret_key = "ipras-dev-secret"
DB_READY = False


def calculate_age(dob):
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


def calculate_risk_score(violations, suspicious_activities, overstay_count, risky_country_count):
    score = (
        int(violations) * 0.2
        + int(suspicious_activities) * 0.2
        + int(overstay_count) * 0.2
        + int(risky_country_count) * 0.1
    )
    return round(min(score, 1), 2)


def get_risk_label(score):
    score = float(score or 0)
    if score <= 0.3:
        return "Low", "success"
    if score <= 0.6:
        return "Medium", "warning"
    if score <= 0.8:
        return "High", "orange"
    return "Critical", "danger"


def get_travel_eligibility(score):
    return "Allowed" if float(score or 0) < 0.7 else "Restricted"


def add_risk_badge(row):
    if not row.get("risk_label"):
        row["risk_label"], _ = get_risk_label(row.get("risk_score"))
    if row.get("risk_score") is None:
        row["risk_score"] = 0
    if not row.get("travel_eligibility"):
        row["travel_eligibility"] = get_travel_eligibility(row.get("risk_score"))
    if not row.get("profile_image"):
        row["profile_image"] = f"https://i.pravatar.cc/150?img={(int(row.get('passenger_id') or 1) % 70) + 1}"
    row["risk_badge"] = get_risk_label(row.get("risk_score"))[1]
    return row


def serialize_row(row):
    clean = {}
    for key, value in row.items():
        if hasattr(value, "isoformat"):
            clean[key] = value.isoformat()
        elif hasattr(value, "__float__") and value.__class__.__name__ == "Decimal":
            clean[key] = float(value)
        else:
            clean[key] = value
    return clean


def fetch_one(query, params=None):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(query, params or ())
    row = cursor.fetchone()
    cursor.close()
    connection.close()
    return row


def fetch_all(query, params=None):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute(query, params or ())
    rows = cursor.fetchall()
    cursor.close()
    connection.close()
    return rows


def execute_query(query, params=None):
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute(query, params or ())
    connection.commit()
    last_id = cursor.lastrowid
    cursor.close()
    connection.close()
    return last_id


def ensure_profile_image_column():
    connection = get_db_connection()
    cursor = connection.cursor()
    cursor.execute(
        """
        SELECT COUNT(*)
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE()
          AND TABLE_NAME = 'Passenger'
          AND COLUMN_NAME = 'profile_image'
        """
    )
    exists = cursor.fetchone()[0] > 0
    if not exists:
        cursor.execute("ALTER TABLE Passenger ADD COLUMN profile_image VARCHAR(255)")
        connection.commit()
    cursor.close()
    connection.close()


@app.before_request
def prepare_database():
    global DB_READY
    if request.endpoint == "static":
        return
    if not DB_READY:
        ensure_profile_image_column()
        DB_READY = True


# ---------------------------------------------------------------------------
# Query helpers — all passenger reads go through v_passenger_profile so the
# JOIN logic lives in the database, not scattered across route handlers.
# ---------------------------------------------------------------------------

def get_dashboard_stats():
    stats = fetch_one("SELECT * FROM v_dashboard_stats")
    return stats or {"total_passengers": 0, "high_risk_count": 0, "average_risk": 0}


def get_top_risk_passengers(limit=5):
    passengers = fetch_all(
        """
        SELECT * FROM v_passenger_profile
        ORDER BY risk_score DESC, passenger_id DESC
        LIMIT %s
        """,
        (limit,),
    )
    return [add_risk_badge(p) for p in passengers]


def get_passenger_details(passenger_id):
    passenger = fetch_one(
        "SELECT * FROM v_passenger_profile WHERE passenger_id = %s",
        (passenger_id,),
    )
    if not passenger:
        return None

    passenger["age"] = calculate_age(passenger["date_of_birth"])
    add_risk_badge(passenger)

    travel_history = fetch_all(
        """
        SELECT th.*, f.flight_number, f.airline_name, f.departure_city, f.arrival_city,
               f.departure_time, f.arrival_time
        FROM TravelHistory th
        LEFT JOIN Flight f ON f.flight_id = th.flight_id
        WHERE th.passenger_id = %s
        ORDER BY th.travel_date DESC
        """,
        (passenger_id,),
    )
    security_checks = fetch_all(
        """
        SELECT *
        FROM SecurityCheck
        WHERE passenger_id = %s
        ORDER BY check_date DESC
        """,
        (passenger_id,),
    )
    return passenger, travel_history, security_checks


def refresh_risk_assessment(passenger_id):
    """Recalculate and upsert RiskAssessment from the Python layer.
    Triggers handle this automatically on SecurityCheck/TravelHistory inserts;
    this function is kept as a manual fallback called after passenger updates."""
    checks = fetch_one(
        """
        SELECT
            COALESCE(SUM(violation_count), 0) AS violations,
            COALESCE(SUM(suspicious_activity_count), 0) AS suspicious,
            COALESCE(SUM(overstay_count), 0) AS overstays
        FROM SecurityCheck
        WHERE passenger_id = %s
        """,
        (passenger_id,),
    )
    risky = fetch_one(
        """
        SELECT COUNT(DISTINCT th.country_visited) AS risky_countries
        FROM TravelHistory th
        JOIN RiskCountry rc ON LOWER(rc.country_name) = LOWER(th.country_visited)
        WHERE th.passenger_id = %s
        """,
        (passenger_id,),
    )

    violations = int((checks or {}).get("violations") or 0)
    suspicious = int((checks or {}).get("suspicious") or 0)
    overstays = int((checks or {}).get("overstays") or 0)
    risky_countries = int((risky or {}).get("risky_countries") or 0)
    score = calculate_risk_score(violations, suspicious, overstays, risky_countries)
    label, _ = get_risk_label(score)
    eligibility = get_travel_eligibility(score)

    execute_query(
        """
        INSERT INTO RiskAssessment
            (passenger_id, violation_count, suspicious_activity_count, overstay_count,
             risky_country_count, risk_score, risk_label, travel_eligibility)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            violation_count           = VALUES(violation_count),
            suspicious_activity_count = VALUES(suspicious_activity_count),
            overstay_count            = VALUES(overstay_count),
            risky_country_count       = VALUES(risky_country_count),
            risk_score                = VALUES(risk_score),
            risk_label                = VALUES(risk_label),
            travel_eligibility        = VALUES(travel_eligibility)
        """,
        (passenger_id, violations, suspicious, overstays, risky_countries, score, label, eligibility),
    )


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return render_template(
        "index.html",
        stats=get_dashboard_stats(),
        top_risk_passengers=get_top_risk_passengers(),
    )


@app.route("/search", methods=["GET", "POST"])
def search():
    query = request.values.get("query", "").strip()
    if not query:
        flash("Please enter a first name or last name.", "warning")
        return redirect(url_for("index"))

    pattern = f"%{query.lower()}%"
    passengers = fetch_all(
        """
        SELECT * FROM v_passenger_profile
        WHERE LOWER(first_name) LIKE %s OR LOWER(last_name) LIKE %s
        ORDER BY risk_score DESC, first_name, last_name
        LIMIT 20
        """,
        (pattern, pattern),
    )
    passengers = [add_risk_badge(p) for p in passengers]

    return render_template(
        "results.html",
        query=query,
        passengers=passengers,
        no_results=len(passengers) == 0,
    )


@app.route("/passenger/<int:passenger_id>")
def passenger_detail(passenger_id):
    details = get_passenger_details(passenger_id)
    if not details:
        flash("No results found for that passenger.", "warning")
        return redirect(url_for("passengers"))
    passenger, travel_history, security_checks = details
    return render_template(
        "results.html",
        query=f"Passenger #{passenger_id}",
        passengers=[passenger],
        travel_history=travel_history,
        security_checks=security_checks,
        detail_view=True,
    )


@app.route("/result/<int:passenger_id>")
def result(passenger_id):
    return redirect(url_for("passenger_detail", passenger_id=passenger_id))


@app.route("/passengers")
def passengers():
    page = max(request.args.get("page", default=1, type=int), 1)
    limit = 50
    offset = (page - 1) * limit
    total = fetch_one("SELECT COUNT(*) AS count FROM Passenger")["count"]
    rows = fetch_all(
        """
        SELECT * FROM v_passenger_profile
        ORDER BY passenger_id DESC
        LIMIT %s OFFSET %s
        """,
        (limit, offset),
    )
    rows = [add_risk_badge(row) for row in rows]
    has_next = offset + limit < total
    return render_template(
        "passengers.html",
        passengers=rows,
        page=page,
        has_next=has_next,
        total=total,
        limit=limit,
    )


@app.route("/alerts")
def alerts():
    """High-risk watchlist powered by v_high_risk_passengers (DB view)."""
    rows = fetch_all(
        "SELECT * FROM v_high_risk_passengers ORDER BY risk_score DESC"
    )
    rows = [add_risk_badge(row) for row in rows]
    return render_template("alerts.html", passengers=rows, total=len(rows))


@app.route("/add_check/<int:passenger_id>", methods=["GET", "POST"])
def add_security_check(passenger_id):
    details = get_passenger_details(passenger_id)
    if not details:
        flash("Passenger not found.", "warning")
        return redirect(url_for("passengers"))
    passenger, _, _ = details

    if request.method == "POST":
        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            cursor.callproc("sp_add_security_check", (
                passenger_id,
                int(request.form.get("violation_count") or 0),
                int(request.form.get("suspicious_activity_count") or 0),
                int(request.form.get("overstay_count") or 0),
                request.form.get("result", "Pending Review"),
                request.form.get("remarks", ""),
            ))
            connection.commit()
        except Error as error:
            connection.rollback()
            flash(f"Could not log security check: {error}", "danger")
            return render_template("add_check.html", passenger=passenger)
        finally:
            cursor.close()
            connection.close()

        flash("Security check logged. Risk score updated automatically.", "success")
        return redirect(url_for("passenger_detail", passenger_id=passenger_id))

    return render_template("add_check.html", passenger=passenger)


@app.route("/view_all")
def view_all():
    return redirect(url_for("passengers"))


@app.route("/debug/passengers")
def debug_passengers():
    rows = fetch_all(
        """
        SELECT passenger_id, first_name, last_name, nationality, profile_image, created_at
        FROM Passenger
        ORDER BY passenger_id DESC
        LIMIT 20
        """
    )
    return render_template("debug.html", title="Last 20 Passengers", rows=rows)


@app.route("/debug/full")
def debug_full():
    rows = fetch_all(
        """
        SELECT p.passenger_id, p.first_name, p.last_name, p.nationality, p.profile_image,
               ra.risk_score, ra.risk_label, ra.travel_eligibility
        FROM Passenger p
        LEFT JOIN RiskAssessment ra ON ra.passenger_id = p.passenger_id
        ORDER BY p.passenger_id DESC
        LIMIT 20
        """
    )
    return render_template("debug.html", title="Passenger + Risk Joined Data", rows=rows)


@app.route("/api/passengers")
def api_passengers():
    rows = fetch_all(
        """
        SELECT * FROM v_passenger_profile
        ORDER BY passenger_id DESC
        LIMIT 50
        """
    )
    return jsonify([serialize_row(add_risk_badge(row)) for row in rows])


@app.route("/api/autocomplete")
def api_autocomplete():
    query = request.args.get("q", "").strip().lower()
    if len(query) < 1:
        return jsonify([])

    rows = fetch_all(
        """
        SELECT passenger_id, first_name, last_name
        FROM Passenger
        WHERE LOWER(first_name) LIKE %s OR LOWER(last_name) LIKE %s
        ORDER BY first_name, last_name
        LIMIT 8
        """,
        (f"%{query}%", f"%{query}%"),
    )
    return jsonify(
        [
            {
                "id": row["passenger_id"],
                "name": f"{row['first_name']} {row['last_name']}",
            }
            for row in rows
        ]
    )


@app.route("/add", methods=["GET", "POST"])
def add_passenger():
    if request.method == "POST":
        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            cursor.execute("START TRANSACTION")

            cursor.execute(
                """
                INSERT INTO Passenger (first_name, last_name, date_of_birth, gender, nationality, profile_image)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    request.form["first_name"],
                    request.form["last_name"],
                    request.form["date_of_birth"],
                    request.form["gender"],
                    request.form["nationality"],
                    request.form.get("profile_image") or "https://i.pravatar.cc/150?img=12",
                ),
            )
            passenger_id = cursor.lastrowid

            cursor.execute(
                """
                INSERT INTO Passport
                    (passenger_id, passport_number, issue_country, issue_date, expiry_date)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    passenger_id,
                    request.form["passport_number"],
                    request.form["passport_issue_country"],
                    request.form["passport_issue_date"],
                    request.form["passport_expiry_date"],
                ),
            )
            passport_id = cursor.lastrowid

            cursor.execute(
                """
                INSERT INTO Visa
                    (passenger_id, visa_number, visa_type, issuing_country, issue_date, expiry_date)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    passenger_id,
                    request.form["visa_number"],
                    request.form["visa_type"],
                    request.form["visa_issuing_country"],
                    request.form["visa_issue_date"],
                    request.form["visa_expiry_date"],
                ),
            )

            # sp_add_security_check inserts the SecurityCheck row;
            # trg_refresh_risk_on_security_check fires automatically after.
            cursor.callproc("sp_add_security_check", (
                passenger_id,
                int(request.form.get("violation_count") or 0),
                int(request.form.get("suspicious_activity_count") or 0),
                int(request.form.get("overstay_count") or 0),
                "Pending Review",
                request.form.get("remarks", ""),
            ))

            if request.form.get("flight_number"):
                # SAVEPOINT lets flight creation fail independently: if the
                # flight number is a duplicate we roll back only that section
                # and still commit the passenger record above.
                cursor.execute("SAVEPOINT flight_insert")
                try:
                    cursor.execute(
                        """
                        INSERT INTO Flight
                            (flight_number, airline_name, departure_city, arrival_city,
                             departure_time, arrival_time)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        """,
                        (
                            request.form["flight_number"],
                            request.form["airline_name"],
                            request.form["departure_city"],
                            request.form["arrival_city"],
                            request.form["departure_time"],
                            request.form["arrival_time"],
                        ),
                    )
                    flight_id = cursor.lastrowid
                    cursor.execute(
                        """
                        INSERT INTO TravelHistory
                            (passenger_id, passport_id, flight_id, travel_date, country_visited, travel_type)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        """,
                        (
                            passenger_id,
                            passport_id,
                            flight_id,
                            request.form["travel_date"],
                            request.form["country_visited"],
                            request.form["travel_type"],
                        ),
                    )
                except Error:
                    cursor.execute("ROLLBACK TO SAVEPOINT flight_insert")
                    flash("Flight details could not be saved, but passenger was recorded.", "warning")

            connection.commit()
        except Error as error:
            connection.rollback()
            flash(f"Could not add passenger: {error}", "danger")
            return render_template("add.html", passenger=None)
        finally:
            cursor.close()
            connection.close()

        flash("Passenger added successfully.", "success")
        return redirect(url_for("passenger_detail", passenger_id=passenger_id))

    return render_template("add.html", passenger=None)


@app.route("/update/<int:passenger_id>", methods=["GET", "POST"])
def update_passenger(passenger_id):
    details = get_passenger_details(passenger_id)
    if not details:
        flash("No results found for that passenger.", "warning")
        return redirect(url_for("passengers"))
    passenger, _, _ = details

    if request.method == "POST":
        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            cursor.execute("START TRANSACTION")

            cursor.execute(
                """
                UPDATE Passenger
                SET first_name = %s, last_name = %s, date_of_birth = %s, gender = %s, nationality = %s
                WHERE passenger_id = %s
                """,
                (
                    request.form["first_name"],
                    request.form["last_name"],
                    request.form["date_of_birth"],
                    request.form["gender"],
                    request.form["nationality"],
                    passenger_id,
                ),
            )
            cursor.execute(
                """
                UPDATE Passport
                SET passport_number = %s, issue_country = %s, issue_date = %s, expiry_date = %s
                WHERE passenger_id = %s
                """,
                (
                    request.form["passport_number"],
                    request.form["passport_issue_country"],
                    request.form["passport_issue_date"],
                    request.form["passport_expiry_date"],
                    passenger_id,
                ),
            )
            cursor.execute(
                """
                UPDATE Visa
                SET visa_number = %s, visa_type = %s, issuing_country = %s, issue_date = %s, expiry_date = %s
                WHERE passenger_id = %s
                """,
                (
                    request.form["visa_number"],
                    request.form["visa_type"],
                    request.form["visa_issuing_country"],
                    request.form["visa_issue_date"],
                    request.form["visa_expiry_date"],
                    passenger_id,
                ),
            )
            connection.commit()
        except Error as error:
            connection.rollback()
            flash(f"Could not update passenger: {error}", "danger")
            return render_template("update.html", passenger=passenger)
        finally:
            cursor.close()
            connection.close()

        refresh_risk_assessment(passenger_id)
        flash("Passenger updated successfully.", "success")
        return redirect(url_for("passenger_detail", passenger_id=passenger_id))

    return render_template("update.html", passenger=passenger)


@app.route("/delete/<int:passenger_id>", methods=["POST"])
def delete_passenger(passenger_id):
    execute_query("DELETE FROM Passenger WHERE passenger_id = %s", (passenger_id,))
    flash("Passenger and related records deleted safely.", "success")
    return redirect(url_for("passengers"))


@app.errorhandler(Error)
def handle_database_error(error):
    return render_template("error.html", message=str(error)), 500


if __name__ == "__main__":
    app.run(debug=True)
