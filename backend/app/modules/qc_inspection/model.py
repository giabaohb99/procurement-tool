"""Kiểm tra chất lượng thành phẩm gia công (kế hoạch doc/plans/261207 P15; tính năng SX-DH-55…61).

Theo MISA: **yêu cầu KTCL** (ai kiểm, bao nhiêu, hạn) → một hay nhiều **phiếu KTCL** (kết quả). Ở DEGO có hai loại phiếu:

- **KCS kho nhận hàng**: SL thực nhận, phụ kiện, ngoại dạng, chứng từ NCC, SL đạt / không đạt. Khi NCC bật cổng *KCS trước nhập
  kho* thì chỉ phần đạt mới được nhập kho thành phẩm; phần không đạt vào tồn lỗi.
- **Kiểm mẫu Lab**: tiêu chí ngoại dạng, màu, trọng lượng, thể tích, hàm lượng; kết luận Đạt khi số mẫu lỗi ≤ ngưỡng. Không chặn
  nhập kho (mẫu hàm lượng mất 14 ngày), không đạt thì đánh dấu để sang sự cố.
"""
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import JSON, BigInteger, Boolean, Date, DateTime, Numeric, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import AuditMixin, Base, SoftDeleteMixin


class QcRequest(Base, AuditMixin, SoftDeleteMixin):
    __tablename__ = "tab_qc_request"

    code: Mapped[str] = mapped_column(String(30), unique=True)
    kind: Mapped[int] = mapped_column(SmallInteger, default=1)                      # QcKind
    company_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    outsource_order_id: Mapped[int] = mapped_column(BigInteger, index=True)
    receipt_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    product_code: Mapped[str] = mapped_column(String(50), default="")
    product_name: Mapped[str] = mapped_column(String(255), default="")
    qty_requested: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    assignee_user_id: Mapped[int] = mapped_column(BigInteger, default=0)            # người nhận yêu cầu (Kho / Lab)
    priority: Mapped[int] = mapped_column(SmallInteger, default=2)
    multi_inspection: Mapped[bool] = mapped_column(Boolean, default=False)          # cho tách nhiều phiếu
    status: Mapped[int] = mapped_column(SmallInteger, default=1, index=True)        # QcStatus (tự chuyển theo phiếu)
    note: Mapped[str] = mapped_column(String(500), default="")


class QcInspection(Base, AuditMixin):
    __tablename__ = "tab_qc_inspection"

    request_id: Mapped[int] = mapped_column(BigInteger, index=True)
    code: Mapped[str] = mapped_column(String(30), unique=True)
    inspected_at: Mapped[date] = mapped_column(Date)
    inspector_user_id: Mapped[int] = mapped_column(BigInteger, default=0)
    status: Mapped[int] = mapped_column(SmallInteger, default=1)                    # QcStatus
    #  KCS kho.
    qty_received: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)
    qty_passed: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)
    qty_failed: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)
    accessories_ok: Mapped[bool] = mapped_column(Boolean, default=True)
    appearance_ok: Mapped[bool] = mapped_column(Boolean, default=True)
    documents_match: Mapped[bool] = mapped_column(Boolean, default=True)
    lot_no: Mapped[str] = mapped_column(String(50), default="")
    mfg_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    expiry_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    #  Lab: số mẫu, mẫu đạt / lỗi, tiêu chí (danh sách {name, passed, note}, trần 50 dòng).
    sample_qty: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)
    sample_failed: Mapped[Decimal] = mapped_column(Numeric(18, 3), default=0)
    criteria: Mapped[list] = mapped_column(JSON, default=list)
    conclusion: Mapped[int] = mapped_column(SmallInteger, default=0)                # QcConclusion, 0 = chưa kết luận
    accept_stock: Mapped[bool] = mapped_column(Boolean, default=False)              # Đồng ý nhập kho
    defect_reason: Mapped[str] = mapped_column(String(500), default="")
    note: Mapped[str] = mapped_column(String(500), default="")
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
