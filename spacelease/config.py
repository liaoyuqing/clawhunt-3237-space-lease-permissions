"""Runtime configuration read only from environment variables.

The platform convention for this module is PostgreSQL 16, so the default URL
points at a local PostgreSQL 16 instance. Tests and CI override it through
SPACELEASE_DATABASE_URL (the test suite never falls back to SQLite unless the
variable explicitly asks for it, e.g. sqlite+pysqlite:// for a quick smoke run).
"""

import os

DEFAULT_DATABASE_URL = "postgresql+psycopg://postgres:postgres@localhost:5432/spacelease"


def database_url() -> str:
    return os.environ.get("SPACELEASE_DATABASE_URL", DEFAULT_DATABASE_URL)
