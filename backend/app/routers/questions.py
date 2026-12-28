from fastapi import APIRouter, Depends, HTTPException, Query

from ..languages import Language
from ..repositories.progress import progress
from ..repositories.questions import PublicQuestion, questions
from ..repositories.users import User
from ..security import current_user

router = APIRouter(prefix="/api/questions", tags=["Questions"])


def require_unlocked(user: User, language: Language, level: int) -> None:
    if not progress.is_unlocked(user.id, language, level):
        raise HTTPException(403, "Pass the previous level to unlock this one.")


@router.get("/instructions")
def instructions(user: User = Depends(current_user)):
    return {"pass_percentage": 70,
            "rules": ["Read input from standard input and print only the answer.",
                      "Hidden tests are used when you submit.",
                      "You need 70% to unlock the next level."]}


@router.get("", response_model=list[PublicQuestion])
def list_questions(language: Language, level: int = Query(ge=1, le=3),
                   user: User = Depends(current_user)):
    require_unlocked(user, language, level)
    return questions.by_level(level)  # response_model strips hidden_tests


@router.get("/{question_id}", response_model=PublicQuestion)
def get_question(question_id: str, language: Language, user: User = Depends(current_user)):
    question = questions.get(question_id)
    if not question:
        raise HTTPException(404, "Question not found.")
    require_unlocked(user, language, question.level)
    return question
