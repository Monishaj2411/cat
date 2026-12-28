from pydantic import BaseModel
from sqlalchemy import select

from ..database import SessionLocal
from ..languages import Language
from ..models import Question as Row, TestCase as TestRow


class TestCase(BaseModel):
    input: str
    output: str


class PublicQuestion(BaseModel):
    id: str
    level: int
    title: str
    topic: str
    description: str
    input_format: str
    output_format: str
    constraints: str
    max_marks: int
    supported_languages: list[Language] = list(Language)
    sample_tests: list[TestCase]


class Question(PublicQuestion):
    hidden_tests: list[TestCase]


class SqlQuestionRepository:
    def _build(self, db, row: Row) -> Question:
        tests = db.scalars(select(TestRow).where(TestRow.question_id == row.id).order_by(TestRow.id)).all()
        pick = lambda hidden: [TestCase(input=t.input, output=t.expected_output)
                               for t in tests if t.is_hidden == hidden]
        fields = ("id", "title", "topic", "description", "input_format", "output_format",
                  "constraints", "max_marks")
        return Question(level=row.level_id, sample_tests=pick(False), hidden_tests=pick(True),
                        **{f: getattr(row, f) for f in fields})

    def by_level(self, level: int) -> list[Question]:
        with SessionLocal() as db:
            rows = db.scalars(select(Row).where(Row.level_id == level, Row.is_active)).all()
            return [self._build(db, r) for r in rows]

    def get(self, question_id: str) -> Question | None:
        with SessionLocal() as db:
            row = db.get(Row, question_id)
            return self._build(db, row) if row else None


questions = SqlQuestionRepository()
