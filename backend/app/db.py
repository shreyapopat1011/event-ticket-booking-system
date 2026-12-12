"""SQLite schema and connection helpers."""
import sqlite3
from contextlib import contextmanager

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, email TEXT UNIQUE NOT NULL,
  password TEXT NOT NULL, is_admin INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, code TEXT UNIQUE NOT NULL,
  name TEXT, venue TEXT, category TEXT, starts_at TEXT, price_cents INTEGER,
  seats INTEGER CHECK(seats >= 0));
CREATE TABLE IF NOT EXISTS bookings(id INTEGER PRIMARY KEY,
  user_id INTEGER REFERENCES users, event_id INTEGER REFERENCES events,
  tickets INTEGER, total_cents INTEGER, booked_at TEXT, status TEXT);
"""

@contextmanager
def connect(path):
    """One transaction per block: commit on success, roll back on error."""
    con = sqlite3.connect(path, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    try:
        with con:
            yield con
    finally:
        con.close()
