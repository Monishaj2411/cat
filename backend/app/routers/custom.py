from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from ..languages import Language
from ..repositories.questions import TestCase
from ..repositories.users import User
from ..security import current_user
from ..services.executor import execute

router = APIRouter(prefix="/api/custom-run", tags=["Submissions"])


class CustomIn(BaseModel):
    language: Language
    code: str = Field(min_length=1, max_length=65536)
    stdin: str = Field(default="", max_length=10000)


@router.post("")
def custom_run(body: CustomIn, user: User = Depends(current_user)):
    result = execute(body.code, body.language, TestCase(input=body.stdin, output=""))
    # There is no expected answer, so a normal exit is neither right nor wrong.
    if result["status_id"] in (3, 4) and result["status"] != "Simulated":
        result["status"] = "Finished"
    return result
