from conftest import event, when

def test_only_admin_creates_and_codes_are_unique(client, user, admin):
    assert client.post("/api/events", json=event(), headers=user).status_code == 403
    assert client.post("/api/events", json=event(), headers=admin).status_code == 201
    dup = client.post("/api/events", json=event(), headers=admin)
    assert dup.status_code == 409 and "code" in dup.json()["detail"]

def test_list_upcoming_and_search(client, admin):
    client.post("/api/events", json=event(), headers=admin)
    client.post("/api/events", json=event(code="OLD", starts_at=when(-1)), headers=admin)
    assert [e["code"] for e in client.get("/api/events", headers=admin).json()] == ["E1"]
    def search(q): return len(client.get("/api/events/search?" + q, headers=admin).json())
    assert search("name=rock&venue=are&category=concert&min_price=500&max_price=1000") == 1
    assert search("min_price=2000") == 0
    assert search(f"date_from={when(6)[:10]}") == 0
    assert search(f"date_to={when(5)[:10]}") == 1

def test_update_delete_add_seats(client, admin):
    client.post("/api/events", json=event(), headers=admin)
    client.post("/api/events", json=event(code="E2"), headers=admin)
    assert client.put("/api/events/2", json=event(), headers=admin).status_code == 409
    assert client.put("/api/events/1", json=event(name="New"), headers=admin).json()["name"] == "New"
    assert client.post("/api/events/1/add-seats", json={"seats": 5}, headers=admin).json()["seats"] == 15
    assert client.delete("/api/events/1", headers=admin).status_code == 204
    assert client.delete("/api/events/1", headers=admin).status_code == 404

def test_events_require_token(client):
    assert client.get("/api/events").status_code in (401, 403)
