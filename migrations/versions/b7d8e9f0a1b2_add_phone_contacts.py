"""add internal phone directory contacts

Revision ID: b7d8e9f0a1b2
Revises: a1b2c3d4e5f6
Create Date: 2026-12-12
"""
from alembic import op
import sqlalchemy as sa

revision = "b7d8e9f0a1b2"
down_revision = "a1b2c3d4e5f6"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "phone_contacts",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(length=150), nullable=False),
        sa.Column("designation", sa.String(length=120), nullable=False),
        sa.Column("department_id", sa.Integer(), nullable=False),
        sa.Column("extension", sa.String(length=20), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.Column("created_by_user_id", sa.Integer(), nullable=True),
        sa.Column("updated_by_user_id", sa.Integer(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("deleted_at", sa.DateTime(), nullable=True),
        sa.Column("deleted_by_user_id", sa.Integer(), nullable=True),
        sa.Column("version", sa.Integer(), nullable=False, server_default="1"),
        sa.ForeignKeyConstraint(["department_id"], ["departments.id"], name="fk_phone_contacts_department"),
    )
    op.create_index("ix_phone_contacts_name", "phone_contacts", ["name"])
    op.create_index("ix_phone_contacts_department_id", "phone_contacts", ["department_id"])
    op.create_index("ix_phone_contacts_extension", "phone_contacts", ["extension"])


def downgrade():
    op.drop_index("ix_phone_contacts_extension", table_name="phone_contacts")
    op.drop_index("ix_phone_contacts_department_id", table_name="phone_contacts")
    op.drop_index("ix_phone_contacts_name", table_name="phone_contacts")
    op.drop_table("phone_contacts")
