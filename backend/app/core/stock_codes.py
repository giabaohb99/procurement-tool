"""Bộ mã của kho lõi (QLSX đợt đầu, kế hoạch 261128 P3, CN-SX-09, 10).

Thuần stdlib: `code_sets.py` phải nạp được khi chạy `scripts/gen_status_ts.py`. Số đã cấp KHÔNG ĐỔI, KHÔNG TÁI DÙNG (luật R2).
"""
from enum import IntEnum

from app.core.status_catalog import Code, CodeSet, register


class StockDirection(IntEnum):
    """Chiều của một loại giao dịch kho — `tab_stock_txn_type.direction`."""

    IN = 1
    OUT = 2


class StockBucket(IntEnum):
    """Nhóm tồn mà giao dịch tác động (sheet Admin cột Tồn) — `tab_stock_txn_type.bucket`, `tab_inventory_move.bucket`.

    Tồn có thể sản xuất = thực tế + tạm (tính khi đọc, không lưu). Dòng sổ cũ (nhận hàng từ ĐMH, điều chỉnh tay) là THỰC TẾ.
    """

    ACTUAL = 1   # nhập / xuất thực tế, đã kiểm duyệt
    TEMP = 2     # nhập tạm / xuất tạm: đã phát sinh nhưng chưa chốt
    DEFECT = 3   # hàng lỗi, hư hỏng


class StockTxnGroup(IntEnum):
    """Nhóm loại giao dịch theo ba cột của sheet Admin — `tab_stock_txn_type.txn_group`."""

    RECEIPT = 1        # nhập
    ISSUE_OTHER = 2    # xuất ngoài sản xuất
    ISSUE_ORDER = 3    # xuất kho theo đơn hàng — cần đơn gia công, chưa lập phiếu tay ở P3


class StockDocStatus(IntEnum):
    """Trạng thái phiếu kho — `tab_stock_doc.status`. Phiếu đã ghi sổ không sửa, không xóa; sai thì lập phiếu điều chỉnh.

    Dòng đời (chốt 01/12/2026: mọi phiếu kho có Trưởng bộ phận duyệt như YCMH): Nháp → Chờ duyệt → Đã duyệt → Đã ghi sổ;
    Chờ duyệt có thể Trả lại (người lập sửa rồi trình lại). Số 4–6 cấp thêm sau, thứ tự hiển thị đi theo `DOC_STATUS_RANK`.
    """

    DRAFT = 1
    POSTED = 2
    CANCELLED = 3
    PENDING = 4
    APPROVED = 5
    RETURNED = 6


class FinishedLotSource(IntEnum):
    """Lô thành phẩm sinh từ đâu — `tab_finished_lot.source`."""

    PRODUCTION = 1   # nhập kho thành phẩm từ lệnh gia công
    OPENING = 2      # khai tay (hàng tồn đầu, hàng chưa có số lô)


class StockPlanStatus(IntEnum):
    """Phương án dùng tồn kho cho đơn hàng — `tab_stock_plan.status`. Chờ duyệt và Đã duyệt thì hàng bị giữ cho đơn."""

    PENDING = 1
    APPROVED = 2
    RETURNED = 3
    ISSUED = 4
    CANCELLED = 5


class StockChoice(IntEnum):
    """Kinh doanh chọn dùng tồn kho hay không cho một dòng đơn hàng — `tab_sales_order_line.stock_choice`."""

    UNDECIDED = 0
    USE_STOCK = 1
    PRODUCE_ALL = 2


class LotExpiryState(IntEnum):
    """Tình trạng hạn sử dụng của lô — tính lúc đọc, không lưu."""

    VALID = 1
    NEAR_EXPIRY = 2
    EXPIRED = 3
    UNKNOWN = 4


STOCK_DIRECTION_LABELS = {StockDirection.IN: "Nhập", StockDirection.OUT: "Xuất"}
STOCK_BUCKET_LABELS = {StockBucket.ACTUAL: "Thực tế", StockBucket.TEMP: "Tạm", StockBucket.DEFECT: "Lỗi"}
STOCK_TXN_GROUP_LABELS = {
    StockTxnGroup.RECEIPT: "Nhập",
    StockTxnGroup.ISSUE_OTHER: "Xuất ngoài sản xuất",
    StockTxnGroup.ISSUE_ORDER: "Xuất theo đơn hàng",
}
STOCK_DOC_STATUS_LABELS = {
    StockDocStatus.DRAFT: "Nháp",
    StockDocStatus.PENDING: "Chờ duyệt",
    StockDocStatus.RETURNED: "Trả lại",
    StockDocStatus.APPROVED: "Đã duyệt, chờ ghi sổ",
    StockDocStatus.POSTED: "Đã ghi sổ",
    StockDocStatus.CANCELLED: "Đã hủy",
}
# Thứ tự dòng đời khi hiển thị / xếp (số mã cấp theo thời gian, không theo dòng đời).
DOC_STATUS_RANK = {k: i for i, k in enumerate(STOCK_DOC_STATUS_LABELS, start=1)}


def _set(name: str, title: str, labels: dict) -> CodeSet:
    return register(CodeSet(name, title, [Code(str(int(k)), v, sort_order=int(k), key=k.name) for k, v in labels.items()]))


STOCK_DIRECTION_SET = _set("stock_direction", "Chiều giao dịch kho", STOCK_DIRECTION_LABELS)
STOCK_BUCKET_SET = _set("stock_bucket", "Nhóm tồn", STOCK_BUCKET_LABELS)
STOCK_TXN_GROUP_SET = _set("stock_txn_group", "Nhóm loại giao dịch kho", STOCK_TXN_GROUP_LABELS)
STOCK_DOC_STATUS_SET = register(CodeSet(
    "stock_doc_status", "Trạng thái phiếu kho",
    [Code(str(int(k)), v, sort_order=DOC_STATUS_RANK[k], key=k.name) for k, v in STOCK_DOC_STATUS_LABELS.items()]))

FINISHED_LOT_SOURCE_LABELS = {FinishedLotSource.PRODUCTION: "Nhập từ sản xuất", FinishedLotSource.OPENING: "Khai tồn đầu"}
STOCK_PLAN_STATUS_LABELS = {
    StockPlanStatus.PENDING: "Chờ điều phối duyệt",
    StockPlanStatus.RETURNED: "Trả Kinh doanh chọn lại",
    StockPlanStatus.APPROVED: "Đã duyệt, đang giữ hàng",
    StockPlanStatus.ISSUED: "Đã xuất kho",
    StockPlanStatus.CANCELLED: "Đã hủy",
}
STOCK_PLAN_STATUS_RANK = {k: i for i, k in enumerate(STOCK_PLAN_STATUS_LABELS, start=1)}
STOCK_CHOICE_LABELS = {StockChoice.UNDECIDED: "Chưa chọn", StockChoice.USE_STOCK: "Dùng tồn kho",
                       StockChoice.PRODUCE_ALL: "Không dùng tồn, sản xuất toàn bộ"}
LOT_EXPIRY_STATE_LABELS = {LotExpiryState.VALID: "Còn hạn", LotExpiryState.NEAR_EXPIRY: "Sắp hết hạn",
                           LotExpiryState.EXPIRED: "Hết hạn", LotExpiryState.UNKNOWN: "Chưa khai HSD"}

FINISHED_LOT_SOURCE_SET = _set("finished_lot_source", "Nguồn lô thành phẩm", FINISHED_LOT_SOURCE_LABELS)
STOCK_PLAN_STATUS_SET = register(CodeSet(
    "stock_plan_status", "Trạng thái phương án dùng tồn kho",
    [Code(str(int(k)), v, sort_order=STOCK_PLAN_STATUS_RANK[k], key=k.name) for k, v in STOCK_PLAN_STATUS_LABELS.items()]))
STOCK_CHOICE_SET = _set("stock_choice", "Chọn dùng tồn kho", STOCK_CHOICE_LABELS)
LOT_EXPIRY_STATE_SET = _set("lot_expiry_state", "Tình trạng hạn sử dụng lô", LOT_EXPIRY_STATE_LABELS)
