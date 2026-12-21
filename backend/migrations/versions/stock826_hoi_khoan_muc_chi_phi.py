"""bao-CR-810 Kho: cờ *Hỏi khoản mục chi phí* của loại nhập xuất (cột needs_cost_note của tab_stock_reason).

Ô **Khoản mục chi phí** ở phiếu kho chỉ hiện khi loại nhập xuất có cờ này (demo dev 21/12: ô hiện cả ở *Xuất sản xuất theo đơn*).
Mặc định false. Bật sẵn cho bốn loại hao hụt / đưa vào chi phí: XUAT_CP, XUAT_HAO, XUAT_HUY, DC_THIEU (chép tay từ
`reason_seed.COST_NOTE_REASONS`, migration không import `app`).

Chỉ bật bốn mã đó ở LẦN THÊM CỘT: chạy lại khi cột đã có thì không đụng dữ liệu, quản trị đã tắt / bật ở màn Loại nhập xuất thì
giữ nguyên. Viết tay, chạy lại được.

Revision ID: stock826
Revises: stock825
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "stock826"
down_revision: Union[str, None] = "stock825"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_TABLE = "tab_stock_reason"
_COLUMN = "needs_cost_note"
_COST_NOTE_CODES = ("XUAT_CP", "XUAT_HAO", "XUAT_HUY", "DC_THIEU")


def _columns() -> set[str]:
    return {c["name"] for c in sa.inspect(op.get_bind()).get_columns(_TABLE)}


def upgrade() -> None:
    if _COLUMN in _columns():
        return
    op.add_column(_TABLE, sa.Column(_COLUMN, sa.Boolean(), nullable=False, server_default=sa.false()))
    op.execute(sa.text(f"UPDATE {_TABLE} SET {_COLUMN} = :on WHERE code IN :codes")
               .bindparams(sa.bindparam("codes", expanding=True), on=True, codes=list(_COST_NOTE_CODES)))


def downgrade() -> None:
    if _COLUMN in _columns():
        op.drop_column(_TABLE, _COLUMN)
