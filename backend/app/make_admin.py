"""Promote a registered user: python -m app.make_admin EMAIL"""
import os, sys
from .db import connect

def make_admin(path, email):
    with connect(path) as con:
        con.execute("UPDATE users SET is_admin = 1 WHERE email = ?", (email,))

if __name__ == "__main__":
    make_admin(os.getenv("DB_PATH", "tickets.db"), sys.argv[1])
