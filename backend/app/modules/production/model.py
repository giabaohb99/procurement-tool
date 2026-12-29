"""Yêu cầu sản xuất và Đơn hàng sản xuất — chín bảng `tab_production_*`.

Thiết kế: `doc/erp/san-xuat/plans/261225-yeu-cau-va-don-hang-san-xuat/thiet-ke-du-lieu.md` (bản 0.2). Bộ mã ở
`app/core/production_codes.py`. Cột nối là khóa ngoài thật, trống là `NULL` (không phải 0); id nhân sự cũng có khóa ngoài
(`tab_employee`, xóa thì chặn). Các cột *máy cộng* chỉ được ghi bởi hàm tính lại của phân hệ, không nhận từ API.
"""
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (JSON, BigInteger, Boolean, Date, DateTime, ForeignKey, Index, Integer, Numeric, SmallInteger,
                        String, UniqueConstraint, text)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import AuditMixin, Base, SoftDeleteMixin
from app.core.production_codes import (ProductionApprovalState, ProductionOrderStatus, ProductionReceiptState,
                                       ProductionRequestStatus, StatusChangeMode)

QTY = Numeric(18, 3)        # số lượng
UNIT_PRICE = Numeric(18, 4)  # đơn giá
MONEY = Numeric(18, 2)      # tiền
ZERO = Decimal("0")


def _fk(target: str, *, nullable: bool = False, ondelete: str = "RESTRICT", **kw):
    return mapped_column(BigInteger, ForeignKey(target, ondelete=ondelete), nullable=nullable, **kw)


class ProductionRequest(Base, AuditMixin, SoftDeleteMixin):
    """Yêu cầu sản xuất — Kinh doanh lập, Trưởng phòng duyệt (thiết kế mục 4.1)."""

    __tablename__ = "tab_production_request"
    __table_args__ = (
        Index("ix_tab_production_request_company_status", "company_id", "status", "request_date"),
        Index("ix_tab_production_request_requester", "requester_id", "request_date"),
        Index("ix_tab_production_request_dept", "department_id", "request_date"),
        Index("ix_tab_production_request_created_by", "created_by"),
        Index("ix_tab_production_request_blocked", "company_id", "blocked_mask"),
    )

    #  `YCSX` + id 5 chữ số, cấp ngay sau lần ghi đầu (cùng giao dịch). Trống trong khoảnh khắc giữa hai lệnh nên để NULL được,
    #  tránh hai yêu cầu cùng mang chuỗi rỗng đụng ràng buộc duy nhất.
    code: Mapped[str | None] = mapped_column(String(30), unique=True, nullable=True)
    company_id: Mapped[int] = _fk("tab_company.id")
    brand_id: Mapped[int | None] = _fk("tab_product_brand.id", nullable=True, index=True)
    request_date: Mapped[date] = mapped_column(Date)
    requester_id: Mapped[int | None] = _fk("tab_employee.id", nullable=True)
    department_id: Mapped[int | None] = _fk("tab_department.id", nullable=True)
    status: Mapped[int] = mapped_column(SmallInteger, default=int(ProductionRequestStatus.DRAFT))
    blocked_mask: Mapped[int] = mapped_column(SmallInteger, default=0)          # `RequestBlockedFlag`, máy tính
    received_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=ZERO)  # máy tính
    approved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    note: Mapped[str] = mapped_column(String(500), default="")
    #  Plan điều 61 L25: tăng mỗi lần nội dung sửa được đổi; Lưu, Gửi duyệt gửi kèm số đã đọc, lệch thì 409 `stale_document`.
    content_version: Mapped[int] = mapped_column(Integer, default=1, server_default="1")
    decision_reason: Mapped[str] = mapped_column(String(500), default="")


class ProductionRequestLine(Base, AuditMixin):
    """Một sản phẩm trong yêu cầu sản xuất (thiết kế mục 4.2)."""

    __tablename__ = "tab_production_request_line"
    __table_args__ = (
        UniqueConstraint("request_id", "line_no", name="uq_tab_production_request_line_no"),
        Index("ix_tab_production_request_line_open", "is_open", "need_date"),
    )

    request_id: Mapped[int] = _fk("tab_production_request.id", ondelete="CASCADE")
    line_no: Mapped[int] = mapped_column(SmallInteger)
    product_id: Mapped[int] = _fk("tab_product.id", index=True)
    product_code: Mapped[str] = mapped_column(String(50), default="", index=True)
    unit_id: Mapped[int | None] = _fk("tab_unit.id", nullable=True)
    pack_size: Mapped[int] = mapped_column(Integer, default=1)
    qty_carton: Mapped[Decimal] = mapped_column(QTY, default=ZERO)
    qty: Mapped[Decimal] = mapped_column(QTY, default=ZERO)
    need_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    wish_processor_id: Mapped[int | None] = _fk("tab_supplier.id", nullable=True, index=True)
    #  `ProductionRequestKind`: 1 Mới, 2 Xử lý (plan điều 59; migration sxdh839 đổi từ ô chữ).
    request_kind: Mapped[int] = mapped_column(SmallInteger, default=1, server_default="1")
    bdm_btp_code: Mapped[str] = mapped_column(String(50), default="")
    other_material_note: Mapped[str] = mapped_column(String(500), default="")
    customer_material_note: Mapped[str] = mapped_column(String(500), default="")
    min_sale_price: Mapped[Decimal | None] = mapped_column(UNIT_PRICE, nullable=True)  # chỉ ghi nhận
    note: Mapped[str] = mapped_column(String(500), default="")
    #  Máy cộng (thiết kế mục 6).
    qty_ordered: Mapped[Decimal] = mapped_column(QTY, default=ZERO)
    qty_produced: Mapped[Decimal] = mapped_column(QTY, default=ZERO)
    qty_received: Mapped[Decimal] = mapped_column(QTY, default=ZERO)
    #  Bỏ phần còn lại (plan mục 15 điều 19): số còn chờ lúc bấm, bắt buộc lý do; Quản lý sản xuất hoàn lại được (về 0).
    #  Số còn chờ lên đơn = qty - qty_ordered - qty_skipped.
    qty_skipped: Mapped[Decimal] = mapped_column(QTY, default=ZERO)
    skip_reason: Mapped[str] = mapped_column(String(500), default="")
    skipped_by: Mapped[int | None] = _fk("tab_employee.id", nullable=True)
    skipped_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    is_open: Mapped[bool] = mapped_column(Boolean, default=False)
    extra: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class ProductionOrder(Base, AuditMixin, SoftDeleteMixin):
    """Đơn hàng sản xuất — Chuyên viên Sản xuất lập, bảy bộ phận duyệt (thiết kế mục 4.3)."""

    __tablename__ = "tab_production_order"
    __table_args__ = (
        Index("ix_tab_production_order_company_status", "company_id", "status", "order_date"),
        Index("ix_tab_production_order_processor", "processor_id", "order_date"),
        Index("ix_tab_production_order_owner", "owner_id", "status"),
        Index("ix_tab_production_order_created_by", "created_by"),
        Index("ix_tab_production_order_approval", "approval_state", "order_date"),
        Index("ix_tab_production_order_status_mode", "status_mode"),
        Index("ix_tab_production_order_sent", "sent_date", "order_date"),
        Index("ix_tab_production_order_send_delay", "send_delay_days"),
        Index("ix_tab_production_order_expected", "expected_date"),
        Index("ix_tab_production_order_processor_company", "processor_id", "company_id", "is_deleted"),   # sxdh834
        #  Nhánh *đã gửi, trễ* của ô lọc cảnh báo danh sách đơn theo công ty (EXPLAIN H02 lần 3 của Agent 3), sxdh838.
        Index("ix_tab_production_order_company_delay", "company_id", "send_delay_days"),
    )

    code: Mapped[str | None] = mapped_column(String(30), unique=True, nullable=True)   # DHSX + id 5 chữ số
    #  Số đơn cũ trên sheet điều phối, cho đơn chuyển từ sheet (lát f); ô tìm danh sách tìm cả cột này.
    legacy_code: Mapped[str] = mapped_column(String(50), default="", index=True)
    company_id: Mapped[int] = _fk("tab_company.id")
    processor_id: Mapped[int] = _fk("tab_supplier.id")
    order_date: Mapped[date] = mapped_column(Date)
    owner_id: Mapped[int | None] = _fk("tab_employee.id", nullable=True)
    approval_state: Mapped[int] = mapped_column(SmallInteger, default=int(ProductionApprovalState.NOT_SUBMITTED))
    approval_done: Mapped[int] = mapped_column(SmallInteger, default=0)
    approval_total: Mapped[int] = mapped_column(SmallInteger, default=0)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    #  Lần gửi duyệt kế tiếp duyệt lại từ đầu (đã đổi nơi gia công hoặc công ty sau khi bị trả lại / từ chối).
    approval_restart: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("0"))
    status: Mapped[int] = mapped_column(SmallInteger, default=int(ProductionOrderStatus.NOT_SENT))
    status_mode: Mapped[int] = mapped_column(SmallInteger, default=int(StatusChangeMode.AUTO))
    status_reason: Mapped[str] = mapped_column(String(500), default="")
    status_set_by: Mapped[int | None] = _fk("tab_employee.id", nullable=True)
    status_set_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    #  Plan điều 70 (sxdh842): trạng thái máy tính ra lúc người dùng đặt tay; trả về tự động thì xóa.
    status_auto_at_manual: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    sent_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    send_delay_days: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    material_ready_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    expected_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    last_receipt_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    close_reason: Mapped[str] = mapped_column(String(500), default="")
    plan_change_note: Mapped[str] = mapped_column(String(1000), default="")
    processor_note: Mapped[str] = mapped_column(String(500), default="")
    note: Mapped[str] = mapped_column(String(500), default="")
    #  Plan điều 61 L25: tăng mỗi lần nội dung sửa được đổi; Lưu, Gửi duyệt gửi kèm số đã đọc, lệch thì 409 `stale_document`.
    content_version: Mapped[int] = mapped_column(Integer, default=1, server_default="1")
    split_from_id: Mapped[int | None] = _fk("tab_production_order.id", nullable=True, index=True)
    #  Máy cộng.
    line_count: Mapped[int] = mapped_column(SmallInteger, default=0)
    qty_ordered_total: Mapped[Decimal] = mapped_column(QTY, default=ZERO)
    qty_produced_total: Mapped[Decimal] = mapped_column(QTY, default=ZERO)
    qty_received_total: Mapped[Decimal] = mapped_column(QTY, default=ZERO)
    amount_payable: Mapped[Decimal] = mapped_column(MONEY, default=ZERO)
    amount_paid: Mapped[Decimal] = mapped_column(MONEY, default=ZERO)


class ProductionOrderLine(Base, AuditMixin):
    """Một sản phẩm trong đơn hàng sản xuất (thiết kế mục 4.4). Số gửi = đặt + mẫu; còn lại = gửi - đã làm: tính lúc đọc."""

    __tablename__ = "tab_production_order_line"
    __table_args__ = (UniqueConstraint("order_id", "line_no", name="uq_tab_production_order_line_no"),)

    order_id: Mapped[int] = _fk("tab_production_order.id", ondelete="CASCADE")
    line_no: Mapped[int] = mapped_column(SmallInteger)
    product_id: Mapped[int] = _fk("tab_product.id", index=True)
    product_code: Mapped[str] = mapped_column(String(50), default="", index=True)
    brand_id: Mapped[int | None] = _fk("tab_product_brand.id", nullable=True)   # chép từ yêu cầu; phiếu kho cần ở từng dòng
    unit_id: Mapped[int | None] = _fk("tab_unit.id", nullable=True)
    pack_size: Mapped[int] = mapped_column(Integer, default=1)
    qty_ordered: Mapped[Decimal] = mapped_column(QTY, default=ZERO)
    qty_sample: Mapped[Decimal] = mapped_column(QTY, default=ZERO)
    unit_price: Mapped[Decimal | None] = mapped_column(UNIT_PRICE, nullable=True)
    #  Máy cộng từ `posted_qty` của các lần nhập.
    qty_produced: Mapped[Decimal] = mapped_column(QTY, default=ZERO)
    qty_invoiced: Mapped[Decimal] = mapped_column(QTY, default=ZERO)
    qty_received: Mapped[Decimal] = mapped_column(QTY, default=ZERO)
    qty_returned: Mapped[Decimal] = mapped_column(QTY, default=ZERO)
    note: Mapped[str] = mapped_column(String(500), default="")
    #  Plan điều 59 bản 0.10, 61 L05 (sxdh843): ghi trên dòng đơn, đồng bộ sang yêu cầu lúc đọc. Đổi ở `line_checks`.
    label_approval: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")     # 0 chưa, 1 đã duyệt nhãn
    packaging_survey: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")   # 0 chưa, 1 đã khảo sát
    label_plan_ref: Mapped[str] = mapped_column(String(100), default="", server_default="")      # mã dự trù nhãn
    semi_plan_ref: Mapped[str] = mapped_column(String(100), default="", server_default="")       # mã dự trù BTP
    extra: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class ProductionOrderLineRequest(Base, AuditMixin):
    """Nối dòng đơn với dòng yêu cầu, có số lượng (thiết kế mục 4.5). Giai đoạn này một dòng đơn một dòng nối."""

    __tablename__ = "tab_production_order_line_request"
    __table_args__ = (UniqueConstraint("order_line_id", "request_line_id", name="uq_tab_production_order_line_request"),)

    order_line_id: Mapped[int] = _fk("tab_production_order_line.id", ondelete="CASCADE")
    request_line_id: Mapped[int] = _fk("tab_production_request_line.id", index=True)
    qty: Mapped[Decimal] = mapped_column(QTY, default=ZERO)


class ProductionReceipt(Base, AuditMixin):
    """Một lần nhập kho của dòng đơn — nguồn duy nhất của các phiếu kho lập cho nó (thiết kế mục 4.6 và 7)."""

    __tablename__ = "tab_production_receipt"
    __table_args__ = (
        #  Chốt chặn cuối cho số lần nhập khi nhiều người cùng thêm (mã cấp số lúc giữ khóa dòng đơn), migration sxdh833. Khóa
        #  này cũng là chỉ mục tìm theo dòng: chỉ mục thường trùng hai cột đã bỏ ở sxdh836.
        UniqueConstraint("order_line_id", "receipt_no", name="uq_tab_production_receipt_line_no"),
        Index("ix_tab_production_receipt_line_cancel_date", "order_line_id", "is_cancelled", "doc_date"),   # sxdh834
        Index("ix_tab_production_receipt_order", "order_id", "doc_date"),
    )

    order_id: Mapped[int] = _fk("tab_production_order.id")
    order_line_id: Mapped[int] = _fk("tab_production_order_line.id")
    receipt_no: Mapped[int] = mapped_column(SmallInteger)
    kind: Mapped[int] = mapped_column(SmallInteger)                      # `ProductionReceiptKind`
    doc_date: Mapped[date] = mapped_column(Date, index=True)
    qty: Mapped[Decimal] = mapped_column(QTY, default=ZERO)
    from_warehouse_id: Mapped[int | None] = _fk("tab_warehouse.id", nullable=True)
    to_warehouse_id: Mapped[int | None] = _fk("tab_warehouse.id", nullable=True)
    lot_no: Mapped[str] = mapped_column(String(50), default="", index=True)
    mfg_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    exp_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    invoice_no: Mapped[str] = mapped_column(String(255), default="", index=True)
    invoice_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    lab_request_code: Mapped[str] = mapped_column(String(50), default="")
    lab_sent_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    lab_reply_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    lab_result: Mapped[int] = mapped_column(SmallInteger, default=0)     # `LabResult`
    lab_resolved: Mapped[bool] = mapped_column(Boolean, default=False)
    vehicle_no: Mapped[str] = mapped_column(String(30), default="")
    driver_name: Mapped[str] = mapped_column(String(100), default="")
    note: Mapped[str] = mapped_column(String(500), default="")
    is_cancelled: Mapped[bool] = mapped_column(Boolean, default=False)
    state: Mapped[int] = mapped_column(SmallInteger, default=int(ProductionReceiptState.PENDING), index=True)
    posted_qty: Mapped[Decimal] = mapped_column(QTY, default=ZERO)
    stock_doc_id: Mapped[int | None] = _fk("tab_stock_doc.id", nullable=True, index=True)
    sync_error: Mapped[str] = mapped_column(String(500), default="")


class ProductionStatusLog(Base, AuditMixin):
    """Một lần đơn đổi trạng thái (thiết kế mục 4.7)."""

    __tablename__ = "tab_production_status_log"
    __table_args__ = (
        Index("ix_tab_production_status_log_order", "order_id", "created_at"),
        Index("ix_tab_production_status_log_to", "to_status", "created_at"),
    )

    order_id: Mapped[int] = _fk("tab_production_order.id", ondelete="CASCADE")
    from_status: Mapped[int] = mapped_column(SmallInteger, default=0)
    to_status: Mapped[int] = mapped_column(SmallInteger)
    mode: Mapped[int] = mapped_column(SmallInteger)                     # `StatusChangeMode`
    reason: Mapped[str] = mapped_column(String(500), default="")
    actor_id: Mapped[int | None] = _fk("tab_employee.id", nullable=True)


class ProductionDept(Base, AuditMixin):
    """Bộ phận duyệt đơn — mã cũng là mã nhánh trên Luồng phê duyệt (thiết kế mục 4.8). Nạp sẵn kiểu chỉ chèn thêm."""

    __tablename__ = "tab_production_dept"

    code: Mapped[str] = mapped_column(String(20), unique=True)
    name: Mapped[str] = mapped_column(String(100))
    stage: Mapped[int] = mapped_column(SmallInteger)                    # `ProductionDeptStage`
    state_set: Mapped[int] = mapped_column(SmallInteger)                # `ProductionDeptStateSet`
    sort_order: Mapped[int] = mapped_column(SmallInteger, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class ProductionDeptField(Base, AuditMixin):
    """Một ô mà bộ phận phải ghi cho từng dòng đơn (thiết kế mục 4.8)."""

    __tablename__ = "tab_production_dept_field"
    __table_args__ = (UniqueConstraint("dept_id", "field_key", name="uq_tab_production_dept_field_key"),)

    dept_id: Mapped[int] = _fk("tab_production_dept.id")
    field_key: Mapped[str] = mapped_column(String(50))
    label: Mapped[str] = mapped_column(String(150))
    data_type: Mapped[int] = mapped_column(SmallInteger)                # `DeptFieldType`
    options: Mapped[list | None] = mapped_column(JSON, nullable=True)
    sort_order: Mapped[int] = mapped_column(SmallInteger, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    #  Plan điều 66 (sxdh840): nhóm hiển thị trên khung ghi, nhãn ngắn trong nhóm, ô ở bảng cấu thành (hàng, cột).
    group_code: Mapped[str] = mapped_column(String(30), default="", server_default="")
    group_name: Mapped[str] = mapped_column(String(100), default="", server_default="")
    short_label: Mapped[str] = mapped_column(String(100), default="", server_default="")
    grid_row: Mapped[str] = mapped_column(String(20), default="", server_default="")
    grid_col: Mapped[str] = mapped_column(String(20), default="", server_default="")


class ProductionOrderDeptInfo(Base, AuditMixin):
    """Phần một bộ phận ghi cho một dòng đơn (thiết kế mục 4.9). `locked_at` chỉ là bản lưu; khóa thật tính từ nhánh duyệt."""

    __tablename__ = "tab_production_order_dept_info"
    __table_args__ = (
        UniqueConstraint("order_line_id", "dept_id", name="uq_tab_production_order_dept_info"),
        Index("ix_tab_production_order_dept_info_state", "dept_id", "state"),
    )

    order_line_id: Mapped[int] = _fk("tab_production_order_line.id", ondelete="CASCADE")
    dept_id: Mapped[int] = _fk("tab_production_dept.id")
    state: Mapped[int] = mapped_column(SmallInteger, default=0)
    ready_date_internal: Mapped[date | None] = mapped_column(Date, nullable=True)
    ready_date_tax: Mapped[date | None] = mapped_column(Date, nullable=True)
    data: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    locked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
