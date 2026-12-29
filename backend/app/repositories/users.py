from sqlalchemy import func, select, update
from sqlalchemy.exc import IntegrityError

from ..database import SessionLocal
from ..models import User
from .activity import log


class SqlUserRepository:
    def add(self, username: str, email: str, password_hash: str) -> User | None:
        try:
            with SessionLocal.begin() as db:
                user = User(username=username, email=email.lower(), password_hash=password_hash)
                db.add(user)
                db.flush()
                log(db, user.id, "registration", "Account created")
            return user
        except IntegrityError:  # the database rejects duplicates, even simultaneous ones
            return None

    def by_email(self, email: str) -> User | None:
        with SessionLocal() as db:
            return db.scalar(select(User).where(func.lower(User.email) == email.lower(), User.is_active))

    def by_id(self, user_id: str) -> User | None:
        with SessionLocal() as db:
            return db.scalar(select(User).where(User.id == user_id, User.is_active))

    def revoke_tokens(self, user_id: str) -> None:
        with SessionLocal.begin() as db:
            db.execute(update(User).where(User.id == user_id).values(token_version=User.token_version + 1))

    def rename(self, user_id: str, username: str) -> User | None:
        try:
            with SessionLocal.begin() as db:
                user = db.get(User, user_id)
                user.username = username
            return user
        except IntegrityError:
            return None


users = SqlUserRepository()
