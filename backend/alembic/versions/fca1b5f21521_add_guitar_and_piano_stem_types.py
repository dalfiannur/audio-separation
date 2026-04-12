"""add guitar and piano stem types

Revision ID: fca1b5f21521
Revises: 91810aae13e6
Create Date: 2026-04-13 04:09:41.456562

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'fca1b5f21521'
down_revision: Union[str, Sequence[str], None] = '91810aae13e6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TYPE stemtype ADD VALUE IF NOT EXISTS 'guitar'")
    op.execute("ALTER TYPE stemtype ADD VALUE IF NOT EXISTS 'piano'")


def downgrade() -> None:
    # PostgreSQL does not support removing enum values
    pass
