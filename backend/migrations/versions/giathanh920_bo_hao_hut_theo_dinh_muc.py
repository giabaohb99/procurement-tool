"""duoc-CR-920, 924: khoản hao hụt của từng định mức và bộ hao hụt đặt sẵn.

Revision ID: giathanh920
Revises: phaply919
Create Date: 2026-12-28

Ba bảng mới, không đụng dữ liệu cũ, kèm một bộ trống để người dùng điền tiếp. Bộ chỉ tạo ở đây một lần: xóa hay đổi tên rồi thì lần
dựng sau không tạo lại. Chạy lại được sau khi đứt giữa chừng (MySQL không cuộn lại DDL).
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "giathanh920"
down_revision: Union[str, None] = "phaply919"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

DEFAULT_SET = "Hao hụt thành phẩm"
WASTE_SET, SET_ITEM, BOM_ITEM = "tab_waste_set", "tab_waste_set_item", "tab_bom_waste_item"


def _audit_columns() -> list[sa.Column]:
    return [
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("created_by", sa.BigInteger(), server_default="0", nullable=False),
        sa.Column("updated_by", sa.BigInteger(), server_default="0", nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
    ]


def _line_columns() -> list[sa.Column]:
    """Một khoản hao hụt: giống nhau ở định mức và ở bộ."""
    return [
        sa.Column("name", sa.String(60), nullable=False),
        sa.Column("qty", sa.Numeric(18, 3), server_default="0", nullable=False),
        sa.Column("basis", sa.SmallInteger(), server_default="1", nullable=False),
    ]


def _add_default_set() -> None:
    """Bộ trống để người dùng điền tiếp; tên đã có thì giữ bộ đang có."""
    bind = op.get_bind()
    table = sa.table(WASTE_SET, sa.column("name", sa.String))
    if bind.scalar(sa.select(table.c.name).where(table.c.name == DEFAULT_SET)) is None:
        bind.execute(table.insert().values(name=DEFAULT_SET))


def upgrade() -> None:
    inspector = sa.inspect(op.get_bind())
    if not inspector.has_table(WASTE_SET):
        op.create_table(
            WASTE_SET,
            sa.Column("name", sa.String(100), nullable=False),
            sa.Column("is_favorite", sa.Boolean(), server_default=sa.false(), nullable=False),
            sa.Column("note", sa.String(255), server_default="", nullable=False),
            *_audit_columns(),
            sa.UniqueConstraint("name", name="uq_tab_waste_set_name"),
        )
    if not inspector.has_table(SET_ITEM):
        op.create_table(
            SET_ITEM,
            sa.Column("set_id", sa.BigInteger(), sa.ForeignKey("tab_waste_set.id", ondelete="CASCADE"), nullable=False),
            sa.Column("line_no", sa.Integer(), server_default="0", nullable=False),
            *_line_columns(),
            *_audit_columns(),
            sa.Index("ix_tab_waste_set_item_set_id", "set_id"),
        )
    if not inspector.has_table(BOM_ITEM):
        op.create_table(
            BOM_ITEM,
            sa.Column("bom_id", sa.BigInteger(), sa.ForeignKey("tab_bom.id", ondelete="CASCADE"), nullable=False),
            sa.Column("waste_set_id", sa.BigInteger(), sa.ForeignKey("tab_waste_set.id", ondelete="SET NULL"), nullable=True),
            *_line_columns(),
            *_audit_columns(),
            sa.Index("ix_tab_bom_waste_item_bom_id", "bom_id"),
            sa.Index("ix_tab_bom_waste_item_waste_set_id", "waste_set_id"),
        )
    _add_default_set()


def downgrade() -> None:
    op.drop_table(BOM_ITEM)
    op.drop_table(SET_ITEM)
    op.drop_table(WASTE_SET)
