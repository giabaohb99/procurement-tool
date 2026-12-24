"""Tạo nhiều mã một lượt (duoc-CR-888): phần chung khai một lần, mỗi dòng một mã, tên và bộ thuộc tính riêng.

Mỗi dòng ra một mã ĐỘC LẬP trong `tab_product` như tạo từng mã; không có bảng cha hay cờ nhóm (D-025: `tab_product` là bảng mã).
Tạo hết hoặc không tạo mã nào: cả lô là một giao dịch.
"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.crud import commit_or_conflict
from app.modules.product.model import Product

from .schema import ProductBatchCheck, ProductBatchCreate
from .similar_service import find_similar_rows
from .value_service import ENTITY, apply_product_values


def find_taken_codes(db: Session, codes: list[str]) -> dict[str, Product]:
    """Mã đã có trong danh mục, khóa là mã viết hoa. Không lọc phạm vi: mã là duy nhất cả bảng."""
    wanted = [c for c in codes if c]
    return {p.code.upper(): p for p in db.query(Product).filter(Product.code.in_(wanted))} if wanted else {}


def check_batch(db: Session, base_query, data: ProductBatchCheck) -> list[dict]:
    """Từng dòng: mã đã có (`taken`) và các mã trùng bộ thuộc tính (`similar`), đúng thứ tự gửi lên."""
    taken = find_taken_codes(db, [r.code for r in data.rows])
    similar = find_similar_rows(db, base_query, data, [r.items for r in data.rows])
    return [{"taken": {"id": p.id, "code": p.code, "name": p.name} if (p := taken.get(row.code)) else None, "similar": found}
            for row, found in zip(data.rows, similar)]


def create_batch(db: Session, data: ProductBatchCreate, user_id: int) -> list[dict]:
    taken = find_taken_codes(db, [r.code for r in data.rows])
    if taken:
        raise HTTPException(400, f"Mã hàng đã có: {', '.join(sorted(taken))}. Chưa tạo mã nào, hãy đổi các mã này.")
    shared = data.base.model_dump(exclude_unset=True, exclude={"code", "name", "barcode"})   # mã vạch là của riêng từng mã
    created = []
    try:
        for row in data.rows:
            product = Product(**shared, code=row.code, name=row.name, created_by=user_id, updated_by=user_id)
            db.add(product)
            db.flush()
            if row.items:
                apply_product_values(db, product.id, row.items, user_id)
            created.append(product)
        out = [{"id": p.id, "code": p.code, "name": p.name} for p in created]
        for product in out:
            record(db, user_id, ENTITY, product["id"], "create", f"Tạo cùng lượt {len(out)} mã", doc_code=product["code"], commit=False)
        commit_or_conflict(db, "Có mã vừa được người khác tạo. Chưa tạo mã nào, hãy kiểm lại mã hàng.")
    except Exception:
        db.rollback()
        raise
    return out
