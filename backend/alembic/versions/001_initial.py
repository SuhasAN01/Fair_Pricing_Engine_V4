"""initial schema - create all tables

Revision ID: 001
Revises:
Create Date: 2026-05-26
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Tables are created via Base.metadata.create_all in lifespan;
    # This migration is a marker for Alembic tracking.
    # For production use, enable autogenerate:
    #   alembic revision --autogenerate -m "initial"
    pass


def downgrade() -> None:
    pass
