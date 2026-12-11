"""duoc-CR-811 — P2 phan San pham: tinh chat cua ma (bon bang, KHONG co du lieu).

Revision ID: sanpham811
Revises: sanpham809
Create Date: 2026-12-11

Viet tay (da got tu autogenerate), KHONG import `app`. Bon bang moi: `tab_attribute`, `tab_attribute_option`,
`tab_attribute_value`, `tab_item_group_attribute`. Du lieu ban dau (15 tinh chat he thong) KHONG nap o day: ham
`ensure_standard_attributes` o seed lam viec do (plan P2 quyet 3).

CHAY LAI DUOC. MySQL tu commit sau moi cau DDL; `start.prod.sh` co `set -e` nen migration dang do se lam API khoi dong lap chet.
  * Moi bang kiem ton tai truoc khi tao (bang co roi thi chi bu chi muc con thieu); `create_table` la MOT cau nen khong de lai bang
    do dang. Chi muc do khoa ngoai khai ngay trong `create_table` de MySQL khong tu de chi muc an lech voi model.
  * Sau moi buoc log `sanpham811 buoc N xong`. Bien moi truong `SANPHAM811_DUNG_SAU_BUOC=N` (CHI dung khi kiem) co y `raise` sau
    buoc N de thu "dung giua chung roi chay lai".
  * Khong `raise` giua chung sau DDL (khong co buoc kiem trung truoc DDL vi day la bang moi).

Cac buoc: 1 `tab_attribute` · 2 `tab_attribute_option` · 3 `tab_attribute_value` · 4 `tab_item_group_attribute` · 5 log tong.
downgrade: bo bon bang theo thu tu con truoc cha (khong con gi tro vao chung); bang nao chua co thi bo qua.
"""
import logging
import os
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "sanpham811"
down_revision: Union[str, None] = "sanpham809"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_log = logging.getLogger("alembic.runtime.migration")

# Cac cot chuan (AuditMixin) o cuoi moi bang.
def _audit_cols() -> list[sa.Column]:
    return [
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0"),
    ]


# (ten bang, [(ten chi muc, cot, la unique)]) — dung de bu chi muc con thieu o bang da co.
_INDEXES: dict[str, list[tuple[str, list[str], bool]]] = {
    "tab_attribute": [
        ("uq_tab_attribute_code", ["code"], True),
        ("uq_tab_attribute_name_key", ["name_key"], True),
        ("ix_tab_attribute_unit", ["unit_id"], False),
    ],
    "tab_attribute_option": [
        ("uq_tab_attribute_option_code", ["attribute_id", "code"], True),
        ("uq_tab_attribute_option_label", ["attribute_id", "label_key"], True),
    ],
    "tab_attribute_value": [
        ("uq_tab_attribute_value_key", ["source_type", "source_id", "attribute_id", "value_option_id"], True),
        ("ix_tab_attribute_value_opt", ["attribute_id", "value_option_id", "source_type", "source_id"], False),
        ("ix_tab_attribute_value_num", ["attribute_id", "value_num", "source_type", "source_id"], False),
        ("ix_tab_attribute_value_unit", ["value_unit_id"], False),
    ],
    "tab_item_group_attribute": [
        ("uq_tab_item_group_attribute", ["item_group_id", "attribute_id"], True),
        ("ix_tab_item_group_attribute_attr", ["attribute_id"], False),
    ],
}


def _has_table(insp, t: str) -> bool:
    return t in insp.get_table_names()


def _index_names(insp, t: str) -> set[str]:
    return {i["name"] for i in insp.get_indexes(t)} | {u["name"] for u in insp.get_unique_constraints(t)}


def _done(n: int) -> None:
    _log.info("sanpham811 bước %s xong", n)
    stop = os.environ.get("SANPHAM811_DUNG_SAU_BUOC", "").strip()
    if stop.isdigit() and int(stop) == n:
        raise RuntimeError(f"sanpham811: cố ý dừng sau bước {n} (SANPHAM811_DUNG_SAU_BUOC, chỉ dùng khi kiểm)")


def _unique(name: str, *cols: str) -> sa.UniqueConstraint:
    return sa.UniqueConstraint(*cols, name=name)


def _create_attribute() -> None:
    op.create_table(
        "tab_attribute",
        sa.Column("code", sa.String(50), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("name_key", sa.String(100), nullable=False),
        sa.Column("data_type", sa.SmallInteger(), nullable=False),
        sa.Column("unit_id", sa.BigInteger(), nullable=True),
        sa.Column("is_system", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("1")),
        *_audit_cols(),
        _unique("uq_tab_attribute_code", "code"),
        _unique("uq_tab_attribute_name_key", "name_key"),
        sa.Index("ix_tab_attribute_unit", "unit_id"),
        sa.ForeignKeyConstraint(["unit_id"], ["tab_unit.id"], name="fk_tab_attribute_unit", ondelete="RESTRICT"),
    )


def _create_option() -> None:
    op.create_table(
        "tab_attribute_option",
        sa.Column("attribute_id", sa.BigInteger(), nullable=False),
        sa.Column("code", sa.String(50), nullable=False),
        sa.Column("label", sa.String(100), nullable=False),
        sa.Column("label_key", sa.String(100), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("1")),
        *_audit_cols(),
        _unique("uq_tab_attribute_option_code", "attribute_id", "code"),
        _unique("uq_tab_attribute_option_label", "attribute_id", "label_key"),
        sa.ForeignKeyConstraint(["attribute_id"], ["tab_attribute.id"], name="fk_tab_attribute_option_attr", ondelete="CASCADE"),
    )


def _create_value() -> None:
    op.create_table(
        "tab_attribute_value",
        sa.Column("source_type", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("source_id", sa.BigInteger(), nullable=False),
        sa.Column("attribute_id", sa.BigInteger(), nullable=False),
        sa.Column("value_text", sa.String(500), nullable=False, server_default=""),
        sa.Column("value_num", sa.Numeric(18, 4), nullable=True),
        sa.Column("value_unit_id", sa.BigInteger(), nullable=True),
        sa.Column("value_option_id", sa.BigInteger(), nullable=False, server_default="0"),
        *_audit_cols(),
        _unique("uq_tab_attribute_value_key", "source_type", "source_id", "attribute_id", "value_option_id"),
        sa.Index("ix_tab_attribute_value_opt", "attribute_id", "value_option_id", "source_type", "source_id"),
        sa.Index("ix_tab_attribute_value_num", "attribute_id", "value_num", "source_type", "source_id"),
        sa.Index("ix_tab_attribute_value_unit", "value_unit_id"),
        sa.ForeignKeyConstraint(["attribute_id"], ["tab_attribute.id"], name="fk_tab_attribute_value_attr", ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["value_unit_id"], ["tab_unit.id"], name="fk_tab_attribute_value_unit", ondelete="RESTRICT"),
    )


def _create_group_attribute() -> None:
    op.create_table(
        "tab_item_group_attribute",
        sa.Column("item_group_id", sa.BigInteger(), nullable=False),
        sa.Column("attribute_id", sa.BigInteger(), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        *_audit_cols(),
        _unique("uq_tab_item_group_attribute", "item_group_id", "attribute_id"),
        sa.Index("ix_tab_item_group_attribute_attr", "attribute_id"),
        sa.ForeignKeyConstraint(["item_group_id"], ["tab_item_group.id"], name="fk_tab_item_group_attribute_group",
                                ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["attribute_id"], ["tab_attribute.id"], name="fk_tab_item_group_attribute_attr",
                                ondelete="CASCADE"),
    )


_CREATORS = (
    ("tab_attribute", _create_attribute),
    ("tab_attribute_option", _create_option),
    ("tab_attribute_value", _create_value),
    ("tab_item_group_attribute", _create_group_attribute),
)


def upgrade() -> None:
    bind = op.get_bind()
    for step, (table, creator) in enumerate(_CREATORS, start=1):
        insp = sa.inspect(bind)
        if not _has_table(insp, table):
            creator()
        else:
            # Bang da co (chay lai, hay dung bang tay): chi bu chi muc con thieu.
            have = _index_names(insp, table)
            for name, cols, unique in _INDEXES[table]:
                if name not in have:
                    op.create_index(name, table, cols, unique=unique)
                    _log.warning("sanpham811: bu chi muc %s cua bang %s", name, table)
        _done(step)
    _log.info("sanpham811 buoc 5 tong: bon bang tinh chat san sang (khong du lieu)")
    _done(5)


def downgrade() -> None:
    bind = op.get_bind()
    # Con truoc cha: gia tri, bo o cua phan loai, lua chon, roi tinh chat.
    for table in ("tab_item_group_attribute", "tab_attribute_value", "tab_attribute_option", "tab_attribute"):
        if _has_table(sa.inspect(bind), table):
            rows = bind.execute(sa.text(f"SELECT COUNT(*) FROM {table}")).scalar() or 0
            if rows:
                _log.warning("sanpham811 downgrade: bo bang %s dang co %s dong", table, rows)
            op.drop_table(table)
    # Dau phien ban seed: khong xoa thi len lai, seed thay "da nap" va de tu dien rong (ra ma N2).
    if _has_table(sa.inspect(bind), "tab_setting"):
        bind.execute(sa.text("DELETE FROM tab_setting WHERE skey = :k"), {"k": "product_attribute_seed_version"})
