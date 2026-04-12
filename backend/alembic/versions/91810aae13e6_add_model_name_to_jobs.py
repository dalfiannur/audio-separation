"""add model_name to jobs

Revision ID: 91810aae13e6
Revises: ce4653c67763
Create Date: 2026-04-13 04:04:38.044795

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '91810aae13e6'
down_revision: Union[str, Sequence[str], None] = 'ce4653c67763'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("jobs", sa.Column("model_name", sa.String(50), nullable=False, server_default="htdemucs"))


def downgrade() -> None:
    op.drop_column("jobs", "model_name")
