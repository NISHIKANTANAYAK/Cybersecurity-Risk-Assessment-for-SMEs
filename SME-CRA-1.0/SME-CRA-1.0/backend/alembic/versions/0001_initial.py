"""Initial relational schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-11-16
"""
from alembic import op
from app.db import Base
from app import models  # noqa: F401
revision='0001_initial'
down_revision=None
branch_labels=None
depends_on=None

def upgrade():
    # Explicit immutable baseline: metadata shared with ORM, schema evolution uses future migrations.
    Base.metadata.create_all(bind=op.get_bind())

def downgrade():
    # DESTRUCTIVE: for disposable DEV only; back up data before any downgrade.
    Base.metadata.drop_all(bind=op.get_bind())
