import os

import mysql.connector


MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", "root"),
}


def run_sql_file(path):
    with open(path, "r", encoding="utf-8") as file:
        sql = file.read()

    statements = []
    current = []
    for line in sql.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("--"):
            continue
        current.append(line)
        if stripped.endswith(";"):
            statements.append("\n".join(current).rstrip(";"))
            current = []

    connection = mysql.connector.connect(**MYSQL_CONFIG)
    cursor = connection.cursor()
    try:
        for statement in statements:
            cursor.execute(statement)
        connection.commit()
        print("Database setup completed. Created ipras_db and all project tables.")
    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    run_sql_file("database/schema.sql")
