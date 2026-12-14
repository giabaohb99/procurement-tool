"""Kho lõi (QLSX đợt đầu, kế hoạch 261128 P3): loại giao dịch kho và phiếu kho.

- `StockTxnType`: danh mục loại giao dịch (23 loại của DRIVE ĐẦU VÀO SX › Admin, tạm chốt A3), ghi NGUỒN, sửa và thêm được.
  Loại đã có giao dịch thì chỉ ngưng dùng, không xóa.
- `StockDoc` + `StockDocLine`: phiếu nhập khác, xuất ngoài sản xuất, chuyển kho, đầu kỳ. Lập nháp → ghi sổ. Ghi sổ ghi
  `tab_inventory_move` và tính lại `tab_inventory` trong một giao dịch, **chặn khi làm tồn âm**. Phiếu đã ghi sổ không sửa.
- Chốt 01/12/2026 (thay đề xuất T1): phiếu kho mang thông tin người lập như YCMH — nhân sự, bộ phận, chức vụ chụp lúc lập (khóa
  cứng), trưởng bộ phận / người liên hệ, **công ty sở hữu** chọn theo danh mục Công ty, người duyệt chọn trong danh sách người có
  quyền duyệt. Mọi phiếu qua Trưởng bộ phận duyệt rồi mới ghi sổ. Tồn và giá vốn tách theo **công ty** (khóa dòng tồn sẵn có
  công ty × kho × mã), không trộn giá giữa hai công ty; công ty thiếu hàng thì lập **phiếu chuyển công ty** từ công ty có hàng.
- `brand_code` (thương hiệu gõ tay của lát 1) giữ cột cho dữ liệu cũ, màn mới không dùng nữa.
"""
from datetime import date, datetime

from sqlalchemy import BigInteger, Boolean, Date, DateTime, Integer, Numeric, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import AuditMixin, Base, SoftDeleteMixin


class StockTxnType(Base, AuditMixin):
    __tablename__ = "tab_stock_txn_type"

    code: Mapped[str] = mapped_column(String(30), unique=True)
    name: Mapped[str] = mapped_column(String(100))
    direction: Mapped[int] = mapped_column(SmallInteger, default=1)          # StockDirection
    bucket: Mapped[int] = mapped_column(SmallInteger, default=1)             # StockBucket
    txn_group: Mapped[int] = mapped_column(SmallInteger, default=1)          # StockTxnGroup
    is_transfer: Mapped[bool] = mapped_column(Boolean, default=False)        # phiếu cần cả kho đi và kho đến
    is_opening: Mapped[bool] = mapped_column(Boolean, default=False)         # số dư đầu kỳ
    is_loss: Mapped[bool] = mapped_column(Boolean, default=False)            # hao hụt / đổ bỏ (báo cáo hao hụt)
    is_company_transfer: Mapped[bool] = mapped_column(Boolean, default=False)  # chuyển hàng giữa hai công ty trong tập đoàn
    item_scope: Mapped[str] = mapped_column(String(50), default="")          # "" = dùng chung; "NL/BTP" = chỉ NL, BTP
    description: Mapped[str] = mapped_column(String(255), default="")
    source: Mapped[str] = mapped_column(String(100), default="")             # nơi lấy định nghĩa (A3: ghi nguồn)
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class StockDoc(Base, AuditMixin, SoftDeleteMixin):
    __tablename__ = "tab_stock_doc"

    code: Mapped[str] = mapped_column(String(30), unique=True)
    doc_date: Mapped[date] = mapped_column(Date)
    txn_type_id: Mapped[int] = mapped_column(BigInteger, index=True)
    company_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    department_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    from_warehouse_code: Mapped[str] = mapped_column(String(50), default="")
    to_warehouse_code: Mapped[str] = mapped_column(String(50), default="")
    brand_code: Mapped[str] = mapped_column(String(50), default="")
    status: Mapped[int] = mapped_column(SmallInteger, default=1, index=True)    # StockDocStatus
    reason: Mapped[str] = mapped_column(String(500), default="")
    receiver: Mapped[str] = mapped_column(String(255), default="")
    posted_by: Mapped[int] = mapped_column(BigInteger, default=0)
    posted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    #  Người lập (chụp lúc lập, khóa cứng — như YCMH).
    requester: Mapped[str] = mapped_column(String(255), default="")
    requester_employee_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    requester_position: Mapped[str] = mapped_column(String(100), default="")
    department_name: Mapped[str] = mapped_column(String(255), default="")
    #  Trưởng bộ phận / người liên hệ (hồ sơ nhân sự; mặc định trưởng phòng của bộ phận người lập).
    head_of_dept_id: Mapped[int] = mapped_column(BigInteger, default=0)
    head_of_dept: Mapped[str] = mapped_column(String(255), default="")
    #  Người duyệt người lập chọn (id TÀI KHOẢN, như `first_approver_id` của đặt xe) + ai đã duyệt thật.
    approver_user_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    approved_by: Mapped[int] = mapped_column(BigInteger, default=0)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    return_note: Mapped[str] = mapped_column(String(500), default="")
    #  Phiếu chuyển công ty: công ty chuyển đi (`company_id` là công ty nhận), phiếu xuất gây ra, lý do sửa đơn giá chuyển.
    counter_company_id: Mapped[int] = mapped_column(BigInteger, default=0)
    source_doc_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    price_note: Mapped[str] = mapped_column(String(500), default="")
    #  Kế hoạch 261207 P13: phiếu do chứng từ khác sinh ra (vd `outsource_order` = chuyển vật tư sang kho NCC cho lệnh gia công).
    origin_type: Mapped[str] = mapped_column(String(30), default="", server_default="")
    origin_id: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0", index=True)


class StockDocLine(Base, AuditMixin):
    __tablename__ = "tab_stock_doc_line"

    doc_id: Mapped[int] = mapped_column(BigInteger, index=True)
    line_no: Mapped[int] = mapped_column(Integer, default=1)
    product_code: Mapped[str] = mapped_column(String(50))
    product_name: Mapped[str] = mapped_column(String(255), default="")
    unit: Mapped[str] = mapped_column(String(25), default="")
    qty: Mapped[float] = mapped_column(Numeric(18, 3), default=0)
    unit_price: Mapped[float] = mapped_column(Numeric(18, 4), default=0)   # chỉ phiếu nhập; xuất lấy đơn giá bình quân
    note: Mapped[str] = mapped_column(String(255), default="")
