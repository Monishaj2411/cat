from enum import Enum

from fastapi import APIRouter, Depends, Query

from ..languages import Language
from ..repositories.users import User
from ..security import current_user
from ..services.stats import leaderboard

router = APIRouter(prefix="/api/leaderboards", tags=["Leaderboards"])


class Slug(str, Enum):  # "C++" is awkward in a URL, so paths use slugs
    python = "python"
    java = "java"
    cpp = "cpp"
    rust = "rust"


FIELDS = ("rank", "username", "score", "problems_solved", "accuracy", "current_level")


@router.get("/{language}")
def get_leaderboard(language: Slug, limit: int = Query(50, ge=1, le=100),
                    user: User = Depends(current_user)):
    rows = leaderboard(Language[language.name])
    return [{**{f: r[f] for f in FIELDS}, "is_me": r["user_id"] == user.id} for r in rows[:limit]]
