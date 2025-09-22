from logging.config import fileConfig
import os
import sys
from pathlib import Path
from alembic import context
from sqlalchemy import engine_from_config, pool
from app.database.core import Base 
from app.entitis import users
from app.entitis import refresh_tokens,user_relationships,wish_me_enums,contact,invitation,call_session,event


target_metadata = Base.metadata
# --- Alembic Config ---
config = context.config

# --- Logging ---
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# -------- load .env & set sqlalchemy.url (same behavior as your app) --------
# project root = <repo> (since this file is <repo>/alembic/env.py)
ROOT_DIR = Path(__file__).resolve().parents[1].parent  # parents[1] = alembic/, parents[2] = repo
ENV_FILE = ROOT_DIR / ".env"
if ENV_FILE.exists():
    try:
        from dotenv import load_dotenv
        load_dotenv(dotenv_path=ENV_FILE)
    except Exception:
        # python-dotenv not installed? it's okay if DATABASE_URL is already in the env.
        pass

db_url = os.getenv("DATABASE_URL", "").strip()
if not db_url:
    # fall back to alembic.ini if present
    db_url = config.get_main_option("sqlalchemy.url", "").strip()

if not db_url:
    raise RuntimeError("No database URL found. Set DATABASE_URL or sqlalchemy.url in alembic.ini")

if db_url.startswith("host="):
    raise RuntimeError(
        "DATABASE_URL looks like a libpq DSN. Use a SQLAlchemy URL like "
        "'postgresql+psycopg://user:pass@host:5432/dbname?connect_timeout=10&sslmode=prefer'."
    )

config.set_main_option("sqlalchemy.url", db_url)

# -------- import your Base and expose its metadata --------
# Add repo root to sys.path so the import below works no matter where Alembic runs from.
sys.path.append(str(ROOT_DIR))



# -------- migration runners --------
def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        compare_server_default=True,
    )
    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            compare_server_default=True,
        )
        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
