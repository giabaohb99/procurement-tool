"""gop hai dau migration: thoi luong xem cong thuc (gopfv820) va nơi gia công (procgc818)

Hai nhánh cùng rẽ từ `stock820`: feature-product đi `fvsess818 → gopfv820`, erp-v2 đi `procgc818` (bao-CR-818, nơi gia công). Bản gộp rỗng.

Revision ID: gopfv821
Revises: gopfv820, procgc818
Create Date: 2026-12-14
"""
from typing import Sequence, Union

# revision identifiers, used by Alembic.
revision: str = "gopfv821"
down_revision: Union[str, Sequence[str], None] = ("gopfv820", "procgc818")
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
