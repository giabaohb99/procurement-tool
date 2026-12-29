"""Nhóm hiển thị của ô bảy khối bộ phận (plan Sản xuất điều 66): nhóm, nhãn ngắn, ô ở bảng cấu thành, thứ tự.

Revision ID: sxdh840
Revises: sxdh839
Create Date: 2026-12-29

Thêm năm cột vào `tab_production_dept_field` (`group_code`, `group_name`, `short_label`, `grid_row`, `grid_col`, mặc định
rỗng) rồi điền cho các ô hệ thống đang có theo bảng dưới (chép đúng `dept_seed.FIELD_GROUPS` lúc viết, không nhập mã ứng dụng
để lịch sử migration không đổi theo mã). Chỉ điền ô còn `group_code` rỗng; đặt lại `sort_order` của chính các ô đó. Không đổi
khóa ô, nhãn, kiểu, giá trị đã ghi. Chạy lại được: cột đã có thì bỏ qua bước thêm. Hạ thì bỏ năm cột (thứ tự ô giữ như sau khi
lên).
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "sxdh840"
down_revision: Union[str, None] = "sxdh839"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABLE = "tab_production_dept_field"
COLUMNS = (("group_code", 30), ("group_name", 100), ("short_label", 100), ("grid_row", 20), ("grid_col", 20))

_NOTE = ("NOTE", "Ghi chú", (("note", ""),))
_BOM = ("BOM", "Mã định mức", (("bom_code_internal", "Nội bộ"), ("bom_code_tax", "Thuế")))
_COMPOSITION = ("COMPOSITION", "Cấu thành", (
    ("comp_internal_own", "Bên mình"), ("comp_internal_customer", "Khách hàng"), ("comp_internal_processor", "NCC"),
    ("comp_tax_own", "Bên mình"), ("comp_tax_processor", "NCC")))
GROUPS = {
    "PHAP_LY": (
        ("LABEL", "Trên nhãn", (("print_mfg_date", "Ngày sản xuất in trên bao bì"),
                                ("label_maker", "Đơn vị sản xuất trên nhãn"))),
        ("INVOICE", "Hóa đơn", (("processor_seller", "Đơn vị NCC bán hàng"), ("invoice_company", "Công ty nhận hóa đơn"),
                                ("composition_company", "Công ty cấu thành"), ("invoice_line", "Dòng hóa đơn"))),
        ("CONCLUSION", "Kết luận", (("accepted_risk", "Rủi ro phải chấp nhận"), ("note", "Ghi chú"))),
    ),
    "NVL": (_BOM, ("SEMI", "Bán thành phẩm", (("semi_mfg_date", "Ngày sản xuất"), ("formula", "Công thức"),
                                               ("semi_color", "Màu"))), _COMPOSITION, _NOTE),
    "VTBB": (_BOM, ("PACKAGING", "Vật tư", (("pkg_bottle", "Chai, xô, can"), ("pkg_cap", "Nắp"), ("pkg_label", "Nhãn, túi"),
                                            ("pkg_ndt", "NDT"), ("pkg_carton", "Thùng"))), _COMPOSITION, _NOTE),
    "GIA_VON": (_NOTE,),
    "SU_CO": (("INCIDENT", "Sự cố", (("related_incident", "Sự cố có liên quan"),)), _NOTE),
    "QLDL": (("POLICY", "Chính sách", (("price_policy_code", "Mã số chính sách giá"),
                                       ("processor_invoice", "Hóa đơn lấy từ NCC"))), _NOTE),
    "QLSX": (_NOTE,),
}
GRID = {"comp_internal_own": ("internal", "own"), "comp_internal_customer": ("internal", "customer"),
        "comp_internal_processor": ("internal", "processor"), "comp_tax_own": ("tax", "own"),
        "comp_tax_processor": ("tax", "processor")}


def _columns() -> set[str]:
    return {c["name"] for c in sa.inspect(op.get_bind()).get_columns(TABLE)}


def upgrade() -> None:
    have = _columns()
    for name, length in COLUMNS:
        if name not in have:
            op.add_column(TABLE, sa.Column(name, sa.String(length), nullable=False, server_default=""))
    bind = op.get_bind()
    update = sa.text(
        f"UPDATE {TABLE} SET group_code = :gc, group_name = :gn, short_label = :sl, grid_row = :gr, grid_col = :gcol, "
        "sort_order = :so WHERE field_key = :key AND group_code = '' "
        "AND dept_id IN (SELECT id FROM tab_production_dept WHERE code = :dept)")
    for dept, groups in GROUPS.items():
        order = 0
        for group_code, group_name, items in groups:
            for key, short in items:
                order += 1
                row, col = GRID.get(key, ("", ""))
                bind.execute(update, {"gc": group_code, "gn": group_name, "sl": short, "gr": row, "gcol": col,
                                      "so": order * 10, "key": key, "dept": dept})


def downgrade() -> None:
    have = _columns()
    for name, _length in reversed(COLUMNS):
        if name in have:
            op.drop_column(TABLE, name)
