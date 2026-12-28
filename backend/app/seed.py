"""Loads languages, levels and questions. Safe to run more than once."""
import json
from pathlib import Path

from .database import SessionLocal
from .models import Language, Level, Question, QuestionLanguage, TestCase

LANGUAGES = [(1, "Python", "python"), (2, "Java", "java"), (3, "C++", "cpp"), (4, "Rust", "rust")]
LEVELS = [(1, "Beginner"), (2, "Intermediate"), (3, "Advanced")]


def seed() -> None:
    bank = json.loads((Path(__file__).parent / "data" / "questions.json").read_text(encoding="utf-8"))
    with SessionLocal.begin() as db:  # one transaction: all or nothing
        for id_, name, code in LANGUAGES:
            db.merge(Language(id=id_, name=name, code=code))
        for id_, name in LEVELS:
            db.merge(Level(id=id_, name=name, difficulty_order=id_))
        db.flush()
        for q in bank:
            if db.get(Question, q["id"]):
                continue
            db.add(Question(level_id=q["level"], **{k: q[k] for k in (
                "id", "title", "description", "topic", "input_format",
                "output_format", "constraints", "max_marks")}))
            db.flush()
            db.add_all(QuestionLanguage(question_id=q["id"], language_id=i) for i, _, _ in LANGUAGES)
            for key, hidden in (("sample_tests", False), ("hidden_tests", True)):
                db.add_all(TestCase(question_id=q["id"], input=t["input"],
                                    expected_output=t["output"], is_hidden=hidden) for t in q[key])
    print("Seed complete.")


if __name__ == "__main__":
    seed()
