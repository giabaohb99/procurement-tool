"""Bộ mã của phần Kho cho Sản xuất gia công (bao-CR-810) — thiết kế ở `doc/erp/kho/tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md` mục 5.

Thuần stdlib: `code_sets.py` phải nạp được khi chạy `scripts/gen_status_ts.py`. Số đã cấp KHÔNG ĐỔI, KHÔNG TÁI DÙNG (luật R2).
Bộ `StockCondition` (tình trạng hàng) nằm ở `core/product_codes.py` vì phần Sản phẩm cũng dùng. Các bộ mã của giữ hàng (K2) và
đối chiếu, kiểm kê (K3) khai khi làm tới phần đó.
"""
from enum import IntEnum

from app.core.status_catalog import Code, CodeSet, register


class WarehouseType(IntEnum):
    """Loại kho — cột `tab_warehouse.warehouse_type`. Kho tổng KHÔNG phải một loại: là cờ `is_group`."""

    UNSET = 0        # chưa phân loại (mọi kho có trước bao-CR-810)
    COMPANY = 1      # kho công ty
    PROCESSOR = 2    # kho tại nơi gia công: hàng của mình gửi ở nhà máy gia công
    TRADING = 3      # kho thương mại: kho thành phẩm để bán
    TRANSIT = 4      # kho trung chuyển: không có thật, ghi hàng đang đi đường, ở cảng


class StockDocType(IntEnum):
    """Loại phiếu kho — quyết định tồn tăng hay giảm (loại nhập xuất chỉ là nhãn)."""

    RECEIPT = 1      # nhập
    ISSUE = 2        # xuất
    TRANSFER = 3     # chuyển
    ADJUSTMENT = 4   # điều chỉnh


class StockDocStatus(IntEnum):
    DRAFT = 1        # nháp
    POSTED = 2       # đã xác nhận
    CANCELLED = 3    # đã hủy (bằng một phiếu hủy)


class StockOwner(IntEnum):
    """Chủ hàng. Hàng không phải của mình chỉ theo dõi số lượng, giá trị luôn 0."""

    OWN = 1          # của mình
    CUSTOMER = 2     # của khách
    PROCESSOR = 3    # của nơi gia công


class StockSourceType(IntEnum):
    """Chứng từ gốc của phiếu kho là gì."""

    NONE = 0
    PURCHASE_ORDER = 1       # đơn mua hàng (dòng phiếu trỏ lần giao)
    PRODUCTION_REQUEST = 2   # yêu cầu sản xuất
    FINISHED_DELIVERY = 3    # đợt giao thành phẩm của đơn
    BLEND_ORDER = 4          # lệnh phối
    INCIDENT = 5             # sự cố
    RECON = 6                # đối chiếu, kiểm kê
    STOCK_DOC = 7            # phiếu kho khác


class StockReportGroup(IntEnum):
    """Cột của báo cáo xuất nhập tồn mà một loại nhập xuất rơi vào."""

    OPENING = 1      # đầu kỳ
    RECEIPT = 2      # nhập
    ISSUE = 3        # xuất
    TRANSFER = 4     # chuyển kho
    ADJUSTMENT = 5   # điều chỉnh


class StockPeriodStatus(IntEnum):
    OPEN = 1         # đang mở
    CLOSED = 2       # đã chốt


#  ── Thủ kho nhận hàng theo ĐMH và đồng bộ hai chiều (bao-CR-810, `doc/erp/kho/chuc-nang/03-...md` mục 7.2, 8.1) ──

class DeliverySource(IntEnum):
    """Ai lập lần giao của ĐMH — cột `tab_po_delivery.created_source`."""

    PURCHASING = 1   # thu mua lập ở tab vận chuyển (mọi lần giao cũ)
    WAREHOUSE = 2    # kho thêm: lần nhận ngoài kế hoạch ở màn thủ kho, hoặc *Lần nhận mới* ở màn phiếu kho


class ReceiptState(IntEnum):
    """Tình trạng nhận của một ĐMH ở danh sách màn thủ kho (máy tính, không lưu)."""

    WAITING = 1      # chưa dòng nào nhận
    PARTIAL = 2      # đã nhận một phần
    FULL = 3         # mọi dòng còn hiệu lực đã nhận đủ


class PoSyncMode(IntEnum):
    """Phiếu kho theo ĐMH thế nào — cột `tab_stock_doc.po_sync_mode`."""

    NONE = 0         # không theo ĐMH: xác nhận, hủy không đụng ĐMH
    STOCK_SCREEN = 1   # kho lập ở màn phiếu kho, dòng trỏ lần giao: cộng, trừ ĐMH ngay
    RECEIVING = 2    # màn thủ kho lập: cộng, trừ ĐMH ngay
    FROM_PO = 3      # tự sinh từ phần chênh của ĐMH: KHÔNG đụng ĐMH (chống vòng lặp)


class ReceiptDeltaDirection(IntEnum):
    """Chiều của một dòng phần chênh — cột `tab_po_receipt_delta.direction`."""

    PO_TO_STOCK = 1  # thu mua, nhập liệu, hoàn tác lô đổi số nhận: sổ kho phải theo
    STOCK_TO_PO = 2  # phiếu kho đã xác nhận mà chưa ghi được vào ĐMH


class ReceiptDeltaCause(IntEnum):
    """Vì sao có dòng phần chênh — cột `tab_po_receipt_delta.cause`."""

    PO_SAVE = 1      # lưu ĐMH
    IMPORT = 2       # nhập liệu
    REVERT = 3       # hoàn tác lô nhập liệu
    REMAINDER = 4    # phần còn lại khi hủy phiếu tự sinh
    DOC_PENDING = 5  # phiếu kho chưa ghi được vào ĐMH
    BEFORE_LEDGER = 6   # số nhận có từ trước khi kho bật sổ


class ReceiptDeltaState(IntEnum):
    PENDING = 1      # chờ
    DONE = 2         # xong
    SKIPPED = 3      # bỏ qua


WAREHOUSE_TYPE_LABELS = {
    WarehouseType.UNSET: "Chưa phân loại",
    WarehouseType.COMPANY: "Kho công ty",
    WarehouseType.PROCESSOR: "Kho tại nơi gia công",
    WarehouseType.TRADING: "Kho thương mại",
    WarehouseType.TRANSIT: "Kho trung chuyển",
}
STOCK_DOC_TYPE_LABELS = {
    StockDocType.RECEIPT: "Phiếu nhập",
    StockDocType.ISSUE: "Phiếu xuất",
    StockDocType.TRANSFER: "Phiếu chuyển",
    StockDocType.ADJUSTMENT: "Phiếu điều chỉnh",
}
STOCK_DOC_STATUS_LABELS = {
    StockDocStatus.DRAFT: "Nháp",
    StockDocStatus.POSTED: "Đã xác nhận",
    StockDocStatus.CANCELLED: "Đã hủy",
}
STOCK_OWNER_LABELS = {
    StockOwner.OWN: "Của mình",
    StockOwner.CUSTOMER: "Của khách",
    StockOwner.PROCESSOR: "Của nơi gia công",
}
STOCK_SOURCE_TYPE_LABELS = {
    StockSourceType.NONE: "Không có",
    StockSourceType.PURCHASE_ORDER: "Đơn mua hàng",
    StockSourceType.PRODUCTION_REQUEST: "Yêu cầu sản xuất",
    StockSourceType.FINISHED_DELIVERY: "Đợt giao thành phẩm",
    StockSourceType.BLEND_ORDER: "Lệnh phối",
    StockSourceType.INCIDENT: "Sự cố",
    StockSourceType.RECON: "Đối chiếu, kiểm kê",
    StockSourceType.STOCK_DOC: "Phiếu kho khác",
}
STOCK_REPORT_GROUP_LABELS = {
    StockReportGroup.OPENING: "Đầu kỳ",
    StockReportGroup.RECEIPT: "Nhập",
    StockReportGroup.ISSUE: "Xuất",
    StockReportGroup.TRANSFER: "Chuyển kho",
    StockReportGroup.ADJUSTMENT: "Điều chỉnh",
}
STOCK_PERIOD_STATUS_LABELS = {
    StockPeriodStatus.OPEN: "Đang mở",
    StockPeriodStatus.CLOSED: "Đã chốt",
}
DELIVERY_SOURCE_LABELS = {
    DeliverySource.PURCHASING: "Kế hoạch",
    DeliverySource.WAREHOUSE: "Ngoài kế hoạch",
}
RECEIPT_STATE_LABELS = {
    ReceiptState.WAITING: "Chờ nhận",
    ReceiptState.PARTIAL: "Nhận một phần",
    ReceiptState.FULL: "Đã nhận đủ",
}
PO_SYNC_MODE_LABELS = {
    PoSyncMode.NONE: "Không theo ĐMH",
    PoSyncMode.STOCK_SCREEN: "Kho lập theo ĐMH",
    PoSyncMode.RECEIVING: "Thủ kho ghi lần nhận",
    PoSyncMode.FROM_PO: "Từ ĐMH",
}
RECEIPT_DELTA_DIRECTION_LABELS = {
    ReceiptDeltaDirection.PO_TO_STOCK: "ĐMH sang sổ kho",
    ReceiptDeltaDirection.STOCK_TO_PO: "Sổ kho sang ĐMH",
}
RECEIPT_DELTA_CAUSE_LABELS = {
    ReceiptDeltaCause.PO_SAVE: "Lưu ĐMH",
    ReceiptDeltaCause.IMPORT: "Nhập liệu",
    ReceiptDeltaCause.REVERT: "Hoàn tác lô nhập liệu",
    ReceiptDeltaCause.REMAINDER: "Phần còn lại khi hủy phiếu tự sinh",
    ReceiptDeltaCause.DOC_PENDING: "Phiếu kho chưa ghi được vào ĐMH",
    ReceiptDeltaCause.BEFORE_LEDGER: "Trước bật sổ",
}
RECEIPT_DELTA_STATE_LABELS = {
    ReceiptDeltaState.PENDING: "Chờ",
    ReceiptDeltaState.DONE: "Xong",
    ReceiptDeltaState.SKIPPED: "Bỏ qua",
}


def _set(name: str, title: str, labels: dict) -> CodeSet:
    return register(CodeSet(name, title, [Code(str(int(k)), v, sort_order=int(k), key=k.name) for k, v in labels.items()]))


WAREHOUSE_TYPE_SET = _set("warehouse_type", "Loại kho", WAREHOUSE_TYPE_LABELS)
STOCK_DOC_TYPE_SET = _set("stock_doc_type", "Loại phiếu kho", STOCK_DOC_TYPE_LABELS)
STOCK_DOC_STATUS_SET = _set("stock_doc_status", "Trạng thái phiếu kho", STOCK_DOC_STATUS_LABELS)
STOCK_OWNER_SET = _set("stock_owner", "Chủ hàng", STOCK_OWNER_LABELS)
STOCK_SOURCE_TYPE_SET = _set("stock_source_type", "Chứng từ gốc của phiếu kho", STOCK_SOURCE_TYPE_LABELS)
STOCK_REPORT_GROUP_SET = _set("stock_report_group", "Nhóm báo cáo xuất nhập tồn", STOCK_REPORT_GROUP_LABELS)
STOCK_PERIOD_STATUS_SET = _set("stock_period_status", "Trạng thái sổ tháng", STOCK_PERIOD_STATUS_LABELS)
DELIVERY_SOURCE_SET = _set("delivery_source", "Nguồn lần giao của ĐMH", DELIVERY_SOURCE_LABELS)
RECEIPT_STATE_SET = _set("receipt_state", "Tình trạng nhận của ĐMH ở màn thủ kho", RECEIPT_STATE_LABELS)
PO_SYNC_MODE_SET = _set("po_sync_mode", "Phiếu kho theo ĐMH", PO_SYNC_MODE_LABELS)
RECEIPT_DELTA_DIRECTION_SET = _set("receipt_delta_direction", "Chiều phần chênh số nhận", RECEIPT_DELTA_DIRECTION_LABELS)
RECEIPT_DELTA_CAUSE_SET = _set("receipt_delta_cause", "Lý do phần chênh số nhận", RECEIPT_DELTA_CAUSE_LABELS)
RECEIPT_DELTA_STATE_SET = _set("receipt_delta_state", "Trạng thái phần chênh số nhận", RECEIPT_DELTA_STATE_LABELS)

#  Kho loại này không cho chọn ở yêu cầu mua hàng, đơn mua hàng: hàng mua không về kho trung chuyển.
NON_PURCHASING_WAREHOUSE_TYPES = frozenset({int(WarehouseType.TRANSIT)})
