"""Practice never changes scores, progress or leaderboards."""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from ..database import SessionLocal
from ..languages import Language
from ..models import PracticeSubmission
from ..repositories.progress import progress
from ..repositories.questions import questions
from ..repositories.users import User
from ..security import current_user
from ..services.executor import run_hidden_tests, run_samples
from .questions import require_unlocked

router = APIRouter(prefix="/api/practice", tags=["Practice"])


class CodeIn(BaseModel):
    question_id: str
    language: Language
    code: str = Field(min_length=1, max_length=65536)


def allowed(user: User, body: CodeIn):
    question = questions.get(body.question_id)
    if not question:
        raise HTTPException(404, "Question not found.")
    require_unlocked(user, body.language, question.level)
    return question


@router.get("")
def list_practice(language: Language, user: User = Depends(current_user)):
    return [{"id": q.id, "title": q.title, "topic": q.topic, "level": q.level}
            for level in (1, 2, 3) if progress.is_unlocked(user.id, language, level)
            for q in questions.by_level(level)]


@router.post("/run")
def run(body: CodeIn, user: User = Depends(current_user)):
    return run_samples(body.code, body.language, allowed(user, body))


@router.post("/submit")
def submit(body: CodeIn, user: User = Depends(current_user)):
    result = run_hidden_tests(body.code, body.language, allowed(user, body))
    with SessionLocal.begin() as db:
        db.add(PracticeSubmission(
            user_id=user.id, question_id=body.question_id,
            language_id=list(Language).index(body.language) + 1, source_code=body.code,
            status=result["status"], tests_passed=result["tests_passed"],
            tests_total=result["tests_total"]))
    return result
