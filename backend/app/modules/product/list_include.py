"""Trường tùy chọn của danh sách mã `GET /api/products` (duoc-CR-824, BE-1): `include=bom,legal` và lọc `has_active_bom`.

- `include=bom`: mỗi dòng thêm `has_active_bom` (mã có ít nhất một bản định mức đang hiệu lực). Chỉ là có / không, không lộ công
  thức nên chỉ cần `product.read` như danh sách.
- `include=legal`: mỗi dòng thêm `legal_display` + `legal_display_label` (chín giá trị tính từ giấy tờ, cùng hàm
  `check_product_legal` với thẻ sản phẩm). CHỈ có giá trị khi người gọi có `legal_name.read`; thiếu quyền thì hai khóa là `null`
  (không rò, không báo lỗi để màn vẫn dựng được).
- Không gửi `include` thì danh sách y như cũ. Tính THEO LÔ cho cả trang: một truy vấn `has_active_bom`, một truy vấn pháp lý,
  không N+1. Danh sách mã KHÔNG đi qua `core/catalog_read_cache` nên kết quả theo quyền không bị đệm chung giữa hai người.
- Lọc `has_active_bom=true|false` dùng `EXISTS` / `NOT EXISTS` trên `tab_bom (product_id, status)`; không phụ thuộc `include`.
"""
from fastapi import HTTPException
from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from app.core import bom_codes as bc
from app.core.auth import user_has_permission
from app.modules.bom.model import Bom
from app.modules.legal_name.legal_check import check_product_legal
from app.modules.legal_name.legal_state import read_legal_warn_days

from .model import Product

INCLUDE_KEYS = ("bom", "legal")
INCLUDE_MAX_LENGTH = 30
LEGAL_CHUNK = 1000        # số mã mỗi lượt gọi kiểm pháp lý (xuất Excel tới 5.000 mã)


def parse_include(raw: str | None) -> set[str]:
    """`include` dạng `bom,legal` -> tập khóa; khóa lạ là 422 (không bỏ qua im lặng)."""
    keys = {part.strip().lower() for part in (raw or "").split(",") if part.strip()}
    unknown = keys - set(INCLUDE_KEYS)
    if unknown:
        raise HTTPException(422, "Tham số include chỉ nhận: " + ", ".join(INCLUDE_KEYS))
    return keys


def _active_bom_exists():
    return exists().where(Bom.product_id == Product.id, Bom.status == int(bc.BomStatus.ACTIVE))


def apply_has_active_bom_filter(query, value: bool | None):
    """true: chỉ mã có bản hiệu lực; false: chỉ mã chưa có; None: không lọc."""
    if value is None:
        return query
    cond = _active_bom_exists()
    return query.filter(cond if value else ~cond)


def attach_includes(db: Session, user, rows: list[dict], include: set[str]) -> None:
    """Gắn trường tùy chọn vào các dòng đã dựng (sửa tại chỗ). `rows` phải có khóa `id`."""
    if not include or not rows:
        return
    ids = [r["id"] for r in rows]
    if "bom" in include:
        have = set(db.scalars(select(Bom.product_id).where(Bom.product_id.in_(ids),
                                                           Bom.status == int(bc.BomStatus.ACTIVE)).distinct()))
        for r in rows:
            r["has_active_bom"] = r["id"] in have
    if "legal" in include:
        allowed = user_has_permission(db, user, "legal_name", "read")
        checks: dict = {}
        if allowed:
            warn_days = read_legal_warn_days()
            for start in range(0, len(ids), LEGAL_CHUNK):
                checks.update(check_product_legal(db, ids[start:start + LEGAL_CHUNK], warn_days=warn_days))
        for r in rows:
            chk = checks.get(r["id"])
            r["legal_display"] = int(chk.display) if chk else None
            r["legal_display_label"] = chk.label if chk else None

