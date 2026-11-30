# PS1.3 - read users (name, email) from a CSV file and insert them into sqlite
#
# how to run:
#   python import_users.py

import csv
import sqlite3
from pathlib import Path

HERE = Path(__file__).parent
CSV_FILE = HERE / "data" / "users.csv"
DB_FILE = HERE / "users.db"


def read_users(path):
    users = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)  # uses the first line (name,email) as the keys
        for row in reader:
            users.append((row["name"], row["email"]))
    return users


def insert_users(users, db_path):
    conn = sqlite3.connect(db_path)

    # start with a fresh table every run, otherwise running the script twice
    # would insert the same users again
    conn.execute("DROP TABLE IF EXISTS users")
    conn.execute("""
        CREATE TABLE users (
            id    INTEGER PRIMARY KEY AUTOINCREMENT,
            name  TEXT,
            email TEXT
        )
    """)

    # ? placeholders instead of putting the values straight into the sql string
    conn.executemany("INSERT INTO users (name, email) VALUES (?, ?)", users)
    conn.commit()

    rows = conn.execute("SELECT id, name, email FROM users").fetchall()
    conn.close()
    return rows


def main():
    users = read_users(CSV_FILE)
    print(f"Read {len(users)} users from {CSV_FILE.name}")

    rows = insert_users(users, DB_FILE)
    print(f"Inserted {len(users)} users into {DB_FILE.name}\n")

    # print what's in the table now, just to check it worked
    print(f"{'ID':<4} {'Name':<15} {'Email'}")
    print("-" * 45)
    for user_id, name, email in rows:
        print(f"{user_id:<4} {name:<15} {email}")


if __name__ == "__main__":
    main()
