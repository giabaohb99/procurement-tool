"""Gắn / bỏ tên pháp lý cho một hay nhiều mã (duoc-CR-812, plan P3 quyết 3, phase-01 mục 3.4).

Đường riêng `PUT /api/products/legal-name`, gác `legal_name.write` (người có `legal_name.write` mà KHÔNG có `product.write` vẫn gắn
được; PATCH sản phẩm cũ không nhận `legal_name_id`). Chữ `legal_name` do bộ đồng bộ `before_flush` của sản phẩm chép theo tên; bỏ tên
(id về trống) thì giữ chữ. Mã không đổi thì không ghi, không nhật ký; mỗi mã đổi thật một dòng `product_legal_name`, một commit cuối.
"""
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.orm.exc import StaleDataError

from app.core.audit import record
from app.core.crud import commit_or_conflict
from app.modules.product.model import Product

from .locking import lock_row
from .model import LegalName


def link_products(db: Session, products: list[Product], requested: int, legal_name_id: int | None, user_id: int) -> dict:
    """`products` đã lọc phạm vi; `requested` là số id gửi lên (đã bỏ trùng). Trả {changed, unchanged, warning?}."""
    if len(products) != requested:
        raise HTTPException(400, f"Có {requested - len(products)} mã không có hoặc ngoài phạm vi được phép")
    warning = ""
    name_row = None
    if legal_name_id is not None:
        # Khóa dòng tên TRƯỚC khi chép chữ (rà mã N1): `update_name` khóa cùng dòng này, nên gắn và đổi tên tuần tự, chữ trên mã không lệch.
        try:
            name_row = lock_row(db, LegalName, legal_name_id, "")
        except HTTPException as exc:
            raise HTTPException(400, f"Không có tên pháp lý với id {legal_name_id}") from exc
        if not name_row.is_active:
            warning = f"Tên pháp lý \"{name_row.name}\" đang ngưng dùng, vẫn gắn được"
    changed = []
    for prod in products:
        if prod.legal_name_id == legal_name_id:
            continue
        old = prod.legal_name_id
        prod.legal_name_id = legal_name_id
        prod.updated_by = user_id
        changed.append((prod.id, prod.code, old))
    if changed:
        try:
            db.flush()                                   # bộ đồng bộ chép chữ; id tên lạ ném 400 ở đây
        except (IntegrityError, StaleDataError) as exc:  # mã vừa bị xóa / tên vừa bị xóa giữa chừng
            db.rollback()
            raise HTTPException(400, "Mã hoặc tên pháp lý vừa bị xóa, hãy tải lại rồi thử lại") from exc
        target = f"tên pháp lý \"{name_row.name}\"" if name_row else "bỏ tên pháp lý"
        for pid, code, old in changed:
            record(db, user_id, "product", pid, "product_legal_name",
                   f"Mã {code}: {'gắn ' + target if name_row else target} (trước đó id {old if old else 'trống'})", commit=False)
        commit_or_conflict(db, "Tên pháp lý vừa bị xóa hoặc dữ liệu vừa đổi, hãy tải lại rồi thử lại")
    else:
        db.rollback()
    return {"changed": len(changed), "unchanged": len(products) - len(changed), "warning": warning}
