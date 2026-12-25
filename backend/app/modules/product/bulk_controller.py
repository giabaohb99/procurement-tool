"""Thao tác hàng loạt với các mã đã tick ở danh sách (duoc-CR-909). Xóa thật vẫn đi qua `DELETE /api/products?ids=`.

Router này phải gắn TRƯỚC `status_controller`: đường `/{pid}/status` khai trước sẽ bắt `bulk` làm `pid` và trả 422.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.audit import record_many
from app.core.auth import get_perm_profile, require
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope

from .model import Product
from .references import load_reference_counts
from .schema import ProductBulkIds, ProductBulkStatusChange, ProductStatusChange
from .status_controller import apply_status_change

router = APIRouter(prefix="/api/products", tags=["product"])


def _load_products(db: Session, user, ids: list[int], action: str) -> list[Product]:
    """Các mã đã tick mà người gọi được đụng tới, theo mã; 404 khi không còn mã nào."""
    query = apply_scope(db.query(Product).filter(Product.id.in_(ids)), Product, "product", user, get_perm_profile(db, user), action)
    rows = query.order_by(Product.code, Product.id).all()
    if not rows:
        raise HTTPException(404, "Không tìm thấy sản phẩm nào trong các mã đã chọn")
    return rows


@router.post("/bulk/delete-check")
def check_bulk_delete(body: ProductBulkIds, db: Session = Depends(get_db), user=Depends(require("product", "delete"))):
    """Xem trước việc xóa nhiều mã: mã nào xóa được, mã nào đang có chứng từ nên phải giữ. Không xóa gì.

    Quyền `product.delete`, chỉ mã trong phạm vi được xóa; tối đa 500 mã. Trả `deletable` (`id`, `code`) và `blocked` (thêm
    `reason`, vd *2 dòng đơn mua hàng*).
    """
    rows = _load_products(db, user, body.ids, "delete")
    refs = load_reference_counts(db, [p.id for p in rows])
    return success({
        "deletable": [{"id": p.id, "code": p.code} for p in rows if p.id not in refs],
        "blocked": [{"id": p.id, "code": p.code, "reason": ", ".join(f"{n} {label}" for label, n in refs[p.id])}
                    for p in rows if p.id in refs],
    })


@router.post("/bulk/status")
def change_bulk_status(body: ProductBulkStatusChange, db: Session = Depends(get_db), user=Depends(require("product", "write"))):
    """Đổi trạng thái sử dụng của nhiều mã trong một lần: hoặc đổi hết, hoặc không đổi mã nào.

    Quyền `product.write`; tối đa 500 mã. Cùng luật với đổi từng mã: *Tạm ngưng* và *Ngưng* bắt buộc có `note` (thiếu là 400),
    ngưng thì bỏ tick đang dùng. Mã đã ở đúng trạng thái thì bỏ qua, không ghi nhật ký. Trả `changed` và `unchanged`.
    """
    rows = _load_products(db, user, body.ids, "read")
    change = ProductStatusChange(biz_status=body.biz_status, note=body.note)
    note = body.note.strip()
    messages: dict[int, str] = {}
    for obj in rows:
        lines = apply_status_change(obj, change)
        if lines:
            obj.updated_by = user.id
            messages[obj.id] = "; ".join(lines) + (f". Ghi chú: {note}" if note else "")
    record_many(db, user.id, "product", list(messages), "product_status", messages.__getitem__)
    db.commit()
    changed = len(messages)
    return success({"changed": changed, "unchanged": len(rows) - changed},
                   f"Đã đổi trạng thái {changed} mã" if changed else "Không có gì thay đổi")
