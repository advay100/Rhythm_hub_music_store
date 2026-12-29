from logging.config import fileConfig

from alembic import context

from app import models  # noqa: F401  (loads our tables into Base)
from app.database import Base, engine

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Alembic compares the database with these models
target_metadata = Base.metadata


def run_migrations():
    # engine already knows the MySQL details from .env
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


run_migrations()