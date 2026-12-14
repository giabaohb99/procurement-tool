"""bao-CR-818 — hop dong va giay phep noi gia cong: ba cot them o `tab_contract` + bang moi `tab_supplier_license`.

Revision ID: procgc818
Revises: stock820
Create Date: 2026-12-14

Viet tay, KHONG import `app`.
  * `tab_contract`: `is_processing`, `is_renewing` (BOOL NOT NULL 0), `renewal_note` (VARCHAR 255 NOT NULL '') va chi muc
    `ix_tab_contract_processing (is_processing, end_date)`. KHONG tich san cot `is_processing` (C1: co noi gia cong tren prod chua ai
    bat, cau tich san se tich 0 dong); phong San xuat danh dau tren man.
  * `tab_supplier_license`: giay phep cua nha cung cap; khoa ngoai sang `tab_supplier` RESTRICT, `replaces_id` tu tro SET NULL,
    `ux_supplier_license_replaces` duy nhat (mot giay chi bi thay mot lan; MySQL cho nhieu NULL).

CHAY LAI DUOC (MySQL tu commit sau moi cau DDL): cot, chi muc, bang da co thi bo qua. Ngay dau `upgrade` tren MySQL dat
`lock_wait_timeout = 60` (them cot `tab_contract` va tao khoa ngoai toi `tab_supplier` doi khoa sieu du lieu; het han thi loi va chay
lai duoc). Log `procgc818 buoc N xong` sau moi buoc.

downgrade: bo bang `tab_supplier_license`, bo chi muc roi ba cot cua `tab_contract`. Mat du lieu ba cot va giay phep (bang moi).
"""
import logging
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "procgc818"
down_revision: Union[str, None] = "stock820"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_log = logging.getLogger("alembic.runtime.migration")
_CONTRACT = "tab_contract"
_LICENSE = "tab_supplier_license"
_CONTRACT_INDEX = "ix_tab_contract_processing"
_COLLATION = "utf8mb4_unicode_ci"

_CONTRACT_COLUMN_NAMES = ("is_processing", "is_renewing", "renewal_note")


def _contract_column(name: str) -> sa.Column:
    if name == "renewal_note":
        return sa.Column(name, sa.String(255), nullable=False, server_default="")
    return sa.Column(name, sa.Boolean(), nullable=False, server_default=sa.text("0"))

_LICENSE_INDEXES: list[tuple[str, list[str], bool]] = [
    ("ix_supplier_license_supplier", ["supplier_id", "is_active"], False),
    ("ix_supplier_license_valid_to", ["valid_to"], False),
    ("ux_supplier_license_replaces", ["replaces_id"], True),
]


def _done(n: int) -> None:
    _log.info("procgc818 bước %s xong", n)


def _columns(insp, table: str) -> set[str]:
    return {c["name"] for c in insp.get_columns(table)}


def _index_names(insp, table: str) -> set[str]:
    return {i["name"] for i in insp.get_indexes(table)} | {u["name"] for u in insp.get_unique_constraints(table)}


def _create_license_table() -> None:
    op.create_table(
        _LICENSE,
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("supplier_id", sa.BigInteger(), nullable=False),
        sa.Column("license_type", sa.SmallInteger(), nullable=False),
        sa.Column("license_name", sa.String(255), nullable=False, server_default=""),
        sa.Column("license_no", sa.String(100), nullable=False, server_default=""),
        sa.Column("issuer", sa.String(255), nullable=False, server_default=""),
        sa.Column("issued_date", sa.Date(), nullable=True),
        sa.Column("valid_to", sa.Date(), nullable=True),
        sa.Column("is_perpetual", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("is_renewing", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("renewal_note", sa.String(255), nullable=False, server_default=""),
        sa.Column("replaces_id", sa.BigInteger(), nullable=True),
        sa.Column("note", sa.String(500), nullable=False, server_default=""),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("1")),
        sa.Index("ix_supplier_license_supplier", "supplier_id", "is_active"),
        sa.Index("ix_supplier_license_valid_to", "valid_to"),
        sa.UniqueConstraint("replaces_id", name="ux_supplier_license_replaces"),
        sa.ForeignKeyConstraint(["supplier_id"], ["tab_supplier.id"], name="fk_supplier_license_supplier", ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["replaces_id"], [f"{_LICENSE}.id"], name="fk_supplier_license_replaces", ondelete="SET NULL"),
        mysql_charset="utf8mb4",
        mysql_collate=_COLLATION,
    )


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "mysql":
        bind.execute(sa.text("SET SESSION lock_wait_timeout = 60"))
    insp = sa.inspect(bind)
    have = _columns(insp, _CONTRACT)
    for name in _CONTRACT_COLUMN_NAMES:
        if name not in have:
            op.add_column(_CONTRACT, _contract_column(name))
    _done(1)
    insp = sa.inspect(bind)
    if _CONTRACT_INDEX not in _index_names(insp, _CONTRACT):
        op.create_index(_CONTRACT_INDEX, _CONTRACT, ["is_processing", "end_date"])
    _done(2)
    insp = sa.inspect(bind)
    if _LICENSE not in insp.get_table_names():
        _create_license_table()
    else:
        have = _index_names(insp, _LICENSE)
        for name, cols, unique in _LICENSE_INDEXES:
            if name not in have:
                op.create_index(name, _LICENSE, cols, unique=unique)
                _log.warning("procgc818: bù chỉ mục %s", name)
    _done(3)


def downgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)
    if _LICENSE in insp.get_table_names():
        rows = bind.execute(sa.text(f"SELECT COUNT(*) FROM {_LICENSE}")).scalar() or 0
        if rows:
            _log.warning("procgc818 downgrade: bỏ bảng %s đang có %s dòng", _LICENSE, rows)
        op.drop_table(_LICENSE)
    insp = sa.inspect(bind)
    if _CONTRACT_INDEX in _index_names(insp, _CONTRACT):
        op.drop_index(_CONTRACT_INDEX, table_name=_CONTRACT)
    have = _columns(insp, _CONTRACT)
    for name in reversed(_CONTRACT_COLUMN_NAMES):
        if name in have:
            op.drop_column(_CONTRACT, name)
