from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, Field, field_validator
from app.modules.employee.field_limits import Str10, Str50

#  Giới hạn bám theo ĐÚNG cột trong `model.py` — `code` 50, `name` 100,
#  `description` 255. Không khai ở đây thì chuỗi dài hơn cột đi thẳng xuống
#  MySQL và vỡ ở tầng CSDL: người dùng nhận **500 internal_error** thay vì một
#  câu nói rõ sai chỗ nào (ép ra được 25/08/2026, tên 300 ký tự).
RoleCode = Annotated[str, Field(min_length=1, max_length=50)]
RoleName = Annotated[str, Field(min_length=1, max_length=100)]
RoleDescription = Annotated[str, Field(max_length=255)]
#  Plan Sản xuất điều 55: nguồn công nợ / yêu cầu thanh toán vai được thấy, cách nhau dấu phẩy; rỗng là không giới hạn.
RoleSourceLimit = Annotated[str, Field(max_length=100)]


def _check_source_limit(value):
    from app.core.permissions import SOURCE_LIMIT_CHOICES, parse_source_limit

    if value is None:
        return value
    parts = parse_source_limit(value)
    bad = [p for p in parts if p not in SOURCE_LIMIT_CHOICES]
    if bad:
        raise ValueError("Nguồn không hợp lệ: " + ", ".join(bad))
    return ",".join(parts)


def _strip_spaces(value: str | None) -> str | None:
    """Cắt khoảng trắng TRƯỚC khi Pydantic đo độ dài.

    Không cắt thì `"   "` dài 3 ký tự nên lọt qua `min_length=1`, và vai trò ra
    một dòng trắng trong cột trái màn Phân quyền — nhìn như danh sách bị lỗi mà
    không ai đoán ra vì sao (ép ra được 25/08/2026).
    """
    return value.strip() if isinstance(value, str) else value


class RoleCreate(BaseModel):
    code: RoleCode
    name: RoleName
    description: RoleDescription = ""
    source_limit: RoleSourceLimit = ""

    _src = field_validator("source_limit")(_check_source_limit)

    _cat = field_validator("code", "name", "description", mode="before")(_strip_spaces)


class RoleUpdate(BaseModel):
    name: RoleName | None = None
    description: RoleDescription | None = None
    source_limit: RoleSourceLimit | None = None

    _src = field_validator("source_limit")(_check_source_limit)

    _cat = field_validator("name", "description", mode="before")(_strip_spaces)


class RoleOrder(BaseModel):
    """Toàn bộ dãy vai trò theo đúng thứ tự muốn lưu."""

    role_ids: list[int]


class RoleOut(BaseModel):
    id: int
    code: str
    name: str
    description: str = ""
    sort_order: int = 0
    source_limit: str = ""   # plan Sản xuất điều 55
    item_role_limit: str = ""   # duoc-CR-944: loại hàng vai này được xem, chỉ đọc
    updated_at: datetime | None = None   # bao-CR-294 — cột "Ngày cập nhật" (roles sort phía client)
    model_config = {"from_attributes": True}


class PermissionItem(BaseModel):
    entity: Str50
    can_read: bool = False
    can_create: bool = False
    can_write: bool = False
    can_delete: bool = False
    can_approve: bool = False
    can_cancel: bool = False
    can_print: bool = False
    can_export: bool = False
    can_import: bool = False
    scope: Str10 = "own"


class PermissionUpdate(BaseModel):
    """Cập nhật toàn bộ ma trận quyền của 1 vai trò."""

    permissions: list[PermissionItem]
