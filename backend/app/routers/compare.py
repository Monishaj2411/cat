"""Shows only the signed-in student's own accepted solutions."""
from fastapi import APIRouter, Depends
from sqlalchemy import select

from ..database import SessionLocal
from ..languages import Language
from ..models import PracticeSubmission, Question, Submission
from ..repositories.users import User
from ..security import current_user

router = APIRouter(prefix="/api/compare", tags=["Compare"])


@router.get("")
def compare(user: User = Depends(current_user)):
    rows = []
    with SessionLocal() as db:
        for model in (Submission, PracticeSubmission):
            rows += db.execute(
                select(model.question_id, Question.title, model.language_id,
                       model.source_code, model.submitted_at)
                .join(Question, Question.id == model.question_id)
                .where(model.user_id == user.id, model.tests_passed == model.tests_total))
    found: dict[str, dict] = {}
    # Oldest first, so the latest accepted solution in each language wins.
    for qid, title, language_id, code, _ in sorted(rows, key=lambda r: r[4]):
        item = found.setdefault(qid, {"id": qid, "title": title, "solutions": {}})
        item["solutions"][list(Language)[language_id - 1].value] = code
    return sorted(found.values(), key=lambda i: (-len(i["solutions"]), i["title"]))
