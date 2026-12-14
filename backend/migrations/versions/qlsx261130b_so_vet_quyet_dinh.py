"""QLSX đợt đầu (kế hoạch 261128 P1 mục 1.6): sổ vết quyết định `tab_decision_log` — bảng chỉ thêm, dùng chung mọi phân hệ.

Viết tay, không autogenerate (DB local lệch sẵn nhiều chỗ không liên quan).

Revision ID: qlsx261130b
Revises: qlsx261130a
Create Date: 2026-11-30
"""
import sqlalchemy as sa
from alembic import op

revision = "qlsx261130b"
down_revision = "qlsx261130a"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "tab_decision_log",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("entity", sa.String(50), nullable=False),
        sa.Column("entity_id", sa.BigInteger(), nullable=False),
        sa.Column("doc_code", sa.String(50), nullable=False, server_default=""),
        sa.Column("action", sa.SmallInteger(), nullable=False),
        sa.Column("actor_user_id", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("actor_employee_id", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("actor_name", sa.String(150), nullable=False, server_default=""),
        sa.Column("actor_role_label", sa.String(255), nullable=False, server_default=""),
        sa.Column("on_behalf_of", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("audit_log_id", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("evidence", sa.JSON(), nullable=True),
        sa.Column("reason", sa.String(500), nullable=False, server_default=""),
        sa.Column("corrects_id", sa.BigInteger(), nullable=False, server_default="0"),
        mysql_charset="utf8mb4", mysql_collate="utf8mb4_unicode_ci",
    )
    op.create_index("ix_decision_log_entity", "tab_decision_log", ["entity", "entity_id"])


def downgrade() -> None:
    op.drop_index("ix_decision_log_entity", table_name="tab_decision_log")
    op.drop_table("tab_decision_log")
