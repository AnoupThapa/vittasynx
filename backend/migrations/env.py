"""Alembic environment. The database URL comes from VX_DATABASE_URL (or VX_MIGRATION_DATABASE_URL,
which should use a separate migration role in staging/production)."""
import os

from alembic import context
from sqlalchemy import create_engine

from app.config import get_settings
from app.models import Base

target_metadata = Base.metadata


def _url() -> str:
    url = os.environ.get("VX_MIGRATION_DATABASE_URL") or get_settings().database_url
    if get_settings().environment in {"staging", "production"} and ("@localhost" in url or "@127.0.0.1" in url):
        raise RuntimeError("VX_MIGRATION_DATABASE_URL / VX_DATABASE_URL are not set: refusing to migrate a local "
                           "database in staging/production. Set both connection links on the API service.")
    return url


def run_migrations_offline() -> None:
    context.configure(url=_url(), target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    engine = create_engine(_url())
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata, compare_type=True)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
