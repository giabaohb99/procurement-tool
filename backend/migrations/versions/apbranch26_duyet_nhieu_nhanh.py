"""Luồng phê duyệt chạy nhiều nhánh cùng lúc (gói G1 Yêu cầu và Đơn hàng sản xuất).

Bảy cột, mọi giá trị mặc định là CÁCH CŨ — luồng đang có chạy y như trước:
  · `tab_approval_node.branch_mode`  0 chọn một nhánh theo điều kiện (cũ), 1 chạy mọi nhánh cùng lúc;
  · `tab_approval_node.branch_code`  mã nhánh ổn định (không đổi khi đổi thứ tự), rỗng = không khai;
  · `tab_approval_flow.keep_approved_on_resubmit`  gửi lại sau khi bị trả lại thì giữ kết quả nhánh đã duyệt;
  · `tab_approval_task.node_id`  id bước trong bản chụp, việc cũ để NULL;
  · `tab_approval_task.branch_code`  chép từ bước lúc mở việc;
  · `tab_approval_action.node_id`  bước của dòng dấu vết (dấu *nhánh đã đủ duyệt* để lần gửi sau giữ kết quả);
  · `tab_approval_instance.previous_instance_id`  phiên bị trả lại mà phiên này giữ kết quả (rà Agent 5 L8).
Thiết kế: doc/erp/san-xuat/plans/261225-yeu-cau-va-don-hang-san-xuat/thiet-ke-luong-phe-duyet-nhieu-nhanh.md mục 6.
Chạy lại được: cột đã có thì bỏ qua.

Revision ID: apbranch26
Revises: prdaily916
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "apbranch26"
down_revision: Union[str, None] = "prdaily916"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

COLUMNS = (
    ("tab_approval_node", "branch_mode", lambda: sa.Column(
        "branch_mode", sa.SmallInteger(), nullable=False, server_default="0")),
    ("tab_approval_node", "branch_code", lambda: sa.Column(
        "branch_code", sa.String(50), nullable=False, server_default="")),
    ("tab_approval_flow", "keep_approved_on_resubmit", lambda: sa.Column(
        "keep_approved_on_resubmit", sa.Boolean(), nullable=False, server_default=sa.false())),
    ("tab_approval_task", "node_id", lambda: sa.Column("node_id", sa.BigInteger(), nullable=True)),
    ("tab_approval_task", "branch_code", lambda: sa.Column(
        "branch_code", sa.String(50), nullable=False, server_default="")),
    ("tab_approval_action", "node_id", lambda: sa.Column("node_id", sa.BigInteger(), nullable=True)),
    ("tab_approval_instance", "previous_instance_id", lambda: sa.Column(
        "previous_instance_id", sa.BigInteger(), nullable=True)),
)


def _has(table: str, column: str) -> bool:
    return column in {c["name"] for c in sa.inspect(op.get_bind()).get_columns(table)}


def upgrade() -> None:
    for table, column, make in COLUMNS:
        if not _has(table, column):
            op.add_column(table, make())


def downgrade() -> None:
    for table, column, _make in reversed(COLUMNS):
        if _has(table, column):
            op.drop_column(table, column)
