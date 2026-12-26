"""38 loại nhập xuất nạp sẵn của phần Kho (bao-CR-810) — bảng gốc ở `doc/erp/kho/tai-lieu-ky-thuat/07-...md` mục 1.

CHỈ CHÈN THÊM: loại đã có trong bảng không bao giờ bị cập nhật (phòng đã đổi tên, ngưng dùng trên màn thì lần khởi động sau không
ghi đè). Hai bản seed gọi `ensure_stock_reasons` mỗi lần khởi động, nên database dựng bằng migration hay bằng `create_all` đều có đủ.
Loại của đợt sau vẫn nạp ngay nhưng để ngưng dùng; tới đợt đó bật trên màn.
"""
from sqlalchemy.orm import Session

from app.core.stock_codes import StockDocType as T
from app.core.stock_codes import StockReportGroup as G
from app.core.stock_codes import SubWarehouseKind as K

from .model import StockReason

#  (mã, tên, loại phiếu, nhóm báo cáo, hao hụt, giá 0, cần chứng từ gốc, dùng ngay ở đợt 1)
SYSTEM_REASONS: tuple[tuple, ...] = (
    ("NHAP_DAU", "Nhập tồn ban đầu", T.RECEIPT, G.OPENING, False, False, False, True),
    ("NHAP_MUA", "Nhập mua", T.RECEIPT, G.RECEIPT, False, False, True, True),
    ("NHAP_MUA_NB", "Nhập mua nội bộ", T.RECEIPT, G.RECEIPT, False, False, True, True),
    ("NHAP_TANG", "Nhập cho tặng", T.RECEIPT, G.RECEIPT, False, True, False, True),
    ("NHAP_DU", "Nhập dư sau sản xuất", T.RECEIPT, G.RECEIPT, False, False, False, True),
    ("NHAP_DOI", "Nhập hàng đổi", T.RECEIPT, G.RECEIPT, False, False, True, True),
    ("NHAP_KHAC", "Nhập khác", T.RECEIPT, G.RECEIPT, False, False, False, True),
    ("NHAP_TP", "Nhập thành phẩm", T.RECEIPT, G.RECEIPT, False, False, True, True),
    ("NHAP_TP_CT", "Nhập thành phẩm cấn trừ", T.RECEIPT, G.RECEIPT, False, False, True, False),
    ("NHAP_TP_CK", "Nhập thành phẩm chiết khấu bằng hàng", T.RECEIPT, G.RECEIPT, False, True, True, False),
    ("NHAP_MAU", "Nhập mẫu", T.RECEIPT, G.RECEIPT, False, True, False, False),
    ("NHAP_THU_HOI", "Nhập ruột thu hồi từ hàng lỗi", T.RECEIPT, G.RECEIPT, False, False, False, False),
    ("NHAP_PHOI", "Nhập sau phối", T.RECEIPT, G.RECEIPT, False, False, True, False),
    ("XUAT_SX", "Xuất sản xuất theo đơn", T.ISSUE, G.ISSUE, False, False, True, True),
    ("XUAT_TANG", "Xuất cho tặng", T.ISSUE, G.ISSUE, False, False, False, True),
    ("XUAT_MAU", "Xuất mẫu thử", T.ISSUE, G.ISSUE, False, False, False, True),
    ("XUAT_CP", "Xuất đưa vào chi phí", T.ISSUE, G.ISSUE, False, False, False, True),
    ("XUAT_HAO", "Xuất hao hụt, đổ bỏ", T.ISSUE, G.ISSUE, True, False, False, True),
    ("XUAT_HUY", "Xuất hủy", T.ISSUE, G.ISSUE, True, False, False, True),
    ("XUAT_BAN_NB", "Xuất bán nội bộ", T.ISSUE, G.ISSUE, False, False, False, True),
    ("XUAT_BAN_GC", "Xuất bán cho nơi gia công", T.ISSUE, G.ISSUE, False, False, False, True),
    ("XUAT_TRA", "Xuất trả nhà cung cấp", T.ISSUE, G.ISSUE, False, False, True, True),
    ("XUAT_XL_LOI", "Xuất xử lý hàng lỗi", T.ISSUE, G.ISSUE, False, False, False, True),
    ("XUAT_KHAC", "Xuất khác", T.ISSUE, G.ISSUE, False, False, False, True),
    ("XUAT_PHOI", "Xuất nguyên liệu đi phối", T.ISSUE, G.ISSUE, False, False, True, False),
    ("CHUYEN_KHO", "Chuyển kho", T.TRANSFER, G.TRANSFER, False, False, False, True),
    ("CHUYEN_TH", "Chuyển thương hiệu", T.TRANSFER, G.TRANSFER, False, False, False, True),
    ("KIEM_DAT", "Kiểm đạt", T.TRANSFER, G.TRANSFER, False, False, False, True),
    ("PHAT_HIEN_LOI", "Phát hiện lỗi", T.TRANSFER, G.TRANSFER, False, False, False, True),
    ("XU_LY_XONG", "Xử lý xong", T.TRANSFER, G.TRANSFER, False, False, False, True),
    ("DOI_LO", "Đổi lô, gộp lô", T.TRANSFER, G.TRANSFER, False, False, False, True),
    ("CHUYEN_THU_HOI", "Chuyển sang thu hồi", T.TRANSFER, G.TRANSFER, False, False, False, False),
    ("DC_KIEM_KE", "Điều chỉnh theo kiểm kê", T.ADJUSTMENT, G.ADJUSTMENT, False, False, False, True),
    ("DC_GIA_TRI", "Điều chỉnh giá trị", T.ADJUSTMENT, G.ADJUSTMENT, False, False, False, True),
    ("DC_KHAC", "Điều chỉnh khác", T.ADJUSTMENT, G.ADJUSTMENT, False, False, False, True),
    ("DC_DOI_CHIEU", "Điều chỉnh theo đối chiếu", T.ADJUSTMENT, G.ADJUSTMENT, False, False, True, False),
    ("DC_THIEU", "Thiếu hụt khi đối chiếu", T.ADJUSTMENT, G.ADJUSTMENT, True, False, True, False),
    #  phase-02 mục 11.3 (15/12/2026): loại mặc định của phiếu lập bằng nút *Chuyển hủy*. Thêm ở cuối để thứ tự loại cũ không đổi.
    ("CHUYEN_HUY", "Chuyển chờ hủy", T.TRANSFER, G.TRANSFER, False, False, False, True),
)

#  Ngăn đi, ngăn đến của từng loại (plan `doc/erp/kho/plans/261219-o-chon-kho-theo-kho-vat-ly/plan.md` mục 5). Loại không có ở
#  đây để trống cả hai: người lập chọn ngăn ở ô Lấy từ. Chỉ dùng khi CHÈN loại mới; DB đã có loại thì migration `stock825` điền.
REASON_SUB_KINDS: dict[str, tuple[int | None, int | None]] = {
    **{code: (int(K.USABLE), None) for code in ("XUAT_SX", "XUAT_TANG", "XUAT_MAU", "XUAT_CP", "XUAT_BAN_NB", "XUAT_BAN_GC",
                                                 "XUAT_PHOI")},
    "XUAT_XL_LOI": (int(K.DEFECT), None),
    "XUAT_HUY": (int(K.SCRAP), None),
    "KIEM_DAT": (int(K.PENDING_QC), int(K.USABLE)),
    "PHAT_HIEN_LOI": (int(K.USABLE), int(K.DEFECT)),
    "XU_LY_XONG": (int(K.DEFECT), int(K.USABLE)),
    "CHUYEN_HUY": (None, int(K.SCRAP)),
}

#  Loại hao hụt / đưa vào chi phí: phiếu hiện ô *Khoản mục chi phí* (cờ `needs_cost_note`, demo dev 21/12, A1 chốt). Chỉ dùng
#  khi CHÈN loại mới; DB đã có loại thì migration `stock826` bật cho đúng các mã này lúc thêm cột. Quản trị tắt / bật ở màn Loại
#  nhập xuất, phần Thông tin kỹ thuật.
COST_NOTE_REASONS: frozenset[str] = frozenset({"XUAT_CP", "XUAT_HAO", "XUAT_HUY", "DC_THIEU"})

#  Mã các loại mà hàm xác nhận phiếu và các script gọi đích danh.
REASON_OPENING = "NHAP_DAU"
REASON_PURCHASE = "NHAP_MUA"
REASON_TRANSFER = "CHUYEN_KHO"   # loại nhập xuất máy gắn cho phiếu ghi nhận nội bộ (D15)
REASON_SCRAP_TRANSFER = "CHUYEN_HUY"   # loại mặc định của đường `scrap-draft` (phase-02 mục 11.3)
REASON_DEFECT_DONE = "XU_LY_XONG"      # máy gắn cho ghi nhận nội bộ lấy hàng ra khỏi kho con Lỗi (phase-02 mục 11.6)

#  Loại mà mã gọi đích danh (in phiếu, báo cáo, luật kiểm, đồng bộ ĐMH, phiếu máy sinh): KHÓA đổi ngăn ở màn Loại nhập xuất (A1 chốt
#  19/12/2026, phương án B). Cờ `is_system` đánh cho cả 38 loại nạp sẵn nên không dùng được. Bài canh
#  `test/backend/test_ngan_loai_nhap_xuat_sua_cr810.py` dò chuỗi mã loại trong `app/`: thêm chỗ gọi mới mà quên khai ở đây là đỏ.
BIN_LOCKED_REASONS: frozenset[str] = frozenset({
    "NHAP_DAU", "NHAP_MUA", "NHAP_MUA_NB",
    "XUAT_SX", "XUAT_TANG", "XUAT_MAU", "XUAT_CP", "XUAT_HAO", "XUAT_HUY", "XUAT_BAN_NB", "XUAT_BAN_GC", "XUAT_TRA",
    "CHUYEN_KHO", "CHUYEN_HUY", "KIEM_DAT", "PHAT_HIEN_LOI", "XU_LY_XONG",
    "DC_GIA_TRI", "DC_DOI_CHIEU",
    "NHAP_TP", "NHAP_MAU", "NHAP_DU",   # phiếu máy sinh từ lần nhập đơn hàng sản xuất (`production/receipt_sync.py`)
})


def ensure_stock_reasons(db: Session) -> int:
    """Chèn loại nhập xuất hệ thống chưa có (theo mã); trả số dòng chèn. Nơi gọi tự commit."""
    rows = db.query(StockReason.code, StockReason.name).all()
    have_codes = {code for code, _ in rows}
    have_names = {name for _, name in rows}
    added = 0
    for order, (code, name, doc_type, group, is_loss, is_zero_cost, needs_source, active) in enumerate(SYSTEM_REASONS, 1):
        if code in have_codes or name in have_names:   # phòng đã tự thêm loại trùng tên: không chèn, tránh vỡ khóa duy nhất
            continue
        db.add(StockReason(
            code=code, name=name, doc_type=int(doc_type), report_group=int(group), is_loss=is_loss,
            is_zero_cost=is_zero_cost, needs_source=needs_source, needs_cost_note=code in COST_NOTE_REASONS,
            is_system=True, sort_order=order * 10,
            is_active=active, from_sub_kind=REASON_SUB_KINDS.get(code, (None, None))[0],
            to_sub_kind=REASON_SUB_KINDS.get(code, (None, None))[1]))
        added += 1
    if added:
        db.flush()
    return added
