from sqlalchemy import BigInteger, Boolean, Index, String, Text, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import AuditMixin, Base, SoftDeleteMixin


class Contract(Base, AuditMixin, SoftDeleteMixin):
    """Hợp đồng tổng quát — dùng cho nhiều đối tượng (Nhà cung cấp, Khách hàng…).

    Đơn giản: chỉ để biết đối tượng đã ký với công ty nào + đính kèm file HĐ thật.

    ai-CR-177: xóa MỀM (`SoftDeleteMixin`, migration `grp13`). Tệp đính kèm của hợp đồng đã xóa
    giữ nguyên trong DB; `apply_scope` / `get_scoped` tự giấu. Luật được xóa hay không vẫn ở
    `controller.delete_block_reason` (ai-CR-169). Mã `HD{id:05d}` sinh từ id nên không tái dùng.
    """

    __tablename__ = "tab_contract"
    #  bao-CR-818: màn hạn giấy tờ nơi gia công và chuông lọc theo (gia công, ngày hết hạn).
    __table_args__ = (Index("ix_tab_contract_processing", "is_processing", "end_date"),)

    code: Mapped[str] = mapped_column(String(50), default="")           # HD00001
    # MÃ tiếng Anh, bộ cố định `CONTRACT_PARTY_TYPE` ở `app/core/status_codes.py` (B-02).
    party_type: Mapped[str] = mapped_column(String(30), default="supplier")  # supplier | customer | other
    party_code: Mapped[str] = mapped_column(String(50), default="", index=True)  # mã đối tượng (vd mã NCC)
    party_name: Mapped[str] = mapped_column(String(255), default="")    # tên đối tượng
    company_id: Mapped[int] = mapped_column(BigInteger, default=0)       # công ty (pháp nhân mình) ký HĐ
    title: Mapped[str] = mapped_column(String(255), default="")         # tên/trích yếu HĐ
    # MÃ tiếng Anh, bộ giá trị cố định ở `app/core/contract_types.py` (CR-118). Rỗng = chưa
    # phân loại. Giữ VARCHAR(50) chứ không đổi sang Enum: thêm loại mới thì chỉ sửa danh sách
    # trong code, không phải ALTER bảng 177 dòng trên prod.
    contract_type: Mapped[str] = mapped_column(String(50), default="")
    start_date: Mapped[str] = mapped_column(String(10), default="")
    end_date: Mapped[str] = mapped_column(String(10), default="", index=True)
    signed: Mapped[bool] = mapped_column(Boolean, default=False)        # đã ký
    # MÃ tiếng Anh, bộ cố định `CONTRACT_STATUS` ở `app/core/status_codes.py` (B-02).
    # Đừng lẫn với `expiry` — cột này do người dùng đánh dấu, `expiry` do máy tính theo `end_date`.
    status: Mapped[str] = mapped_column(String(30), default="active")  # active|expired|liquidated|cancelled
    note: Mapped[str] = mapped_column(Text, default="")
    #  bao-CR-818 (chỉ THÊM cột, không đổi cột cũ của Thu mua): hợp đồng gia công nhắc trước 90 ngày (ô cấu hình
    #  `processor_expiry_warn_days`), hợp đồng thường giữ 30 ngày. `is_renewing` + `renewal_note`: hết hạn mà đang làm
    #  thủ tục ký lại thì nhãn vàng *Hết hạn, đang gia hạn* thay cho đỏ.
    is_processing: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("0"))
    is_renewing: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("0"))
    renewal_note: Mapped[str] = mapped_column(String(255), default="", server_default="")
