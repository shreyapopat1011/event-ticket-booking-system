CRED = {"email": "u@x.com", "password": "password123"}

def test_register_then_login(client):
    assert client.post("/api/auth/register", json=CRED).status_code == 201
    assert client.post("/api/auth/login", json=CRED).json()["token"]

def test_duplicate_email_and_bad_password_rejected(client):
    client.post("/api/auth/register", json=CRED)
    assert client.post("/api/auth/register", json=CRED).status_code == 409
    assert client.post("/api/auth/login", json={**CRED, "password": "wrongpass1"}).status_code == 401
