"""Nhóm hiển thị của thuộc tính trong loại mã: trang sản phẩm chia khối Thuộc tính theo nhóm (Định danh, Thương hiệu và pháp lý...).

Kế hoạch 261207, đợt 08/12/2026: đối chiếu bảng *Thông tin có trên trang Sản phẩm (hàng hóa)* của bộ câu hỏi vòng 2. Cột nằm ở
liên kết loại mã - thuộc tính vì cùng một thuộc tính có thể thuộc nhóm khác nhau tùy loại mã. Dữ liệu bộ thuộc tính của loại HH
nạp bằng `scripts/nap_loai_ma_san_xuat.py --apply` như các loại khác, không nạp trong migration.

Revision ID: qlsx261208a
Revises: qlsx261207b
Create Date: 2026-12-08
"""
from alembic import op
import sqlalchemy as sa

revision = "qlsx261208a"
down_revision = "qlsx261207b"
branch_labels = None
depends_on = None


def upgrade() -> None:
    with op.batch_alter_table("tab_code_type_attribute") as t:
        t.add_column(sa.Column("section", sa.String(50), nullable=False, server_default=""))


def downgrade() -> None:
    with op.batch_alter_table("tab_code_type_attribute") as t:
        t.drop_column("section")
