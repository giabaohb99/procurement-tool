"""Bộ mã của chuỗi Đơn hàng (CRM) → điều phối sản xuất gia công (kế hoạch doc/plans/261207, tính năng SX-DH).

Thuần stdlib: `code_sets.py` phải nạp được khi chạy `scripts/gen_status_ts.py`. Số đã cấp KHÔNG ĐỔI, KHÔNG TÁI DÙNG (luật R2).
Thứ tự hiển thị / xếp theo dòng đời đi theo thứ tự khai trong từ điển nhãn (`sort_order`), không theo số mã.
"""
from enum import IntEnum

from app.core.status_catalog import Code, CodeSet, register


# ── Khách hàng (P8) ────────────────────────────────────────────────────────────

class CustomerType(IntEnum):
    """Loại khách — `tab_customer.customer_type`."""

    ORGANIZATION = 1
    PERSON = 2


class CustomerGroup(IntEnum):
    """Nhóm khách — `tab_customer.customer_group`. Chốt 07/12/2026: khách ngoài và thương hiệu nội bộ đi cùng một luồng."""

    AGENT = 1
    CHAIN = 2
    RETAIL = 3
    INTERNAL = 4      # thương hiệu / công ty trong tập đoàn đặt hàng (nối `internal_company_id`)
    OTHER = 5


# ── Đơn hàng (P9) ─────────────────────────────────────────────────────────────

class SalesOrderStatus(IntEnum):
    """Trạng thái đơn hàng — `tab_sales_order.status`. Nháp → Chờ duyệt → Đã duyệt → Đang thực hiện → Hoàn thành."""

    DRAFT = 1
    PENDING = 2
    RETURNED = 3
    APPROVED = 4
    IN_PROGRESS = 5
    COMPLETED = 6
    CANCELLED = 7


class SalesOrderType(IntEnum):
    """Loại đơn hàng — `tab_sales_order.order_type` (ô *Loại đơn hàng* trên màn MISA)."""

    NEW = 1
    REPEAT = 2
    EXCHANGE = 3
    SAMPLE = 4


class PaymentTerm(IntEnum):
    """Loại điều khoản thanh toán — `tab_sales_order.payment_term`."""

    IMMEDIATE = 1
    CREDIT = 2
    DEPOSIT = 3


class ProductionRequestStatus(IntEnum):
    """Tình trạng xác nhận sản xuất trên đơn CRM — `tab_sales_order.production_request_status` (MISA: Chưa gửi → Chưa xác nhận)."""

    NOT_SENT = 1
    UNCONFIRMED = 2
    CONFIRMED = 3
    REJECTED = 4
    CANCELLED = 5


class ProductionStatus(IntEnum):
    """Tình trạng sản xuất — suy ra từ lệnh gia công con (`tab_production_order.production_status`, chép sang đơn CRM)."""

    NOT_STARTED = 1
    IN_PROGRESS = 2
    PAUSED = 3
    DONE = 4


# ── Đơn sản xuất (P10, P11) ────────────────────────────────────────────────────

class ProductionConfirmStatus(IntEnum):
    """Trục xác nhận của đơn sản xuất — `tab_production_order.confirm_status`."""

    UNCONFIRMED = 1
    CONFIRMED = 2
    REJECTED = 3
    CANCELLED = 4


class ProductionDispatchStatus(IntEnum):
    """Duyệt điều phối đơn sản xuất — `tab_production_order.dispatch_status`. MỘT vòng duyệt (người chủ chốt 11/12/2026): đơn KD
    gửi sang tự gán chuyên viên điều phối theo bảng phân công → Trưởng bộ phận sản xuất duyệt (Admin sản xuất duyệt thay được)
    → đã giao điều phối. *Yêu cầu chỉnh sửa* trả đơn về Kinh doanh (RETURNED, Kinh doanh *Gửi lại*)."""

    PENDING_APPROVAL = 1
    RETIRED_PENDING_MANAGER = 2   # bước QLSX của luồng hai vòng 10/12/2026 — bỏ 11/12/2026, KHÔNG tái dùng số 2
    ASSIGNED = 3
    RETURNED = 4


class ProductionLineStage(IntEnum):
    """Trạng thái đơn của một dòng trên sổ điều phối (cột *Trạng thái đơn* sheet ĐIỀU PHỐI) — `tab_production_order_line.stage`."""

    PROCESSING = 1
    WAITING_PLAN = 2
    SENT_TO_SUPPLIER = 3
    WIP = 4
    READY_AT_SUPPLIER = 5
    WAITING_INVOICE = 6
    DONE = 7
    CANCELLED = 8


class ReceiptInvoiceStatus(IntEnum):
    """Trạng thái hóa đơn nhận hàng của một dòng (cột *TRẠNG THÁI HOÁ ĐƠN NHẬN HÀNG*) — `tab_production_order_line.invoice_status`."""

    NONE = 1
    READY_TO_RECEIVE = 2
    WAITING_INVOICE = 3
    INVOICED = 4


class BtpSource(IntEnum):
    """Nguồn BTP ruột của dòng (cột *Ghi chú BTP*: BTP Dego / BTP NCC) — `tab_production_order_line.btp_source`."""

    UNKNOWN = 1
    DEGO = 2
    SUPPLIER = 3


class ProductionCheckGroup(IntEnum):
    """Bảy nhóm kiểm điều kiện đơn của QT04 bước 2 — `tab_production_order_check.check_group`."""

    NL_BTP = 1
    VTBB = 2
    COST = 3
    LEGAL = 4
    INCIDENT = 5
    QLDL = 6
    QLSX = 7


class CheckStatus(IntEnum):
    """Kết quả một nhóm kiểm — `tab_production_order_check.status`."""

    PENDING = 1
    PASSED = 2
    FAILED = 3


class SupplySource(IntEnum):
    """Bên cung ứng một dòng vật tư — chỉ dòng công ty cấp mới tính vào nhu cầu mua."""

    COMPANY = 1
    SUPPLIER = 2
    CUSTOMER = 3


# ── Lệnh gia công (P13, P14) ───────────────────────────────────────────────────

class OutsourceOrderStatus(IntEnum):
    """Bảy trạng thái điều phối chốt họp 07/10 (sổ ĐIỀU PHỐI) — `tab_outsource_order.status`."""

    NOT_SENT = 1
    NO_SCHEDULE = 2
    IN_PRODUCTION = 3
    READY = 4
    DONE = 5
    CANCELLED = 6
    PAUSED = 7


class OutsourceOrderKind(IntEnum):
    """Loại đơn — thường / gấp (cờ gấp của báo cáo điều phối)."""

    NORMAL = 1
    URGENT = 2


class OutsourceOrderSource(IntEnum):
    """Nguồn lập lệnh: từ đơn sản xuất, hay lệnh *Khác* (mẫu, R&D, sản xuất bù sau sự cố) như LSX khác của MISA."""

    FROM_ORDER = 1
    OTHER = 2


class Priority(IntEnum):
    LOW = 1
    MEDIUM = 2
    HIGH = 3


class OutputTolerance(IntEnum):
    """So sản lượng NCC làm với số gửi theo dung sai (mặc định 5 %)."""

    SHORT = 1
    OK = 2
    OVER = 3


# ── Kiểm tra chất lượng (P15) ──────────────────────────────────────────────────

class QcKind(IntEnum):
    KCS = 1     # kho kiểm khi nhận hàng: phụ kiện, ngoại dạng, chứng từ, số đạt / không đạt
    LAB = 2     # mẫu gửi Lab: ngoại dạng, màu, trọng lượng, thể tích, hàm lượng


class QcStatus(IntEnum):
    NOT_STARTED = 1
    IN_PROGRESS = 2
    DONE = 3


class QcConclusion(IntEnum):
    PASS = 1
    FAIL = 2



# ── Định mức thành phẩm (BĐM, kế hoạch 261207 đợt 08/12/2026) ────────────────────

class FinishedBomRole(IntEnum):
    """Vai trò một dòng của BĐM thành phẩm — `tab_finished_bom_line.role`."""

    BTP = 1            # bán thành phẩm ruột
    CONTAINER = 2      # chai / túi / xô / can
    CAP = 3
    LABEL = 4          # nhãn chai, túi in sẵn nhãn
    CARTON_LABEL = 5   # nhãn dán thùng
    CARTON = 6
    BOX = 7            # thùng con / hộp
    OTHER = 8          # cốc đong, seal, tem...


class FinishedBomStatus(IntEnum):
    """Trạng thái BĐM thành phẩm — sửa bản đã duyệt thì về nháp, phải duyệt lại mới dùng cho lệnh gia công."""

    DRAFT = 1
    APPROVED = 2


LABELS: dict[str, tuple[str, dict]] = {
    "customer_type": ("Loại khách hàng", {CustomerType.ORGANIZATION: "Tổ chức", CustomerType.PERSON: "Cá nhân"}),
    "customer_group": ("Nhóm khách hàng", {
        CustomerGroup.AGENT: "Đại lý", CustomerGroup.CHAIN: "Chuỗi / siêu thị", CustomerGroup.RETAIL: "Khách lẻ",
        CustomerGroup.INTERNAL: "Nội bộ tập đoàn", CustomerGroup.OTHER: "Khác"}),
    "sales_order_status": ("Trạng thái đơn hàng", {
        SalesOrderStatus.DRAFT: "Nháp", SalesOrderStatus.PENDING: "Chờ duyệt", SalesOrderStatus.RETURNED: "Trả lại",
        SalesOrderStatus.APPROVED: "Đã duyệt", SalesOrderStatus.IN_PROGRESS: "Đang thực hiện",
        SalesOrderStatus.COMPLETED: "Hoàn thành", SalesOrderStatus.CANCELLED: "Đã hủy"}),
    "sales_order_type": ("Loại đơn hàng", {
        SalesOrderType.NEW: "Bán mới", SalesOrderType.REPEAT: "Bổ sung / lặp lại", SalesOrderType.EXCHANGE: "Đổi trả",
        SalesOrderType.SAMPLE: "Hàng mẫu"}),
    "payment_term": ("Loại điều khoản thanh toán", {
        PaymentTerm.IMMEDIATE: "Thanh toán ngay", PaymentTerm.CREDIT: "Công nợ theo ngày", PaymentTerm.DEPOSIT: "Đặt cọc"}),
    "production_request_status": ("Tình trạng xác nhận sản xuất", {
        ProductionRequestStatus.NOT_SENT: "Chưa gửi", ProductionRequestStatus.UNCONFIRMED: "Chưa xác nhận",
        ProductionRequestStatus.CONFIRMED: "Đã xác nhận", ProductionRequestStatus.REJECTED: "Từ chối",
        ProductionRequestStatus.CANCELLED: "Đã hủy"}),
    "production_status": ("Tình trạng sản xuất", {
        ProductionStatus.NOT_STARTED: "Chưa sản xuất", ProductionStatus.IN_PROGRESS: "Đang sản xuất",
        ProductionStatus.PAUSED: "Tạm dừng", ProductionStatus.DONE: "Đã hoàn thành"}),
    "production_confirm_status": ("Xác nhận đơn sản xuất", {
        ProductionConfirmStatus.UNCONFIRMED: "Chưa xác nhận", ProductionConfirmStatus.CONFIRMED: "Đã xác nhận",
        ProductionConfirmStatus.REJECTED: "Từ chối", ProductionConfirmStatus.CANCELLED: "Đã hủy"}),
    "production_dispatch_status": ("Duyệt điều phối đơn sản xuất", {
        ProductionDispatchStatus.RETURNED: "Trả Kinh doanh chỉnh sửa",
        ProductionDispatchStatus.PENDING_APPROVAL: "Chờ TBP sản xuất duyệt",
        ProductionDispatchStatus.ASSIGNED: "Đã duyệt, đã giao điều phối"}),
    "production_line_stage": ("Trạng thái dòng điều phối", {
        ProductionLineStage.PROCESSING: "Đang xử lý", ProductionLineStage.WAITING_PLAN: "Chờ phương án",
        ProductionLineStage.SENT_TO_SUPPLIER: "Đã gửi đơn NCC", ProductionLineStage.WIP: "Thành phẩm dở dang",
        ProductionLineStage.READY_AT_SUPPLIER: "Hàng sẵn kho", ProductionLineStage.WAITING_INVOICE: "Chờ lấy hóa đơn",
        ProductionLineStage.DONE: "Hoàn thành", ProductionLineStage.CANCELLED: "Hủy đơn"}),
    "receipt_invoice_status": ("Trạng thái hóa đơn nhận hàng", {
        ReceiptInvoiceStatus.NONE: "Chưa có", ReceiptInvoiceStatus.READY_TO_RECEIVE: "Đủ điều kiện nhận hàng",
        ReceiptInvoiceStatus.WAITING_INVOICE: "Chờ lấy hóa đơn", ReceiptInvoiceStatus.INVOICED: "Đã có hóa đơn"}),
    "btp_source": ("Nguồn BTP ruột", {
        BtpSource.UNKNOWN: "Chưa rõ", BtpSource.DEGO: "BTP Dego", BtpSource.SUPPLIER: "BTP NCC"}),
    "production_check_group": ("Nhóm kiểm điều kiện đơn", {
        ProductionCheckGroup.NL_BTP: "NL / BTP", ProductionCheckGroup.VTBB: "VTBB", ProductionCheckGroup.COST: "Giá vốn",
        ProductionCheckGroup.LEGAL: "Pháp lý", ProductionCheckGroup.INCIDENT: "Sự cố", ProductionCheckGroup.QLDL: "QLDL",
        ProductionCheckGroup.QLSX: "QLSX"}),
    "check_status": ("Kết quả kiểm", {
        CheckStatus.PENDING: "Chưa kiểm", CheckStatus.PASSED: "Duyệt", CheckStatus.FAILED: "Không đạt"}),
    "supply_source": ("Bên cung ứng", {
        SupplySource.COMPANY: "Công ty cấp", SupplySource.SUPPLIER: "NCC tự lo", SupplySource.CUSTOMER: "Khách mang qua"}),
    "outsource_order_status": ("Trạng thái lệnh gia công", {
        OutsourceOrderStatus.NOT_SENT: "Chưa gửi đơn", OutsourceOrderStatus.NO_SCHEDULE: "Chưa có lịch SX",
        OutsourceOrderStatus.IN_PRODUCTION: "Đang SX", OutsourceOrderStatus.READY: "Đủ điều kiện nhận hàng",
        OutsourceOrderStatus.DONE: "Hoàn thành", OutsourceOrderStatus.PAUSED: "Tạm ngưng",
        OutsourceOrderStatus.CANCELLED: "Hủy đơn"}),
    "outsource_order_kind": ("Loại đơn gia công", {OutsourceOrderKind.NORMAL: "Thường", OutsourceOrderKind.URGENT: "Gấp"}),
    "outsource_order_source": ("Nguồn lệnh gia công", {
        OutsourceOrderSource.FROM_ORDER: "Theo đơn sản xuất", OutsourceOrderSource.OTHER: "Khác (mẫu, R&D, bù)"}),
    "priority": ("Mức ưu tiên", {Priority.LOW: "Thấp", Priority.MEDIUM: "Vừa", Priority.HIGH: "Cao"}),
    "output_tolerance": ("So sản lượng với số gửi", {
        OutputTolerance.SHORT: "Thiếu", OutputTolerance.OK: "Đủ", OutputTolerance.OVER: "Dư"}),
    "qc_kind": ("Loại kiểm tra chất lượng", {QcKind.KCS: "KCS kho nhận hàng", QcKind.LAB: "Kiểm mẫu Lab"}),
    "qc_status": ("Trạng thái kiểm tra chất lượng", {
        QcStatus.NOT_STARTED: "Chưa thực hiện", QcStatus.IN_PROGRESS: "Đang thực hiện", QcStatus.DONE: "Đã hoàn thành"}),
    "qc_conclusion": ("Kết luận kiểm tra", {QcConclusion.PASS: "Đạt", QcConclusion.FAIL: "Không đạt"}),
    "finished_bom_role": ("Vai trò dòng định mức thành phẩm", {
        FinishedBomRole.BTP: "BTP ruột", FinishedBomRole.CONTAINER: "Chai / túi / xô", FinishedBomRole.CAP: "Nắp",
        FinishedBomRole.LABEL: "Nhãn / túi in", FinishedBomRole.CARTON_LABEL: "Nhãn thùng", FinishedBomRole.CARTON: "Thùng",
        FinishedBomRole.BOX: "Thùng con / hộp", FinishedBomRole.OTHER: "Vật tư khác"}),
    "finished_bom_status": ("Trạng thái định mức thành phẩm", {
        FinishedBomStatus.DRAFT: "Nháp", FinishedBomStatus.APPROVED: "Đã duyệt"}),
}


def label_of(set_name: str, value: int) -> str:
    """Nhãn tiếng Việt của một mã (rỗng nếu mã lạ) — serializer dùng để trả số kèm nhãn."""
    for k, v in LABELS[set_name][1].items():
        if int(k) == int(value or 0):
            return v
    return ""


for _name, (_title, _labels) in LABELS.items():
    register(CodeSet(_name, _title, [Code(str(int(k)), v, sort_order=i, key=k.name)
                                     for i, (k, v) in enumerate(_labels.items(), start=1)]))
