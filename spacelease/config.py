"""Runtime configuration read only from environment variables."""

import os

DEFAULT_DATABASE_URL = "sqlite+pysqlite://"


def database_url() -> str:
    return os.environ.get("SPACELEASE_DATABASE_URL", DEFAULT_DATABASE_URL)
