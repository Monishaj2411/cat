from sqlalchemy import select

from ..database import SessionLocal
from ..languages import Language
from ..models import Submission
from .attempts import language_id


class SqlSubmissionRepository:
    def add(self, attempt, question, code: str, result: dict) -> None:
        with SessionLocal.begin() as db:
            db.add(Submission(user_id=attempt.user_id, assessment_id=attempt.id,
                              question_id=question.id, language_id=language_id(attempt.language),
                              source_code=code, status=result["status"],
                              tests_passed=result["tests_passed"], tests_total=result["tests_total"],
                              marks_obtained=question.max_marks if result["solved"] else 0))

    def recent(self, user_id: str, limit: int = 5) -> list[dict]:
        with SessionLocal() as db:
            rows = db.scalars(select(Submission).where(Submission.user_id == user_id)
                              .order_by(Submission.submitted_at.desc()).limit(limit)).all()
        return [{"language": list(Language)[r.language_id - 1], "question_id": r.question_id,
                 "status": r.status, "solved": r.marks_obtained > 0,
                 "submitted_at": r.submitted_at} for r in rows]


submissions = SqlSubmissionRepository()
