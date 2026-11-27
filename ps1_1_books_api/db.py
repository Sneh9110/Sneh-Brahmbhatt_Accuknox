# All the sqlite stuff lives here.

import sqlite3
from contextlib import contextmanager
from pathlib import Path

# db file sits next to this script so it works no matter where you run it from
DEFAULT_DB_PATH = Path(__file__).parent / "books.db"

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS books (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    api_id           TEXT NOT NULL UNIQUE,
    title            TEXT NOT NULL,
    author           TEXT NOT NULL,
    publication_year INTEGER,
    fetched_at       TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE INDEX IF NOT EXISTS idx_books_author ON books(author);
CREATE INDEX IF NOT EXISTS idx_books_year ON books(publication_year);
"""

# can't pass a column name as a ? parameter, so only allow these
SORTABLE = {"title", "author", "publication_year", "fetched_at"}


def connect(db_path=DEFAULT_DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # so I can do row["title"]
    conn.executescript(CREATE_TABLE)
    return conn


@contextmanager
def open_db(db_path=DEFAULT_DB_PATH):
    # sqlite's own "with conn" only commits, it doesn't close the connection.
    # (found this out when the tests couldn't delete the temp db on windows)
    conn = connect(db_path)
    try:
        yield conn
    finally:
        conn.close()


def save_books(conn, books):
    # returns (new, updated) so the CLI can print it
    new = 0
    updated = 0

    with conn:
        for b in books:
            already_there = conn.execute(
                "SELECT 1 FROM books WHERE api_id = ?", (b.api_id,)
            ).fetchone()

            if already_there:
                updated += 1
            else:
                new += 1

            # upsert - if the api_id is already in the table just update that row
            conn.execute("""
                INSERT INTO books (api_id, title, author, publication_year)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(api_id) DO UPDATE SET
                    title = excluded.title,
                    author = excluded.author,
                    publication_year = excluded.publication_year,
                    fetched_at = datetime('now')
            """, (b.api_id, b.title, b.author, b.publication_year))

    return new, updated


def list_books(conn, search=None, sort="title", descending=False):
    if sort not in SORTABLE:
        sort = "title"

    sql = "SELECT id, api_id, title, author, publication_year, fetched_at FROM books"
    params = []

    if search:
        # escape % and _ so searching for "%" doesn't just match everything
        s = search.replace("!", "!!").replace("%", "!%").replace("_", "!_")
        sql += " WHERE title LIKE ? ESCAPE '!' OR author LIKE ? ESCAPE '!'"
        params = ["%" + s + "%", "%" + s + "%"]

    order = "DESC" if descending else "ASC"
    # "x IS NULL" first means books with no year always end up at the bottom
    sql += f" ORDER BY {sort} IS NULL, {sort} COLLATE NOCASE {order}"

    return conn.execute(sql, params).fetchall()


def count_books(conn):
    return conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]


def clear_books(conn):
    with conn:
        conn.execute("DELETE FROM books")
