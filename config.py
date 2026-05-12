import os

import mysql.connector


DB_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", "root"),
    "database": os.getenv("MYSQL_DATABASE", "ipras_db"),
}


def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)
