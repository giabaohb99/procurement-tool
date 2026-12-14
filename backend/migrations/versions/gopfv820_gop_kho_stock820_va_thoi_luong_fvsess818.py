"""gop hai dau migration: Kho (stock820) va thoi luong xem cong thuc (fvsess818)

Phần Kho (erp-v2) đi tới `stock820`, phần Sản phẩm (feature-product) đi tới `fvsess818`. Bản gộp rỗng — không đổi cấu trúc nào.

Revision ID: gopfv820
Revises: stock820, fvsess818
Create Date: 2026-12-14
"""
from typing import Sequence, Union

# revision identifiers, used by Alembic.
revision: str = "gopfv820"
down_revision: Union[str, Sequence[str], None] = ("stock820", "fvsess818")
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
