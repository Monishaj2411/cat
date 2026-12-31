from datetime import datetime
from uuid import uuid4

from sqlalchemy import (CheckConstraint, ForeignKey, ForeignKeyConstraint, Index, String, Text,
                        UniqueConstraint, func, text)
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


def new_id() -> str:
    return str(uuid4())


def fk(target: str, **kw):
    return mapped_column(ForeignKey(target), **kw)


class User(Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    username: Mapped[str] = mapped_column(String(30))
    email: Mapped[str] = mapped_column(String(254), unique=True)  # stored lowercase
    password_hash: Mapped[str] = mapped_column(Text)
    token_version: Mapped[int] = mapped_column(default=0)
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


Index("uq_users_username", func.lower(User.username), unique=True)


class Language(Base):
    __tablename__ = "languages"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(20), unique=True)
    code: Mapped[str] = mapped_column(String(10), unique=True)
    is_active: Mapped[bool] = mapped_column(default=True)


class Level(Base):
    __tablename__ = "levels"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(20), unique=True)
    difficulty_order: Mapped[int] = mapped_column(unique=True)
    passing_percentage: Mapped[int] = mapped_column(default=70)


class Question(Base):
    __tablename__ = "questions"
    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    level_id: Mapped[int] = fk("levels.id", index=True)
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)
    topic: Mapped[str] = mapped_column(String(50))
    input_format: Mapped[str] = mapped_column(Text)
    output_format: Mapped[str] = mapped_column(Text)
    constraints: Mapped[str] = mapped_column(Text)
    max_marks: Mapped[int]
    is_active: Mapped[bool] = mapped_column(default=True)


class QuestionLanguage(Base):
    __tablename__ = "question_languages"
    question_id: Mapped[str] = fk("questions.id", primary_key=True)
    language_id: Mapped[int] = fk("languages.id", primary_key=True)


class TestCase(Base):
    __tablename__ = "test_cases"
    id: Mapped[int] = mapped_column(primary_key=True)
    question_id: Mapped[str] = fk("questions.id", index=True)
    input: Mapped[str] = mapped_column(Text)
    expected_output: Mapped[str] = mapped_column(Text)
    is_hidden: Mapped[bool]


class Assessment(Base):
    __tablename__ = "assessments"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    user_id: Mapped[str] = fk("users.id", index=True)
    language_id: Mapped[int] = fk("languages.id")
    level_id: Mapped[int] = fk("levels.id")
    started_at: Mapped[datetime] = mapped_column(server_default=func.now())
    finished_at: Mapped[datetime | None]
    status: Mapped[str] = mapped_column(String(20), default="in_progress")
    total_marks: Mapped[int]
    marks_obtained: Mapped[int | None]
    percentage: Mapped[float | None]
    passed: Mapped[bool | None]
    __table_args__ = (
        CheckConstraint("status in ('in_progress', 'finished')", name="ck_status"),
        # Only one unfinished assessment per user, language and level.
        Index("uq_active_assessment", "user_id", "language_id", "level_id", unique=True,
              postgresql_where=text("status = 'in_progress'")),
    )


class AssessmentQuestion(Base):
    __tablename__ = "assessment_questions"
    assessment_id: Mapped[str] = fk("assessments.id", primary_key=True)
    question_id: Mapped[str] = fk("questions.id", primary_key=True)
    position: Mapped[int]
    marks: Mapped[int]
    __table_args__ = (UniqueConstraint("assessment_id", "position"),)


class Submission(Base):
    __tablename__ = "submissions"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    user_id: Mapped[str] = fk("users.id", index=True)
    assessment_id: Mapped[str] = mapped_column(String(36))
    question_id: Mapped[str] = mapped_column(String(50))
    language_id: Mapped[int] = fk("languages.id")
    source_code: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(50))
    tests_passed: Mapped[int]
    tests_total: Mapped[int]
    marks_obtained: Mapped[int]
    execution_time: Mapped[float | None]
    submitted_at: Mapped[datetime] = mapped_column(server_default=func.now())
    __table_args__ = (
        # A submission must belong to a question in that assessment.
        ForeignKeyConstraint(["assessment_id", "question_id"],
                             ["assessment_questions.assessment_id", "assessment_questions.question_id"]),
        Index("ix_submissions_assessment", "assessment_id", "question_id"),
    )


class UserProgress(Base):
    __tablename__ = "user_progress"
    user_id: Mapped[str] = fk("users.id", primary_key=True)
    language_id: Mapped[int] = fk("languages.id", primary_key=True)
    level_id: Mapped[int] = fk("levels.id", primary_key=True)
    unlocked: Mapped[bool] = mapped_column(default=False)
    completed: Mapped[bool] = mapped_column(default=False)
    best_score: Mapped[float | None]
    attempts: Mapped[int] = mapped_column(default=0)


class UserActivity(Base):
    __tablename__ = "user_activity"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    user_id: Mapped[str] = fk("users.id", index=True)
    activity_type: Mapped[str] = mapped_column(String(30))
    description: Mapped[str] = mapped_column(String(200))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())


class PracticeSubmission(Base):
    __tablename__ = "practice_submissions"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_id)
    user_id: Mapped[str] = fk("users.id", index=True)
    question_id: Mapped[str] = fk("questions.id")
    language_id: Mapped[int] = fk("languages.id")
    source_code: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(50))
    tests_passed: Mapped[int]
    tests_total: Mapped[int]
    submitted_at: Mapped[datetime] = mapped_column(server_default=func.now())
