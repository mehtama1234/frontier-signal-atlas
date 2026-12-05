from logging.config import fileConfig
from alembic import context
from sqlalchemy import engine_from_config, pool

from app.db.models import Base
from app.db.session import settings
# Register ORM models that are colocated with router modules.
from app.routers import blind_review as _blind_review
from app.routers import decisions as _decisions
from app.routers import outcomes as _outcomes

config = context.config
if not config.attributes.get("signal_desk_override_url"):
    config.set_main_option("sqlalchemy.url", settings.database_url.replace("%", "%%").replace("postgresql://", "postgresql+psycopg://", 1))
if config.config_file_name is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    supplied_connection = config.attributes.get("connection")
    if supplied_connection is not None:
        context.configure(connection=supplied_connection, target_metadata=target_metadata, compare_type=True)
        with context.begin_transaction():
            context.run_migrations()
        return
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata, compare_type=True)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
