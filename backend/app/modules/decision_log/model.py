"""Sổ vết quyết định (QLSX đợt đầu, kế hoạch 261128 P1 mục 1.6, CN-SX-13).

Mỗi dòng trả lời đủ sáu câu: phiếu nào (`entity`, `entity_id`, `doc_code`), việc gì (`action`), ai với vai trò gì lúc đó
(`actor_*`, chụp lại tại thời điểm quyết), lúc nào (`created_at`, máy chủ ghi), căn cứ (`evidence`, số liệu chụp lúc quyết),
lý do (`reason`) — kèm tệp đính kèm qua `FileLink(entity="decision_log")`.

Bảng CHỈ THÊM: không có đường sửa hay xóa. Ghi sai thì thêm một dòng `CORRECT` trỏ `corrects_id` về dòng sai. Không mang
`updated_*` vì không có gì để sửa. Phần "trước → sau" của dữ liệu nằm ở nhật ký thao tác, nối qua `audit_log_id`.
"""
from datetime import datetime

from sqlalchemy import JSON, BigInteger, DateTime, Index, SmallInteger, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import Base


class DecisionLog(Base):
    __tablename__ = "tab_decision_log"
    __table_args__ = (Index("ix_decision_log_entity", "entity", "entity_id"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    entity: Mapped[str] = mapped_column(String(50))
    entity_id: Mapped[int] = mapped_column(BigInteger)
    doc_code: Mapped[str] = mapped_column(String(50), default="", server_default="")
    action: Mapped[int] = mapped_column(SmallInteger)                      # DecisionAction
    actor_user_id: Mapped[int] = mapped_column(BigInteger, default=0)
    actor_employee_id: Mapped[int] = mapped_column(BigInteger, default=0)
    actor_name: Mapped[str] = mapped_column(String(150), default="", server_default="")
    actor_role_label: Mapped[str] = mapped_column(String(255), default="", server_default="")
    on_behalf_of: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    audit_log_id: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")
    evidence: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    reason: Mapped[str] = mapped_column(String(500), default="", server_default="")
    corrects_id: Mapped[int] = mapped_column(BigInteger, default=0, server_default="0")
