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
        print("Schema created: ipras_db tables and views ready.")
    finally:
        cursor.close()
        connection.close()


def run_triggers_file(path):
    """Execute triggers.sql, which uses $$ as statement delimiter
    because trigger bodies contain semicolons that would confuse the
    simple line-by-line parser used for schema.sql."""
    with open(path, "r", encoding="utf-8") as file:
        sql = file.read()

    blocks = [b.strip() for b in sql.split("$$")]
    statements = [b for b in blocks if b and not b.startswith("--")]

    config = {**MYSQL_CONFIG, "database": "ipras_db"}
    connection = mysql.connector.connect(**config)
    cursor = connection.cursor()
    try:
        for statement in statements:
            cursor.execute(statement)
        connection.commit()
        print("Triggers created: trg_init_risk_assessment, trg_refresh_risk_on_security_check, trg_update_risk_on_travel.")
    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    run_sql_file("database/schema.sql")
    run_triggers_file("database/triggers.sql")
