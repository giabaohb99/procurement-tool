"""Đơn sản xuất: hộp nhận đơn của Điều phối thành phẩm (kế hoạch doc/plans/261207 P10, P11; tính năng SX-DH-21…36).

Mỗi đơn CRM gửi yêu cầu sản xuất sinh **một** đơn sản xuất, mã giữ quy tắc sổ điều phối `ITP` / `ATP` + ddmmyy + 2 số (chốt
07/12/2026). Hai trục trạng thái (học MISA): **xác nhận** (QLSX xác nhận và chọn NCC GC / từ chối có lý do) và **sản xuất**,
suy ra từ lệnh gia công con cộng cờ đặt tay *Đã lập đủ lệnh*.

**Con số gốc** của dòng: `qty_needed = qty_ordered + qty_sample − qty_reserved` (SL đặt + mẫu Lab − tạm giữ từ tồn). Mọi chứng
từ con lập từ phần còn lại (`qty_needed − qty_planned`) và cộng ngược lên đây.

Bảy nhóm kiểm điều kiện của QT04 bước 2 là bảng dòng `ProductionOrderCheck` (mỗi nhóm một dòng, dữ liệu riêng dạng JSON có
trần). **Đủ điều kiện = cả 7 nhóm Duyệt.** Liên kết YCMH sinh ra từ nhu cầu vật tư nằm ở `ProductionMaterialRequest`.
"""
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import JSON, BigInteger, Boolean, Date, DateTime, Integer, Numeric, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import AuditMixin, Base, SoftDeleteMixin


class ProductionOrder(Base, AuditMixin, SoftDeleteMixin):
    __tablename__ = "tab_production_order"

    code: Mapped[str] = mapped_column(String(30), unique=True)
    sales_order_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    sales_order_code: Mapped[str] = mapped_column(String(30), default="")
    customer_id: Mapped[int] = mapped_column(BigInteger, default=0)
    customer_name: Mapped[str] = mapped_column(String(255), default="")
    company_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)       # công ty sở hữu hàng / tồn
    department_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)    # phòng KD gửi đơn
    production_due: Mapped[date | None] = mapped_column(Date, nullable=True)         # ngày yêu cầu sẵn kho NCC
    received_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    confirm_status: Mapped[int] = mapped_column(SmallInteger, default=1, index=True)   # ProductionConfirmStatus
    production_status: Mapped[int] = mapped_column(SmallInteger, default=1, index=True)  # ProductionStatus
    all_orders_created: Mapped[bool] = mapped_column(Boolean, default=False)          # cờ *Đã lập đủ lệnh*
    supplier_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)       # NCC GC QLSX chọn khi xác nhận
    suggested_supplier_id: Mapped[int] = mapped_column(BigInteger, default=0)         # NCC KD đề xuất / mong muốn
    confirmed_by: Mapped[int] = mapped_column(BigInteger, default=0)
    confirmed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    reject_reason: Mapped[str] = mapped_column(String(500), default="")
    cancel_reason: Mapped[str] = mapped_column(String(500), default="")
    note: Mapped[str] = mapped_column(String(500), default="")
    #  Duyệt điều phối (một vòng, chốt 11/12/2026): Trưởng bộ phận sản xuất duyệt và giao chuyên viên điều phối từng dòng
    #  (`manager_*`); Admin sản xuất duyệt thay thì `admin_approved_*` cũng ghi chính người đó. `admin_note` là cột của luồng hai
    #  vòng 10/12, không còn ghi. Bảng kiểm các bên (QT5–QT9) và xác nhận gửi NCC chỉ mở sau khi đã duyệt.
    dispatch_status: Mapped[int] = mapped_column(SmallInteger, default=1, server_default="1", index=True)  # ProductionDispatchStatus
    admin_approved_by: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")
    admin_approved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    admin_note: Mapped[str] = mapped_column(String(500), default="", server_default="")
    manager_approved_by: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")
    manager_approved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    manager_note: Mapped[str] = mapped_column(String(500), default="", server_default="")
    #  Lần *Yêu cầu chỉnh sửa* gần nhất (C-06): Admin SX trả về Kinh doanh, hoặc QLSX trả về Admin SX. Giữ lại sau khi gửi lại
    #  để người duyệt kế tiếp đọc; mọi lượt đủ ở sổ vết quyết định.
    return_reason: Mapped[str] = mapped_column(String(500), default="", server_default="")
    returned_by: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")
    returned_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    resubmit_note: Mapped[str] = mapped_column(String(500), default="", server_default="")   # Kinh doanh trả lời khi gửi lại


class ProductionOrderLine(Base, AuditMixin):
    __tablename__ = "tab_production_order_line"

    order_id: Mapped[int] = mapped_column(BigInteger, index=True)
    sales_order_line_id: Mapped[int] = mapped_column(BigInteger, default=0)
    line_no: Mapped[int] = mapped_column(Integer, default=1)
    product_code: Mapped[str] = mapped_column(String(50), index=True)
    product_name: Mapped[str] = mapped_column(String(255), default="")
    unit: Mapped[str] = mapped_column(String(25), default="")
    qty_ordered: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)
    qty_sample: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)            # mẫu Lab (mặc định 2)
    qty_reserved: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)          # tạm giữ từ tồn thành phẩm
    reserve_warehouse_code: Mapped[str] = mapped_column(String(50), default="")
    reserve_released: Mapped[bool] = mapped_column(Boolean, default=False)            # đã nhận đủ / bỏ giữ
    qty_needed: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)            # = đặt + mẫu − giữ
    qty_planned: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)           # đã lập lệnh gia công
    qty_produced: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)          # NCC đã báo có hàng
    qty_stocked: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)           # đã nhập kho thành phẩm (đạt)
    sample_note: Mapped[str] = mapped_column(String(500), default="")
    #  Sổ điều phối theo dòng (sheet ĐIỀU PHỐI, 10/12/2026). Các lần sản xuất xong / đã nhận nằm ở dòng đơn hàng
    #  (`tab_sales_order_line_batch`), không chép lại ở đây.
    coordinator_employee_id: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0", index=True)  # NV điều phối
    actual_supplier_id: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")   # NCC sản xuất thực tế
    stage: Mapped[int] = mapped_column(SmallInteger, default=1, server_default="1")               # ProductionLineStage
    materials_ready_date: Mapped[date | None] = mapped_column(Date, nullable=True)               # NCC xác nhận đủ NVL
    qty_materials_ready: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0, server_default="0")  # SL TP đủ NVL
    supplier_ready_date: Mapped[date | None] = mapped_column(Date, nullable=True)                # ngày sẵn kho NCC (hẹn)
    plan_note: Mapped[str] = mapped_column(String(1000), default="", server_default="")          # diễn giải biến động KHSX
    invoice_status: Mapped[int] = mapped_column(SmallInteger, default=1, server_default="1")      # ReceiptInvoiceStatus
    qty_sent_to_supplier: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0, server_default="0")  # SL gửi đơn NCC
    receive_plan_date: Mapped[date | None] = mapped_column(Date, nullable=True)                   # kế hoạch ngày nhận
    receive_vehicle: Mapped[str] = mapped_column(String(255), default="", server_default="")     # xe + tài xế nhận
    lot_no: Mapped[str] = mapped_column(String(100), default="", server_default="")
    lot_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    stock_out_no: Mapped[str] = mapped_column(String(100), default="", server_default="")        # phiếu xuất kho
    btp_source: Mapped[int] = mapped_column(SmallInteger, default=1, server_default="1")          # BtpSource
    coordinator_note: Mapped[str] = mapped_column(String(1000), default="", server_default="")   # ghi chú của điều phối


class ProductionOrderCheck(Base, AuditMixin):
    __tablename__ = "tab_production_order_check"

    order_id: Mapped[int] = mapped_column(BigInteger, index=True)
    check_group: Mapped[int] = mapped_column(SmallInteger)                           # ProductionCheckGroup
    status: Mapped[int] = mapped_column(SmallInteger, default=1)                     # CheckStatus
    note: Mapped[str] = mapped_column(String(500), default="")
    data: Mapped[dict] = mapped_column(JSON, default=dict)                           # dữ liệu riêng của nhóm (trần 4 KB)
    checked_by: Mapped[int] = mapped_column(BigInteger, default=0)
    checked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class ProductionMaterialRequest(Base, AuditMixin):
    """Một dòng YCMH sinh từ nhu cầu vật tư của đơn sản xuất (theo dõi mua cho đơn — SX-DH-34, 35)."""

    __tablename__ = "tab_production_material_request"

    order_id: Mapped[int] = mapped_column(BigInteger, index=True)
    material_code: Mapped[str] = mapped_column(String(50), index=True)
    pr_id: Mapped[int] = mapped_column(BigInteger, index=True)
    pr_item_id: Mapped[int] = mapped_column(BigInteger, default=0)
    qty: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)


class SupplierProductionProfile(Base, AuditMixin):
    """Thông số sản xuất theo NCC GC (P12, SX-DH-39, 40, 45, 52): số ngày SX tham chiếu, dung sai, cờ đủ vật tư mới gửi đơn,
    cổng KCS trước nhập kho, kho tại NCC mặc định, ngày nghỉ."""

    __tablename__ = "tab_supplier_production_profile"

    supplier_id: Mapped[int] = mapped_column(BigInteger, unique=True)
    lead_days_own_materials: Mapped[int] = mapped_column(Integer, default=0)      # BTP + VTBB bên mình
    lead_days_supplier_btp: Mapped[int] = mapped_column(Integer, default=0)       # BTP do NCC, VTBB bên mình
    lead_days_all_supplier: Mapped[int] = mapped_column(Integer, default=0)       # tất cả do NCC
    tolerance_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=5)
    require_materials_before_send: Mapped[bool] = mapped_column(Boolean, default=False)
    qc_before_stock: Mapped[bool] = mapped_column(Boolean, default=True)
    #  Trừ vật tư tính theo thùng (nhãn thùng, thùng, thùng con) theo số thùng CHẴN đã làm, cộng dồn qua các lần báo có hàng
    #  (08/12/2026). Tắt = trừ đúng tỷ lệ (2.945 gói / 400 = 7,362 thùng).
    consume_whole_packs: Mapped[bool] = mapped_column(Boolean, default=False)
    warehouse_code: Mapped[str] = mapped_column(String(50), default="")           # kho tại NCC (nhận vật tư)
    holidays: Mapped[list] = mapped_column(JSON, default=list)                   # ["2026-12-31", ...]
    notice_days: Mapped[int] = mapped_column(Integer, default=0)                 # báo trước khi nhận hàng
    working_hours: Mapped[str] = mapped_column(String(100), default="")
    note: Mapped[str] = mapped_column(String(500), default="")


class ProductionCoordinatorAssignment(Base, AuditMixin):
    """Phân công chuyên viên điều phối theo NCC gia công (11/12/2026). Đơn KD gửi sang tự gán người chính (nghỉ thì người dự
    phòng) cho mọi dòng có NCC đó. Phòng phụ trách mặc định là phòng của người chính (phòng Sản xuất hiện tại). Lưu dòng phân công
    thì chép người chính vào `tab_supplier.coordinator_employee_id` để dòng đơn hàng KD đọc cùng một người."""

    __tablename__ = "tab_production_coordinator_assignment"

    supplier_id: Mapped[int] = mapped_column(BigInteger, unique=True)
    employee_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    backup_employee_id: Mapped[int] = mapped_column(BigInteger, default=0)
    department_id: Mapped[int] = mapped_column(BigInteger, default=0)
    note: Mapped[str] = mapped_column(String(500), default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
