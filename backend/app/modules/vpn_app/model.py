"""Bảng riêng của nhánh app nhân viên trên ERP (duoc-CR-805) — không phải bản gương, webvpn không có bảng tương ứng."""
from datetime import datetime

from sqlalchemy import BigInteger, DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import Base


class VpnPasswordReset(Base):
    """Một lượt Quên mật khẩu của app: phiên (`token_hash`) nối ba bước + mã OTP gửi qua email (`otp_hash`).

    Chỉ lưu SHA-256, không lưu mã thô. Bảng do máy ghi nên không mang cột người tạo / người sửa.
    """

    __tablename__ = "tab_vpn_password_reset"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    remote_user_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    token_hash: Mapped[str] = mapped_column(String(64), default="", unique=True)
    otp_hash: Mapped[str] = mapped_column(String(64), default="")
    otp_attempts: Mapped[int] = mapped_column(Integer, default=0)
    expires_at: Mapped[datetime] = mapped_column(DateTime)          # giờ UTC không múi
    verified_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    used_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    requested_ip: Mapped[str] = mapped_column(String(45), default="", index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    requested_at: Mapped[datetime] = mapped_column(DateTime)       # giờ UTC không múi — đếm trần theo giờ
