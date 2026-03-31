"""
backend/auth.py
─────────────────────────────────────────────
User authentication routes: signup and login.
Uses a JSON file as a simple local database.
For production: swap with PostgreSQL + SQLAlchemy.
"""

import json
import hashlib
import logging
from pathlib import Path
from fastapi import APIRouter
from pydantic import BaseModel, EmailStr

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["Auth"])

# ─── Simple JSON "database" ────────────────────────────────────
DB_FILE = Path("users_db.json")

def load_db() -> dict:
    if DB_FILE.exists():
        return json.loads(DB_FILE.read_text())
    return {"users": {}}

def save_db(db: dict):
    DB_FILE.write_text(json.dumps(db, indent=2))

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


# ─── MODELS ────────────────────────────────────────────────────
class SignupRequest(BaseModel):
    name: str
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str


# ─── ROUTES ────────────────────────────────────────────────────
@router.post("/signup")
def signup(req: SignupRequest):
    db = load_db()

    email = req.email.strip().lower()

    if email in db["users"]:
        return {"success": False, "detail": "An account with this email already exists."}

    db["users"][email] = {
        "name":     req.name.strip(),
        "email":    email,
        "password": hash_password(req.password)
    }

    save_db(db)
    logger.info(f"New user registered: {email}")

    return {
        "success": True,
        "name":    req.name.strip(),
        "email":   email,
        "message": "Account created successfully."
    }


@router.post("/login")
def login(req: LoginRequest):
    db = load_db()

    email = req.email.strip().lower()
    user  = db["users"].get(email)

    if not user:
        return {"success": False, "detail": "No account found with this email."}

    if user["password"] != hash_password(req.password):
        return {"success": False, "detail": "Incorrect password."}

    logger.info(f"User logged in: {email}")

    return {
        "success": True,
        "name":    user["name"],
        "email":   email,
        "message": "Login successful."
    }