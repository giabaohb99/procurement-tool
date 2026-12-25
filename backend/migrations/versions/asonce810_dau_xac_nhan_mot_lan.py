"""bao-CR-810 Trợ lý: bảng `tab_assistant_once`, dấu *bản nháp đã xác nhận* của `confirm_draft` qua cổng MCP (mỗi bản nháp một phiếu).

Chạy lại được: đã có bảng thì bỏ qua. Bảng ở DB ERP, không thuộc chuỗi `migrations_agent`.

Revision ID: asonce810
Revises: attrsec895
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "asonce810"
down_revision: Union[str, None] = "attrsec895"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE = "tab_assistant_once"


def upgrade() -> None:
    if sa.inspect(op.get_bind()).has_table(TABLE):
        return
    op.create_table(
        TABLE,
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("user_id", sa.BigInteger(), nullable=False),
        sa.Column("once_key", sa.String(64), nullable=False),
        sa.Column("content_hash", sa.String(64), nullable=False, server_default=""),
        sa.Column("kind", sa.String(20), nullable=False, server_default=""),
        sa.Column("state", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("entity_id", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("doc_code", sa.Text(), nullable=True),
        sa.Column("message", sa.Text(), nullable=True),
        sa.Column("submitted", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "once_key", name="uq_tab_assistant_once_user_key"),
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_unicode_ci",
    )
    op.create_index("ix_tab_assistant_once_created_at", TABLE, ["created_at"])


def downgrade() -> None:
    if sa.inspect(op.get_bind()).has_table(TABLE):
        op.drop_table(TABLE)
