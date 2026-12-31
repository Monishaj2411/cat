"""Rule-based advice from the student's own submissions. No AI is used."""
from collections import Counter

from fastapi import APIRouter, Depends
from sqlalchemy import select

from ..database import SessionLocal
from ..languages import Language
from ..models import PracticeSubmission, Submission
from ..repositories.progress import progress
from ..repositories.questions import questions
from ..repositories.users import User
from ..security import current_user

router = APIRouter(prefix="/api/coach", tags=["Coach"])
MIN_ATTEMPTS = 3  # fewer submissions say too little about a topic


@router.get("")
def coach(language: Language, user: User = Depends(current_user)):
    lang_id = list(Language).index(language) + 1
    with SessionLocal() as db:
        rows = [row for model in (Submission, PracticeSubmission)
                for row in db.execute(select(model.question_id, model.status,
                                             model.tests_passed, model.tests_total)
                                      .where(model.user_id == user.id, model.language_id == lang_id))]
    bank = {q.id: q for level in (1, 2, 3) for q in questions.by_level(level)}
    attempts, failed, mistakes, solved = Counter(), Counter(), Counter(), set()
    for qid, status, passed, total in rows:
        if qid not in bank:
            continue
        attempts[bank[qid].topic] += 1
        if passed == total:
            solved.add(qid)
        else:
            failed[bank[qid].topic] += 1
            mistakes[status] += 1
    weak = sorted((t for t in attempts if attempts[t] >= MIN_ATTEMPTS and failed[t]),
                  key=lambda t: (-failed[t] / attempts[t], -failed[t], t))[:3]
    unlocked = {n for n in (1, 2, 3) if progress.is_unlocked(user.id, language, n)}
    suggestions = sorted((q for q in bank.values()
                          if q.topic in weak and q.level in unlocked and q.id not in solved),
                         key=lambda q: (weak.index(q.topic), q.level, q.title))[:5]
    return {
        "submissions": sum(attempts.values()),
        "weak_topics": [{"topic": t, "attempts": attempts[t], "failed": failed[t]} for t in weak],
        "suggestions": [{"id": q.id, "title": q.title, "topic": q.topic} for q in suggestions],
        "mistakes": [{"status": s, "count": n} for s, n in mistakes.most_common()],
    }
