"""duoc-CR-895 Sản xuất: bảng `tab_attribute_section` (nhóm hiển thị của thuộc tính), cột `tab_attribute.section_id`, bốn nhóm ban đầu.

Chạy lại được: đã có bảng thì không dựng, không nạp lại nhóm (người dùng có thể đã xóa, đổi tên). Chỉ xếp nhóm cho thuộc tính chuẩn theo `code`.

Revision ID: attrsec895
Revises: attrtpl890
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "attrsec895"
down_revision: Union[str, None] = "attrtpl890"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE = "tab_attribute_section"
FK = "fk_tab_attribute_section"
INDEX = "ix_tab_attribute_section"
#  (tên, khóa so tên, mã thuộc tính): bản chụp của `SECTION_ATTRIBUTE_CODES` ở `seed_data.py`.
SECTIONS = (
    ("Chung", "chung", ("dong_san_pham",)),
    ("Đặc điểm", "dac diem", ("chat_lieu", "hinh_dang", "mau_sac", "co_chai", "ganty", "dang_ruot", "mau_ruot")),
    ("Kích thước", "kich thuoc", ("dung_tich", "trong_luong", "dai", "rong", "cao", "mep_dan")),
    ("Đóng gói", "dong goi", ("so_chai_mot_thung",)),
)


def _has_column() -> bool:
    return "section_id" in {c["name"] for c in sa.inspect(op.get_bind()).get_columns("tab_attribute")}


def upgrade() -> None:
    conn = op.get_bind()
    is_new = not sa.inspect(conn).has_table(TABLE)
    if is_new:
        op.create_table(
            TABLE,
            sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
            sa.Column("name", sa.String(100), nullable=False),
            sa.Column("name_key", sa.String(100), nullable=False),
            sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
            sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
            sa.Column("created_by", sa.BigInteger(), nullable=False),
            sa.Column("updated_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
            sa.Column("updated_by", sa.BigInteger(), nullable=False),
            sa.PrimaryKeyConstraint("id"),
            sa.UniqueConstraint("name_key", name="uq_tab_attribute_section_name_key"),
        )
    if not _has_column():
        with op.batch_alter_table("tab_attribute") as batch:       # batch để bài kiểm chạy được trên SQLite
            batch.add_column(sa.Column("section_id", sa.BigInteger(), nullable=True))
            batch.create_index(INDEX, ["section_id"])
            batch.create_foreign_key(FK, TABLE, ["section_id"], ["id"], ondelete="SET NULL")
    if not is_new:
        return
    section = sa.table(TABLE, *(sa.column(c) for c in ("id", "name", "name_key", "sort_order", "created_by", "updated_by")))
    attribute = sa.table("tab_attribute", sa.column("code"), sa.column("section_id"))
    for position, (name, key, codes) in enumerate(SECTIONS, start=1):
        conn.execute(section.insert().values(name=name, name_key=key, sort_order=position, created_by=0, updated_by=0))
        section_id = conn.execute(sa.select(section.c.id).where(section.c.name_key == key)).scalar()
        conn.execute(attribute.update().where(attribute.c.code.in_(codes)).values(section_id=section_id))


def downgrade() -> None:
    if _has_column():
        with op.batch_alter_table("tab_attribute") as batch:
            batch.drop_constraint(FK, type_="foreignkey")
            batch.drop_index(INDEX)
            batch.drop_column("section_id")
    if sa.inspect(op.get_bind()).has_table(TABLE):
        op.drop_table(TABLE)
