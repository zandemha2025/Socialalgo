"""baseline

Empty baseline migration. Real tables (personas, accounts, sessions,
feed_items, etc.) land in later milestones as their owning code lands.
Having a baseline now means Alembic has a head to anchor against.

Revision ID: 0001_baseline
Revises:
Create Date: 2026-05-05
"""
from __future__ import annotations

from collections.abc import Sequence

revision: str = "0001_baseline"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
