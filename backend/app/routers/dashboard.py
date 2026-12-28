from fastapi import APIRouter, Depends

from ..languages import Language
from ..repositories.attempts import attempts
from ..repositories.submissions import submissions
from ..repositories.users import User
from ..security import current_user
from ..services import assessments
from ..services.stats import leaderboard, summary

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("")
def dashboard(language: Language, user: User = Depends(current_user)):
    done = [a for a in attempts.for_user(user.id) if a.language == language and a.finished_at]
    by_language = {lang.value: summary(user.id, lang) for lang in Language}
    latest = max(done, key=lambda a: a.finished_at, default=None)
    return {
        "username": user.username,
        "stats": by_language[language.value],
        "overall_progress": round(sum(s["levels_passed"] for s in by_language.values()) / 12 * 100, 2),
        "languages": by_language,
        "levels": [{"level": n,
                    "passed": any(a.level == n and a.percentage >= 70 for a in done)}
                   for n in (1, 2, 3)],
        "latest_result": assessments.view(latest) if latest else None,
        "recent_submissions": submissions.recent(user.id),
        "leaderboard_position": next((r["rank"] for r in leaderboard(language) if r["user_id"] == user.id), None),
    }
