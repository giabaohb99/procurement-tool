"""bao-CR-810 Kho phan A (D15, plan ban 0.5 muc 4.1): cot `tab_stock_doc.transfer_kind` (kieu phieu chuyen).

0 chuyen thuong, 1 ghi nhan noi bo, 2 chuyen loi / huy. Moi phieu co san la 0. Chay lai duoc (cot da co thi bo qua). Viet tay,
khong import `app`.

Revision ID: stock820
Revises: stock819
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "stock820"
down_revision: Union[str, None] = "stock819"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_TABLE = "tab_stock_doc"
_COLUMN = "transfer_kind"


def _has_column() -> bool:
    return any(c["name"] == _COLUMN for c in sa.inspect(op.get_bind()).get_columns(_TABLE))


def upgrade() -> None:
    if not _has_column():
        op.add_column(_TABLE, sa.Column(_COLUMN, sa.SmallInteger(), nullable=False, server_default="0"))


def downgrade() -> None:
    if _has_column():
        op.drop_column(_TABLE, _COLUMN)
