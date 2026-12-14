"""Trang thông tin sản phẩm theo mẫu MISA: ô mới trên mã hàng, danh mục trạng thái + lịch sử đổi, Nhóm VTHH, đơn giá mua cố định.

Dựng sẵn bốn trạng thái (Đang hoạt động, Tạm ngưng, Ngưng sử dụng, Khác) rồi gắn mọi mã cũ theo `is_active`:
đang dùng -> Đang hoạt động, đã ẩn -> Ngưng sử dụng. Không dựng dòng lịch sử cho mã cũ (hơn sáu nghìn dòng không mang thông tin).

Revision ID: qlsx261207b
Revises: qlsx261207a
Create Date: 2026-12-07
"""
from alembic import op
import sqlalchemy as sa

revision = "qlsx261207b"
down_revision = "qlsx261207a"
branch_labels = None
depends_on = None

_AUDIT = lambda: [  # noqa: E731
    sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
    sa.Column("created_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False),
    sa.Column("created_by", sa.BigInteger(), nullable=False, server_default="0"),
    sa.Column("updated_at", sa.DateTime(), server_default=sa.text("now()"), nullable=False),
    sa.Column("updated_by", sa.BigInteger(), nullable=False, server_default="0"),
]

#  mã, tên, còn dùng trên chứng từ, cần duyệt khi chuyển sang, thứ tự
_STATUSES = [
    ("ACTIVE", "Đang hoạt động", True, False, 1),
    ("PAUSED", "Tạm ngưng", False, True, 2),
    ("DISCONTINUED", "Ngưng sử dụng", False, True, 3),
    ("OTHER", "Khác", False, True, 4),
]


def upgrade() -> None:
    with op.batch_alter_table("tab_product") as t:
        t.add_column(sa.Column("production_unit", sa.String(25), nullable=False, server_default=""))
        t.add_column(sa.Column("min_stock", sa.Numeric(18, 3), nullable=True))
        t.add_column(sa.Column("max_stock", sa.Numeric(18, 3), nullable=True))
        t.add_column(sa.Column("loss_rate", sa.Numeric(7, 3), nullable=True))
        t.add_column(sa.Column("vat_rate", sa.Numeric(5, 2), nullable=True))
        t.add_column(sa.Column("description", sa.Text(), nullable=True))
        t.add_column(sa.Column("status_id", sa.BigInteger(), nullable=False, server_default="0"))
        t.create_index("ix_tab_product_status_id", ["status_id"])

    status = op.create_table(
        "tab_product_status",
        sa.Column("code", sa.String(30), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("allow_use", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("requires_approval", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("note", sa.String(255), nullable=False, server_default=""),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        *_AUDIT(),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )
    op.create_table(
        "tab_product_status_change",
        sa.Column("product_id", sa.BigInteger(), nullable=False),
        sa.Column("from_status_id", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("to_status_id", sa.BigInteger(), nullable=False),
        sa.Column("reason", sa.String(500), nullable=False, server_default=""),
        sa.Column("state", sa.SmallInteger(), nullable=False),
        sa.Column("source", sa.SmallInteger(), nullable=False, server_default="1"),
        sa.Column("decided_by", sa.BigInteger(), nullable=False, server_default="0"),
        sa.Column("decided_at", sa.DateTime(), nullable=True),
        sa.Column("decision_note", sa.String(500), nullable=False, server_default=""),
        *_AUDIT(),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_psc_product_state", "tab_product_status_change", ["product_id", "state"])
    op.create_table(
        "tab_product_group",
        sa.Column("code", sa.String(30), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("note", sa.String(255), nullable=False, server_default=""),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        *_AUDIT(),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )
    op.create_table(
        "tab_product_group_link",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("product_id", sa.BigInteger(), nullable=False),
        sa.Column("group_id", sa.BigInteger(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("product_id", "group_id", name="uq_product_group_link"),
    )
    op.create_index("ix_product_group_link_group", "tab_product_group_link", ["group_id"])
    op.create_table(
        "tab_product_fixed_price",
        sa.Column("product_code", sa.String(50), nullable=False),
        sa.Column("price", sa.Numeric(18, 2), nullable=True),
        *_AUDIT(),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_product_fixed_price_code", "tab_product_fixed_price", ["product_code", "id"])

    op.bulk_insert(status, [
        {"code": c, "name": n, "allow_use": a, "requires_approval": r, "sort_order": s, "note": "", "is_active": True,
         "created_by": 0, "updated_by": 0}
        for c, n, a, r, s in _STATUSES
    ])
    conn = op.get_bind()
    ids = dict(conn.execute(sa.text("SELECT code, id FROM tab_product_status")).fetchall())
    conn.execute(sa.text("UPDATE tab_product SET status_id = :sid WHERE is_active = 1"), {"sid": ids["ACTIVE"]})
    conn.execute(sa.text("UPDATE tab_product SET status_id = :sid WHERE is_active = 0"), {"sid": ids["DISCONTINUED"]})


def downgrade() -> None:
    op.drop_index("ix_product_fixed_price_code", table_name="tab_product_fixed_price")
    op.drop_table("tab_product_fixed_price")
    op.drop_index("ix_product_group_link_group", table_name="tab_product_group_link")
    op.drop_table("tab_product_group_link")
    op.drop_table("tab_product_group")
    op.drop_index("ix_psc_product_state", table_name="tab_product_status_change")
    op.drop_table("tab_product_status_change")
    op.drop_table("tab_product_status")
    with op.batch_alter_table("tab_product") as t:
        t.drop_index("ix_tab_product_status_id")
        for col in ("status_id", "description", "vat_rate", "loss_rate", "max_stock", "min_stock", "production_unit"):
            t.drop_column(col)
