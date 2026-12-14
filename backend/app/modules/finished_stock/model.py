"""Tồn kho thành phẩm theo LÔ và phương án dùng tồn kho cho đơn hàng CRM (14/12/2026).

- `FinishedLot`: một lô thành phẩm (HH) của một công ty — số lô, lệnh sản xuất, ngày sản xuất, hạn sử dụng, đơn vị sản xuất.
  Lô tự sinh khi nhập kho thành phẩm từ lệnh gia công, hoặc khai tay cho hàng tồn đầu. **Số tồn KHÔNG lưu ở đây**: tồn của lô
  = cộng `tab_inventory_move.lot_id` (nhóm thực tế) theo kho, nên luôn khớp `tab_inventory` — không có sổ thứ hai.
- `StockPlan` + `StockPlanLine`: phương án lấy hàng tồn cho một đơn hàng. Kinh doanh chọn *Dùng tồn kho* → máy chọn lô theo hạn
  gần nhất xuất trước → **Điều phối sản xuất duyệt**. Trả lại được kể cả SAU khi duyệt (lô hỏng, đơn không đủ điều kiện) miễn
  là chưa xuất kho. Phương án *Chờ duyệt* và *Đã duyệt* thì hàng của nó bị giữ, phiếu kho và đơn khác không lấy lấn.
"""
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import BigInteger, Date, DateTime, Index, Numeric, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import AuditMixin, Base


class FinishedLot(Base, AuditMixin):
    __tablename__ = "tab_finished_lot"
    __table_args__ = (Index("ix_tab_finished_lot_company_product", "company_id", "product_code"),)

    company_id: Mapped[int] = mapped_column(BigInteger, default=0)                    # công ty sở hữu hàng
    product_code: Mapped[str] = mapped_column(String(50), index=True)
    product_name: Mapped[str] = mapped_column(String(255), default="")
    unit: Mapped[str] = mapped_column(String(25), default="")
    lot_no: Mapped[str] = mapped_column(String(50), default="", index=True)           # rỗng = NCC chưa báo số lô
    mfg_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    expiry_date: Mapped[date | None] = mapped_column(Date, nullable=True, index=True)
    #  Ai sản xuất: NCC gia công (chụp tên lúc tạo lô).
    producer_supplier_id: Mapped[int] = mapped_column(BigInteger, default=0)
    producer_name: Mapped[str] = mapped_column(String(255), default="")
    #  Lô sinh từ đâu.
    source: Mapped[int] = mapped_column(SmallInteger, default=1)                      # FinishedLotSource
    outsource_order_id: Mapped[int] = mapped_column(BigInteger, default=0)
    outsource_order_code: Mapped[str] = mapped_column(String(30), default="")         # mã lệnh sản xuất (LGC…)
    production_order_code: Mapped[str] = mapped_column(String(30), default="")        # đơn sản xuất (ATP…)
    receipt_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)        # lần NCC báo có hàng
    receipt_code: Mapped[str] = mapped_column(String(30), default="")
    qty_in: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)                # SL nhập ban đầu
    stocked_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    note: Mapped[str] = mapped_column(String(500), default="")


class StockPlan(Base, AuditMixin):
    """Phương án dùng tồn kho của một đơn hàng. Mỗi đơn tối đa một phương án còn sống; trả lại rồi gửi lại thì dùng tiếp dòng này."""

    __tablename__ = "tab_stock_plan"

    code: Mapped[str] = mapped_column(String(30), unique=True)
    sales_order_id: Mapped[int] = mapped_column(BigInteger, index=True)
    sales_order_code: Mapped[str] = mapped_column(String(30), default="")
    customer_name: Mapped[str] = mapped_column(String(255), default="")
    company_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    status: Mapped[int] = mapped_column(SmallInteger, default=1, index=True)          # StockPlanStatus
    requested_by: Mapped[int] = mapped_column(BigInteger, default=0)
    requested_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    request_note: Mapped[str] = mapped_column(String(500), default="")
    decided_by: Mapped[int] = mapped_column(BigInteger, default=0)
    decided_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    decision_note: Mapped[str] = mapped_column(String(500), default="")
    return_reason: Mapped[str] = mapped_column(String(500), default="")
    issued_by: Mapped[int] = mapped_column(BigInteger, default=0)
    issued_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class StockPlanLine(Base, AuditMixin):
    """Một lô ở một kho lấy cho một dòng đơn hàng. `lot_id` = 0: hàng tồn chưa khai lô."""

    __tablename__ = "tab_stock_plan_line"

    plan_id: Mapped[int] = mapped_column(BigInteger, index=True)
    sales_order_line_id: Mapped[int] = mapped_column(BigInteger, index=True)
    product_code: Mapped[str] = mapped_column(String(50), index=True)
    product_name: Mapped[str] = mapped_column(String(255), default="")
    unit: Mapped[str] = mapped_column(String(25), default="")
    lot_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    warehouse_code: Mapped[str] = mapped_column(String(50), default="")               # hàng đang nằm ở đây
    to_warehouse_code: Mapped[str] = mapped_column(String(50), default="")            # kho giao; rỗng = giao thẳng từ kho đang chứa
    from_warehouse_code: Mapped[str] = mapped_column(String(50), default="")          # kho ban đầu (sau khi đã luân chuyển)
    qty: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)
    moved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    issued_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
