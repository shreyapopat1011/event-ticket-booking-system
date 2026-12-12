"""Event management and search."""
import sqlite3
from datetime import date, timezone, datetime
from fastapi import APIRouter, Depends, HTTPException
from pydantic import AwareDatetime, BaseModel, Field, StrictInt
from .auth import admin_user, current_user, get_db

router = APIRouter(prefix="/api/events", dependencies=[Depends(current_user)])
ADMIN = [Depends(admin_user)]

class EventIn(BaseModel):
    code: str = Field(min_length=1)
    name: str = Field(min_length=1)
    venue: str = Field(min_length=1)
    category: str = Field(min_length=1)
    starts_at: AwareDatetime
    price_cents: StrictInt = Field(ge=0)
    seats: StrictInt = Field(ge=0)

    def row(self):
        # UTC ISO strings sort chronologically, so SQL can compare them.
        return {**self.model_dump(), "starts_at": utc(self.starts_at)}

class Seats(BaseModel):
    seats: StrictInt = Field(ge=1)

def utc(moment): return moment.astimezone(timezone.utc).isoformat(timespec="microseconds")
def now(): return utc(datetime.now(timezone.utc))

def find_event(con, event_id):
    row = con.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
    if not row:
        raise HTTPException(404, "Event not found")
    return dict(row)

def _write(con, sql, values):
    try:
        return con.execute(sql, values)
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Event code already exists")

@router.post("", status_code=201, dependencies=ADMIN)
def create(body: EventIn, con=Depends(get_db, scope="function")):
    cur = _write(con, "INSERT INTO events(code,name,venue,category,starts_at,price_cents,seats) "
                 "VALUES (:code,:name,:venue,:category,:starts_at,:price_cents,:seats)", body.row())
    return find_event(con, cur.lastrowid)

@router.get("/search")
@router.get("")
def search(name: str = "", venue: str = "", category: str = "",
           date_from: date | None = None, date_to: date | None = None,
           min_price: int | None = None, max_price: int | None = None,
           con=Depends(get_db)):
    """Upcoming events only; price filters are in cents, dates are UTC."""
    filters = [("starts_at > ?", now()),
               ("instr(lower(name), lower(?)) > 0", name),
               ("instr(lower(venue), lower(?)) > 0", venue),
               ("lower(category) = lower(?)", category),
               ("substr(starts_at,1,10) >= ?", date_from and date_from.isoformat()),
               ("substr(starts_at,1,10) <= ?", date_to and date_to.isoformat()),
               ("price_cents >= ?", min_price), ("price_cents <= ?", max_price)]
    used = [(sql, v) for sql, v in filters if v not in (None, "")]
    where = " AND ".join(sql for sql, _ in used)
    rows = con.execute(f"SELECT * FROM events WHERE {where} ORDER BY starts_at", [v for _, v in used])
    return [dict(r) for r in rows]

@router.put("/{event_id}", dependencies=ADMIN)
def update(event_id: int, body: EventIn, con=Depends(get_db, scope="function")):
    find_event(con, event_id)
    _write(con, "UPDATE events SET code=:code,name=:name,venue=:venue,category=:category,"
           "starts_at=:starts_at,price_cents=:price_cents,seats=:seats WHERE id=:id",
           {**body.row(), "id": event_id})
    return find_event(con, event_id)

@router.delete("/{event_id}", status_code=204, dependencies=ADMIN)
def delete(event_id: int, con=Depends(get_db, scope="function")):
    find_event(con, event_id)
    try:
        con.execute("DELETE FROM events WHERE id = ?", (event_id,))
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Event has bookings and cannot be deleted")

@router.post("/{event_id}/add-seats", dependencies=ADMIN)
def add_seats(event_id: int, body: Seats, con=Depends(get_db, scope="function")):
    con.execute("UPDATE events SET seats = seats + ? WHERE id = ?", (body.seats, event_id))
    return find_event(con, event_id)
