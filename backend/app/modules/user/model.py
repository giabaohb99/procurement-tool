from typing import TYPE_CHECKING, Optional

from sqlalchemy import BigInteger, Boolean, SmallInteger, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.base_model import Base, AuditMixin

if TYPE_CHECKING:
    from app.modules.attachment.model import StoredFile


class User(Base, AuditMixin):
    __tablename__ = "tab_user"

    email: Mapped[str] = mapped_column(String(255), default="", index=True)
    google_sub: Mapped[str] = mapped_column(String(100), default="")
    password_hash: Mapped[str] = mapped_column(String(255), default="")
    employee_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)
    # Ảnh đại diện = 1 file trong hệ thống (tab_file.id), 0 = chưa có. KHÔNG lưu URL
    # chuỗi nữa: mọi ảnh — kể cả ảnh Google — đều tải hẳn về storage của mình để chỉ
    # còn MỘT nguồn, và đổi ảnh thì xóa được file cũ (hết file rác). Đọc URL qua
    # property `avatar` bên dưới; ghi thì đi qua user/service.set_user_avatar().
    avatar_file_id: Mapped[int] = mapped_column(BigInteger, default=0)
    # Ảnh chữ ký cá nhân (URL trên storage) — người dùng tự tải lên ở Trang cá nhân
    signature: Mapped[str] = mapped_column(String(500), default="")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    # bao-CR-349: tự tắt email thông báo luồng duyệt cho RIÊNG tài khoản này. Chỉ chặn thư
    # workflow — thư đặt lại mật khẩu / cấp tài khoản vẫn gửi, vì đó là thư người dùng tự
    # yêu cầu và tắt nó đi thì họ mất đường vào hệ thống. Chuông trong app và thông báo đẩy
    # không đi qua công tắc này.
    notify_email: Mapped[bool] = mapped_column(Boolean, default=True)
    # bao-CR-360: "đời" của vé đăng nhập. Mọi vé mang `ver` khác giá trị này đều bị
    # chặn ở `core/auth._check_session`. Tăng số này = đăng xuất MỌI thiết bị, hiệu
    # lực tức thì (đổi mật khẩu, khóa tài khoản, quản trị bắt đăng nhập lại) — khác
    # với thu hồi từng phiên, thứ đi qua `tab_login_session.revoked_at` và có đệm
    # tối đa 60 giây. Không bao giờ giảm, không bao giờ đặt lại về 1.
    token_version: Mapped[int] = mapped_column(SmallInteger, default=1)

    # viewonly + lazy="selectin": danh sách nhiều user nạp gộp file trong 1 truy vấn
    # IN, khỏi N+1 ở màn danh sách nhân sự/bình luận. Không có FK cứng nên phải
    # chỉ rõ primaryjoin + foreign().
    avatar_file: Mapped[Optional["StoredFile"]] = relationship(
        "StoredFile",
        primaryjoin="foreign(User.avatar_file_id) == StoredFile.id",
        viewonly=True,
        uselist=False,
        lazy="selectin",
    )

    @property
    def avatar(self) -> str:
        """URL ảnh đại diện để hiển thị — giữ nguyên kiểu chuỗi như trước để mọi nơi
        đang đọc `user.avatar` (đăng nhập, bình luận, phiếu hỗ trợ, nhân sự) không đổi.
        Ưu tiên bản thumbnail (avatar vẽ 32–144px, tải nguyên tệp gốc là phí băng
        thông); ảnh cũ chưa có thumb thì vẫn về bản gốc."""
        f = self.avatar_file
        if not f:
            return ""
        return f.thumb_url or f.url or ""


class UserRole(Base, AuditMixin):
    __tablename__ = "tab_user_role"
    #  duoc-CR-653 (M2): một vai trò chỉ một dòng cho mỗi tài khoản — migration `jobposrole01` dọn trùng rồi mới tạo.
    __table_args__ = (UniqueConstraint("user_id", "role_id", name="uq_user_role_user_role"),)

    user_id: Mapped[int] = mapped_column(BigInteger, index=True)
    role_id: Mapped[int] = mapped_column(BigInteger, index=True)
    #  duoc-CR-653: 0 = quản trị gán tay; >0 = id chức vụ khiến HỆ THỐNG tự cấp dòng này.
    #  Chỉ dòng >0 mới bị gỡ khi nhân sự đổi/bỏ chức vụ — dòng gán tay không bao giờ bị đụng.
    granted_by_position_id: Mapped[int] = mapped_column(
        BigInteger, default=0, server_default="0", index=True)


class UserScope(Base, AuditMixin):
    """Phạm vi dữ liệu theo NGƯỜI DÙNG (Lớp B). Mỗi dòng = 1 giá trị được cấp/loại trừ.

    entity = ''  → áp CHUNG cho mọi chức năng (phạm vi tổng);
    entity = 'purchase_request'... → override riêng cho chức năng đó.
    dim = company (value = company_id) | department (value = tên phòng ban) | employee | item_role (value = số `ItemRole`, duoc-CR-934).
    is_exclude = True → loại trừ giá trị này.
    """

    __tablename__ = "tab_user_scope"

    user_id: Mapped[int] = mapped_column(BigInteger, index=True)
    role_id: Mapped[int] = mapped_column(BigInteger, default=0, index=True)  # phạm vi theo từng vai trò của user
    entity: Mapped[str] = mapped_column(String(50), default="", index=True)  # dự phòng override theo chức năng
    dim: Mapped[str] = mapped_column(String(20), default="company")          # company | department | employee | item_role
    value: Mapped[str] = mapped_column(String(100), default="")
    is_exclude: Mapped[bool] = mapped_column(Boolean, default=False)
