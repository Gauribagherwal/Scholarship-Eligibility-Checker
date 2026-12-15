import os
import sqlite3
from config import Config

def create_database():
    os.makedirs(os.path.dirname(Config.DATABASE), exist_ok=True)

    with open(Config.SCHEMA_FILE, "r", encoding="utf-8") as file:
        schema_sql = file.read()

    connection = sqlite3.connect(Config.DATABASE)
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(schema_sql)
    connection.commit()

    cursor = connection.execute(
        "SELECT name FROM sqlite_master "
        "WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
    )

    tables = [row[0] for row in cursor.fetchall()]
    connection.close()

    print("Database file:", Config.DATABASE)
    print("Tables created:", len(tables))

    for number, name in enumerate(tables, start=1):
        print(number, name)


if __name__ == "__main__":
    create_database()
