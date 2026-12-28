from datetime import datetime

from sqlalchemy import DateTime, create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import settings


def make_engine(url: str):
    url = url.replace("postgresql://", "postgresql+psycopg://", 1)
    # prepare_threshold=None keeps psycopg compatible with Neon's pooler.
    return create_engine(url, pool_pre_ping=True, pool_recycle=300, pool_size=5,
                         connect_args={"prepare_threshold": None})


engine = make_engine(settings.database_url)
SessionLocal = sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    type_annotation_map = {datetime: DateTime(timezone=True)}
