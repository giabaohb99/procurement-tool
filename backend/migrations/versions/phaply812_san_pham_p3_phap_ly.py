"""duoc-CR-812 — P3 phan San pham: phap ly (nam bang + khoa ngoai `tab_product.legal_name_id`).

Revision ID: phaply812
Revises: sanpham811
Create Date: 2026-12-11

Viet tay (da got tu autogenerate), KHONG import `app`. Nam bang: `tab_legal_name`, `tab_legal_record`, `tab_legal_record_party`,
`tab_legal_document`, `tab_legal_record_scope` (cha truoc con) roi khoa ngoai `tab_product.legal_name_id` -> `tab_legal_name.id`.
KHONG co du lieu ban dau, KHONG co dau phien ban o `tab_setting`.

CHAY LAI DUOC. MySQL tu commit sau moi cau DDL; `start.prod.sh` co `set -e` nen migration dang do lam API khoi dong lap chet.
  * Moi bang kiem ton tai truoc khi tao (co roi thi chi bu chi muc thieu); `create_table` la MOT cau nen khong de lai bang do dang.
  * Sau moi buoc log `phaply812 buoc N xong`; bien `PHAPLY812_DUNG_SAU_BUOC=N` (CHI dung khi kiem) co y `raise` sau buoc N.
  * Buoc 6 don mo coi bang cach DAT NULL (khong `raise`): bang ten vua tao rong nen moi id khac NULL deu vo nghia.
  * Buoc 5 (bang con tro `tab_product`) va buoc 7 (gan khoa ngoai): do theo cap (cot, bang duoc tro), khong do theo ten (DB dung bang `create_all` + `stamp head` co ten
    khoa tu sinh). Ngay dau `upgrade` tren MySQL dat `lock_wait_timeout = 60` (mac dinh mot nam: mot giao dich dai giu `tab_product` se lam
    `start.prod.sh` treo chu khong loi). Het han thi loi va CHAY LAI DUOC; cach go: `SHOW PROCESSLIST`, tim giao dich giu khoa
    (celery, Adminer, ban `api` cu), dung no roi khoi dong lai `api`.

`tab_legal_record_scope`: bon khoa ngoai GIU `RESTRICT` — MySQL cam cot trong `CHECK` mang hanh dong tham chieu (loi 3823).
downgrade: bo khoa ngoai `legal_name_id` (do theo cot; GIU chi muc `ix_tab_product_legal_name` cua P1, bo chi muc do khoa ngoai
truoc la loi 1553), roi bo phamvi, giay to, ben, ho so, ten; thu chua co thi bo qua.
"""
import logging
import os
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "phaply812"
down_revision: Union[str, None] = "sanpham811"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_log = logging.getLogger("alembic.runtime.migration")
_SCOPE_CHECK = ("(brand_id IS NOT NULL) + (company_id IS NOT NULL) + (supplier_id IS NOT NULL) "
                "+ (product_id IS NOT NULL) = 1")
_PRODUCT_FK = (("legal_name_id",), "tab_legal_name")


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
    "tab_legal_name": [
        ("uq_tab_legal_name_code", ["code"], True),
        ("uq_tab_legal_name_name", ["name"], True),
        ("ix_tab_legal_name_category", ["category"], False),
    ],
    "tab_legal_record": [
        ("ix_tab_legal_record_name_no", ["legal_name_id", "record_no"], False),
        ("uq_tab_legal_record_source_ref", ["source_ref"], True),
        ("ix_tab_legal_record_biz", ["biz_status"], False),
        ("ix_tab_legal_record_invoice_company", ["invoice_in_company_id"], False),
    ],
    "tab_legal_record_party": [
        ("ix_tab_legal_record_party_role", ["legal_record_id", "party_role"], False),
        ("ix_tab_legal_record_party_company", ["company_id"], False),
        ("ix_tab_legal_record_party_supplier", ["supplier_id"], False),
    ],
    "tab_legal_document": [
        ("ix_tab_legal_document_type", ["legal_record_id", "doc_type"], False),
        ("ix_tab_legal_document_valid_to", ["valid_to"], False),
        ("ix_tab_legal_document_supplier", ["supplier_id"], False),
    ],
    "tab_legal_record_scope": [
        ("ix_tab_legal_record_scope_record", ["legal_record_id"], False),
        ("ix_tab_legal_record_scope_brand", ["brand_id"], False),
        ("ix_tab_legal_record_scope_company", ["company_id"], False),
        ("ix_tab_legal_record_scope_supplier", ["supplier_id"], False),
        ("ix_tab_legal_record_scope_product", ["product_id"], False),
    ],
}


def _has_table(insp, t: str) -> bool:
    return t in insp.get_table_names()


def _index_names(insp, t: str) -> set[str]:
    return {i["name"] for i in insp.get_indexes(t)} | {u["name"] for u in insp.get_unique_constraints(t)}


def _done(n: int) -> None:
    _log.info("phaply812 bước %s xong", n)
    stop = os.environ.get("PHAPLY812_DUNG_SAU_BUOC", "").strip()
    if stop.isdigit() and int(stop) == n:
        raise RuntimeError(f"phaply812: cố ý dừng sau bước {n} (PHAPLY812_DUNG_SAU_BUOC, chỉ dùng khi kiểm)")


def _fk(name: str, col: str, ref: str, ondelete: str) -> sa.ForeignKeyConstraint:
    return sa.ForeignKeyConstraint([col], [f"{ref}.id"], name=name, ondelete=ondelete)


def _create_name() -> None:
    op.create_table(
        "tab_legal_name",
        sa.Column("code", sa.String(50), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("category", sa.SmallInteger(), nullable=False, server_default="9"),
        sa.Column("active_ingredient", sa.String(500), nullable=False, server_default=""),
        sa.Column("search_text", sa.String(800), nullable=False, server_default=""),
        sa.Column("note", sa.String(500), nullable=False, server_default=""),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("1")),
        *_audit_cols(),
        sa.UniqueConstraint("code", name="uq_tab_legal_name_code"),
        sa.UniqueConstraint("name", name="uq_tab_legal_name_name"),
        sa.Index("ix_tab_legal_name_category", "category"),
    )


def _create_record() -> None:
    op.create_table(
        "tab_legal_record",
        sa.Column("legal_name_id", sa.BigInteger(), nullable=False),
        sa.Column("record_no", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("biz_status", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("ownership_type", sa.SmallInteger(), nullable=False, server_default="0"),
        sa.Column("supply_mode", sa.SmallInteger(), nullable=False, server_default="0"),
        sa.Column("invoice_in_company_id", sa.BigInteger(), nullable=True),
        sa.Column("document_url", sa.String(500), nullable=False, server_default=""),
        sa.Column("source_ref", sa.String(100), nullable=True),
        sa.Column("note", sa.String(500), nullable=False, server_default=""),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("1")),
        *_audit_cols(),
        sa.UniqueConstraint("source_ref", name="uq_tab_legal_record_source_ref"),
        sa.Index("ix_tab_legal_record_name_no", "legal_name_id", "record_no"),
        sa.Index("ix_tab_legal_record_biz", "biz_status"),
        sa.Index("ix_tab_legal_record_invoice_company", "invoice_in_company_id"),
        _fk("fk_tab_legal_record_name", "legal_name_id", "tab_legal_name", "CASCADE"),
        _fk("fk_tab_legal_record_invoice_company", "invoice_in_company_id", "tab_company", "RESTRICT"),
    )


def _create_party() -> None:
    op.create_table(
        "tab_legal_record_party",
        sa.Column("legal_record_id", sa.BigInteger(), nullable=False),
        sa.Column("party_role", sa.SmallInteger(), nullable=False, server_default="9"),
        sa.Column("party_name", sa.String(255), nullable=False, server_default=""),
        sa.Column("company_id", sa.BigInteger(), nullable=True),
        sa.Column("supplier_id", sa.BigInteger(), nullable=True),
        sa.Column("note", sa.String(255), nullable=False, server_default=""),
        *_audit_cols(),
        sa.Index("ix_tab_legal_record_party_role", "legal_record_id", "party_role"),
        sa.Index("ix_tab_legal_record_party_company", "company_id"),
        sa.Index("ix_tab_legal_record_party_supplier", "supplier_id"),
        _fk("fk_tab_legal_record_party_record", "legal_record_id", "tab_legal_record", "CASCADE"),
        _fk("fk_tab_legal_record_party_company", "company_id", "tab_company", "RESTRICT"),
        _fk("fk_tab_legal_record_party_supplier", "supplier_id", "tab_supplier", "RESTRICT"),
    )


def _create_document() -> None:
    op.create_table(
        "tab_legal_document",
        sa.Column("legal_record_id", sa.BigInteger(), nullable=False),
        sa.Column("doc_type", sa.SmallInteger(), nullable=False),
        sa.Column("doc_no", sa.String(100), nullable=False, server_default=""),
        sa.Column("issued_date", sa.Date(), nullable=True),
        sa.Column("valid_from", sa.Date(), nullable=True),
        sa.Column("valid_to", sa.Date(), nullable=True),
        sa.Column("is_perpetual", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("is_renewing", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("renewal_note", sa.String(255), nullable=False, server_default=""),
        sa.Column("supplier_id", sa.BigInteger(), nullable=True),
        sa.Column("note", sa.String(500), nullable=False, server_default=""),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("1")),
        *_audit_cols(),
        sa.Index("ix_tab_legal_document_type", "legal_record_id", "doc_type"),
        sa.Index("ix_tab_legal_document_valid_to", "valid_to"),
        sa.Index("ix_tab_legal_document_supplier", "supplier_id"),
        _fk("fk_tab_legal_document_record", "legal_record_id", "tab_legal_record", "CASCADE"),
        _fk("fk_tab_legal_document_supplier", "supplier_id", "tab_supplier", "RESTRICT"),
    )


def _create_scope() -> None:
    op.create_table(
        "tab_legal_record_scope",
        sa.Column("legal_record_id", sa.BigInteger(), nullable=False),
        sa.Column("brand_id", sa.BigInteger(), nullable=True),
        sa.Column("company_id", sa.BigInteger(), nullable=True),
        sa.Column("supplier_id", sa.BigInteger(), nullable=True),
        sa.Column("product_id", sa.BigInteger(), nullable=True),
        sa.Column("relation_type", sa.SmallInteger(), nullable=False, server_default="0"),
        sa.Column("note", sa.String(255), nullable=False, server_default=""),
        *_audit_cols(),
        sa.Index("ix_tab_legal_record_scope_record", "legal_record_id"),
        sa.Index("ix_tab_legal_record_scope_brand", "brand_id"),
        sa.Index("ix_tab_legal_record_scope_company", "company_id"),
        sa.Index("ix_tab_legal_record_scope_supplier", "supplier_id"),
        sa.Index("ix_tab_legal_record_scope_product", "product_id"),
        sa.CheckConstraint(_SCOPE_CHECK, name="ck_legal_scope_one"),
        _fk("fk_tab_legal_record_scope_record", "legal_record_id", "tab_legal_record", "CASCADE"),
        _fk("fk_tab_legal_record_scope_brand", "brand_id", "tab_product_brand", "RESTRICT"),
        _fk("fk_tab_legal_record_scope_company", "company_id", "tab_company", "RESTRICT"),
        _fk("fk_tab_legal_record_scope_supplier", "supplier_id", "tab_supplier", "RESTRICT"),
        _fk("fk_tab_legal_record_scope_product", "product_id", "tab_product", "RESTRICT"),
    )


_CREATORS = (
    ("tab_legal_name", _create_name),
    ("tab_legal_record", _create_record),
    ("tab_legal_record_party", _create_party),
    ("tab_legal_document", _create_document),
    ("tab_legal_record_scope", _create_scope),
)


def _clear_orphan_legal_name_ids(conn) -> int:
    """Buoc 6 (ham thuan de kiem rieng): dat NULL `tab_product.legal_name_id` tro toi id khong co o `tab_legal_name`.

    Tra so ma da don. Log so dem va toi da 50 id ma. Khong `raise`: bang ten vua tao rong nen moi id khac NULL deu vo nghia
    (do 11/12/2026: `procurement` 0 ma co id, `prod_snap` chua co cot).
    """
    cond = "legal_name_id IS NOT NULL AND legal_name_id NOT IN (SELECT id FROM tab_legal_name)"
    n = conn.execute(sa.text(f"SELECT COUNT(*) FROM tab_product WHERE {cond}")).scalar() or 0
    if not n:
        return 0
    ids = [r[0] for r in conn.execute(sa.text(f"SELECT id FROM tab_product WHERE {cond} ORDER BY id LIMIT 50"))]
    _log.warning("phaply812: dat NULL legal_name_id cua %s ma mo coi (toi da 50 id ma: %s)", n, ids)
    conn.execute(sa.text(f"UPDATE tab_product SET legal_name_id = NULL WHERE {cond}"))
    return int(n)


def _product_fk_names(insp) -> list[str]:
    """Ten khoa ngoai `tab_product.legal_name_id` -> `tab_legal_name` (do theo cot + bang duoc tro, khong theo ten)."""
    cols, ref = _PRODUCT_FK
    return [f["name"] for f in insp.get_foreign_keys("tab_product")
            if tuple(f["constrained_columns"]) == cols and f["referred_table"] == ref]


def upgrade() -> None:
    bind = op.get_bind()
    if bind.dialect.name == "mysql":
        # Bang con co khoa ngoai toi `tab_product` / `tab_company`... (buoc 5) va ALTER ADD FOREIGN KEY (buoc 7) deu doi khoa sieu du
        # lieu cua bang cha; mac dinh mot nam. Dat ngay tu dau de giao dich dai khong lam `start.prod.sh` treo.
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
                    _log.warning("phaply812: bù chỉ mục %s của bảng %s", name, table)
        _done(step)

    cleared = _clear_orphan_legal_name_ids(bind)
    _done(6)

    insp = sa.inspect(bind)
    if not _product_fk_names(insp):
        op.create_foreign_key("fk_tab_product_legal_name", "tab_product", "tab_legal_name",
                              ["legal_name_id"], ["id"], ondelete="RESTRICT")
    _done(7)
    _log.info("phaply812 bước 8 tổng: năm bảng pháp lý sẵn sàng (không dữ liệu), dọn %s mã mồ côi", cleared)
    _done(8)


def downgrade() -> None:
    bind = op.get_bind()
    insp = sa.inspect(bind)
    if _has_table(insp, "tab_product"):
        for fk in _product_fk_names(insp):
            op.drop_constraint(fk, "tab_product", type_="foreignkey")      # giữ chỉ mục ix_tab_product_legal_name của P1
    for table in ("tab_legal_record_scope", "tab_legal_document", "tab_legal_record_party",
                  "tab_legal_record", "tab_legal_name"):
        if _has_table(sa.inspect(bind), table):
            rows = bind.execute(sa.text(f"SELECT COUNT(*) FROM {table}")).scalar() or 0
            if rows:
                _log.warning("phaply812 downgrade: bỏ bảng %s đang có %s dòng", table, rows)
            op.drop_table(table)
