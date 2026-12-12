"""Booking and cancellation. Guarded UPDATEs prevent overselling and double refunds."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, StrictInt
from .auth import current_user, get_db
from .events import find_event, now

router = APIRouter(prefix="/api")
tx = Depends(get_db, scope="function")  # commit before the response is sent

class Tickets(BaseModel):
    tickets: StrictInt = Field(ge=1)

@router.post("/events/{event_id}/book", status_code=201)
def book(event_id: int, body: Tickets, user=Depends(current_user), con=tx):
    taken = con.execute(
        "UPDATE events SET seats = seats - ? WHERE id = ? AND seats >= ? AND starts_at > ?",
        (body.tickets, event_id, body.tickets, now())).rowcount
    event = find_event(con, event_id)
    if not taken:
        started = event["starts_at"] <= now()
        raise HTTPException(409, "Event has already started" if started else "Not enough seats available")
    cur = con.execute(
        "INSERT INTO bookings(user_id,event_id,tickets,total_cents,booked_at,status) "
        "VALUES (?,?,?,?,?,'confirmed')",
        (user["id"], event_id, body.tickets, body.tickets * event["price_cents"], now()))
    return dict(con.execute("SELECT * FROM bookings WHERE id = ?", (cur.lastrowid,)).fetchone())

@router.get("/bookings/me")
def my_bookings(user=Depends(current_user), con=tx):
    rows = con.execute(
        "SELECT b.*, e.name AS event_name, e.starts_at FROM bookings b "
        "JOIN events e ON e.id = b.event_id WHERE user_id = ? ORDER BY booked_at DESC", (user["id"],))
    return [dict(r) for r in rows]

@router.post("/bookings/{booking_id}/cancel")
def cancel(booking_id: int, user=Depends(current_user), con=tx):
    booking = con.execute("SELECT * FROM bookings WHERE id = ?", (booking_id,)).fetchone()
    if not booking:
        raise HTTPException(404, "Booking not found")
    if booking["user_id"] != user["id"]:
        raise HTTPException(403, "You can only cancel your own bookings")
    if find_event(con, booking["event_id"])["starts_at"] <= now():
        raise HTTPException(409, "Event has already started")
    changed = con.execute("UPDATE bookings SET status='cancelled' WHERE id = ? AND status='confirmed'",
                          (booking_id,)).rowcount
    if not changed:
        raise HTTPException(409, "Booking is already cancelled")
    con.execute("UPDATE events SET seats = seats + ? WHERE id = ?", (booking["tickets"], booking["event_id"]))
    return {**dict(booking), "status": "cancelled"}
