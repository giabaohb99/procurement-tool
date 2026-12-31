from sqlalchemy import BigInteger, Boolean, Integer, String, text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import Base, AuditMixin


class Role(Base, AuditMixin):
    __tablename__ = "tab_role"

    code: Mapped[str] = mapped_column(String(50), unique=True)
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(String(255), default="")

    #  THỨ TỰ HIỆN trên màn Phân quyền, người quản trị tự kéo thả (CR-172).
    #  Không phải `id`: vai trò tạo sau chưa chắc đứng cuối trong đầu người dùng,
    #  và danh sách xếp theo id thì mấy vai trò hay dùng nằm lẫn giữa vai trò
    #  hiếm dùng. Vai trò mới mặc định `0` nên nổi lên đầu; xếp lại một lần là
    #  xong. Sắp xếp luôn kèm `id` làm khóa phụ để hai vai trò cùng số không
    #  đảo chỗ nhau mỗi lần nạp.
    sort_order: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    #  Plan Sản xuất điều 55 (28/12): vai chỉ được thấy / lập / duyệt công nợ và yêu cầu thanh toán của MỘT số nguồn
    #  (`source_type`), cách nhau dấu phẩy, vd `production`. Rỗng là không giới hạn. Nằm trên chính vai nên chép vai (lập vai
    #  mới cùng cấu hình) thì cờ đi theo; `core/scoping` AND điều kiện nguồn vào grant của vai (migration sxdh837).
    source_limit: Mapped[str] = mapped_column(String(100), default="", server_default="")
    #  duoc-CR-944: vai chỉ xem một số LOẠI HÀNG (số `ItemRole`, cách nhau dấu phẩy, vd `4` là thành phẩm); rỗng là mọi loại. Vai trò
    #  chuẩn khai trong `seed.py`, chưa có đường sửa. Áp ở `core/item_role_limit`, cộng thêm giới hạn riêng của từng tài khoản.
    item_role_limit: Mapped[str] = mapped_column(String(50), default="", server_default="")


class Permission(Base, AuditMixin):
    """Quyền chi tiết theo (vai trò x đối tượng) — các cờ hành động + phạm vi dòng."""

    __tablename__ = "tab_permission"

    role_id: Mapped[int] = mapped_column(BigInteger, index=True)
    entity: Mapped[str] = mapped_column(String(50), index=True)
    can_read: Mapped[bool] = mapped_column(Boolean, default=False)
    can_create: Mapped[bool] = mapped_column(Boolean, default=False)
    can_write: Mapped[bool] = mapped_column(Boolean, default=False)
    can_delete: Mapped[bool] = mapped_column(Boolean, default=False)
    can_approve: Mapped[bool] = mapped_column(Boolean, default=False)
    can_cancel: Mapped[bool] = mapped_column(Boolean, default=False)
    can_print: Mapped[bool] = mapped_column(Boolean, default=False)
    can_export: Mapped[bool] = mapped_column(Boolean, default=False)
    #  duoc-CR-660: nhập file hàng loạt. `server_default` khớp migration `cr660imp01` — thiếu nó thì migration cũ chèn
    #  thẳng `tab_permission` (không kể cột này) hỏng trên DB dựng từ model (bộ test SQLite).
    can_import: Mapped[bool] = mapped_column(Boolean, default=False, server_default=text("0"))
    scope: Mapped[str] = mapped_column(String(10), default="own")  # own | dept | company | all
