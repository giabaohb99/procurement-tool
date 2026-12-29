"""Đường API hành động trên cặp mã nhà cung cấp (duoc-CR-815): duyệt (một hay nhiều cặp), đặt mặc định, ngưng, mở lại.

Duyệt gác `product_supplier_code.approve` (hôm nay: Quản lý thu mua và `admin`); ba hành động còn lại gác `product_supplier_code.write`. Phạm vi lấy bằng `get_scoped` /
`apply_scope` ngay trong tệp này (bài BB-4 đếm chuỗi theo từng tệp controller). Khóa chết / hết chờ khóa là 409.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped

from . import approve_service, write_service
from .model import ProductSupplierCode
from .schema import PairApprove, PairStop
from .serializer import serialize_pair_detail
from .write_rules import NOT_FOUND

router = APIRouter(prefix="/api/product-supplier-codes", tags=["product_supplier_code"])


def _scoped_or_404(db: Session, user, pair_id: int) -> ProductSupplierCode:
    row = get_scoped(db, ProductSupplierCode, "product_supplier_code", pair_id, user, get_perm_profile(db, user), "write")
    if row is None:
        raise HTTPException(404, NOT_FOUND)
    return row


@router.post("/approve")
def approve_product_supplier_codes(data: PairApprove, db: Session = Depends(get_db), user=Depends(require("product_supplier_code", "approve"))):
    """Duyệt một hay nhiều cặp mã còn CHỜ DUYỆT từ trước duoc-CR-922 (tối đa 500), CẢ LÔ HOẶC KHÔNG GÌ. Chỉ cặp đã duyệt mới dùng để đổi mã bên họ ra mã của mình.

    Quyền `product_supplier_code.approve`. Cặp đã duyệt từ trước thì bỏ qua (đếm); cặp đã ngưng là 400; id không có hay ngoài phạm vi cùng một câu 400 *Không có cặp mã id N*, cả lô không ghi gì. Mã bên họ đã trỏ sang mã khác
    (cặp đã duyệt cùng nhà cung cấp, mã bên họ, tình trạng), hay hai cặp trong lô cùng mã bên họ mà khác mã, là 400 liệt kê tối đa
    20 dòng. Mã bên họ rỗng duyệt được, không đụng ai. Trả `approved`, `skipped` (id) kèm số đếm.
    """
    query = apply_scope(db.query(ProductSupplierCode).filter(ProductSupplierCode.id.in_(data.ids)), ProductSupplierCode, "product_supplier_code",
                        user, get_perm_profile(db, user), "approve")
    allowed = {row[0] for row in query.with_entities(ProductSupplierCode.id).all()}
    result = approve_service.approve_pairs(db, data.ids, user.id, allowed)
    return success({"approved": result.approved, "skipped": result.skipped,
                    "approved_count": len(result.approved), "skipped_count": len(result.skipped)},
                   f"Đã duyệt {len(result.approved)} cặp" + (f", bỏ qua {len(result.skipped)} cặp đang hiệu lực" if result.skipped else ""))


@router.post("/{pair_id}/set-default")
def set_default_product_supplier_code(pair_id: int, db: Session = Depends(get_db), user=Depends(require("product_supplier_code", "write"))):
    """Đặt cặp chưa ngưng làm MẶC ĐỊNH của bộ (mã, nhà cung cấp, tình trạng); cặp mặc định cũ thôi mặc định.

    Quyền `product_supplier_code.write`. Cặp đã ngưng là 400. Đã là mặc định thì không ghi gì.
    """
    _scoped_or_404(db, user, pair_id)
    result = write_service.set_default(db, pair_id, user.id)
    return success(serialize_pair_detail(db, result.pair), result.message or "Đã đặt mặc định")


@router.post("/{pair_id}/stop")
def stop_product_supplier_code(pair_id: int, data: PairStop | None = None, db: Session = Depends(get_db),
                               user=Depends(require("product_supplier_code", "write"))):
    """Ngưng cặp (chờ duyệt hay đã duyệt sang ngưng dùng); ghi chú ngưng tùy chọn tối đa 200 ký tự, chép vào ĐẦU ghi chú của cặp.

    Quyền `product_supplier_code.write` (ngưng chỉ làm HẸP phạm vi đổi mã nên không cần duyệt). Ghi chú sau khi ghép dài quá 500 ký tự là 400 (không tự cắt).
    Cặp đang mặc định thì cặp chưa ngưng kế tiếp của bộ nhận cờ (ưu tiên cặp đã duyệt). Cặp đã ngưng là 400.
    """
    _scoped_or_404(db, user, pair_id)
    result = write_service.stop_pair(db, pair_id, user.id, data.note if data else "")
    return success(serialize_pair_detail(db, result.pair), "Đã ngưng")


@router.post("/{pair_id}/reopen")
def reopen_product_supplier_code(pair_id: int, db: Session = Depends(get_db), user=Depends(require("product_supplier_code", "write"))):
    """Mở lại cặp đã ngưng, có HIỆU LỰC ngay. Mã bên họ đang hiệu lực cho một mã khác là 400. Bộ chưa có mặc định thì cặp này nhận cờ.

    Quyền `product_supplier_code.write`. Mã hay nhà cung cấp đã ngưng dùng là 400 (như thêm mới). Chỉ cặp đã ngưng mới mở lại được.
    """
    _scoped_or_404(db, user, pair_id)
    result = write_service.reopen_pair(db, pair_id, user.id)
    return success(serialize_pair_detail(db, result.pair), result.message or "Đã mở lại")
