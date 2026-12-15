"""gop hai dau migration: search_text san pham (cr823stxt) va tinh trang nhan phieu gui (stock823)

Hai nhánh cùng rẽ từ `stock822`: feature-product đi `cr823stxt` (duoc-CR-823, dựng bù search_text sản phẩm), erp-v2 đi `stock823` (bao-CR-810, Kho). Bản gộp rỗng.

Revision ID: gopsp823
Revises: cr823stxt, stock823
Create Date: 2026-12-15
"""
from typing import Sequence, Union

# revision identifiers, used by Alembic.
revision: str = "gopsp823"
down_revision: Union[str, Sequence[str], None] = ("cr823stxt", "stock823")
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
