from sqlalchemy import select

from ..database import SessionLocal
from ..models import UserActivity


def log(db, user_id: str, activity_type: str, description: str) -> None:
    """Adds to the caller's transaction, so both are saved or neither is."""
    db.add(UserActivity(user_id=user_id, activity_type=activity_type, description=description))


def record(user_id: str, activity_type: str, description: str) -> None:
    with SessionLocal.begin() as db:
        log(db, user_id, activity_type, description)


def recent(user_id: str, limit: int = 20) -> list[dict]:
    with SessionLocal() as db:
        rows = db.scalars(select(UserActivity).where(UserActivity.user_id == user_id)
                          .order_by(UserActivity.created_at.desc()).limit(limit)).all()
    return [{"type": r.activity_type, "description": r.description, "created_at": r.created_at}
            for r in rows]
