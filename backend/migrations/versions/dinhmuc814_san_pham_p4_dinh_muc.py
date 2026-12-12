"""duoc-CR-814 — P4 phan San pham: dinh muc (hai bang `tab_bom`, `tab_bom_line`).

Revision ID: dinhmuc814
Revises: phaply812
Create Date: 2026-12-12

Viet tay (da got tu autogenerate), KHONG import `app`. Hai bang: `tab_bom` (co ba cot sinh kieu ao `default_slot`, `processor_key`,
`company_key` va khoa duy nhat `uq_tab_bom_default` tren chung) roi `tab_bom_line` (cha truoc con). KHONG co du lieu ban dau,
KHONG co dau phien ban o `tab_setting`. `code` la VARCHAR(64) (ke hoach quyet 16, thiet ke ghi 50).

CHAY LAI DUOC. MySQL tu commit sau moi cau DDL; `start.prod.sh` co `set -e` nen migration dang do lam API khoi dong lap chet.
  * Moi bang kiem ton tai truoc khi tao (co roi thi chi bu chi muc thieu); `create_table` la MOT cau nen khong de lai bang do dang.
    Bang dung bang `create_all` + `stamp` da co du cot sinh nen khong bu cot.
  * Sau moi buoc log `dinhmuc814 buoc N xong`; bien `DINHMUC814_DUNG_SAU_BUOC=N` (CHI dung khi kiem) co y `raise` sau buoc N.
  * Ngay dau `upgrade` tren MySQL dat `lock_wait_timeout = 60` (mac dinh mot nam: mot giao dich dai giu `tab_product`,
    `tab_supplier`, `tab_unit`, `tab_company` se lam buoc tao bang co khoa ngoai cho vo han, `start.prod.sh` treo chu khong loi).
    Het han thi loi va CHAY LAI DUOC; cach go: `SHOW PROCESSLIST`, tim giao dich giu khoa (celery, Adminer, ban `api` cu),
    dung no roi khoi dong lai `api`.

downgrade: bo `tab_bom_line` roi `tab_bom` (dong truoc bang dau); thu chua co thi bo qua. Khong dung bang cu nao nen lui khong mat
du lieu ngoai hai bang nay.
"""
import logging
import os
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "dinhmuc814"
down_revision: Union[str, None] = "phaply812"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_log = logging.getLogger("alembic.runtime.migration")


def _audit_cols() -> list[sa.Column]:
    return [
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0"),
    ]


# (ten bang, [(ten chi muc, cot, unique)]) — de bu chi muc con thieu o bang da co.
_INDEXES: dict[str, list[tuple[str, list[str], bool]]] = {
    "tab_bom": [
        ("uq_tab_bom_code", ["code"], True),
        ("uq_tab_bom_product_version", ["product_id", "version_no"], True),
        ("uq_tab_bom_replaces", ["replaces_bom_id"], True),
        ("uq_tab_bom_default", ["default_slot", "processor_key", "purpose", "company_key"], True),
        ("ix_tab_bom_processor_status", ["processor_id", "status"], False),
        ("ix_tab_bom_updated_at", ["updated_at"], False),
    ],
    "tab_bom_line": [
        ("ix_tab_bom_line_bom_no", ["bom_id", "line_no"], False),
        ("ix_tab_bom_line_component", ["component_id", "line_role", "bom_id"], False),
        ("ix_tab_bom_line_pinned", ["component_bom_id"], False),
        ("ix_tab_bom_line_same_as", ["same_as_product_id"], False),
    ],
}


def _has_table(insp, t: str) -> bool:
    return t in insp.get_table_names()


def _index_names(insp, t: str) -> set[str]:
    return {i["name"] for i in insp.get_indexes(t)} | {u["name"] for u in insp.get_unique_constraints(t)}


def _done(n: int) -> None:
    _log.info("dinhmuc814 bước %s xong", n)
    stop = os.environ.get("DINHMUC814_DUNG_SAU_BUOC", "").strip()
    if stop.isdigit() and int(stop) == n:
        raise RuntimeError(f"dinhmuc814: cố ý dừng sau bước {n} (DINHMUC814_DUNG_SAU_BUOC, chỉ dùng khi kiểm)")


def _fk(name: str, col: str, ref: str, ondelete: str) -> sa.ForeignKeyConstraint:
    return sa.ForeignKeyConstraint([col], [f"{ref}.id"], name=name, ondelete=ondelete)


def _create_bom() -> None:
    op.create_table(
        "tab_bom",
        sa.Column("code", sa.String(64), nullable=False),
        sa.Column("product_id", sa.BigInteger(), nullable=False),
        sa.Column("product_code", sa.String(50), nullable=False, server_default=""),
        sa.Column("version_no", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("replaces_bom_id", sa.BigInteger(), nullable=True),
        sa.Column("status", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("is_default", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("processor_id", sa.BigInteger(), nullable=True),
        sa.Column("carton_qty", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("box_qty", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("base_qty", sa.Numeric(18, 4), nullable=False, server_default="1"),
        sa.Column("base_unit_id", sa.BigInteger(), nullable=False),
        sa.Column("density", sa.Numeric(10, 4), nullable=True),
        sa.Column("purpose", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("company_id", sa.BigInteger(), nullable=True),
        sa.Column("valid_from", sa.Date(), nullable=True),
        sa.Column("valid_to", sa.Date(), nullable=True),
        sa.Column("note", sa.String(500), nullable=False, server_default=""),
        sa.Column("import_batch_id", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("default_slot", sa.BigInteger(),
                  sa.Computed("CASE WHEN status = 3 AND is_default = 1 THEN product_id END", persisted=False), nullable=True),
        sa.Column("processor_key", sa.BigInteger(), sa.Computed("COALESCE(processor_id, 0)", persisted=False)),
        sa.Column("company_key", sa.BigInteger(), sa.Computed("COALESCE(company_id, 0)", persisted=False)),
        *_audit_cols(),
        sa.UniqueConstraint("code", name="uq_tab_bom_code"),
        sa.UniqueConstraint("product_id", "version_no", name="uq_tab_bom_product_version"),
        sa.UniqueConstraint("replaces_bom_id", name="uq_tab_bom_replaces"),
        sa.UniqueConstraint("default_slot", "processor_key", "purpose", "company_key", name="uq_tab_bom_default"),
        sa.Index("ix_tab_bom_processor_status", "processor_id", "status"),
        sa.Index("ix_tab_bom_updated_at", "updated_at"),
        _fk("fk_tab_bom_product", "product_id", "tab_product", "RESTRICT"),
        _fk("fk_tab_bom_replaces", "replaces_bom_id", "tab_bom", "RESTRICT"),
        _fk("fk_tab_bom_processor", "processor_id", "tab_supplier", "RESTRICT"),
        _fk("fk_tab_bom_base_unit", "base_unit_id", "tab_unit", "RESTRICT"),
        _fk("fk_tab_bom_company", "company_id", "tab_company", "RESTRICT"),
    )


def _create_line() -> None:
    op.create_table(
        "tab_bom_line",
        sa.Column("bom_id", sa.BigInteger(), nullable=False),
        sa.Column("line_no", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("line_role", sa.SmallInteger(), nullable=False, server_default="7"),
        sa.Column("component_id", sa.BigInteger(), nullable=True),
        sa.Column("component_code", sa.String(50), nullable=False, server_default=""),
        sa.Column("component_text", sa.String(255), nullable=False, server_default=""),
        sa.Column("component_bom_id", sa.BigInteger(), nullable=True),
        sa.Column("qty", sa.Numeric(18, 6), nullable=True),
        sa.Column("qty_basis", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("unit_id", sa.BigInteger(), nullable=True),
        sa.Column("density", sa.Numeric(10, 4), nullable=True),
        sa.Column("loss_pct", sa.Numeric(5, 2), nullable=True),
        sa.Column("supplied_by", sa.SmallInteger(), nullable=False, server_default="0"),
        sa.Column("same_as_product_id", sa.BigInteger(), nullable=True),
        sa.Column("note", sa.String(255), nullable=False, server_default=""),
        *_audit_cols(),
        sa.Index("ix_tab_bom_line_bom_no", "bom_id", "line_no"),
        sa.Index("ix_tab_bom_line_component", "component_id", "line_role", "bom_id"),
        sa.Index("ix_tab_bom_line_pinned", "component_bom_id"),
        sa.Index("ix_tab_bom_line_same_as", "same_as_product_id"),
        _fk("fk_tab_bom_line_bom", "bom_id", "tab_bom", "CASCADE"),
        _fk("fk_tab_bom_line_component", "component_id", "tab_product", "RESTRICT"),
        _fk("fk_tab_bom_line_pinned", "component_bom_id", "tab_bom", "RESTRICT"),
        _fk("fk_tab_bom_line_unit", "unit_id", "tab_unit", "RESTRICT"),
        _fk("fk_tab_bom_line_same_as", "same_as_product_id", "tab_product", "RESTRICT"),
    )


_CREATORS = (("tab_bom", _create_bom), ("tab_bom_line", _create_line))


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "mysql":
        # Tao bang co khoa ngoai toi `tab_product`... doi khoa sieu du lieu cua bang cha; mac dinh mot nam. Dat ngay tu dau.
        bind.execute(sa.text("SET SESSION lock_wait_timeout = 60"))
    for step, (table, creator) in enumerate(_CREATORS, start=1):
        insp = sa.inspect(bind)
        if not _has_table(insp, table):
            creator()
        else:
            have = _index_names(insp, table)
            for name, cols, unique in _INDEXES[table]:
                if name not in have:
                    op.create_index(name, table, cols, unique=unique)
                    _log.warning("dinhmuc814: bù chỉ mục %s của bảng %s", name, table)
        _done(step)


def downgrade() -> None:
    bind = op.get_bind()
    for table in ("tab_bom_line", "tab_bom"):
        if _has_table(sa.inspect(bind), table):
            rows = bind.execute(sa.text(f"SELECT COUNT(*) FROM {table}")).scalar() or 0
            if rows:
                _log.warning("dinhmuc814 downgrade: bỏ bảng %s đang có %s dòng", table, rows)
            op.drop_table(table)
