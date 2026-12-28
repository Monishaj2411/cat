from alembic import context

from app import models  # noqa: F401
from app.config import settings
from app.database import Base, engine, make_engine

target = make_engine(settings.direct_database_url) if settings.direct_database_url else engine
with target.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
