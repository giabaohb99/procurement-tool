"""Số tóm tắt trên tiêu đề các thẻ gập của trang mã (duoc-CR-897): bao nhiêu bản định mức, nơi dùng, lần mua, cặp mã, tệp.

Chỉ ĐẾM, không trả mã thành phần hay mã bản nào, nên không ghi dấu *Xem công thức*. Phạm vi do controller đưa vào, cùng điều kiện
với danh sách tương ứng để số trên thẻ bằng số dòng khi mở. Tối đa năm câu truy vấn, không đổi theo số dòng.
"""
from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.core.bom_codes import BomStatus
from app.core.supplier_code_codes import SupplierCodeStatus
from app.modules.attachment.model import FileLink
from app.modules.bom.content_access import BomAccess
from app.modules.bom.model import Bom
from app.modules.bom.where_used_service import count_where_used
from app.modules.product_supplier_code.model import ProductSupplierCode as Pair
from app.modules.purchase_history.model import PurchaseHistory

from .model import Product

FILE_ENTITIES = ("product_artwork", "product_certificate")


def count_boms(db: Session, product_id: int, scope_cond) -> dict:
    """`{total, active}`: mọi bản của mã và số bản đang hiệu lực."""
    stmt = select(func.count(), func.sum(case((Bom.status == int(BomStatus.ACTIVE), 1), else_=0))).where(Bom.product_id == product_id)
    if scope_cond is not None:
        stmt = stmt.where(scope_cond)
    total, active = db.execute(stmt).one()
    return {"total": int(total or 0), "active": int(active or 0)}


def count_supplier_codes(query) -> dict:
    """`{total, pending}` của `query` cặp mã đã lọc theo mã và phạm vi."""
    pending = func.sum(case((Pair.status == int(SupplierCodeStatus.PENDING), 1), else_=0))
    total, waiting = query.with_entities(func.count(Pair.id), pending).one()
    return {"total": int(total or 0), "pending": int(waiting or 0)}


def build_section_summary(db: Session, product: Product, *, can_read: dict[str, bool], bom_scope, used_scope, pair_query, access: BomAccess) -> dict:
    """Khóa nào người xem không có quyền thì là `null` (giao diện để trống, không hiện số 0 gây hiểu nhầm)."""
    purchases = files = None
    if can_read["product_purchase_history"]:
        purchases = int(db.scalar(select(func.count()).where(PurchaseHistory.product_code == product.code)) or 0)
    if can_read["product_file"]:
        files = int(db.scalar(select(func.count()).where(FileLink.entity.in_(FILE_ENTITIES), FileLink.entity_id == product.id)) or 0)
    return {
        "boms": count_boms(db, product.id, bom_scope) if can_read["bom"] else None,
        "where_used": count_where_used(db, product.id, used_scope, access=access) if can_read["bom_where_used"] else None,
        "purchases": purchases,
        "supplier_codes": count_supplier_codes(pair_query) if pair_query is not None else None,
        "files": files,
    }
