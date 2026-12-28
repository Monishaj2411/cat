from sqlalchemy import select

from ..database import SessionLocal
from ..languages import Language
from ..models import Assessment
from .attempts import language_id


class SqlProgressRepository:
    """Unlocking is read from assessment history, so it can't drift out of step."""
    def is_unlocked(self, user_id: str, language: Language, level: int) -> bool:
        if level == 1:
            return True
        with SessionLocal() as db:
            return db.scalar(select(Assessment.id).where(
                Assessment.user_id == user_id, Assessment.language_id == language_id(language),
                Assessment.level_id == level - 1, Assessment.passed).limit(1)) is not None


progress = SqlProgressRepository()
