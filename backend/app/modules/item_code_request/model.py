"""Phiếu khai mã mới có duyệt (QLSX đợt đầu, kế hoạch 261128 P2, CN-SX-03, SX-SP-13).

Luồng: Nháp → Chờ duyệt → Chờ mã MISA → Đã kích hoạt; nhánh Trả lại (về sửa, có lý do) và Hủy. Tạm chốt A2: MISA tạo mã
trước, ERP lấy mã về — nên `proposed_code` chỉ là mã hệ gợi ý, `misa_code` mới là mã thật và trở thành `tab_product.code`
lúc kích hoạt. Mỗi bước ghi một dòng sổ vết quyết định (`modules/decision_log`).

Người khai, phòng ban, công ty chép từ hồ sơ lúc lập phiếu để lọc phạm vi; không đổi theo hồ sơ sau này.
"""
from datetime import datetime

from sqlalchemy import JSON, BigInteger, DateTime, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import AuditMixin, Base, SoftDeleteMixin


class ItemCodeRequest(Base, AuditMixin, SoftDeleteMixin):
    __tablename__ = "tab_item_code_request"

    code: Mapped[str] = mapped_column(String(30), unique=True)                 # số phiếu KMM...
    code_type_id: Mapped[int] = mapped_column(BigInteger, index=True)
    proposed_code: Mapped[str] = mapped_column(String(50), default="", server_default="")
    name: Mapped[str] = mapped_column(String(255))
    invoice_name: Mapped[str] = mapped_column(String(255), default="", server_default="")
    unit: Mapped[str] = mapped_column(String(25), default="", server_default="")
    hh_code: Mapped[str] = mapped_column(String(50), default="", server_default="")
    #  [{attribute_id, value}] đúng dạng gửi lên màn Thuộc tính của mã hàng; kiểm lại theo bộ thuộc tính của loại mã mỗi lần
    #  lưu, gửi duyệt và kích hoạt (bộ thuộc tính có thể đổi giữa chừng).
    attributes: Mapped[list | None] = mapped_column(JSON, nullable=True)
    reason_kind: Mapped[int] = mapped_column(SmallInteger, default=1, server_default="1")   # ItemCodeRequestReason
    note: Mapped[str] = mapped_column(String(500), default="", server_default="")
    status: Mapped[int] = mapped_column(SmallInteger, default=1, server_default="1", index=True)  # ItemCodeRequestStatus
    requester_employee_id: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")
    department_id: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0", index=True)
    company_id: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0", index=True)
    approval_instance_id: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")
    decision_note: Mapped[str] = mapped_column(String(500), default="", server_default="")
    misa_code: Mapped[str] = mapped_column(String(50), default="", server_default="")
    misa_by: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")
    misa_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    product_id: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")
