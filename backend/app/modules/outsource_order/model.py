"""Lệnh gia công gửi NCC GC và các lần NCC báo có hàng (kế hoạch doc/plans/261207 P13, P14; tính năng SX-DH-42…54).

Lệnh gia công là *Lệnh sản xuất* của MISA đặt vào cách DEGO làm (không xưởng, không công đoạn / máy): một lệnh = một mã thành
phẩm giao một NCC GC. Lúc lập, lệnh **chụp định mức** (`OutsourceOrderMaterial`) — sửa định mức sau không đổi lệnh đang chạy.

Số theo dõi của từng dòng vật tư: cần (`qty_required`) → đã yêu cầu chuyển → đã chuyển sang kho NCC (phiếu kho đã ghi sổ) → đã
tiêu hao (trừ theo định mức mỗi lần NCC báo có hàng). Phần chưa tiêu hao ở kho NCC là **hàng giữ cho lệnh**.

Mỗi lần NCC báo có hàng (`OutsourceReceipt`, phiếu thống kê sản lượng của MISA) cộng dồn SL đã sản xuất lên lệnh → đơn sản
xuất → đơn CRM; kiểm tra chất lượng và nhập kho thành phẩm đi theo từng lần báo này (P15).
"""
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import BigInteger, Date, DateTime, Integer, Numeric, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import AuditMixin, Base, SoftDeleteMixin


class OutsourceOrder(Base, AuditMixin, SoftDeleteMixin):
    __tablename__ = "tab_outsource_order"

    code: Mapped[str] = mapped_column(String(30), unique=True)
    source: Mapped[int] = mapped_column(SmallInteger, default=1)                    # OutsourceOrderSource
    production_order_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    production_order_line_id: Mapped[int] = mapped_column(BigInteger, default=0)
    production_order_code: Mapped[str] = mapped_column(String(30), default="")
    company_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    supplier_id: Mapped[int] = mapped_column(BigInteger, index=True)
    supplier_warehouse_code: Mapped[str] = mapped_column(String(50), default="")    # kho tại NCC nhận vật tư
    product_code: Mapped[str] = mapped_column(String(50), index=True)
    product_name: Mapped[str] = mapped_column(String(255), default="")
    unit: Mapped[str] = mapped_column(String(25), default="")
    carton_qty: Mapped[int] = mapped_column(Integer, default=0)                     # quy cách thùng (chai / thùng)
    qty: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)                 # SL lệnh (đã gồm mẫu)
    qty_sample: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)
    formula: Mapped[str] = mapped_column(String(100), default="")                    # dòng công thức (V1…)
    color: Mapped[str] = mapped_column(String(100), default="")                      # màu BTP
    kind: Mapped[int] = mapped_column(SmallInteger, default=1)                      # OutsourceOrderKind
    priority: Mapped[int] = mapped_column(SmallInteger, default=2)                  # Priority
    status: Mapped[int] = mapped_column(SmallInteger, default=1, index=True)        # OutsourceOrderStatus
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)              # ngày yêu cầu sẵn kho NCC
    sent_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    supplier_confirmed_at: Mapped[date | None] = mapped_column(Date, nullable=True) # NCC xác nhận đủ NVL
    expected_date: Mapped[date | None] = mapped_column(Date, nullable=True)         # NCC hẹn có hàng
    finished_date: Mapped[date | None] = mapped_column(Date, nullable=True)         # ngày NCC SX xong (lần báo cuối)
    qty_produced: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)
    qty_stocked: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)
    qty_defect: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)
    progress_note: Mapped[str] = mapped_column(String(500), default="")             # diễn giải biến động kế hoạch
    note: Mapped[str] = mapped_column(String(500), default="")
    cancel_reason: Mapped[str] = mapped_column(String(500), default="")


class OutsourceOrderMaterial(Base, AuditMixin):
    """Dòng vật tư của lệnh — bản chụp định mức lúc lập."""

    __tablename__ = "tab_outsource_order_material"

    order_id: Mapped[int] = mapped_column(BigInteger, index=True)
    material_code: Mapped[str] = mapped_column(String(50), index=True)
    material_name: Mapped[str] = mapped_column(String(255), default="")
    unit: Mapped[str] = mapped_column(String(25), default="")
    role: Mapped[str] = mapped_column(String(50), default="")                       # chai, nắp, nhãn, thùng, BTP…
    qty_per_unit: Mapped[Decimal] = mapped_column(Numeric(18, 6), default=0)        # định mức cho 1 thành phẩm
    supply_source: Mapped[int] = mapped_column(SmallInteger, default=1)             # SupplySource
    qty_required: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)
    qty_requested: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)       # đã lập phiếu chuyển
    qty_transferred: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)     # phiếu chuyển đã ghi sổ
    qty_consumed: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)        # trừ theo định mức khi báo có hàng


class OutsourceReceipt(Base, AuditMixin):
    """Một lần NCC báo có hàng."""

    __tablename__ = "tab_outsource_receipt"

    order_id: Mapped[int] = mapped_column(BigInteger, index=True)
    code: Mapped[str] = mapped_column(String(30), unique=True)
    report_date: Mapped[date] = mapped_column(Date)
    qty: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)                 # theo ĐVT chính (chai / gói)
    qty_carton: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)          # quy đổi theo quy cách thùng
    lot_no: Mapped[str] = mapped_column(String(50), default="")
    mfg_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    expiry_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    note: Mapped[str] = mapped_column(String(500), default="")
    #  Sau KTCL (P15).
    qc_status: Mapped[int] = mapped_column(SmallInteger, default=1)                 # QcStatus
    qty_passed: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)
    qty_failed: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)
    qty_stocked: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)
    stock_warehouse_code: Mapped[str] = mapped_column(String(50), default="")
    stocked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
