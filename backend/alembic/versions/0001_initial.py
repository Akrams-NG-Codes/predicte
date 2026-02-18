"""initial schema

Revision ID: 0001_initial
Revises: 
Create Date: 2026-02-05 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Basic tables; full schema created by SQLAlchemy models
    op.create_table('leagues',
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('country', sa.String(), nullable=True),
        sa.Column('tier', sa.Integer(), nullable=True),
        sa.Column('active', sa.Boolean(), nullable=True)
    )


def downgrade():
    op.drop_table('leagues')
