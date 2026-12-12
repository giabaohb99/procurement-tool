"""gop hai dau migration: Kho (stock815) va San pham P4-P6 (mancc815)

Hai nhánh cùng rẽ từ `sanpham811`: erp-v2 đi `stock812 → stock813 → stock814 → stock815` (phần Kho), feature-product đi
`phaply812 → dinhmuc814 → mancc815` (phần Sản phẩm P3 đến P5). Bản gộp rỗng — không đổi cấu trúc nào.

Revision ID: gopsp817
Revises: stock815, mancc815
Create Date: 2026-12-12
"""
from typing import Sequence, Union

# revision identifiers, used by Alembic.
revision: str = "gopsp817"
down_revision: Union[str, Sequence[str], None] = ("stock815", "mancc815")
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
