from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Numeric, SmallInteger, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.advance_codes import AdvancePaymentMethod, AdvanceStatus
from app.core.base_model import AuditMixin, Base, SoftDeleteMixin


class AdvanceRequest(Base, AuditMixin, SoftDeleteMixin):
    """Phiếu đề nghị tạm ứng (PĐNTU) của MỘT đơn mua hàng — mẫu 001/BM/PKT.

    Nhân sự thu mua xin công ty ứng tiền để chi cho đơn (đặt cọc, phí vận chuyển, phí phát sinh...). Tiền đã ứng được
    cấn trừ lại trên phiếu đề nghị thanh toán của chính đơn đó qua bảng `tab_payment_request_advance`.
    Xóa MỀM; chỉ phiếu Nháp mới sửa / xóa được.
    """

    __tablename__ = "tab_advance_request"

    code: Mapped[str] = mapped_column(String(50), default="", index=True)          # PDNTU00012
    po_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    po_code: Mapped[str] = mapped_column(String(50), default="", index=True)
    # Bản chụp từ đơn lúc lập phiếu: "Đối tượng" trên bản in là NCC của đơn.
    supplier_code: Mapped[str] = mapped_column(String(50), default="")
    supplier_name: Mapped[str] = mapped_column(String(255), default="")
    company_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)      # pháp nhân của đơn
    department_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)   # phòng của người lập
    request_date: Mapped[str] = mapped_column(String(10), default="")
    content: Mapped[str] = mapped_column(Text, default="")                          # "Nội dung" trên bản in
    payment_method: Mapped[int] = mapped_column(SmallInteger, default=int(AdvancePaymentMethod.CASH))
    # Thông tin chuyển khoản — chỉ có nghĩa khi hình thức là Chuyển khoản; tài khoản của NGƯỜI NHẬN tạm ứng.
    bank_account_name: Mapped[str] = mapped_column(String(255), default="")
    bank_account_no: Mapped[str] = mapped_column(String(50), default="")
    bank_name: Mapped[str] = mapped_column(String(255), default="")
    total: Mapped[float] = mapped_column(Numeric(18, 2), default=0)                 # = tổng các dòng chi phí
    note: Mapped[str] = mapped_column(Text, default="")
    reject_reason: Mapped[str] = mapped_column(Text, default="")                    # lý do lần từ chối gần nhất
    status: Mapped[int] = mapped_column(SmallInteger, default=int(AdvanceStatus.DRAFT), index=True)
    approved_by: Mapped[int] = mapped_column(BigInteger, default=0)
    approved_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    paid_by: Mapped[int] = mapped_column(BigInteger, default=0)
    paid_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class AdvanceRequestLine(Base, AuditMixin):
    """Một khoản chi phí tạm ứng. `po_item_id = 0` nghĩa là chi cho CẢ ĐƠN, khác 0 là chi cho đúng một dòng hàng."""

    __tablename__ = "tab_advance_request_line"

    request_id: Mapped[int] = mapped_column(BigInteger, index=True)
    po_item_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    product_code: Mapped[str] = mapped_column(String(50), default="")     # bản chụp từ dòng hàng
    product_name: Mapped[str] = mapped_column(String(255), default="")
    description: Mapped[str] = mapped_column(String(355), default="")     # diễn giải khoản chi
    amount: Mapped[float] = mapped_column(Numeric(18, 2), default=0)
    note: Mapped[str] = mapped_column(String(355), default="")


class PaymentRequestAdvance(Base, AuditMixin):
    """Phần tạm ứng được CẤN TRỪ trên một phiếu đề nghị thanh toán.

    Số còn cấn trừ được của một phiếu tạm ứng KHÔNG lưu: tính khi đọc = total - tổng `amount` của các dòng ở đây mà phiếu
    đề nghị thanh toán còn sống (chưa xóa, chưa bị từ chối). Nhờ vậy xóa nháp / từ chối phiếu thanh toán là tiền tạm ứng
    tự quay lại, không phải gỡ tay.
    """

    __tablename__ = "tab_payment_request_advance"

    payment_request_id: Mapped[int] = mapped_column(BigInteger, index=True)
    advance_id: Mapped[int] = mapped_column(BigInteger, index=True)
    amount: Mapped[float] = mapped_column(Numeric(18, 2), default=0)
