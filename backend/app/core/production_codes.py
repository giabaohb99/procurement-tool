"""Bộ mã của Yêu cầu sản xuất và Đơn hàng sản xuất.

Thiết kế: `doc/erp/san-xuat/plans/261225-yeu-cau-va-don-hang-san-xuat/thiet-ke-du-lieu.md` mục 4. Thuần stdlib: `code_sets.py`
phải nạp được khi chạy `scripts/gen_status_ts.py`. Số đã cấp KHÔNG ĐỔI, KHÔNG TÁI DÙNG (luật R2). Trạng thái cách nhau 10 để
chen thêm được; thứ tự mã là thứ tự khi sắp theo trạng thái.
"""
from enum import IntEnum

from app.core.status_catalog import Code, CodeSet, register


class ProductionRequestStatus(IntEnum):
    """Trạng thái yêu cầu sản xuất — cột `tab_production_request.status`. 30, 40, 50 do máy chuyển."""

    DRAFT = 10          # nháp
    PENDING = 20        # chờ duyệt
    APPROVED = 30       # đã duyệt, chờ lên đơn
    IN_PROGRESS = 40    # đang thực hiện: đã có đơn
    COMPLETED = 50      # hoàn thành: mọi dòng hết số chờ lên đơn và mọi đơn chứa dòng đã đóng hoặc hủy (plan mục 5.2)
    RETURNED = 60       # bị trả lại
    CANCELLED = 70      # đã hủy


class ProductionRequestKind(IntEnum):
    """Loại yêu cầu của dòng — cột `tab_production_request_line.request_kind` (plan điều 59)."""

    NEW = 1             # Mới
    REWORK = 2          # Xử lý: xử lý lại hàng sự cố (sheet YÊU CẦU XỬ LÝ LẠI)


class RequestBlockedFlag(IntEnum):
    """Bit của cột `tab_production_request.blocked_mask`: các trạng thái đang vướng của đơn liên kết, cộng lại."""

    PAUSED = 1          # có đơn Tạm ngưng
    LEGAL = 2           # có đơn Bổ sung Pháp lý
    WAIT_PLAN = 4       # có đơn Chờ phương án


class ProductionOrderStatus(IntEnum):
    """18 trạng thái đơn hàng sản xuất theo sheet điều phối của phòng — cột `tab_production_order.status`."""

    NOT_SENT = 10           # Chưa gửi đơn (máy)
    LEGAL_SUPPLEMENT = 20   # Bổ sung Pháp lý (máy)
    NO_SCHEDULE = 30        # Chưa có lịch SX (máy)
    SCHEDULED = 40          # Đã có lịch SX (máy)
    WAIT_MATERIAL = 50      # Chờ nhập kho NL/BTP
    WIP = 60                # Thành phẩm dở dang
    READY_STOCK = 70        # Hàng sẵn kho
    RECEIVING = 80          # Đang nhận hàng (máy)
    WAIT_TEST = 90          # Đã lấy hàng, chờ kq test ngoại dạng
    WAIT_PLAN = 100         # Chờ phương án
    WAIT_INVOICE = 110      # Chờ lấy hoá đơn
    READY_DELIVERY = 120    # Đủ điều kiện giao hàng
    LABEL_CHECK = 130       # Kiểm tra nhãn
    LABEL_SIGN = 140        # Chờ Ký BB nhãn
    LEFTOVER_AT_PROCESSOR = 150  # TP lẻ tồn kho NCC
    PAUSED = 160            # Tạm ngưng
    COMPLETED = 170         # Hoàn thành (bấm Đóng đơn)
    CANCELLED = 180         # Hủy đơn (chỉ Quản lý sản xuất)


#  Sáu trạng thái máy tự đặt; mười hai trạng thái còn lại đặt tay.
AUTO_ORDER_STATUSES = frozenset({ProductionOrderStatus.NOT_SENT, ProductionOrderStatus.LEGAL_SUPPLEMENT,
                                 ProductionOrderStatus.NO_SCHEDULE, ProductionOrderStatus.SCHEDULED,
                                 ProductionOrderStatus.RECEIVING, ProductionOrderStatus.COMPLETED})
#  Trạng thái kết: đơn ở đây không tính vào số đã lên đơn (hủy) hoặc đã đóng.
CLOSED_ORDER_STATUSES = frozenset({ProductionOrderStatus.COMPLETED, ProductionOrderStatus.CANCELLED})


class ProductionApprovalState(IntEnum):
    """Tình trạng duyệt của đơn — cột `tab_production_order.approval_state`, máy ghi từ cầu nối duyệt."""

    NOT_SUBMITTED = 1   # chưa gửi duyệt (cả khi rút)
    APPROVING = 2       # đang duyệt
    APPROVED = 3        # đủ duyệt
    RETURNED = 4        # bị trả lại
    REJECTED = 5        # bị từ chối


class StatusChangeMode(IntEnum):
    """Ai đặt trạng thái đơn — `tab_production_order.status_mode` (1, 2) và `tab_production_status_log.mode` (1, 2, 3)."""

    AUTO = 1            # máy tự đặt
    MANUAL = 2          # đặt tay
    BACK_TO_AUTO = 3    # trả về tự động (chỉ ở nhật ký)


class ProductionReceiptKind(IntEnum):
    """Loại lần nhập — cột `tab_production_receipt.kind`. Để dành 6, 7 cho xuất xử lý, nhập sau xử lý."""

    FINISHED = 1        # nhập thành phẩm vào kho nơi gia công
    SAMPLE = 2          # nhập mẫu
    SURPLUS = 3         # nhập dư
    BRING_HOME = 4      # nhận về kho công ty (chuyển từ kho nơi gia công)
    RETURN = 5          # trả hàng: chuyển từ kho công ty về kho nơi gia công


class ProductionReceiptState(IntEnum):
    """Tình trạng lần nhập với sổ kho — cột `tab_production_receipt.state` (thiết kế mục 7)."""

    PENDING = 1         # chờ ghi sổ
    POSTED = 2          # khớp sổ
    REMOVED = 3         # đã gỡ khỏi sổ: lần nhập bị bỏ và phiếu đã hủy xong
    FAILED = 4          # ghi sổ lỗi, xem `sync_error`


class LabResult(IntEnum):
    """Kết quả test mẫu Lab — cột `tab_production_receipt.lab_result`."""

    NONE = 0            # chưa có
    PASSED = 1          # đạt
    FAILED = 2          # không đạt


class ProductionDeptStage(IntEnum):
    """Chặng duyệt của bộ phận — cột `tab_production_dept.stage`."""

    FIRST = 1           # duyệt trước (Pháp lý)
    PARALLEL = 2        # duyệt cùng lúc


class ProductionDeptStateSet(IntEnum):
    """Bộ giá trị trạng thái khối của bộ phận — cột `tab_production_dept.state_set`."""

    COMMON = 1          # bộ chung: `DeptCommonState`
    MATERIAL = 2        # bộ của Nguyên liệu: `DeptMaterialState`


class DeptCommonState(IntEnum):
    """Trạng thái khối của sáu bộ phận dùng bộ chung — `tab_production_order_dept_info.state`. 0 là chưa chọn."""

    UNSET = 0
    WAITING = 1         # Chờ duyệt
    OK = 2              # Duyệt
    CANCELLED = 3       # Hủy
    NOT_ENOUGH = 4      # Chưa đủ TT duyệt


class DeptMaterialState(IntEnum):
    """Trạng thái khối của bộ phận Nguyên liệu và bán thành phẩm — `tab_production_order_dept_info.state`. 0 là chưa chọn."""

    UNSET = 0
    IN_STOCK = 1        # Đủ tồn
    TRANSFER = 2        # Chuyển kho
    PURCHASE = 3        # Mua
    AT_PROCESSOR = 4    # Tồn NCC
    WAIT_BLEND = 5      # Chờ phối BTP


class DeptFieldType(IntEnum):
    """Kiểu ô bộ phận ghi — cột `tab_production_dept_field.data_type`."""

    TEXT = 1
    DATE = 2
    NUMBER = 3
    SELECT = 4


PRODUCTION_REQUEST_STATUS_LABELS = {
    ProductionRequestStatus.DRAFT: "Nháp",
    ProductionRequestStatus.PENDING: "Chờ duyệt",
    ProductionRequestStatus.APPROVED: "Đã duyệt, chờ lên đơn",
    ProductionRequestStatus.IN_PROGRESS: "Đang thực hiện",
    ProductionRequestStatus.COMPLETED: "Hoàn thành",
    ProductionRequestStatus.RETURNED: "Bị trả lại",
    ProductionRequestStatus.CANCELLED: "Đã hủy",
}
PRODUCTION_REQUEST_KIND_LABELS = {
    ProductionRequestKind.NEW: "Mới",
    ProductionRequestKind.REWORK: "Xử lý",
}
REQUEST_BLOCKED_FLAG_LABELS = {
    RequestBlockedFlag.PAUSED: "Tạm ngưng",
    RequestBlockedFlag.LEGAL: "Bổ sung Pháp lý",
    RequestBlockedFlag.WAIT_PLAN: "Chờ phương án",
}
PRODUCTION_ORDER_STATUS_LABELS = {
    ProductionOrderStatus.NOT_SENT: "Chưa gửi đơn",
    ProductionOrderStatus.LEGAL_SUPPLEMENT: "Bổ sung Pháp lý",
    ProductionOrderStatus.NO_SCHEDULE: "Chưa có lịch SX",
    ProductionOrderStatus.SCHEDULED: "Đã có lịch SX",
    ProductionOrderStatus.WAIT_MATERIAL: "Chờ nhập kho NL/BTP",
    ProductionOrderStatus.WIP: "Thành phẩm dở dang",
    ProductionOrderStatus.READY_STOCK: "Hàng sẵn kho",
    ProductionOrderStatus.RECEIVING: "Đang nhận hàng",
    ProductionOrderStatus.WAIT_TEST: "Đã lấy hàng, chờ kq test ngoại dạng",
    ProductionOrderStatus.WAIT_PLAN: "Chờ phương án",
    ProductionOrderStatus.WAIT_INVOICE: "Chờ lấy hoá đơn",
    ProductionOrderStatus.READY_DELIVERY: "Đủ điều kiện giao hàng",
    ProductionOrderStatus.LABEL_CHECK: "Kiểm tra nhãn",
    ProductionOrderStatus.LABEL_SIGN: "Chờ Ký BB nhãn",
    ProductionOrderStatus.LEFTOVER_AT_PROCESSOR: "TP lẻ tồn kho NCC",
    ProductionOrderStatus.PAUSED: "Tạm ngưng",
    ProductionOrderStatus.COMPLETED: "Hoàn thành",
    ProductionOrderStatus.CANCELLED: "Hủy đơn",
}
PRODUCTION_APPROVAL_STATE_LABELS = {
    ProductionApprovalState.NOT_SUBMITTED: "Chưa gửi duyệt",
    ProductionApprovalState.APPROVING: "Đang duyệt",
    ProductionApprovalState.APPROVED: "Đủ duyệt",
    ProductionApprovalState.RETURNED: "Bị trả lại",
    ProductionApprovalState.REJECTED: "Bị từ chối",
}
STATUS_CHANGE_MODE_LABELS = {
    StatusChangeMode.AUTO: "Máy tự đặt",
    StatusChangeMode.MANUAL: "Đặt tay",
    StatusChangeMode.BACK_TO_AUTO: "Trả về tự động",
}
PRODUCTION_RECEIPT_KIND_LABELS = {
    ProductionReceiptKind.FINISHED: "Nhập thành phẩm",
    ProductionReceiptKind.SAMPLE: "Nhập mẫu",
    ProductionReceiptKind.SURPLUS: "Nhập dư",
    ProductionReceiptKind.BRING_HOME: "Nhận về kho",
    ProductionReceiptKind.RETURN: "Trả hàng",
}
PRODUCTION_RECEIPT_STATE_LABELS = {
    ProductionReceiptState.PENDING: "Chờ ghi sổ",
    ProductionReceiptState.POSTED: "Khớp sổ",
    ProductionReceiptState.REMOVED: "Đã gỡ khỏi sổ",
    ProductionReceiptState.FAILED: "Ghi sổ lỗi",
}
LAB_RESULT_LABELS = {LabResult.NONE: "Chưa có", LabResult.PASSED: "Đạt", LabResult.FAILED: "Không đạt"}
PRODUCTION_DEPT_STAGE_LABELS = {ProductionDeptStage.FIRST: "Duyệt trước", ProductionDeptStage.PARALLEL: "Duyệt cùng lúc"}
PRODUCTION_DEPT_STATE_SET_LABELS = {ProductionDeptStateSet.COMMON: "Bộ chung",
                                    ProductionDeptStateSet.MATERIAL: "Bộ của Nguyên liệu"}
DEPT_COMMON_STATE_LABELS = {
    DeptCommonState.UNSET: "Chưa chọn",
    DeptCommonState.WAITING: "Chờ duyệt",
    DeptCommonState.OK: "Duyệt",
    DeptCommonState.CANCELLED: "Hủy",
    DeptCommonState.NOT_ENOUGH: "Chưa đủ TT duyệt",
}
DEPT_MATERIAL_STATE_LABELS = {
    DeptMaterialState.UNSET: "Chưa chọn",
    DeptMaterialState.IN_STOCK: "Đủ tồn",
    DeptMaterialState.TRANSFER: "Chuyển kho",
    DeptMaterialState.PURCHASE: "Mua",
    DeptMaterialState.AT_PROCESSOR: "Tồn NCC",
    DeptMaterialState.WAIT_BLEND: "Chờ phối BTP",
}
DEPT_FIELD_TYPE_LABELS = {DeptFieldType.TEXT: "Chữ", DeptFieldType.DATE: "Ngày", DeptFieldType.NUMBER: "Số",
                          DeptFieldType.SELECT: "Chọn"}
#  Bộ giá trị trạng thái khối theo `state_set` (khung ghi của bộ phận trả `state_options` từ đây).
DEPT_STATE_LABELS_BY_SET = {ProductionDeptStateSet.COMMON: DEPT_COMMON_STATE_LABELS,
                            ProductionDeptStateSet.MATERIAL: DEPT_MATERIAL_STATE_LABELS}


def _set(name: str, title: str, labels: dict, *, terminal: frozenset = frozenset()) -> CodeSet:
    return register(CodeSet(name, title, [Code(str(int(k)), v, sort_order=int(k), key=k.name, is_terminal=k in terminal)
                                          for k, v in labels.items()]))


PRODUCTION_REQUEST_STATUS_SET = _set(
    "production_request_status", "Trạng thái yêu cầu sản xuất", PRODUCTION_REQUEST_STATUS_LABELS,
    terminal=frozenset({ProductionRequestStatus.COMPLETED, ProductionRequestStatus.CANCELLED}))
PRODUCTION_REQUEST_KIND_SET = _set("production_request_kind", "Loại yêu cầu sản xuất", PRODUCTION_REQUEST_KIND_LABELS)
REQUEST_BLOCKED_FLAG_SET = _set("production_request_blocked", "Yêu cầu đang vướng", REQUEST_BLOCKED_FLAG_LABELS)
PRODUCTION_ORDER_STATUS_SET = _set("production_order_status", "Trạng thái đơn hàng sản xuất",
                                   PRODUCTION_ORDER_STATUS_LABELS, terminal=CLOSED_ORDER_STATUSES)
PRODUCTION_APPROVAL_STATE_SET = _set("production_approval_state", "Tình trạng duyệt đơn hàng sản xuất",
                                     PRODUCTION_APPROVAL_STATE_LABELS)
STATUS_CHANGE_MODE_SET = _set("production_status_mode", "Cách đặt trạng thái đơn", STATUS_CHANGE_MODE_LABELS)
PRODUCTION_RECEIPT_KIND_SET = _set("production_receipt_kind", "Loại lần nhập của đơn", PRODUCTION_RECEIPT_KIND_LABELS)
PRODUCTION_RECEIPT_STATE_SET = _set("production_receipt_state", "Tình trạng lần nhập với sổ kho",
                                    PRODUCTION_RECEIPT_STATE_LABELS)
LAB_RESULT_SET = _set("production_lab_result", "Kết quả test mẫu Lab", LAB_RESULT_LABELS)
PRODUCTION_DEPT_STAGE_SET = _set("production_dept_stage", "Chặng duyệt của bộ phận", PRODUCTION_DEPT_STAGE_LABELS)
PRODUCTION_DEPT_STATE_SET_SET = _set("production_dept_state_set", "Bộ trạng thái khối của bộ phận",
                                     PRODUCTION_DEPT_STATE_SET_LABELS)
DEPT_COMMON_STATE_SET = _set("production_dept_common_state", "Trạng thái khối bộ phận (bộ chung)",
                             DEPT_COMMON_STATE_LABELS)
DEPT_MATERIAL_STATE_SET = _set("production_dept_material_state", "Trạng thái khối Nguyên liệu",
                               DEPT_MATERIAL_STATE_LABELS)
DEPT_FIELD_TYPE_SET = _set("production_dept_field_type", "Kiểu ô bộ phận ghi", DEPT_FIELD_TYPE_LABELS)
