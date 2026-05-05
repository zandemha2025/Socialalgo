"""Database configuration sourced from environment variables.

Single source of truth for DB URL — used by SQLAlchemy at runtime *and* by
Alembic during migrations.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from urllib.parse import quote_plus


@dataclass(frozen=True)
class DatabaseConfig:
    host: str
    port: int
    user: str
    password: str
    database: str

    @classmethod
    def from_env(cls) -> DatabaseConfig:
        return cls(
            host=os.environ.get("POSTGRES_HOST", "localhost"),
            port=int(os.environ.get("POSTGRES_PORT", "5432")),
            user=os.environ.get("POSTGRES_USER", "socialalgo"),
            password=os.environ.get("POSTGRES_PASSWORD", "socialalgo"),
            database=os.environ.get("POSTGRES_DB", "socialalgo"),
        )

    def url(self, driver: str = "psycopg") -> str:
        return (
            f"postgresql+{driver}://{quote_plus(self.user)}:{quote_plus(self.password)}"
            f"@{self.host}:{self.port}/{self.database}"
        )


def get_database_url(driver: str = "psycopg") -> str:
    explicit = os.environ.get("DATABASE_URL")
    if explicit:
        return explicit
    return DatabaseConfig.from_env().url(driver=driver)
