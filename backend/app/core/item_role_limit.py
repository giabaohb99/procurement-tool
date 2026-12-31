"""Giới hạn theo LOẠI HÀNG của từng người (duoc-CR-934): ô *Chỉ xem loại hàng* ở mục Ngoại lệ của hộp Phạm vi.

Lưu ở `tab_user_scope` với `dim = item_role`, `value` = số `ItemRole`; gắn vào cặp (tài khoản, vai trò) như công ty, phòng ban, nhân sự. Không
khai dòng nào là không giới hạn. Vai trò cũng tự mang giới hạn được (`tab_role.item_role_limit`, duoc-CR-944): khai cả hai thì lấy phần CHUNG. Nhiều vai trò thì vẫn là HỢP: vai trò khác cho xem sản phẩm mà không giới hạn thì người đó thấy đủ.

Vì sao không đổi `SCOPE_FIELDS["product"]` khỏi `PUBLIC`: mã hàng không có công ty, phòng ban hay người phụ trách, khai cột vào đó là vai trò
đang ở bậc *của mình* bị chặn sạch. Chứng từ (đơn mua, phiếu kho, đơn sản xuất) nối nhau bằng mã hàng và CỐ Ý không lọc theo giới hạn này.
"""
from fastapi import HTTPException
from sqlalchemy import false, select

from app.core.bom_content import CONTENT_ENTITIES
from app.core.product_codes import ItemRole

ITEM_ROLE_DIM = "item_role"
PRODUCT_ENTITY = "product"
#  Danh mục mã, các tab của trang mã và định mức CỦA mã.
ITEM_ROLE_LIMITED_ENTITIES = frozenset({
    PRODUCT_ENTITY, "product_purchase_history", "product_history", "product_supplier_code", "product_file", "bom_where_used", *CONTENT_ENTITIES})
_KNOWN = frozenset(int(r) for r in ItemRole)


def parse_role_limit(text: str | None) -> frozenset[int] | None:
    """Giới hạn ghi trên vai trò: `"3,4"` -> `{3, 4}`; rỗng -> `None` (mọi loại). Có ghi mà toàn giá trị hỏng thì tập rỗng, tức là chặn."""
    parts = [p.strip() for p in (text or "").split(",") if p.strip()]
    return frozenset(int(p) for p in parts if p.isdigit() and int(p) in _KNOWN) if parts else None


def _list_limits(entity: str, grant: dict) -> set[int] | None:
    """Loại hàng của một grant; `None` = không giới hạn. Có khai mà toàn giá trị hỏng thì tập rỗng (chặn, không nới ra)."""
    if entity not in ITEM_ROLE_LIMITED_ENTITIES:
        return None
    raw = ((grant.get("scope") or {}).get("inc") or {}).get(ITEM_ROLE_DIM)
    of_user = {v for v in raw if v in _KNOWN} if raw else None
    of_role = grant.get("item_role_limit")
    if of_role is None:
        return of_user
    return set(of_role) if of_user is None else of_user & of_role


def build_item_role_condition(model, entity: str, grant: dict):
    """Điều kiện loại hàng của một grant trên `model`; `None` khi không giới hạn. Model không nối được về mã hàng thì chặn."""
    roles = _list_limits(entity, grant)
    if roles is None:
        return None
    from app.modules.product.model import Product  # nhập trong hàm: tránh vòng nhập

    if not roles:
        return false()
    if hasattr(model, "item_role"):
        return model.item_role.in_(roles)
    for column, key in (("product_id", Product.id), ("product_code", Product.code)):
        if hasattr(model, column):
            return getattr(model, column).in_(select(key).where(Product.item_role.in_(roles)))
    return false()


def list_allowed_item_roles(profile: dict, entity: str, action: str) -> set[int] | None:
    """Loại hàng người này được làm `action`: `None` = mọi loại, tập rỗng = không grant nào cấp quyền."""
    out: set[int] = set()
    for grant in profile.get("grants", []):
        perms = grant["perms"].get(entity)
        if not perms or not perms.get(action):
            continue
        roles = _list_limits(entity, grant)
        if roles is None:
            return None
        out |= roles
    return out


def ensure_item_role_allowed(profile: dict, action: str, item_role: int | None) -> None:
    """403 khi tạo mã, hoặc đổi mã sang, một loại hàng nằm ngoài giới hạn của người gọi."""
    allowed = list_allowed_item_roles(profile, PRODUCT_ENTITY, action)
    if allowed is not None and int(item_role or 0) not in allowed:
        raise HTTPException(403, "Tài khoản của bạn chỉ được làm với một số loại hàng, không gồm loại mã này")


def ensure_no_item_role_limit(profile: dict) -> None:
    """403 cho đường nhập tệp cả danh mục: một tệp chạm mọi loại hàng nên người bị giới hạn không dùng được."""
    limited = [g for g in profile.get("grants", []) if _list_limits(PRODUCT_ENTITY, g) is not None]
    if limited and list_allowed_item_roles(profile, PRODUCT_ENTITY, "read") is not None:
        raise HTTPException(403, "Tài khoản của bạn chỉ được làm với một số loại hàng nên không nhập tệp danh mục sản phẩm được")
