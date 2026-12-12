from datetime import datetime, timedelta, timezone
import pytest
from fastapi.testclient import TestClient
from app.main import create_app
from app.make_admin import make_admin

def when(days): return (datetime.now(timezone.utc) + timedelta(days=days)).isoformat()
def event(**kw):
    return {"code": "E1", "name": "Rock Night", "venue": "Arena", "category": "concert",
            "starts_at": when(5), "price_cents": 1000, "seats": 10, **kw}

@pytest.fixture
def db(tmp_path): return str(tmp_path / "test.db")
@pytest.fixture
def client(db): return TestClient(create_app(db, "test-secret-key-at-least-32-bytes!"))

def login(client, email):
    cred = {"email": email, "password": "password123"}
    client.post("/api/auth/register", json=cred)
    token = client.post("/api/auth/login", json=cred).json()["token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def user(client): return login(client, "u@x.com")
@pytest.fixture
def admin(client, db):
    headers = login(client, "a@x.com"); make_admin(db, "a@x.com"); return headers
