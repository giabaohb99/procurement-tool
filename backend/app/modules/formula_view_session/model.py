"""Bảng `tab_formula_view_session` (duoc-CR-818): MỘT dòng cho mỗi lần một người mở công thức của một bản định mức.

Bảng MÁY GHI (không `AuditMixin`, cùng nếp `tab_ui_event`), cố ý KHÔNG thêm cột vào `tab_audit_log`: nhật ký chỉ-thêm, phân vùng theo
năm, mà một phiên được cập nhật mỗi 30 giây. Không khóa ngoài:
  * `bom_id`: bản nháp xóa cứng thì phiên vẫn giữ làm dấu vết (cùng nếp nhật ký);
  * `view_audit_id`: `tab_audit_log` phân vùng `RANGE(YEAR(created_at))`, khóa chính `(id, created_at)`; MySQL không cho khóa ngoài trỏ
    vào bảng phân vùng. Hệ quả: dòng nhật ký bị dọn thì cột này treo, vô hại vì lịch sử chỉ tra `IN (id của trang)`.
Giữ 500 ngày rồi xóa hẳn (KHÔNG gói lên R2).
"""
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Index, Integer, SmallInteger
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import Base


class FormulaViewSession(Base):
    __tablename__ = "tab_formula_view_session"
    __table_args__ = (
        Index("ix_fvs_bom_started", "bom_id", "started_at"),        # số liệu theo bản
        Index("ix_fvs_user_started", "user_id", "started_at"),      # luật *trừ lướt* của phiên rỗng
        Index("ix_fvs_view_audit", "view_audit_id"),                # lịch sử + đếm *không đo được*
        Index("ix_fvs_open_beat", "end_reason", "last_beat_at"),    # việc đêm đóng phiên treo
        Index("ix_fvs_started", "started_at"),                      # dọn quá hạn
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(BigInteger)                 # lấy từ token, không bao giờ từ thân
    bom_id: Mapped[int] = mapped_column(BigInteger)
    view_audit_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)   # dòng `formula_view` gánh phiên này
    login_session_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)  # nối tới thiết bị, IP ở `tab_login_session`
    started_at: Mapped[datetime] = mapped_column(DateTime)           # đồng hồ cơ sở dữ liệu lúc mở
    last_beat_at: Mapped[datetime] = mapped_column(DateTime)         # lúc nhận nhịp (hay đóng) gần nhất; lúc mở = `started_at`
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    active_ms: Mapped[int] = mapped_column(Integer, default=0, server_default="0")   # tổng đã kẹp, luôn <= visible_ms
    visible_ms: Mapped[int] = mapped_column(Integer, default=0, server_default="0")  # tổng đã kẹp, <= (last_beat_at - started_at) + 2 giây
    beat_count: Mapped[int] = mapped_column(Integer, default=0, server_default="0")  # số nhịp đã nhận, cũng là số phiên bản cho `UPDATE`
    end_reason: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")   # `FormulaViewEndReason`
