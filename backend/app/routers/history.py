from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from ..database import SessionLocal
from ..languages import Language
from ..models import PracticeSubmission, Question, Submission
from ..repositories.users import User
from ..security import current_user

router = APIRouter(prefix="/api/history", tags=["Submissions"])
SOURCES = {"assessment": Submission, "practice": PracticeSubmission}


def summary(row, title: str, source: str) -> dict:
    return {"id": row.id, "source": source, "title": title,
            "language": list(Language)[row.language_id - 1], "status": row.status,
            "tests_passed": row.tests_passed, "tests_total": row.tests_total,
            "submitted_at": row.submitted_at}


@router.get("")
def history(user: User = Depends(current_user)):
    items = []
    with SessionLocal() as db:
        for source, model in SOURCES.items():
            rows = db.execute(select(model, Question.title).join(Question, Question.id == model.question_id)
                              .where(model.user_id == user.id)
                              .order_by(model.submitted_at.desc()).limit(100))
            items += [summary(row, title, source) for row, title in rows]
    return sorted(items, key=lambda i: i["submitted_at"], reverse=True)[:100]


@router.get("/{source}/{submission_id}")
def code(source: str, submission_id: str, user: User = Depends(current_user)):
    model = SOURCES.get(source)
    with SessionLocal() as db:
        row = db.get(model, submission_id) if model else None
        if not row or row.user_id != user.id:  # never reveal someone else's code
            raise HTTPException(404, "Submission not found.")
        return {"source_code": row.source_code}
