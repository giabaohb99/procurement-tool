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

#  mã bộ phận -> các ô (khóa, nhãn, kiểu). Thứ tự trong bộ là thứ tự hiện trên khung ghi.
SYSTEM_FIELDS: dict[str, tuple[tuple, ...]] = {
    "PHAP_LY": (
        ("print_mfg_date", "Ngày sản xuất yêu cầu in trên bao bì", F.DATE),
        ("label_maker", "Đơn vị sản xuất trên nhãn", F.TEXT),
        ("processor_seller", "Đơn vị nơi gia công bán hàng", F.TEXT),
        ("composition_company", "Công ty cấu thành", F.TEXT),
        ("invoice_company", "Công ty nhận hóa đơn từ nơi gia công", F.TEXT),
        ("invoice_line", "Dòng hóa đơn", F.TEXT),
        ("accepted_risk", "Rủi ro phải chấp nhận", F.TEXT),
    ) + _NOTE,
    "NVL": _BOM_CODES + (
        ("semi_mfg_date", "Ngày sản xuất bán thành phẩm", F.DATE),
        ("formula", "Công thức", F.TEXT),
        ("semi_color", "Màu bán thành phẩm", F.TEXT),
    ) + _COMPOSITION + _NOTE,
    #  Năm ô vật tư cho mẫu in gửi nơi gia công (plan điều 25); khóa do bộ điền mẫu in của Agent 3 đọc, không đổi tên.
    "VTBB": _BOM_CODES + _COMPOSITION + (
        ("pkg_bottle", "Chai, xô, can", F.TEXT),
        ("pkg_cap", "Nắp", F.TEXT),
        ("pkg_label", "Nhãn, túi", F.TEXT),
        ("pkg_ndt", "NDT", F.TEXT),
        ("pkg_carton", "Thùng", F.TEXT),
    ) + _NOTE,
    "GIA_VON": _NOTE,
    "SU_CO": (("related_incident", "Sự cố có liên quan", F.TEXT),) + _NOTE,
    "QLDL": (
        ("price_policy_code", "Mã số chính sách giá", F.TEXT),
        ("processor_invoice", "Hóa đơn lấy từ nơi gia công", F.TEXT),
    ) + _NOTE,
    "QLSX": _NOTE,
}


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
    have = {(f.dept_id, f.field_key) for f in db.query(ProductionDeptField.dept_id, ProductionDeptField.field_key)}
    for code, fields in SYSTEM_FIELDS.items():
        dept = depts[code]
        for order, (key, label, data_type) in enumerate(fields, start=1):
            if (dept.id, key) in have:
                continue
            db.add(ProductionDeptField(dept_id=dept.id, field_key=key, label=label, data_type=int(data_type),
                                       options=None, sort_order=order * 10, is_active=True))
            added += 1
    db.flush()
    return added
