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
    connection = op.get_bind()
    for column in ("name", "designation", "department_id"):
        has_nulls = connection.execute(
            sa.text(f"SELECT 1 FROM phone_contacts WHERE {column} IS NULL LIMIT 1")
        ).first()
        if has_nulls:
            raise RuntimeError(
                f"Cannot make phone_contacts.{column} NOT NULL while NULL values exist."
            )
    op.alter_column("phone_contacts", "name", existing_type=sa.String(length=150), nullable=False)
    op.alter_column("phone_contacts", "designation", existing_type=sa.String(length=120), nullable=False)
    op.alter_column("phone_contacts", "department_id", existing_type=sa.Integer(), nullable=False)
