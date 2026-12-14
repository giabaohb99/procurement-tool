"""Đơn hàng Kinh doanh trên tab CRM (kế hoạch doc/plans/261207 P9, tính năng SX-DH-08…18; màn theo ảnh MISA B2, B3).

- Trưởng bộ phận của thương hiệu duyệt (chốt 07/12/2026), người duyệt chọn được như phiếu kho; **hạn mức duyệt theo người**
  (`SalesApprovalLimit`), không khai = không giới hạn.
- Đã duyệt và có **hạn sản xuất** thì gửi yêu cầu sản xuất: sinh đơn sản xuất (`production_order`), tình trạng xác nhận về
  *Chưa xác nhận*; thu hồi được khi còn Chưa xác nhận. Tình trạng sản xuất và số đã sản xuất / đã nhập kho cập nhật ngược từ
  phía sản xuất (không ai gõ tay).
- Tiền `DECIMAL(18,2)`, số lượng `DECIMAL(18,3)`, đơn giá 4 số lẻ; tổng tính lại ở máy chủ. Khách, liên hệ, địa chỉ giao chụp
  lại lúc lập để sửa hồ sơ khách sau không đổi đơn cũ.
"""
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import BigInteger, Boolean, Date, DateTime, Integer, Numeric, SmallInteger, String, false
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import AuditMixin, Base, SoftDeleteMixin


class SalesOrder(Base, AuditMixin, SoftDeleteMixin):
    __tablename__ = "tab_sales_order"

    code: Mapped[str] = mapped_column(String(30), unique=True)
    order_date: Mapped[date] = mapped_column(Date)
    status: Mapped[int] = mapped_column(SmallInteger, default=1, index=True)          # SalesOrderStatus
    order_type: Mapped[int] = mapped_column(SmallInteger, default=1)                  # SalesOrderType
    description: Mapped[str] = mapped_column(String(500), default="")
    #  Khách (chụp tên, mã số thuế lúc lập), liên hệ, đại lý / công ty con, đơn cha.
    customer_id: Mapped[int] = mapped_column(BigInteger, index=True)
    customer_code: Mapped[str] = mapped_column(String(30), default="")
    customer_name: Mapped[str] = mapped_column(String(255), default="")
    contact_id: Mapped[int] = mapped_column(BigInteger, default=0)
    contact_name: Mapped[str] = mapped_column(String(255), default="")
    agent_customer_id: Mapped[int] = mapped_column(BigInteger, default=0)
    parent_order_id: Mapped[int] = mapped_column(BigInteger, default=0)
    product_category: Mapped[str] = mapped_column(String(100), default="")            # Loại hàng hóa (nhãn tự do, như MISA)
    customer_po: Mapped[str] = mapped_column(String(100), default="")
    external_ref: Mapped[str] = mapped_column(String(100), default="")                # Số ĐĐH từ hệ thống khác
    #  Pháp nhân bán (xuất hóa đơn), phòng ban, người phụ trách — phạm vi.
    company_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    department_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    department_name: Mapped[str] = mapped_column(String(255), default="")
    owner_user_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    requester: Mapped[str] = mapped_column(String(255), default="")
    requester_employee_id: Mapped[int] = mapped_column(BigInteger, default=0)
    #  Tiền tệ.
    currency: Mapped[str] = mapped_column(String(10), default="VND")
    exchange_rate: Mapped[Decimal] = mapped_column(Numeric(18, 4), default=1)
    amount_fc: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0)             # giá trị đơn NT
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0)                # giá trị quy đổi VND
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0)
    vat_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0)
    settlement_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0)     # giá trị thanh lý
    #  Thanh toán, giao hàng, hạn sản xuất.
    payment_term: Mapped[int] = mapped_column(SmallInteger, default=1)                # PaymentTerm
    payment_days: Mapped[int] = mapped_column(Integer, default=0)
    payment_due: Mapped[date | None] = mapped_column(Date, nullable=True)
    paid_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0)
    delivery_due: Mapped[date | None] = mapped_column(Date, nullable=True)
    production_due: Mapped[date | None] = mapped_column(Date, nullable=True)
    receiver_name: Mapped[str] = mapped_column(String(255), default="")
    receiver_phone: Mapped[str] = mapped_column(String(30), default="")
    delivery_address: Mapped[str] = mapped_column(String(500), default="")
    #  Duyệt (khuôn phiếu kho: người duyệt chọn được, id TÀI KHOẢN).
    approver_user_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    approved_by: Mapped[int] = mapped_column(BigInteger, default=0)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    return_note: Mapped[str] = mapped_column(String(500), default="")
    cancel_reason: Mapped[str] = mapped_column(String(500), default="")
    #  Hai trục sản xuất (cập nhật ngược từ đơn sản xuất).
    production_request_status: Mapped[int] = mapped_column(SmallInteger, default=1, index=True)   # ProductionRequestStatus
    production_status: Mapped[int] = mapped_column(SmallInteger, default=1)                       # ProductionStatus
    production_reject_reason: Mapped[str] = mapped_column(String(500), default="")
    production_order_id: Mapped[int] = mapped_column(BigInteger, default=0)
    production_requested_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    #  Công ty đặt hàng (`company_id`) quyết chữ đầu mã đơn (`tab_company.order_letter`) và là nơi nhận hóa đơn chi phí sản
    #  xuất (10/12/2026). Đơn gấp: tick tay được; máy tự BẬT khi ngày sẵn kho NCC gần hơn số ngày quy định của một mã trên
    #  đơn (không tự tắt).
    is_urgent: Mapped[bool] = mapped_column(Boolean, default=False, server_default=false())


class SalesOrderLine(Base, AuditMixin):
    __tablename__ = "tab_sales_order_line"

    order_id: Mapped[int] = mapped_column(BigInteger, index=True)
    line_no: Mapped[int] = mapped_column(Integer, default=1)
    product_code: Mapped[str] = mapped_column(String(50), index=True)
    product_name: Mapped[str] = mapped_column(String(255), default="")
    description: Mapped[str] = mapped_column(String(500), default="")
    spec: Mapped[str] = mapped_column(String(255), default="")                         # Thuộc tính / quy cách
    unit: Mapped[str] = mapped_column(String(25), default="")
    warehouse_code: Mapped[str] = mapped_column(String(50), default="")
    qty: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)
    unit_price: Mapped[Decimal] = mapped_column(Numeric(18, 4), default=0)
    discount_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0)
    discount_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0)
    vat_pct: Mapped[Decimal] = mapped_column(Numeric(5, 2), default=0)
    vat_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0)
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0)                 # thành tiền NT sau CK, cộng thuế
    #  Cập nhật ngược từ phía sản xuất / kho.
    qty_produced: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)
    qty_stocked: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)
    qty_delivered: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)
    #  Trường của sổ "Cập nhật dữ liệu Drive đặt hàng KD" theo TỪNG mã hàng (10/12/2026): một dòng sổ cũ = một dòng hàng.
    line_code: Mapped[str] = mapped_column(String(30), default="", server_default="", index=True)  # mã YC dòng (ATP09042601)
    legal_name: Mapped[str] = mapped_column(String(255), default="", server_default="")
    formula_line: Mapped[str] = mapped_column(String(255), default="", server_default="")          # Dòng V1 / mã Lab
    btp_color: Mapped[str] = mapped_column(String(100), default="", server_default="")
    proposed_supplier_id: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")   # NCC thành phẩm đề xuất
    proposed_supplier_name: Mapped[str] = mapped_column(String(255), default="", server_default="")
    coordinator_employee_id: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")  # CVSX phụ trách
    sample_note: Mapped[str] = mapped_column(String(255), default="", server_default="")
    other_requirements: Mapped[str] = mapped_column(String(1000), default="", server_default="")
    customer_materials: Mapped[str] = mapped_column(String(500), default="", server_default="")    # NVL khách mang qua
    extra_packaging: Mapped[str] = mapped_column(String(500), default="", server_default="")       # VTBB phát sinh thêm ngoài
    production_note: Mapped[str] = mapped_column(String(1000), default="", server_default="")     # SX yêu cầu bổ sung
    expected_collect_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    sellout_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    stock_qty: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0, server_default="0")
    stock_sellout_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    #  14/12/2026: kinh doanh chọn dùng tồn kho thành phẩm hay không; phần còn lại (`qty − stock_use_qty`) mới đi sản xuất.
    stock_choice: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")       # StockChoice
    stock_use_qty: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0, server_default="0")


class SalesOrderLineBatch(Base, AuditMixin):
    """Một lần sản xuất xong (sẵn kho NCC) của một dòng hàng, kèm số lượng / ngày báo đã nhận hàng — nhóm cột *Ngày lần 1-3,
    SL lần 1-3* sheet ĐIỀU PHỐI — và phần nhận hàng theo khuôn *Giao hàng (nhiều lần)* của Đơn mua hàng: kho nhận, vận chuyển,
    hóa đơn, chi phí, ngày cam kết, số ngày quy định (11/12/2026). Phía sản xuất ghi; kinh doanh chỉ thấy phần tiến độ (máy chủ
    bỏ các cột vận chuyển / chi phí / hóa đơn khỏi bản trả cho người không có `production_order.read`)."""

    __tablename__ = "tab_sales_order_line_batch"

    order_id: Mapped[int] = mapped_column(BigInteger, index=True)
    line_id: Mapped[int] = mapped_column(BigInteger, index=True)
    batch_no: Mapped[int] = mapped_column(Integer, default=1)
    ready_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    ready_qty: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)
    received_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    received_qty: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)
    note: Mapped[str] = mapped_column(String(255), default="")                     # yêu cầu khác của lần này
    warehouse_code: Mapped[str] = mapped_column(String(50), default="", server_default="")      # kho nhận
    carrier_code: Mapped[str] = mapped_column(String(50), default="", server_default="")        # đơn vị VC ("" = NCC tự chở)
    carrier_name: Mapped[str] = mapped_column(String(255), default="", server_default="")
    ship_qty: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0, server_default="0")    # SL gửi
    ship_unit: Mapped[str] = mapped_column(String(25), default="", server_default="")           # ĐVT vận chuyển
    shipping_unit_price: Mapped[Decimal] = mapped_column(Numeric(18, 4), default=0, server_default="0")
    shipping_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0, server_default="0")
    other_cost: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0, server_default="0")  # chi phí khác
    invoice_no: Mapped[str] = mapped_column(String(50), default="", server_default="")
    invoice_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    committed_date: Mapped[date | None] = mapped_column(Date, nullable=True)                    # NCC cam kết giao
    std_days: Mapped[int] = mapped_column(Integer, default=0, server_default="0")               # số ngày quy định


class SalesApprovalLimit(Base, AuditMixin):
    """Hạn mức duyệt đơn hàng theo người duyệt (chốt 07/12/2026). Không có dòng = không giới hạn."""

    __tablename__ = "tab_sales_approval_limit"

    user_id: Mapped[int] = mapped_column(BigInteger, unique=True)
    max_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), default=0)
    note: Mapped[str] = mapped_column(String(500), default="")
