import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User

SECRET_KEY = os.environ["SECRET_KEY"]
ALGORITHM = "HS256"
TOKEN_HOURS = 12

# Reads the "Authorization: Bearer <token>" header
bearer = HTTPBearer(auto_error=False)


# ---------- Passwords ----------
# bcrypt only accepts 72 bytes, so we cut anything longer
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode()[:72], bcrypt.gensalt()).decode()


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode()[:72], hashed.encode())


# ---------- Token ----------
def create_token(user: User) -> str:
    payload = {
        "sub": user.username,
        "role": user.role,
        "exp": datetime.now(timezone.utc) + timedelta(hours=TOKEN_HOURS),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


# ---------- Route guards ----------
def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    error = HTTPException(status_code=401, detail="Please log in")
    if credentials is None:
        raise error

    try:
        payload = jwt.decode(
            credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM]
        )
    except jwt.InvalidTokenError:
        raise error

    user = db.query(User).filter(User.username == payload.get("sub")).first()
    if user is None:
        raise error
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != "admin": # type: ignore
        raise HTTPException(status_code=403, detail="Admins only")
    return user


def require_customer(user: User = Depends(get_current_user)) -> User:
    if user.role != "customer": # type: ignore
        raise HTTPException(status_code=403, detail="Customers only")
    return user