from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Cookie, HTTPException
from pwdlib import PasswordHash

from .config import settings
from .repositories.users import User, users

hasher = PasswordHash.recommended()  # Argon2


def create_token(user: User) -> str:
    expires = datetime.now(timezone.utc) + timedelta(minutes=settings.token_minutes)
    payload = {"sub": user.id, "ver": user.token_version, "exp": expires}
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")


def current_user(access_token: str | None = Cookie(default=None)) -> User:
    """Add this as a dependency to protect a route."""
    error = HTTPException(401, "Please log in again.")
    if not access_token:
        raise error
    try:
        data = jwt.decode(access_token, settings.jwt_secret, algorithms=["HS256"],
                          options={"require": ["exp", "sub", "ver"]})
    except jwt.InvalidTokenError:
        raise error
    user = users.by_id(data["sub"])
    if not user or user.token_version != data["ver"]:
        raise error
    return user
