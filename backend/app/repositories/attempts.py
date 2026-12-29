from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import func, select, update

from ..database import SessionLocal
from ..languages import Language
from ..models import Assessment, AssessmentQuestion, Question, Submission, UserProgress
from .activity import log


def now() -> datetime:
    return datetime.now(timezone.utc)


def language_id(language: Language) -> int:
    return list(Language).index(language) + 1  # matches the seed order


@dataclass
class Attempt:
    user_id: str
    language: Language
    level: int
    question_ids: list[str]
    id: str = field(default_factory=lambda: str(uuid4()))
    started_at: datetime = field(default_factory=now)
    finished_at: datetime | None = None
    results: dict[str, bool] = field(default_factory=dict)
    percentage: float | None = None


class SqlAttemptRepository:
    def add(self, a: Attempt) -> None:
        with SessionLocal.begin() as db:
            marks = [db.get(Question, q).max_marks for q in a.question_ids]
            db.add(Assessment(id=a.id, user_id=a.user_id, language_id=language_id(a.language),
                              level_id=a.level, started_at=a.started_at, total_marks=sum(marks)))
            db.flush()
            db.add_all(AssessmentQuestion(assessment_id=a.id, question_id=q, position=i, marks=m)
                       for i, (q, m) in enumerate(zip(a.question_ids, marks)))

    def _load(self, db, row: Assessment) -> Attempt:
        ids = db.scalars(select(AssessmentQuestion.question_id)
                         .where(AssessmentQuestion.assessment_id == row.id)
                         .order_by(AssessmentQuestion.position)).all()
        results: dict[str, bool] = {}
        for qid, marks in db.execute(select(Submission.question_id, Submission.marks_obtained)
                                     .where(Submission.assessment_id == row.id)):
            results[qid] = results.get(qid, False) or marks > 0
        return Attempt(row.user_id, list(Language)[row.language_id - 1], row.level_id, list(ids),
                       row.id, row.started_at, row.finished_at, results, row.percentage)

    def get(self, attempt_id: str) -> Attempt | None:
        with SessionLocal() as db:
            row = db.get(Assessment, attempt_id)
            return self._load(db, row) if row else None

    def for_user(self, user_id: str) -> list[Attempt]:
        with SessionLocal() as db:
            rows = db.scalars(select(Assessment).where(Assessment.user_id == user_id)
                              .order_by(Assessment.started_at)).all()
            return [self._load(db, r) for r in rows]

    def user_ids(self) -> set[str]:
        with SessionLocal() as db:
            return set(db.scalars(select(Assessment.user_id).distinct()))

    def finish(self, a: Attempt, earned: int, passed: bool) -> None:
        with SessionLocal.begin() as db:  # only an unfinished assessment can change
            changed = db.execute(update(Assessment)
                       .where(Assessment.id == a.id, Assessment.status == "in_progress")
                       .values(status="finished", finished_at=a.finished_at, marks_obtained=earned,
                               percentage=a.percentage, passed=passed))
            if not changed.rowcount:
                return
            lang = language_id(a.language)
            count, best, ever_passed = db.execute(
                select(func.count(), func.max(Assessment.percentage), func.bool_or(Assessment.passed))
                .where(Assessment.user_id == a.user_id, Assessment.language_id == lang,
                       Assessment.level_id == a.level, Assessment.status == "finished")).one()

            def row(level: int) -> UserProgress:
                found = db.get(UserProgress, (a.user_id, lang, level))
                if not found:
                    found = UserProgress(user_id=a.user_id, language_id=lang, level_id=level,
                                         unlocked=False, completed=False, attempts=0)
                    db.add(found)
                return found

            current = row(a.level)
            current.unlocked, current.completed = True, bool(ever_passed)
            current.best_score, current.attempts = best, count
            log(db, a.user_id, "assessment_completed",
                f"{a.language.value} level {a.level}: {a.percentage:.0f}%")
            if passed and a.level < 3:
                following = row(a.level + 1)
                if not following.unlocked:
                    following.unlocked = True
                    log(db, a.user_id, "level_unlocked", f"{a.language.value} level {a.level + 1}")


attempts = SqlAttemptRepository()
