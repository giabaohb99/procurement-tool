"""Bộ mã của phần Kho cho Sản xuất gia công (bao-CR-810) — thiết kế ở `doc/erp/kho/tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md` mục 5.

Thuần stdlib: `code_sets.py` phải nạp được khi chạy `scripts/gen_status_ts.py`. Số đã cấp KHÔNG ĐỔI, KHÔNG TÁI DÙNG (luật R2).
Bộ `StockCondition` (tình trạng hàng) nằm ở `core/product_codes.py` vì phần Sản phẩm cũng dùng. Các bộ mã của giữ hàng (K2) và
đối chiếu, kiểm kê (K3) khai khi làm tới phần đó.
"""
from enum import IntEnum

from app.core.status_catalog import Code, CodeSet, register


class WarehouseType(IntEnum):
    """Loại địa điểm — cột `tab_warehouse.warehouse_type`. Luật đích (sau khi chạy script chuyển dữ liệu): loại đặt ở kho vật lý
    (cấp 1, `WarehouseLevel.SITE`), kho con chép loại của kho vật lý. Kho cũ chưa xếp (cấp 2 không cha) vẫn mang loại thật của nó.

    Mô hình ba cấp: `doc/erp/kho/plans/261212-mo-hinh-kho-va-man-chi-tiet/plan.md` mục 2. `TRANSIT` và `PORT` là hai kho hệ thống
    do máy tạo, không sửa, không xóa, không tạo tay.
    """

    UNSET = 0        # chưa phân loại (mọi kho có trước bao-CR-810)
    COMPANY = 1      # nhà máy của công ty
    PROCESSOR = 2    # nơi gia công: hàng của mình gửi ở nhà máy gia công
    TRADING = 3      # kho thương mại: kho thành phẩm để bán
    TRANSIT = 4      # Đang vận chuyển: hàng đã xuất khỏi kho đi, chưa nhận ở kho đến
    PORT = 5         # Kho cảng: hàng nhập khẩu đã nhận ở cảng, chưa chở về kho


class WarehouseLevel(IntEnum):
    """Cấp kho — cột `tab_warehouse.level` (plan mục 2.1). Chỉ cấp `SUB` có tồn và nhận phiếu."""

    TOTAL = 0        # Kho tổng: một dòng cho cả hệ thống, chỉ cộng số
    SITE = 1         # Kho vật lý: một địa điểm thật hoặc một kho hệ thống; cộng các kho con
    SUB = 2          # Kho con: một ngăn trong kho vật lý, mỗi kho con là một cột tồn


class SubWarehouseKind(IntEnum):
    """Loại kho con — cột `tab_warehouse.sub_kind` (plan mục 2.3). `NONE` cho kho tổng và kho vật lý."""

    NONE = 0         # không phải kho con
    USABLE = 1       # Dùng được: tính vào kho tổng, dùng được, có giá trị
    PENDING_QC = 2   # Chờ kiểm: tính vào kho tổng, chưa dùng được, có giá trị
    DEFECT = 3       # Lỗi: tính vào kho tổng, không dùng được, có giá trị
    HELD = 4         # Giữ hộ: hàng của người khác; không tính, không giá trị (chỉ số lượng)
    SCRAP = 5        # Chờ hủy: chờ tiêu hủy; không tính vào kho tổng, có giá trị (để biết giá trị mất)


class StockDocType(IntEnum):
    """Loại phiếu kho — quyết định tồn tăng hay giảm (loại nhập xuất chỉ là nhãn)."""

    RECEIPT = 1      # nhập
    ISSUE = 2        # xuất
    TRANSFER = 3     # chuyển
    ADJUSTMENT = 4   # điều chỉnh


class TransferKind(IntEnum):
    """Kiểu của phiếu chuyển — cột `tab_stock_doc.transfer_kind` (plan bản 0.5 mục 4.1, 05-man-hinh D15). Phiếu khác loại chuyển
    luôn là `NORMAL`. `INTERNAL` và `TO_DEFECT` chỉ trong cùng một kho vật lý (luật 32)."""

    NORMAL = 0       # chuyển thường: nháp, xác nhận như mọi phiếu
    INTERNAL = 1     # ghi nhận nội bộ: máy lập và xác nhận ngay, không duyệt, không in, không bắt lý do; danh sách ẩn mặc định
    TO_DEFECT = 2    # chuyển lỗi / hủy: đưa hàng vào kho con Lỗi hoặc Hủy; có số, bắt ghi lý do, in được
    SEND = 3         # phiếu gửi (phase-02 mục 4): giữa hai kho vật lý thường, hàng sang kho con Đang vận chuyển; máy đặt
    RECEIVE = 4      # phiếu nhận (phase-02 mục 4): ra khỏi Đang vận chuyển vào kho đến, chỉ lập bằng nút Nhận hàng; máy đặt


class TransitShortageAction(IntEnum):
    """Cách xử lý phần còn thiếu khi nhận hàng của phiếu gửi (phase-02 mục 8). Không lưu: tham số của đường *Nhận hàng*."""

    IN_TRANSIT = 1   # vẫn còn đang đi: không lập gì, phần đó ở lại Đang vận chuyển
    LOSS = 2         # hao hụt: máy lập phiếu xuất loại XUAT_HAO ở kho con Đang vận chuyển


class TransitState(IntEnum):
    """Trạng thái tính ra của phiếu gửi đã xác nhận (phase-02 mục 4). Không lưu: máy tính, trả kèm phiếu gửi."""

    IN_TRANSIT = 1   # còn ít nhất một dòng có số còn phải nhận lớn hơn 0
    RECEIVED = 2     # mọi dòng còn 0


class StockPrintTemplate(IntEnum):
    """Mẫu in phiếu kho (phase-02 mục 13.2). Không lưu: tham số `template` của trang in. Bộ số này KHÁC bộ số của tệp 04."""

    ISSUE_REQUEST = 1      # phiếu đề nghị xuất kho
    RECEIPT_REQUEST = 2    # phiếu đề nghị nhập kho
    TRANSFER_REQUEST = 3   # phiếu đề nghị chuyển kho
    EXPENSE_REQUEST = 4    # phiếu đề nghị đưa vào chi phí
    INTERNAL_SALE = 5      # phiếu đề nghị xuất bán hàng nội bộ
    TRANSIT_PAIR = 6       # bộ phiếu xuất kho và phiếu nhập kho (chuyển giữa hai kho vật lý)
    SCRAP_TRANSFER = 7     # phiếu chuyển hàng chờ hủy / hàng lỗi
    GENERIC = 8            # phiếu kho (mẫu chung)


class StockPrintCopyKind(IntEnum):
    """Bản nào của bộ hai tờ (mẫu 6, phase-02 mục 13.6). Không lưu: trường `copy_kind` của dữ liệu in; mẫu khác null."""

    ARCHIVE = 1        # bản lưu: in sau khi nhận, có số thực nhận
    IN_TRANSIT = 2     # bản đi đường: in trước khi nhận, cột nhận để trống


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
    PRODUCTION_ORDER = 8     # đơn hàng sản xuất (dòng phiếu trỏ lần nhập `tab_production_receipt`)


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
    KEEPER_FILL = 7     # thủ kho bấm Ghi vào sổ kho cho phần ĐMH đã nhận mà sổ kho chưa có (A1 19/12/2026)


class ReceiptDeltaState(IntEnum):
    PENDING = 1      # chờ
    DONE = 2         # xong
    SKIPPED = 3      # bỏ qua


class LotSource(IntEnum):
    """Ai chọn lô của dòng phiếu (08-lo-han-dung-so-seri mục 4.1). Máy chọn là luật TẠM, chờ câu 9.1 vòng 3."""
    NONE = 0         # chưa chọn
    USER = 1         # người chọn
    AUTO = 2         # máy chọn theo hạn dùng gần nhất


class StockSerialStatus(IntEnum):
    """Chỗ của một số seri trong sổ seri (08-lo-han-dung-so-seri mục 6.1). Sổ seri ghi theo phiếu, không ràng buộc."""
    IN_STOCK = 1     # trong kho
    OUT = 2          # đã ra khỏi kho
    NOT_IN = 3       # chưa nhập: seri của phiếu nhập đã hủy


WAREHOUSE_TYPE_LABELS = {
    WarehouseType.UNSET: "Chưa phân loại",
    WarehouseType.COMPANY: "Nhà máy",
    WarehouseType.PROCESSOR: "Nơi gia công",
    WarehouseType.TRADING: "Thương mại",
    WarehouseType.TRANSIT: "Đang vận chuyển",
    WarehouseType.PORT: "Kho cảng",
}

WAREHOUSE_LEVEL_LABELS = {
    WarehouseLevel.TOTAL: "Kho tổng",
    WarehouseLevel.SITE: "Kho vật lý",
    WarehouseLevel.SUB: "Ngăn",
}

SUB_WAREHOUSE_KIND_LABELS = {
    SubWarehouseKind.NONE: "Không phải ngăn",
    SubWarehouseKind.USABLE: "Dùng được",
    SubWarehouseKind.PENDING_QC: "Chờ kiểm",
    SubWarehouseKind.DEFECT: "Lỗi",
    SubWarehouseKind.HELD: "Giữ hộ",
    SubWarehouseKind.SCRAP: "Chờ hủy",   # plan 261216 rút gọn kho con, bản phác duyệt 16/12/2026 (trước: Hủy)
}
STOCK_DOC_TYPE_LABELS = {
    StockDocType.RECEIPT: "Phiếu nhập",
    StockDocType.ISSUE: "Phiếu xuất",
    StockDocType.TRANSFER: "Phiếu chuyển",
    StockDocType.ADJUSTMENT: "Phiếu điều chỉnh",
}
TRANSFER_KIND_LABELS = {
    TransferKind.NORMAL: "Chuyển thường",
    TransferKind.INTERNAL: "Ghi nhận nội bộ",
    TransferKind.TO_DEFECT: "Chuyển lỗi / hủy",
    TransferKind.SEND: "Gửi đi (hai bước)",
    TransferKind.RECEIVE: "Nhận chuyển tới",
}
TRANSIT_SHORTAGE_ACTION_LABELS = {
    TransitShortageAction.IN_TRANSIT: "Vẫn còn đang đi",
    TransitShortageAction.LOSS: "Hao hụt",
}
TRANSIT_STATE_LABELS = {
    TransitState.IN_TRANSIT: "Đang vận chuyển",
    TransitState.RECEIVED: "Đã nhận đủ",
}
STOCK_PRINT_TEMPLATE_LABELS = {
    StockPrintTemplate.ISSUE_REQUEST: "Phiếu đề nghị xuất kho",
    StockPrintTemplate.RECEIPT_REQUEST: "Phiếu đề nghị nhập kho",
    StockPrintTemplate.TRANSFER_REQUEST: "Phiếu đề nghị chuyển kho",
    StockPrintTemplate.EXPENSE_REQUEST: "Phiếu đề nghị đưa vào chi phí",
    StockPrintTemplate.INTERNAL_SALE: "Phiếu đề nghị xuất bán hàng nội bộ",
    StockPrintTemplate.TRANSIT_PAIR: "Bộ phiếu xuất kho và phiếu nhập kho",
    StockPrintTemplate.SCRAP_TRANSFER: "Phiếu chuyển hàng chờ hủy / hàng lỗi",
    StockPrintTemplate.GENERIC: "Phiếu kho (mẫu chung)",
}
STOCK_PRINT_COPY_KIND_LABELS = {
    StockPrintCopyKind.ARCHIVE: "Bản lưu",
    StockPrintCopyKind.IN_TRANSIT: "Bản đi đường",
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
    StockSourceType.PRODUCTION_ORDER: "Đơn hàng sản xuất",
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
    ReceiptDeltaCause.KEEPER_FILL: "Thủ kho ghi bù vào sổ",
}
RECEIPT_DELTA_STATE_LABELS = {
    ReceiptDeltaState.PENDING: "Chờ",
    ReceiptDeltaState.DONE: "Xong",
    ReceiptDeltaState.SKIPPED: "Bỏ qua",
}
LOT_SOURCE_LABELS = {
    LotSource.NONE: "Chưa chọn",
    LotSource.USER: "Người chọn",
    LotSource.AUTO: "Máy chọn",
}
STOCK_SERIAL_STATUS_LABELS = {
    StockSerialStatus.IN_STOCK: "Trong kho",
    StockSerialStatus.OUT: "Đã ra khỏi kho",
    StockSerialStatus.NOT_IN: "Chưa nhập",
}


def _set(name: str, title: str, labels: dict) -> CodeSet:
    return register(CodeSet(name, title, [Code(str(int(k)), v, sort_order=int(k), key=k.name) for k, v in labels.items()]))


WAREHOUSE_TYPE_SET = _set("warehouse_type", "Loại địa điểm của kho", WAREHOUSE_TYPE_LABELS)
WAREHOUSE_LEVEL_SET = _set("warehouse_level", "Cấp kho", WAREHOUSE_LEVEL_LABELS)
SUB_WAREHOUSE_KIND_SET = _set("sub_warehouse_kind", "Loại ngăn", SUB_WAREHOUSE_KIND_LABELS)
STOCK_DOC_TYPE_SET = _set("stock_doc_type", "Loại phiếu kho", STOCK_DOC_TYPE_LABELS)
TRANSFER_KIND_SET = _set("transfer_kind", "Kiểu phiếu chuyển", TRANSFER_KIND_LABELS)
TRANSIT_SHORTAGE_ACTION_SET = _set("transit_shortage_action", "Cách xử lý phần còn thiếu khi nhận hàng",
                                   TRANSIT_SHORTAGE_ACTION_LABELS)
TRANSIT_STATE_SET = _set("transit_state", "Trạng thái chuyến của phiếu gửi", TRANSIT_STATE_LABELS)
STOCK_PRINT_TEMPLATE_SET = _set("stock_print_template", "Mẫu in phiếu kho", STOCK_PRINT_TEMPLATE_LABELS)
STOCK_PRINT_COPY_KIND_SET = _set("stock_print_copy_kind", "Bản của bộ hai tờ khi in", STOCK_PRINT_COPY_KIND_LABELS)
STOCK_DOC_STATUS_SET = _set("stock_doc_status", "Trạng thái phiếu kho", STOCK_DOC_STATUS_LABELS)
STOCK_OWNER_SET = _set("stock_owner", "Chủ hàng", STOCK_OWNER_LABELS)
STOCK_SOURCE_TYPE_SET = _set("stock_source_type", "Chứng từ gốc của phiếu kho", STOCK_SOURCE_TYPE_LABELS)
STOCK_REPORT_GROUP_SET = _set("stock_report_group", "Nhóm báo cáo xuất nhập tồn", STOCK_REPORT_GROUP_LABELS)
STOCK_PERIOD_STATUS_SET = _set("stock_period_status", "Trạng thái sổ tháng", STOCK_PERIOD_STATUS_LABELS)
DELIVERY_SOURCE_SET = _set("delivery_source", "Nguồn lần giao của ĐMH", DELIVERY_SOURCE_LABELS)
RECEIPT_STATE_SET = _set("receipt_state", "Tiến độ nhận của ĐMH ở màn thủ kho", RECEIPT_STATE_LABELS)
PO_SYNC_MODE_SET = _set("po_sync_mode", "Phiếu kho theo ĐMH", PO_SYNC_MODE_LABELS)
RECEIPT_DELTA_DIRECTION_SET = _set("receipt_delta_direction", "Chiều phần chênh số nhận", RECEIPT_DELTA_DIRECTION_LABELS)
RECEIPT_DELTA_CAUSE_SET = _set("receipt_delta_cause", "Lý do phần chênh số nhận", RECEIPT_DELTA_CAUSE_LABELS)
RECEIPT_DELTA_STATE_SET = _set("receipt_delta_state", "Trạng thái phần chênh số nhận", RECEIPT_DELTA_STATE_LABELS)
LOT_SOURCE_SET = _set("lot_source", "Nguồn lô của dòng phiếu", LOT_SOURCE_LABELS)
STOCK_SERIAL_STATUS_SET = _set("stock_serial_status", "Trạng thái số seri", STOCK_SERIAL_STATUS_LABELS)

#  Kho loại này không cho chọn ở yêu cầu mua hàng, đơn mua hàng. Plan mục 4.4: ô chọn chỉ hiện kho vật lý; hàng nhập khẩu
#  nhận ở Kho cảng là việc của bước NHẬN (thủ kho đổi kho con lúc nhận), ĐMH vẫn mang kho đích (plan 4.6).
NON_PURCHASING_WAREHOUSE_TYPES = frozenset({int(WarehouseType.TRANSIT), int(WarehouseType.PORT)})

#  Hai kho hệ thống (cấp 1), máy tạo ở migration `stock815`: không sửa, không xóa.
SYSTEM_SITE_TYPES = frozenset({int(WarehouseType.TRANSIT), int(WarehouseType.PORT)})
#  Loại địa điểm người dùng chọn được khi tạo kho vật lý.
USER_SITE_TYPES = (WarehouseType.COMPANY, WarehouseType.PROCESSOR, WarehouseType.TRADING)

#  Luật số theo loại kho con (plan mục 3): tính vào *Tồn tại kho* và kho tổng / có giá trị / dùng được.
SUB_KIND_COUNTED = frozenset({int(SubWarehouseKind.USABLE), int(SubWarehouseKind.PENDING_QC), int(SubWarehouseKind.DEFECT)})
SUB_KIND_VALUED = SUB_KIND_COUNTED | {int(SubWarehouseKind.SCRAP)}
SUB_KIND_USABLE = frozenset({int(SubWarehouseKind.USABLE)})
#  Kho con đến thuộc loại này thì phiếu chuyển cùng kho vật lý phải là *chuyển lỗi / hủy* (plan bản 0.5 mục 4.1).
SUB_KIND_TO_DEFECT = frozenset({int(SubWarehouseKind.DEFECT), int(SubWarehouseKind.SCRAP)})

#  Mã cố định của ba dòng máy tạo (migration `stock815`) và hậu tố gợi ý mã kho con (plan mục 2.4).
TOTAL_WAREHOUSE_CODE = "KHOTONG"
TRANSIT_SITE_CODE = "VANCHUYEN"
PORT_SITE_CODE = "KHOCANG"
SUB_CODE_SUFFIX = {
    SubWarehouseKind.PENDING_QC: "Q",
    SubWarehouseKind.DEFECT: "L",
    SubWarehouseKind.SCRAP: "H",
    SubWarehouseKind.HELD: "G",
}

#  Mẫu kho con máy tạo khi lập một kho vật lý (plan 261216 rút gọn kho con mục 2.2): (tên, loại). Mỗi kho vật lý đúng MỘT ngăn
#  Dùng được (máy luôn tạo, đứng đầu, màn không hiện); hàng mọi loại mã nằm chung, phân biệt bằng Loại mã của mã hàng. Không còn
#  ngăn Chờ kiểm. Người dùng thêm, đổi tên, tắt các ngăn Lỗi, Hủy, Giữ hộ sau.
USABLE_SUB_NAME = "Dùng được"
SUB_TEMPLATES: dict[int, tuple[tuple[str, SubWarehouseKind], ...]] = {
    int(WarehouseType.COMPANY): (
        (USABLE_SUB_NAME, SubWarehouseKind.USABLE), ("Lỗi", SubWarehouseKind.DEFECT), ("Chờ hủy", SubWarehouseKind.SCRAP),
    ),
    int(WarehouseType.PROCESSOR): (
        (USABLE_SUB_NAME, SubWarehouseKind.USABLE), ("Lỗi", SubWarehouseKind.DEFECT), ("Chờ hủy", SubWarehouseKind.SCRAP),
        ("Giữ hộ", SubWarehouseKind.HELD),
    ),
    int(WarehouseType.TRADING): (
        (USABLE_SUB_NAME, SubWarehouseKind.USABLE), ("Hàng khách trả lỗi", SubWarehouseKind.DEFECT),
        ("Chờ hủy", SubWarehouseKind.SCRAP),
    ),
}
