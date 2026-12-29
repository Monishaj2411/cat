from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from ..languages import Language
from ..repositories.activity import recent
from ..repositories.attempts import attempts
from ..repositories.progress import progress
from ..repositories.questions import questions
from ..repositories.submissions import submissions
from ..repositories.users import User
from ..security import current_user
from ..services import assessments as service

router = APIRouter(prefix="/api")


class StartIn(BaseModel):
    language: Language
    level: int = Field(ge=1, le=3)


class SubmitIn(BaseModel):
    attempt_id: str
    question_id: str
    code: str = Field(min_length=1, max_length=65536)


@router.post("/assessments", tags=["Assessments"])
def start(body: StartIn, user: User = Depends(current_user)):
    return service.view(service.start(user.id, body.language, body.level))


@router.get("/assessments", tags=["Assessments"])
def history(user: User = Depends(current_user)):
    return [service.view(a) for a in attempts.for_user(user.id)]


@router.get("/assessments/{attempt_id}", tags=["Assessments"])
def get_one(attempt_id: str, user: User = Depends(current_user)):
    attempt = service.owned(user.id, attempt_id)
    total = sum(len(questions.get(q).hidden_tests) for q in attempt.question_ids)
    passed = sum(submissions.best_tests(attempt_id).values())
    return {**service.view(attempt), "tests_passed": passed, "tests_total": total}


@router.post("/assessments/{attempt_id}/finish", tags=["Assessments"])
def finish(attempt_id: str, user: User = Depends(current_user)):
    return service.view(service.finish(user.id, attempt_id))


@router.post("/submissions/run", tags=["Submissions"])
def run(body: SubmitIn, user: User = Depends(current_user)):
    return service.run(user.id, body.attempt_id, body.question_id, body.code)


@router.post("/submissions/hint", tags=["Submissions"])
def hint(body: SubmitIn, user: User = Depends(current_user)):
    return {"hint": service.hint(user.id, body.attempt_id, body.question_id, body.code)}


@router.post("/submissions", tags=["Submissions"])
def submit(body: SubmitIn, user: User = Depends(current_user)):
    return service.submit(user.id, body.attempt_id, body.question_id, body.code)


@router.get("/users/me/progress", tags=["Users"])
def my_progress(language: Language, user: User = Depends(current_user)):
    done = [a for a in attempts.for_user(user.id) if a.language == language and a.finished_at]
    return [{"level": level,
             "unlocked": progress.is_unlocked(user.id, language, level),
             "best_percentage": max((a.percentage for a in done if a.level == level), default=None)}
            for level in (1, 2, 3)]


@router.get("/users/me/activity", tags=["Users"])
def my_activity(user: User = Depends(current_user)):
    return recent(user.id)
