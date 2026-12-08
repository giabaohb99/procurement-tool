"""Bảng chụp thiết bị NetBird của phân hệ Kế toán (duoc-CR-805, anh Được 08/12/2026: "tab_vpn_device bên ERP cũng có, sao
lại gọi ngược qua bên kia").

`tab_vpn_device` là SỔ GHI DANH của webvpn (mỗi lần app đăng ký máy thêm một dòng, dòng cũ không tự bỏ: một máy có thể có
nhiều dòng với IP cũ) nên không dùng được cho màn Thiết bị. Hiện trạng thật nằm ở NetBird; bảng này là ẢNH CHỤP danh sách
NetBird do ERP tự chụp (Celery mỗi 5 phút + lúc mở màn / bấm Làm mới). Webvpn tắt thì màn đọc lần chụp gần nhất.
Sau này ngắt hẳn webvpn chỉ cần đổi nguồn chụp sang gọi thẳng NetBird, màn hình không đổi.

Bảng do MÁY ghi (không có AuditMixin): mỗi lượt chụp thay toàn bộ — dòng không còn trên NetBird bị xóa hẳn.
"""
from datetime import datetime

from sqlalchemy import BigInteger, Boolean, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import Base


class VpnPeerSnapshot(Base):
    """Một thiết bị NetBird ở lượt chụp gần nhất (máy nhân viên hoặc máy chủ MISA)."""

    __tablename__ = "tab_vpn_peer"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    peer_id: Mapped[str] = mapped_column(String(64), unique=True)   # mã peer NetBird
    name: Mapped[str] = mapped_column(String(255), default="")
    hostname: Mapped[str] = mapped_column(String(255), default="")
    ip: Mapped[str] = mapped_column(String(45), default="")
    connected: Mapped[bool] = mapped_column(Boolean, default=False)   # trực tuyến LÚC CHỤP
    is_server: Mapped[bool] = mapped_column(Boolean, default=False)
    os: Mapped[str] = mapped_column(String(100), default="")
    version: Mapped[str] = mapped_column(String(50), default="")
    user_name: Mapped[str] = mapped_column(String(255), default="")
    user_email: Mapped[str] = mapped_column(String(255), default="")
    last_seen: Mapped[str] = mapped_column(String(40), default="")    # chuỗi ISO nguyên văn của NetBird
    captured_at: Mapped[datetime] = mapped_column(DateTime)          # giờ UTC của lượt chụp
