from fastapi import APIRouter

from ..languages import RUNTIMES, Language

router = APIRouter(prefix="/api/languages", tags=["Languages"])


@router.get("")
def list_languages():
    return [{"name": lang, "time_multiplier": RUNTIMES[lang]["time_multiplier"]} for lang in Language]
