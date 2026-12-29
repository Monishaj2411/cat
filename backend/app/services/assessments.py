import random
from threading import RLock

from fastapi import HTTPException

from ..ai.prompts import PROMPTS
from ..ai.providers import AIError, AIRequest, get_provider
from ..config import settings
from ..languages import Language
from ..repositories.attempts import Attempt, attempts, now
from ..repositories.progress import progress
from ..repositories.questions import questions
from ..repositories.submissions import submissions
from .blueprint import pick
from .executor import run_hidden_tests, run_samples

QUESTIONS_PER_ASSESSMENT = 5  # raise to 5 or 10 when the bank is larger
PASS_PERCENTAGE = 70
lock = RLock()


def seconds_left(a: Attempt) -> int:
    used = (now() - a.started_at).total_seconds()
    return max(0, int(settings.assessment_minutes * 60 - used))


def hint(user_id: str, attempt_id: str, question_id: str, code: str) -> str:
    attempt, q = question_in(user_id, attempt_id, question_id)
    # Only public question text and the student's own code are sent: no hidden tests.
    prompt = f"Question: {q.title}. {q.description}\nConstraints: {q.constraints}\n" \
             f"Student's {attempt.language.value} code:\n{code[:8000]}"
    try:
        return get_provider().generate(AIRequest(system=PROMPTS["hint"], prompt=prompt)).text
    except AIError as error:
        raise HTTPException(503, str(error))


def start(user_id: str, language: Language, level: int) -> Attempt:
    if not progress.is_unlocked(user_id, language, level):
        raise HTTPException(403, "Pass the previous level to unlock this one.")
    with lock:
        history = attempts.for_user(user_id)
        for a in history:
            if a.language == language and a.level == level and not a.finished_at:
                if seconds_left(a):
                    return a  # same questions after a refresh
                finish(user_id, a.id)  # time ran out: score it, then start a new one
        pool = questions.by_level(level)
        if len(pool) < QUESTIONS_PER_ASSESSMENT:
            raise HTTPException(503, "Not enough questions for this level.")
        last_seen = {qid: a.started_at.timestamp() for a in history for qid in a.question_ids}
        # Unseen questions first, then the least recently seen; ties are random.
        random.shuffle(pool)
        pool.sort(key=lambda q: last_seen.get(q.id, 0))
        attempt = Attempt(user_id, language, level, [q.id for q in pick(level, pool, QUESTIONS_PER_ASSESSMENT)])
        attempts.add(attempt)
        return attempt


def owned(user_id: str, attempt_id: str) -> Attempt:
    attempt = attempts.get(attempt_id)
    if not attempt or attempt.user_id != user_id:
        raise HTTPException(404, "Assessment not found.")
    return attempt


def question_in(user_id: str, attempt_id: str, question_id: str):
    attempt = owned(user_id, attempt_id)
    if attempt.finished_at:
        raise HTTPException(409, "This assessment is already finished.")
    if question_id not in attempt.question_ids:
        raise HTTPException(400, "That question is not in this assessment.")
    if not seconds_left(attempt):
        finish(user_id, attempt_id)
        raise HTTPException(409, "Time is up. This assessment has been finished.")
    return attempt, questions.get(question_id)


def run(user_id: str, attempt_id: str, question_id: str, code: str) -> list[dict]:
    attempt, question = question_in(user_id, attempt_id, question_id)
    return run_samples(code, attempt.language, question)


def submit(user_id: str, attempt_id: str, question_id: str, code: str) -> dict:
    attempt, question = question_in(user_id, attempt_id, question_id)
    # No lock while waiting for Judge0, so other users are not blocked.
    result = run_hidden_tests(code, attempt.language, question)
    with lock:
        question_in(user_id, attempt_id, question_id)  # may have finished meanwhile
        submissions.add(attempt, question, code, result)
    return result


def finish(user_id: str, attempt_id: str) -> Attempt:
    with lock:
        attempt = owned(user_id, attempt_id)
        if not attempt.finished_at:
            items = [questions.get(qid) for qid in attempt.question_ids]
            total = sum(q.max_marks for q in items)
            earned = sum(q.max_marks for q in items if attempt.results.get(q.id))
            attempt.percentage = earned / total * 100
            attempt.finished_at = now()
            attempts.finish(attempt, earned, attempt.percentage >= PASS_PERCENTAGE)
        return attempt


def view(a: Attempt) -> dict:
    done = a.finished_at is not None
    return {
        "id": a.id, "language": a.language, "level": a.level,
        "started_at": a.started_at, "finished_at": a.finished_at,
        "question_ids": a.question_ids, "seconds_left": 0 if done else seconds_left(a), "results": a.results,
        "percentage": a.percentage,
        "passed": a.percentage >= PASS_PERCENTAGE if done else None,
        "seconds_taken": int((a.finished_at - a.started_at).total_seconds()) if done else None,
    }
