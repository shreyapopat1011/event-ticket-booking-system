"""App factory, so tests can inject their own database and secret."""
import os, secrets
from fastapi import FastAPI
from .auth import router as auth_router
from .db import SCHEMA, connect
from .bookings import router as bookings_router
from .events import router as events_router

def create_app(db_path=None, secret=None):
    app = FastAPI(title="Event Ticket Booking")
    app.state.db = db_path or os.getenv("DB_PATH", "tickets.db")
    app.state.secret = secret or os.getenv("JWT_SECRET") or secrets.token_hex(32)
    with connect(app.state.db) as con:
        con.executescript(SCHEMA)
    app.include_router(auth_router)
    app.include_router(events_router)
    app.include_router(bookings_router)
    return app
