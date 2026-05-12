from datetime import timedelta
import random
import sys

from faker import Faker

from config import get_db_connection

fake = Faker()
Faker.seed(7)
random.seed(7)

SAFE_COUNTRIES = [
    "India",
    "United States",
    "Canada",
    "Germany",
    "France",
    "Japan",
    "Australia",
    "Singapore",
    "United Arab Emirates",
    "United Kingdom",
    "China",
    "South Korea",
]

RISKY_COUNTRIES = ["Afghanistan", "Iran", "Iraq", "North Korea", "Somalia", "Syria", "Yemen"]
VISA_TYPES = ["Tourist", "Business", "Student"]
GENDERS = ["Male", "Female", "Other"]
TRAVEL_TYPES = ["Arrival", "Departure", "Transit"]


def calculate_risk_score(violations, suspicious, overstay, risky_country):
    score = violations * 0.2 + suspicious * 0.2 + overstay * 0.2 + risky_country * 0.1
    return round(min(score, 1), 2)


def get_risk_label(score):
    if score <= 0.3:
        return "Low"
    if score <= 0.6:
        return "Medium"
    if score <= 0.8:
        return "High"
    return "Critical"


def get_travel_eligibility(score):
    return "Allowed" if score < 0.7 else "Restricted"


def unique_code(prefix, used_codes, digits=8):
    while True:
        code = f"{prefix}{random.randint(10 ** (digits - 1), (10 ** digits) - 1)}"
        if code not in used_codes:
            used_codes.add(code)
            return code


def insert_risk_countries(cursor):
    for country in RISKY_COUNTRIES:
        cursor.execute(
            "INSERT IGNORE INTO RiskCountry (country_name) VALUES (%s)",
            (country,),
        )


def ensure_profile_image_column(cursor):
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


def load_existing_codes(cursor, table_name, column_name):
    try:
        cursor.execute(f"SELECT {column_name} FROM {table_name}")
    except Exception as error:
        raise RuntimeError(
            f"Missing table or column while reading {table_name}.{column_name}. "
            "Run `python setup_database.py` first, then run `python seed_data.py`."
        ) from error
    return {row[0] for row in cursor.fetchall()}


def insert_flight(cursor, used_flights):
    departure_time = fake.date_time_between(start_date="-2y", end_date="+90d")
    arrival_time = departure_time + timedelta(hours=random.randint(2, 15))
    flight_number = unique_code(random.choice(["AI", "EK", "QR", "BA", "SQ", "LH"]), used_flights, 4)
    cursor.execute(
        """
        INSERT INTO Flight
            (flight_number, airline_name, departure_city, arrival_city, departure_time, arrival_time)
        VALUES (%s, %s, %s, %s, %s, %s)
        """,
        (
            flight_number,
            random.choice(["Air India", "Emirates", "Qatar Airways", "British Airways", "Singapore Airlines"]),
            fake.city(),
            fake.city(),
            departure_time,
            arrival_time,
        ),
    )
    return cursor.lastrowid


def seed_passengers(total=100):
    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        ensure_profile_image_column(cursor)
        insert_risk_countries(cursor)
        used_passports = load_existing_codes(cursor, "Passport", "passport_number")
        used_visas = load_existing_codes(cursor, "Visa", "visa_number")
        used_flights = load_existing_codes(cursor, "Flight", "flight_number")

        for _ in range(total):
            first_name = fake.first_name()
            last_name = fake.last_name()
            dob = fake.date_of_birth(minimum_age=18, maximum_age=75)
            nationality = random.choice(SAFE_COUNTRIES)

            cursor.execute(
                """
                INSERT INTO Passenger (first_name, last_name, date_of_birth, gender, nationality, profile_image)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    first_name,
                    last_name,
                    dob,
                    random.choice(GENDERS),
                    nationality,
                    f"https://i.pravatar.cc/150?img={random.randint(1, 70)}",
                ),
            )
            passenger_id = cursor.lastrowid

            passport_issue = fake.date_between(start_date="-8y", end_date="-1y")
            passport_expiry = passport_issue + timedelta(days=random.randint(1825, 3650))
            cursor.execute(
                """
                INSERT INTO Passport
                    (passenger_id, passport_number, issue_country, issue_date, expiry_date)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    passenger_id,
                    unique_code("P", used_passports),
                    nationality,
                    passport_issue,
                    passport_expiry,
                ),
            )
            passport_id = cursor.lastrowid

            visa_issue = fake.date_between(start_date="-3y", end_date="-30d")
            visa_expiry = visa_issue + timedelta(days=random.randint(180, 1460))
            cursor.execute(
                """
                INSERT INTO Visa
                    (passenger_id, visa_number, visa_type, issuing_country, issue_date, expiry_date)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    passenger_id,
                    unique_code("V", used_visas),
                    random.choice(VISA_TYPES),
                    random.choice(SAFE_COUNTRIES),
                    visa_issue,
                    visa_expiry,
                ),
            )

            risky_country_count = random.randint(0, 3)
            travel_count = random.randint(max(1, risky_country_count), 4)
            risky_visits = random.sample(RISKY_COUNTRIES, risky_country_count)
            safe_visits = [random.choice(SAFE_COUNTRIES) for _ in range(max(travel_count - risky_country_count, 0))]
            countries_visited = (risky_visits + safe_visits)[:travel_count]
            random.shuffle(countries_visited)

            for country in countries_visited:
                flight_id = insert_flight(cursor, used_flights)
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
                        fake.date_between(start_date="-2y", end_date="today"),
                        country,
                        random.choice(TRAVEL_TYPES),
                    ),
                )

            violations = random.randint(0, 3)
            suspicious = random.randint(0, 3)
            overstay = random.randint(0, 2)
            cursor.execute(
                """
                INSERT INTO SecurityCheck
                    (passenger_id, check_date, violation_count, suspicious_activity_count,
                     overstay_count, result, remarks)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    passenger_id,
                    fake.date_between(start_date="-1y", end_date="today"),
                    violations,
                    suspicious,
                    overstay,
                    random.choice(["Clear", "Warning", "Pending Review"]),
                    fake.sentence(nb_words=8),
                ),
            )

            score = calculate_risk_score(violations, suspicious, overstay, risky_country_count)
            cursor.execute(
                """
                INSERT INTO RiskAssessment
                    (passenger_id, violation_count, suspicious_activity_count, overstay_count,
                     risky_country_count, risk_score, risk_label, travel_eligibility)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    passenger_id,
                    violations,
                    suspicious,
                    overstay,
                    risky_country_count,
                    score,
                    get_risk_label(score),
                    get_travel_eligibility(score),
                ),
            )

        connection.commit()
        print(f"Inserted {total} passengers with passport, visa, travel, security, and risk records.")
        cursor.execute(
            """
            SELECT first_name, last_name
            FROM Passenger
            ORDER BY passenger_id DESC
            LIMIT 10
            """
        )
        print("\nSample passengers:")
        for first_name, last_name in cursor.fetchall():
            print(f"- {first_name} {last_name}")
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 100
    seed_passengers(count)
