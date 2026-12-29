"""duoc-CR-919: mỗi pháp lý một hồ sơ, một mã gắn nhiều pháp lý.

Revision ID: phaply919
Revises: sxdh838
Create Date: 2026-12-28

1. Bảng nối `tab_legal_name_product`, đổ từ `tab_product.legal_name_id` (cột này giữ lại làm pháp lý chính của mã).
2. Tên pháp lý thôi duy nhất. Tên đang có nhiều hồ sơ thì tách: hồ sơ số nhỏ nhất ở lại, mỗi hồ sơ còn lại sang một pháp lý mới
   cùng tên (mã thêm đuôi `-2`, `-3`...); mã hàng đang gắn tên cũ gắn đủ các pháp lý mới. Không xóa hồ sơ, giấy tờ hay tệp nào.
3. `tab_legal_record.legal_name_id` thành duy nhất.

Chạy lại được sau khi đứt giữa chừng (MySQL không cuộn lại DDL). downgrade gộp các pháp lý trùng tên về một, hồ sơ đánh lại số.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "phaply919"
down_revision: Union[str, None] = "sxdh838"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

LINK, NAME, RECORD = "tab_legal_name_product", "tab_legal_name", "tab_legal_record"
COPIED = "name, category, active_ingredient, search_text, note, is_active, created_by, updated_by"


def _indexes(table: str) -> set[str]:
    return {i["name"] for i in sa.inspect(op.get_bind()).get_indexes(table)}


def _run(sql: str, **params):
    return op.get_bind().execute(sa.text(sql), params)


def _create_link_table() -> None:
    if sa.inspect(op.get_bind()).has_table(LINK):
        return
    op.create_table(
        LINK,
        sa.Column("id", sa.BigInteger(), autoincrement=True, primary_key=True),
        sa.Column("product_id", sa.BigInteger(), sa.ForeignKey("tab_product.id", ondelete="CASCADE"), nullable=False),
        sa.Column("legal_name_id", sa.BigInteger(), sa.ForeignKey("tab_legal_name.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.UniqueConstraint("product_id", "legal_name_id", name="uq_tab_legal_name_product"),
        sa.Index("ix_tab_legal_name_product_name", "legal_name_id"),
    )


def _new_code(base: str, taken: set[str]) -> str:
    n = 2
    while True:
        suffix = f"-{n}"
        code = base[:50 - len(suffix)] + suffix
        if code.lower() not in taken:
            taken.add(code.lower())
            return code
        n += 1


def _split_names() -> None:
    taken = {r[0].lower() for r in _run(f"SELECT code FROM {NAME}")}
    rows = _run(f"SELECT r.id, r.legal_name_id, n.code FROM {RECORD} r JOIN {NAME} n ON n.id = r.legal_name_id "
                f"WHERE r.legal_name_id IN (SELECT x.legal_name_id FROM (SELECT legal_name_id FROM {RECORD} "
                "GROUP BY legal_name_id HAVING COUNT(*) > 1) x) ORDER BY r.legal_name_id, r.record_no, r.id").all()
    seen: set[int] = set()
    for record_id, name_id, code in rows:
        if name_id not in seen:                       # hồ sơ đầu ở lại
            seen.add(name_id)
            continue
        new_code = _new_code(code, taken)
        _run(f"INSERT INTO {NAME} (code, {COPIED}) SELECT :code, {COPIED} FROM {NAME} WHERE id = :id", code=new_code, id=name_id)
        new_id = _run(f"SELECT id FROM {NAME} WHERE code = :code", code=new_code).scalar()
        _run(f"INSERT INTO {LINK} (product_id, legal_name_id, created_by, updated_by) "
             f"SELECT product_id, :new_id, created_by, updated_by FROM {LINK} WHERE legal_name_id = :id ORDER BY id", new_id=new_id, id=name_id)
        _run(f"UPDATE {RECORD} SET legal_name_id = :new_id WHERE id = :id", new_id=new_id, id=record_id)


def upgrade() -> None:
    _create_link_table()
    _run(f"INSERT INTO {LINK} (product_id, legal_name_id, created_by, updated_by) SELECT p.id, p.legal_name_id, p.updated_by, p.updated_by "
         f"FROM tab_product p LEFT JOIN {LINK} l ON l.product_id = p.id AND l.legal_name_id = p.legal_name_id "
         "WHERE p.legal_name_id IS NOT NULL AND l.id IS NULL ORDER BY p.id")
    have = _indexes(NAME)
    if "ix_tab_legal_name_name" not in have:
        op.create_index("ix_tab_legal_name_name", NAME, ["name"])
    if "uq_tab_legal_name_name" in have:
        op.drop_index("uq_tab_legal_name_name", table_name=NAME)
    _split_names()
    _run(f"UPDATE {RECORD} SET record_no = 1 WHERE record_no <> 1")
    have = _indexes(RECORD)
    if "uq_tab_legal_record_name" not in have:
        op.create_unique_constraint("uq_tab_legal_record_name", RECORD, ["legal_name_id"])
    if "ix_tab_legal_record_name_no" in have:
        op.drop_index("ix_tab_legal_record_name_no", table_name=RECORD)


def _merge_names() -> None:
    groups: dict[int, list[int]] = {}
    for keep, other in _run(f"SELECT k.id, n.id FROM {NAME} n JOIN (SELECT MIN(id) AS id, name FROM {NAME} GROUP BY name) k "
                            "ON k.name = n.name WHERE n.id <> k.id ORDER BY n.id").all():
        groups.setdefault(keep, []).append(other)
    for keep, others in groups.items():
        for other in others:
            _run(f"UPDATE {RECORD} SET legal_name_id = :keep WHERE legal_name_id = :other", keep=keep, other=other)
            _run("UPDATE tab_product SET legal_name_id = :keep WHERE legal_name_id = :other", keep=keep, other=other)
            _run(f"DELETE FROM {NAME} WHERE id = :other", other=other)
        ids = [r[0] for r in _run(f"SELECT id FROM {RECORD} WHERE legal_name_id = :keep ORDER BY id", keep=keep)]
        for no, record_id in enumerate(ids, start=1):
            _run(f"UPDATE {RECORD} SET record_no = :no WHERE id = :id", no=no, id=record_id)


def downgrade() -> None:
    """Mã gắn nhiều pháp lý KHÁC tên chỉ còn pháp lý chính (cột cũ chỉ chứa được một)."""
    have = _indexes(RECORD)
    if "ix_tab_legal_record_name_no" not in have:
        op.create_index("ix_tab_legal_record_name_no", RECORD, ["legal_name_id", "record_no"])
    if "uq_tab_legal_record_name" in have:
        op.drop_index("uq_tab_legal_record_name", table_name=RECORD)
    if sa.inspect(op.get_bind()).has_table(LINK):
        op.drop_table(LINK)
    _merge_names()
    have = _indexes(NAME)
    if "uq_tab_legal_name_name" not in have:
        op.create_unique_constraint("uq_tab_legal_name_name", NAME, ["name"])
    if "ix_tab_legal_name_name" in have:
        op.drop_index("ix_tab_legal_name_name", table_name=NAME)
