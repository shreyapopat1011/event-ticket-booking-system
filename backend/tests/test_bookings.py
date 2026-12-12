import pytest
from app.db import connect
from conftest import event, login, when

@pytest.fixture
def show(client, admin):
    client.post("/api/events", json=event(), headers=admin)

def book(client, who, tickets=2):
    return client.post("/api/events/1/book", json={"tickets": tickets}, headers=who)

def seats(client, who): return client.get("/api/events", headers=who).json()[0]["seats"]

def test_booking_records_price_and_reduces_seats(client, user, admin, show):
    res = book(client, user)
    assert res.status_code == 201
    assert (res.json()["total_cents"], res.json()["status"]) == (2000, "confirmed")
    client.put("/api/events/1", json=event(price_cents=9999, seats=8), headers=admin)
    [mine] = client.get("/api/bookings/me", headers=user).json()
    assert mine["total_cents"] == 2000 and mine["event_name"] == "Rock Night"

@pytest.mark.parametrize("tickets", [0, -1, 1.5, "2", True, 11, None])
def test_invalid_ticket_counts_change_nothing(client, user, show, tickets):
    assert book(client, user, tickets).status_code in (409, 422)
    assert seats(client, user) == 10

def test_cannot_book_past_or_missing_event(client, user, admin):
    assert book(client, user).status_code == 404
    client.post("/api/events", json=event(starts_at=when(-1)), headers=admin)
    assert book(client, user).status_code == 409

def test_only_owner_cancels_once(client, user, show):
    book(client, user)
    other = login(client, "o@x.com")
    cancel = "/api/bookings/1/cancel"
    assert client.post(cancel, headers=other).status_code == 403
    assert client.post(cancel, headers=user).json()["status"] == "cancelled"
    assert client.post(cancel, headers=user).status_code == 409
    assert seats(client, user) == 10

def test_cannot_cancel_after_start_or_delete_booked_event(client, db, user, admin, show):
    book(client, user)
    assert client.delete("/api/events/1", headers=admin).status_code == 409
    with connect(db) as con:
        con.execute("UPDATE events SET starts_at = ?", (when(-1),))
    assert client.post("/api/bookings/1/cancel", headers=user).status_code == 409
