"""Gắn / bỏ pháp lý cho một hay nhiều mã (duoc-CR-812; duoc-CR-919: một mã gắn được NHIỀU pháp lý).

Đường riêng `PUT /api/products/legal-name`, gác `legal_name.write` (người có `legal_name.write` mà KHÔNG có `product.write` vẫn gắn
được; PATCH sản phẩm cũ không nhận `legal_name_id`). Đủ bộ pháp lý của mã nằm ở `LegalNameProduct`; `Product.legal_name_id` là pháp lý
CHÍNH = cái gắn trước nhất, chữ `legal_name` (Thu mua đang hiển thị) do bộ `before_flush` của sản phẩm chép theo nó. Bỏ pháp lý chính
thì cái gắn kế tiếp lên thay; bỏ hết thì giữ chữ. Mã không đổi thì không ghi; mỗi mã đổi thật một dòng `product_legal_name`.
"""
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.orm.exc import StaleDataError

from app.core.audit import record
from app.core.crud import commit_or_conflict
from app.modules.product.model import Product

from .locking import lock_row
from .model import LegalName, LegalNameProduct

CONFLICT = "Mã hoặc tên pháp lý vừa được người khác sửa hoặc xóa, hãy tải lại rồi thử lại"


def _lock_name(db: Session, legal_name_id: int) -> LegalName:
    #  Khóa dòng tên TRƯỚC khi chép chữ (rà mã N1): `update_name` khóa cùng dòng này, nên gắn và đổi tên tuần tự, chữ trên mã không lệch.
    try:
        return lock_row(db, LegalName, legal_name_id, "")
    except HTTPException as exc:
        raise HTTPException(400, f"Không có tên pháp lý với id {legal_name_id}") from exc


def _lock_products(db: Session, products: list[Product]) -> tuple[list[Product], dict[int, list[LegalNameProduct]]]:
    """Khóa các mã rồi đọc lại, kèm các dòng nối của từng mã theo thứ tự gắn."""
    ids = [p.id for p in products]
    locked = (db.query(Product).filter(Product.id.in_(ids)).order_by(Product.id).with_for_update()
              .execution_options(populate_existing=True).all())
    links: dict[int, list[LegalNameProduct]] = {}
    for row in db.query(LegalNameProduct).filter(LegalNameProduct.product_id.in_(ids)).order_by(LegalNameProduct.id).with_for_update():
        links.setdefault(row.product_id, []).append(row)
    return locked, links


def link_products(db: Session, products: list[Product], requested: int, legal_name_id: int | None, user_id: int, *,
                  remove: bool = False) -> dict:
    """Gắn THÊM pháp lý cho các mã; `remove` thì bỏ đúng pháp lý đó; `legal_name_id` trống thì bỏ mọi pháp lý.

    `products` đã lọc phạm vi; `requested` là số id gửi lên (đã bỏ trùng). Trả {changed, unchanged, warning}."""
    if len(products) != requested:
        raise HTTPException(400, f"Có {requested - len(products)} mã không có hoặc ngoài phạm vi được phép")
    name_row = _lock_name(db, legal_name_id) if legal_name_id is not None else None
    adding = name_row is not None and not remove
    warning = f"Tên pháp lý \"{name_row.name}\" đang ngưng dùng, vẫn gắn được" if adding and not name_row.is_active else ""
    locked, links = _lock_products(db, products)
    changed = []
    for prod in locked:
        rows = links.get(prod.id, [])
        if adding:
            if any(r.legal_name_id == legal_name_id for r in rows):
                continue
            db.add(LegalNameProduct(product_id=prod.id, legal_name_id=legal_name_id, created_by=user_id, updated_by=user_id))
            if prod.legal_name_id is None:
                prod.legal_name_id = legal_name_id
        else:
            dropped = [r for r in rows if name_row is None or r.legal_name_id == legal_name_id]
            if not dropped:
                continue
            for row in dropped:
                db.delete(row)
            left = [r.legal_name_id for r in rows if r not in dropped]
            if prod.legal_name_id not in left:
                prod.legal_name_id = left[0] if left else None
        prod.updated_by = user_id
        changed.append((prod.id, prod.code))
    if not changed:
        db.rollback()
        return {"changed": 0, "unchanged": len(products), "warning": warning}
    try:
        db.flush()                                   # bộ đồng bộ chép chữ của pháp lý chính
    except (IntegrityError, StaleDataError) as exc:  # mã / tên vừa bị xóa, hoặc người khác vừa gắn cùng pháp lý
        db.rollback()
        raise HTTPException(400, CONFLICT) from exc
    what = f"tên pháp lý \"{name_row.name}\" ({name_row.code})" if name_row else "mọi tên pháp lý"
    for pid, code in changed:
        record(db, user_id, "product", pid, "product_legal_name", f"Mã {code}: {'gắn' if adding else 'bỏ'} {what}", commit=False)
    commit_or_conflict(db, CONFLICT)
    return {"changed": len(changed), "unchanged": len(products) - len(changed), "warning": warning}


def list_product_names(db: Session, product_id: int) -> list[LegalName]:
    """Các pháp lý của một mã theo thứ tự gắn; pháp lý chính đứng đầu."""
    rows = (db.query(LegalName).join(LegalNameProduct, LegalNameProduct.legal_name_id == LegalName.id)
            .filter(LegalNameProduct.product_id == product_id).order_by(LegalNameProduct.id).all())
    primary = db.query(Product.legal_name_id).filter(Product.id == product_id).scalar()
    return sorted(rows, key=lambda r: r.id != primary)
