"""bao-CR-810 Trợ lý: cột `offers` ở `tab_assistant_message`, giữ thẻ đề xuất / nút tải của câu trả lời cuối để tải lại trang còn thẻ.

Chạy lại được: đã có cột thì bỏ qua. Cho phép null cố ý: bản mã cũ (không biết cột) vẫn thêm tin được khi dựng hoặc quay lui.
Cặp với `migrations_agent/versions/agent0018_the_de_xuat_luu_cung_tin.py`.

Revision ID: asoffer810
Revises: asonce810
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import mysql

revision: str = "asoffer810"
down_revision: Union[str, None] = "asonce810"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE = "tab_assistant_message"


def upgrade() -> None:
    if "offers" not in {c["name"] for c in sa.inspect(op.get_bind()).get_columns(TABLE)}:
        op.add_column(TABLE, sa.Column("offers", sa.Text().with_variant(mysql.MEDIUMTEXT(), "mysql"), nullable=True))


def downgrade() -> None:
    if "offers" in {c["name"] for c in sa.inspect(op.get_bind()).get_columns(TABLE)}:
        op.drop_column(TABLE, "offers")
