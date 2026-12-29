"""Bảy bộ phận duyệt Đơn hàng sản xuất và các ô mỗi bộ phận ghi cho từng dòng (plan mục 6.4, thiết kế dữ liệu mục 4.8).

CHỈ CHÈN THÊM, như `stock/reason_seed.py`: bộ phận hay ô đã có thì không ghi đè (quản trị sửa nhãn trên prod không bị mất).
Hai bản seed gọi `ensure_production_depts` mỗi lần khởi động. Mã bộ phận cũng là mã nhánh trên Luồng phê duyệt.

Hai ngày đủ (nội bộ; thuế) của khối Nguyên liệu và khối Vật tư bao bì là cột cố định của bảng ghi, không khai ở đây. Số mẫu Lab
của bộ phận Sự cố là cột của dòng đơn (`qty_sample`), cũng không khai ở đây.
"""
from sqlalchemy.orm import Session

from app.core.production_codes import DeptFieldType as F
from app.core.production_codes import ProductionDeptStage as S
from app.core.production_codes import ProductionDeptStateSet as SS

from .model import ProductionDept, ProductionDeptField

#  (mã, tên, chặng, bộ trạng thái, thứ tự)
SYSTEM_DEPTS: tuple[tuple, ...] = (
    ("PHAP_LY", "Pháp lý", S.FIRST, SS.COMMON, 10),
    ("NVL", "Nguyên liệu và bán thành phẩm", S.PARALLEL, SS.MATERIAL, 20),
    ("VTBB", "Vật tư bao bì", S.PARALLEL, SS.COMMON, 30),
    ("GIA_VON", "Giá vốn", S.PARALLEL, SS.COMMON, 40),
    ("SU_CO", "Sự cố", S.PARALLEL, SS.COMMON, 50),
    ("QLDL", "QLDL", S.PARALLEL, SS.COMMON, 60),
    ("QLSX", "Quản lý sản xuất", S.PARALLEL, SS.COMMON, 70),
)
#  Hai khối có hai cột ngày đủ (nội bộ; thuế).
DEPTS_WITH_READY_DATES = frozenset({"NVL", "VTBB"})
#  Khối của bộ phận Sự cố có thêm cột số mẫu Lab (cột của dòng đơn).
DEPT_WITH_SAMPLE_QTY = "SU_CO"
#  Pháp lý để một dòng ở *Chưa đủ TT duyệt* thì đơn chưa gửi sang *Bổ sung Pháp lý* (plan mục 5.1 dòng 5).
LEGAL_DEPT = "PHAP_LY"

_COMPOSITION = (
    ("comp_internal_own", "Cấu thành nội bộ: bên mình", F.TEXT),
    ("comp_internal_customer", "Cấu thành nội bộ: khách hàng", F.TEXT),
    ("comp_internal_processor", "Cấu thành nội bộ: nơi gia công", F.TEXT),
    ("comp_tax_own", "Cấu thành thuế: bên mình", F.TEXT),
    ("comp_tax_processor", "Cấu thành thuế: nơi gia công", F.TEXT),
)
_BOM_CODES = (
    ("bom_code_internal", "Mã bảng định mức (nội bộ)", F.TEXT),
    ("bom_code_tax", "Mã bảng định mức (thuế)", F.TEXT),
)
_NOTE = (("note", "Ghi chú", F.TEXT),)

#  mã bộ phận -> các ô (khóa, nhãn, kiểu). Thứ tự trong bộ là thứ tự hiện trên khung ghi (theo nhóm ở `FIELD_GROUPS`).
SYSTEM_FIELDS: dict[str, tuple[tuple, ...]] = {
    "PHAP_LY": (
        ("print_mfg_date", "Ngày sản xuất yêu cầu in trên bao bì", F.DATE),
        ("label_maker", "Đơn vị sản xuất trên nhãn", F.TEXT),
        ("processor_seller", "Đơn vị nơi gia công bán hàng", F.TEXT),
        ("invoice_company", "Công ty nhận hóa đơn từ nơi gia công", F.TEXT),
        ("composition_company", "Công ty cấu thành", F.TEXT),
        ("invoice_line", "Dòng hóa đơn", F.TEXT),
        ("accepted_risk", "Rủi ro phải chấp nhận", F.TEXT),
    ) + _NOTE,
    "NVL": _BOM_CODES + (
        ("semi_mfg_date", "Ngày sản xuất bán thành phẩm", F.DATE),
        ("formula", "Công thức", F.TEXT),
        ("semi_color", "Màu bán thành phẩm", F.TEXT),
    ) + _COMPOSITION + _NOTE,
    #  Năm ô vật tư cho mẫu in gửi nơi gia công (plan điều 25); khóa do bộ điền mẫu in của Agent 3 đọc, không đổi tên.
    "VTBB": _BOM_CODES + (
        ("pkg_bottle", "Chai, xô, can", F.TEXT),
        ("pkg_cap", "Nắp", F.TEXT),
        ("pkg_label", "Nhãn, túi", F.TEXT),
        ("pkg_ndt", "NDT", F.TEXT),
        ("pkg_carton", "Thùng", F.TEXT),
    ) + _COMPOSITION + _NOTE,
    "GIA_VON": _NOTE,
    "SU_CO": (("related_incident", "Sự cố có liên quan", F.TEXT),) + _NOTE,
    "QLDL": (
        ("price_policy_code", "Mã số chính sách giá", F.TEXT),
        ("processor_invoice", "Hóa đơn lấy từ nơi gia công", F.TEXT),
    ) + _NOTE,
    "QLSX": _NOTE,
}

#  Plan điều 66: nhóm hiển thị của ô (mã nhóm, tên nhóm) -> các ô (khóa, nhãn ngắn). Bản mẫu 2.1, mẫu BG. Nhãn ngắn rỗng thì màn
#  chỉ hiện tên nhóm. Migration sxdh840 chép đúng bảng này cho dữ liệu đang có; đổi ở đây thì thêm migration mới.
_G_NOTE = ("NOTE", "Ghi chú", (("note", ""),))
_G_BOM = ("BOM", "Mã định mức", (("bom_code_internal", "Nội bộ"), ("bom_code_tax", "Thuế")))
_G_COMPOSITION = ("COMPOSITION", "Cấu thành", (
    ("comp_internal_own", "Bên mình"), ("comp_internal_customer", "Khách hàng"), ("comp_internal_processor", "NCC"),
    ("comp_tax_own", "Bên mình"), ("comp_tax_processor", "NCC")))
FIELD_GROUPS: dict[str, tuple[tuple, ...]] = {
    "PHAP_LY": (
        ("LABEL", "Trên nhãn", (("print_mfg_date", "Ngày sản xuất in trên bao bì"),
                                ("label_maker", "Đơn vị sản xuất trên nhãn"))),
        ("INVOICE", "Hóa đơn", (("processor_seller", "Đơn vị NCC bán hàng"), ("invoice_company", "Công ty nhận hóa đơn"),
                                ("composition_company", "Công ty cấu thành"), ("invoice_line", "Dòng hóa đơn"))),
        ("CONCLUSION", "Kết luận", (("accepted_risk", "Rủi ro phải chấp nhận"), ("note", "Ghi chú"))),
    ),
    "NVL": (_G_BOM, ("SEMI", "Bán thành phẩm", (("semi_mfg_date", "Ngày sản xuất"), ("formula", "Công thức"),
                                                 ("semi_color", "Màu"))), _G_COMPOSITION, _G_NOTE),
    "VTBB": (_G_BOM, ("PACKAGING", "Vật tư", (("pkg_bottle", "Chai, xô, can"), ("pkg_cap", "Nắp"), ("pkg_label", "Nhãn, túi"),
                                              ("pkg_ndt", "NDT"), ("pkg_carton", "Thùng"))), _G_COMPOSITION, _G_NOTE),
    "GIA_VON": (_G_NOTE,),
    "SU_CO": (("INCIDENT", "Sự cố", (("related_incident", "Sự cố có liên quan"),)), _G_NOTE),
    "QLDL": (("POLICY", "Chính sách", (("price_policy_code", "Mã số chính sách giá"),
                                       ("processor_invoice", "Hóa đơn lấy từ NCC"))), _G_NOTE),
    "QLSX": (_G_NOTE,),
}
#  Bảng cấu thành: ô -> (hàng, cột). Hàng Thuế không có ô Khách hàng.
GRID_ROWS = (("internal", "Nội bộ"), ("tax", "Thuế"))
GRID_COLS = (("own", "Bên mình"), ("customer", "Khách hàng"), ("processor", "NCC"))
COMPOSITION_GRID: dict[str, tuple[str, str]] = {
    "comp_internal_own": ("internal", "own"), "comp_internal_customer": ("internal", "customer"),
    "comp_internal_processor": ("internal", "processor"), "comp_tax_own": ("tax", "own"),
    "comp_tax_processor": ("tax", "processor"),
}
#  Nhóm hai ngày đủ (cột cố định của bảng ghi, không phải ô khai) đứng đầu khối Nguyên liệu, Vật tư bao bì.
READY_GROUP = ("READY_DATES", "Ngày đủ")
OTHER_GROUP = ("OTHER", "Khác")


def field_layout(code: str) -> dict[str, dict]:
    """Khóa ô -> {group_code, group_name, short_label, grid_row, grid_col, sort_order} của khối `code`."""
    out, order = {}, 0
    for group_code, group_name, items in FIELD_GROUPS.get(code, ()):
        for key, short in items:
            order += 1
            row, col = COMPOSITION_GRID.get(key, ("", ""))
            out[key] = {"group_code": group_code, "group_name": group_name, "short_label": short, "grid_row": row,
                        "grid_col": col, "sort_order": order * 10}
    return out


#  Plan điều 61, L15: ô chữ có danh mục để chọn có gõ tìm (vẫn gõ tay được, giá trị vẫn là chữ). Theo `field_key` nên dữ liệu
#  và ô đã có trên prod không phải sửa. Năm ô cấu thành giữ là chữ.
FIELD_LOOKUPS: dict[str, str] = {
    "label_maker": "company_or_processor",
    "processor_seller": "processor",
    "composition_company": "company",
    "invoice_company": "company",
    "bom_code_internal": "bom",
    "bom_code_tax": "bom",
}
LOOKUP_SOURCES = frozenset(FIELD_LOOKUPS.values())


def ensure_production_depts(db: Session) -> int:
    """Chèn bộ phận và ô còn thiếu. Trả số dòng đã chèn (bộ phận + ô). Không commit."""
    depts = {d.code: d for d in db.query(ProductionDept)}
    added = 0
    for code, name, stage, state_set, sort_order in SYSTEM_DEPTS:
        if code not in depts:
            dept = ProductionDept(code=code, name=name, stage=int(stage), state_set=int(state_set),
                                  sort_order=sort_order, is_active=True)
            db.add(dept)
            depts[code] = dept
            added += 1
    db.flush()
    have = {(f.dept_id, f.field_key): f for f in db.query(ProductionDeptField)}
    for code, fields in SYSTEM_FIELDS.items():
        dept = depts[code]
        layout = field_layout(code)
        for order, (key, label, data_type) in enumerate(fields, start=1):
            place = layout.get(key, {"sort_order": order * 10})
            current = have.get((dept.id, key))
            if current is not None:
                #  Điều 66: ô đã có mà chưa có nhóm thì điền nhóm (chỉ điền chỗ trống, không đè nhóm quản trị đã đặt).
                if not current.group_code and "group_code" in place:
                    for name, value in place.items():
                        setattr(current, name, value)
                continue
            db.add(ProductionDeptField(dept_id=dept.id, field_key=key, label=label, data_type=int(data_type),
                                       options=None, is_active=True, **place))
            added += 1
    db.flush()
    return added
