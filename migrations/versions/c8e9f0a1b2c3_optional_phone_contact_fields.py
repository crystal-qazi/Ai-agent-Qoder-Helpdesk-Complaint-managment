"""allow optional phone directory name, designation and department

Revision ID: c8e9f0a1b2c3
Revises: b7d8e9f0a1b2
Create Date: 2026-12-12
"""
from alembic import op
import sqlalchemy as sa

revision = "c8e9f0a1b2c3"
down_revision = "b7d8e9f0a1b2"
branch_labels = None
depends_on = None


def upgrade():
    op.alter_column("phone_contacts", "name", existing_type=sa.String(length=150), nullable=True)
    op.alter_column("phone_contacts", "designation", existing_type=sa.String(length=120), nullable=True)
    op.alter_column("phone_contacts", "department_id", existing_type=sa.Integer(), nullable=True)


def downgrade():
    # Existing records may contain NULL values; fill them before restoring NOT NULL.
    op.execute("UPDATE phone_contacts SET name = '' WHERE name IS NULL")
    op.execute("UPDATE phone_contacts SET designation = '' WHERE designation IS NULL")
    # A department cannot be safely inferred for NULL rows; keep this column nullable
    # on downgrade rather than risking data loss or inventing a department.
    op.alter_column("phone_contacts", "name", existing_type=sa.String(length=150), nullable=False)
    op.alter_column("phone_contacts", "designation", existing_type=sa.String(length=120), nullable=False)
