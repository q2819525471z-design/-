import hashlib
import os
import uuid

from fastapi import Request, HTTPException
from fastapi.responses import RedirectResponse

from config import USERS_FILE
from data import get_users, save_users

SESSION_KEY = "admin_user"


def init_default_user():
    """Create default admin account if no users exist."""
    users = get_users()
    if not users or "_initialized" not in users:
        salt = uuid.uuid4().hex[:16]
        pwd_hash = hashlib.sha256(f"admin123{salt}".encode()).hexdigest()
        users = {
            "_initialized": True,
            "username": "admin",
            "password_hash": pwd_hash,
            "salt": salt
        }
        save_users(users)


def verify_password(username: str, password: str) -> bool:
    users = get_users()
    if username != users.get("username"):
        return False
    salt = users.get("salt", "")
    expected = hashlib.sha256(f"{password}{salt}".encode()).hexdigest()
    return expected == users.get("password_hash", "")


def require_admin(request: Request):
    """FastAPI dependency: redirect to login if not authenticated."""
    if request.session.get(SESSION_KEY) != "authenticated":
        raise HTTPException(status_code=302, headers={"Location": "/admin/login"})
    return True


def login(request: Request, username: str, password: str) -> bool:
    if verify_password(username, password):
        request.session[SESSION_KEY] = "authenticated"
        return True
    return False


def logout(request: Request):
    request.session.pop(SESSION_KEY, None)
