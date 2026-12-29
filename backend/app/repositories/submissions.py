from sqlalchemy import func, select

from ..database import SessionLocal
from ..languages import Language
from ..models import Submission
from .activity import log
from .attempts import language_id


class SqlSubmissionRepository:
    def add(self, attempt, question, code: str, result: dict) -> None:
        with SessionLocal.begin() as db:
            solved_before = db.scalar(select(Submission.id).where(
                Submission.user_id == attempt.user_id, Submission.question_id == question.id,
                Submission.language_id == language_id(attempt.language),
                Submission.marks_obtained > 0).limit(1))
            db.add(Submission(user_id=attempt.user_id, assessment_id=attempt.id,
                              question_id=question.id, language_id=language_id(attempt.language),
                              source_code=code, status=result["status"],
                              tests_passed=result["tests_passed"], tests_total=result["tests_total"],
                              marks_obtained=question.max_marks if result["solved"] else 0))
            if result["solved"] and not solved_before:
                log(db, attempt.user_id, "question_solved", question.title)

    def best_tests(self, attempt_id: str) -> dict[str, int]:
        with SessionLocal() as db:
            return dict(db.execute(select(Submission.question_id, func.max(Submission.tests_passed))
                                   .where(Submission.assessment_id == attempt_id)
                                   .group_by(Submission.question_id)).all())

    def recent(self, user_id: str, limit: int = 5) -> list[dict]:
        with SessionLocal() as db:
            rows = db.scalars(select(Submission).where(Submission.user_id == user_id)
                              .order_by(Submission.submitted_at.desc()).limit(limit)).all()
        return [{"language": list(Language)[r.language_id - 1], "question_id": r.question_id,
                 "status": r.status, "solved": r.marks_obtained > 0,
                 "submitted_at": r.submitted_at} for r in rows]


submissions = SqlSubmissionRepository()
