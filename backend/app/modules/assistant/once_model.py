"""Dấu *bản nháp đã xác nhận* của `confirm_draft` qua cổng MCP (bao-CR-810, plan `doc/erp/kho/plans/261225-confirm-draft-mot-lan`).

Mỗi lần xác nhận một bản nháp thì chèn MỘT dòng TRƯỚC khi tạo phiếu; ràng buộc duy nhất `(user_id, once_key)` là chốt thật: hai lần
gọi cùng lúc chỉ một lần chèn được, lần kia đọc dòng đã có và trả đúng phiếu đã lập. Bảng ở DB ERP (tên không mang tiền tố
`tab_agent_`, xem `core/agent_tables.py`). Trạng thái SMALLINT theo IntEnum (R2 / QĐ-11). Việc hằng ngày xóa dòng quá 90 ngày.
"""
from datetime import datetime
from enum import IntEnum

from sqlalchemy import BigInteger, Boolean, DateTime, Index, SmallInteger, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import AuditMixin, Base


class OnceState(IntEnum):
    WRITING = 1     # đang ghi
    DONE = 2        # đã xong
    UNCLEAR = 3     # lỗi chưa rõ: không biết phiếu đã lưu chưa
    PARTIAL = 4     # đã ghi một phần (lần nhận hàng ghi được ĐMH đầu, kế hoạch đã thành đề xuất chờ duyệt)


class AssistantOnce(Base, AuditMixin):
    __tablename__ = "tab_assistant_once"
    __table_args__ = (
        UniqueConstraint("user_id", "once_key", name="uq_tab_assistant_once_user_key"),
        Index("ix_tab_assistant_once_created_at", "created_at"),
    )

    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    once_key: Mapped[str] = mapped_column(String(64), nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False, default="")
    kind: Mapped[str] = mapped_column(String(20), nullable=False, default="")
    state: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=int(OnceState.WRITING))
    entity_id: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    doc_code: Mapped[str | None] = mapped_column(Text, nullable=True)     # đề nghị thanh toán tách tới 200 mã: không dùng VARCHAR
    message: Mapped[str | None] = mapped_column(Text, nullable=True)
    submitted: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    #  Ghi giờ UTC từ mã (không để máy DB tự điền) để so hạn 15 phút / 2 phút cùng một đồng hồ.
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
