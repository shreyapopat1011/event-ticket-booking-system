"""Registration, login and JWT guards."""
import hashlib, hmac, os, sqlite3, time
import jwt
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import HTTPBearer
from pydantic import BaseModel, Field
from .db import connect

router = APIRouter(prefix="/api/auth")

class Credentials(BaseModel):
    email: str = Field(pattern=r"^\S+@\S+\.\S+$")
    password: str = Field(min_length=8)

def _hash(password, salt):
    return salt.hex() + ":" + hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1).hex()

def get_db(request: Request):
    with connect(request.app.state.db) as con:
        yield con

@router.post("/register", status_code=201)
def register(body: Credentials, con=Depends(get_db, scope="function")):
    try:
        con.execute("INSERT INTO users(email, password) VALUES (?, ?)",
                    (body.email.lower(), _hash(body.password, os.urandom(16))))
    except sqlite3.IntegrityError:
        raise HTTPException(409, "Email already registered")
    return {"email": body.email.lower()}

@router.post("/login")
def login(body: Credentials, request: Request, con=Depends(get_db, scope="function")):
    row = con.execute("SELECT * FROM users WHERE email = ?", (body.email.lower(),)).fetchone()
    salt = bytes.fromhex(row["password"].split(":")[0]) if row else b""
    if not row or not hmac.compare_digest(row["password"], _hash(body.password, salt)):
        raise HTTPException(401, "Invalid email or password")
    claims = {"sub": str(row["id"]), "exp": int(time.time()) + 3600}
    return {"token": jwt.encode(claims, request.app.state.secret, "HS256"),
            "is_admin": bool(row["is_admin"])}

def current_user(request: Request, token=Depends(HTTPBearer()), con=Depends(get_db, scope="function")):
    try:
        claims = jwt.decode(token.credentials, request.app.state.secret, ["HS256"])
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid or expired token")
    row = con.execute("SELECT * FROM users WHERE id = ?", (claims["sub"],)).fetchone()
    if not row:
        raise HTTPException(401, "Unknown user")
    return row

def admin_user(user=Depends(current_user)):
    if not user["is_admin"]:
        raise HTTPException(403, "Admin only")
    return user
