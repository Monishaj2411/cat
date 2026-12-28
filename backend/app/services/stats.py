from ..languages import Language
from ..repositories.attempts import attempts
from ..repositories.progress import progress
from ..repositories.users import users


def summary(user_id: str, language: Language) -> dict:
    """Statistics from finished assessments in one language."""
    done = sorted((a for a in attempts.for_user(user_id)
                   if a.language == language and a.finished_at), key=lambda a: a.finished_at)
    best: dict[int, float] = {}
    solved: set[str] = set()
    asked = correct = 0
    reached_at = None
    for a in done:
        before = (sum(best.values()), len(solved))
        best[a.level] = max(best.get(a.level, 0), a.percentage)
        solved |= {qid for qid, ok in a.results.items() if ok}
        asked += len(a.question_ids)
        correct += sum(a.results.values())
        if reached_at is None or (sum(best.values()), len(solved)) != before:
            reached_at = a.finished_at
    return {
        "score": round(sum(best.values()), 2),  # best percentage of each level, max 300
        "problems_solved": len(solved),
        "questions_attempted": asked,
        "accuracy": round(correct / asked * 100, 2) if asked else 0,
        "current_level": max(n for n in (1, 2, 3) if progress.is_unlocked(user_id, language, n)),
        "levels_passed": sum(score >= 70 for score in best.values()),
        "assessments_taken": len(done),
        "reached_at": reached_at,
    }


def leaderboard(language: Language) -> list[dict]:
    rows = []
    for user_id in attempts.user_ids():
        stats = summary(user_id, language)
        if stats["assessments_taken"]:
            rows.append({"user_id": user_id, "username": users.by_id(user_id).username, **stats})
    # Score, then solved, then accuracy (all highest first), then earliest.
    rows.sort(key=lambda r: (-r["score"], -r["problems_solved"], -r["accuracy"], r["reached_at"]))
    for rank, row in enumerate(rows, start=1):
        row["rank"] = rank
    return rows
