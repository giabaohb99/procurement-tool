"""Số của hai báo cáo sản phẩm theo từng ngày (duoc-CR-916), để vẽ đường *Số mã còn thiếu theo ngày*.

Máy ghi mỗi đêm một dòng cho mỗi (báo cáo, loại mã), tám dòng một ngày, nên không cần dọn. Không dùng `AuditMixin`: không ai sửa tay.
"""
from datetime import date, datetime
from enum import IntEnum

from sqlalchemy import JSON, BigInteger, Date, DateTime, Integer, SmallInteger, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import Base


class DailyReport(IntEnum):
    READINESS = 1      # Chưa đủ điều kiện lên đơn
    CLEANUP = 2        # Dữ liệu chưa sạch


class ProductReportDaily(Base):
    __tablename__ = "tab_product_report_daily"
    #  Đúng thứ tự cột của câu đọc: một báo cáo, một loại mã, một khoảng ngày.
    __table_args__ = (UniqueConstraint("report", "item_role", "day", name="uq_product_report_daily"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    report: Mapped[int] = mapped_column(SmallInteger)
    item_role: Mapped[int] = mapped_column(SmallInteger)
    day: Mapped[date] = mapped_column(Date)                       # ngày theo giờ VN
    scanned: Mapped[int] = mapped_column(Integer, default=0)      # số mã đã xét
    affected: Mapped[int] = mapped_column(Integer, default=0)     # số mã còn vướng ít nhất một điều
    #  {khóa điều: số mã}. Chưa vẽ, nhưng phải ghi từ đầu vì không dựng lại được số cũ.
    issue_counts: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
