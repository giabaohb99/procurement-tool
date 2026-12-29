"""Đường API cặp mã nhà cung cấp (duoc-CR-815): danh sách (lõi B13), chi tiết, thêm, sửa, xóa.

Không có khóa quyền riêng (plan quyết 1): ĐỌC gác `require_any(bom.read, supplier.read)`, phạm vi theo khóa người đó thật sự giữ
(`scope.pick_read_entity`, quyết 20); GHI gác `product.write`. Duyệt, ngưng, mở lại, đặt mặc định ở `action_controller.py`. Mọi đường
ghi chạy qua `write_service` (đọc khóa dòng, `flush_or_conflict`, nhật ký ở cấp mã); khóa chết / hết chờ khóa là 409, khóa duy nhất
lọt thành 400. Không có đường HTTP cho hàm đổi mã (Kho gọi hàm Python `resolve.resolve_supplier_item`).
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require, require_any
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope, get_scoped

from . import list_export_service, write_service
from .list_service import apply_filters, list_pairs
from .model import ProductSupplierCode
from .schema import PairCreate, PairUpdate
from .scope import pick_export_entity, pick_read_entity
from .serializer import serialize_pair_detail
from .write_rules import NOT_FOUND

router = APIRouter(prefix="/api/product-supplier-codes", tags=["product_supplier_code"])
read_gate = require_any(("bom", "read"), ("supplier", "read"))
export_gate = require_any(("bom", "export"), ("supplier", "export"))


def _writable_or_404(db: Session, user, pair_id: int) -> ProductSupplierCode:
    row = get_scoped(db, ProductSupplierCode, "product", pair_id, user, get_perm_profile(db, user), "write")
    if row is None:
        raise HTTPException(404, NOT_FOUND)
    return row


@router.get("")
def list_product_supplier_codes(
    supplier_id: int | None = Query(None, description="Chỉ cặp của nhà cung cấp này"),
    product_id: int | None = Query(None, description="Chỉ cặp của mã này"),
    supplier_item_code: str = Query("", max_length=100, description="Mã bên họ: đúng hay đầu mã; dưới 2 ký tự bỏ qua"),
    q: str = Query("", max_length=100, description="Tìm trong mã và tên của mình như màn Sản phẩm, không cần dấu; dưới 2 ký tự bỏ qua"),
    stock_condition: list[int] | None = Query(None, max_length=3, description="Tình trạng hàng (1 thường, 2 lỗi, 3 thu hồi), nhiều giá trị"),
    status: list[int] | None = Query(None, max_length=3, description="Trạng thái (1 chờ duyệt, 2 hiệu lực, 3 ngưng), nhiều giá trị"),
    sort_by: str | None = Query(None, description="supplier_code (mặc định), supplier_item_code, supplier_item_name, product_code, "
                                                    "stock_condition, status, conversion_factor, updated_at"),
    sort_dir: str | None = Query(None, description="asc (mặc định) hoặc desc"),
    page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=200, description="Số dòng mỗi trang, tối đa 200"),
    db: Session = Depends(get_db), user=Depends(read_gate),
):
    """Danh sách cặp mã nhà cung cấp kèm mã, tên của mình, đơn vị bên họ, người duyệt (lõi báo cáo B13).

    Quyền `bom.read` hoặc `supplier.read` (một trong hai). Mọi người có `supplier.read` (Thu mua, Kho, Trưởng phòng, Quản lý công ty)
    xem được mọi cặp. Xếp tại máy chủ (ô trống xuống cuối, khóa phụ id); khóa xếp lạ là 422. Số truy vấn cố định bất kể số dòng.
    """
    entity = pick_read_entity(db, user)
    query = apply_scope(db.query(ProductSupplierCode), ProductSupplierCode, entity, user, get_perm_profile(db, user), "read")
    query = apply_filters(query, supplier_id=supplier_id, product_id=product_id, supplier_item_code=supplier_item_code, q=q,
                          conditions=stock_condition, statuses=status)
    return success(list_pairs(db, query, sort_by, sort_dir, (page - 1) * page_size, page_size))


#  ⚠️ `/export` khai TRƯỚC `/{pair_id}`: khai sau thì FastAPI bắt `export` làm `pair_id` (kiểu int) và trả 422.
@router.get("/export")
def export_product_supplier_codes(
    supplier_id: int | None = Query(None, description="Như danh sách"),
    product_id: int | None = Query(None, description="Như danh sách"),
    supplier_item_code: str = Query("", max_length=100, description="Như danh sách"),
    q: str = Query("", max_length=100, description="Như danh sách"),
    stock_condition: list[int] | None = Query(None, max_length=3, description="Như danh sách"),
    status: list[int] | None = Query(None, max_length=3, description="Như danh sách"),
    sort_by: str | None = Query(None, description="Như danh sách"),
    sort_dir: str | None = Query(None, description="Như danh sách"),
    db: Session = Depends(get_db), user=Depends(export_gate), _read=Depends(read_gate),
):
    """Xuất Excel danh sách cặp mã nhà cung cấp (B13) theo đúng bộ lọc và thứ tự của danh sách.

    Quyền `bom.export` hoặc `supplier.export` (một trong hai), VÀ quyền đọc của danh sách (`bom.read` hoặc `supplier.read`).
    Phạm vi theo khóa xuất người đó giữ. Tối đa 5.000 dòng (quá thì 400, hãy thu hẹp bộ lọc). Ghi `tab_export_log` kèm bộ lọc.
    """
    entity = pick_export_entity(db, user)
    query = apply_scope(db.query(ProductSupplierCode), ProductSupplierCode, entity, user, get_perm_profile(db, user), "export")
    query = apply_filters(query, supplier_id=supplier_id, product_id=product_id, supplier_item_code=supplier_item_code, q=q,
                          conditions=stock_condition, statuses=status)
    filters = {"supplier_id": supplier_id, "product_id": product_id, "supplier_item_code": supplier_item_code.strip(), "q": q.strip(),
               "stock_condition": ",".join(map(str, stock_condition or [])), "status": ",".join(map(str, status or [])),
               "sort_by": sort_by, "sort_dir": sort_dir}
    return list_export_service.export_pairs(db, user, query, sort_by, sort_dir, filters)


@router.get("/{pair_id}")
def get_product_supplier_code(pair_id: int, db: Session = Depends(get_db), user=Depends(read_gate)):
    """Chi tiết một cặp kèm cảnh báo tính lúc đọc.

    Quyền `bom.read` hoặc `supplier.read`. Cảnh báo không lưu, không chặn: hệ số lệch số tính từ hai đơn vị (`factor_differs_from_units`),
    mã chưa có đơn vị tồn (`product_no_stock_unit`), mã hay nhà cung cấp đã ngưng. Không có hoặc ngoài phạm vi: 404.
    """
    row = get_scoped(db, ProductSupplierCode, pick_read_entity(db, user), pair_id, user, get_perm_profile(db, user), "read")
    if row is None:
        raise HTTPException(404, NOT_FOUND)
    return success(serialize_pair_detail(db, row))


@router.post("")
def create_product_supplier_code(data: PairCreate, db: Session = Depends(get_db), user=Depends(require("product", "write"))):
    """Thêm một cặp mã, có HIỆU LỰC ngay không qua duyệt. Dòng đầu chưa ngưng của bộ (mã, nhà cung cấp, tình trạng) tự thành mặc định.

    Quyền `product.write`. Mã phải đang dùng, nhà cung cấp phải đang dùng; trùng mã bên họ trong bộ (không phân biệt hoa thường, dấu)
    là 400. Không gửi hệ số thì tự tính khi hai đơn vị cùng nhóm vật lý (khối lượng, thể tích, dài, diện tích), còn lại là 1;
    `lượng của mình = lượng bên họ x hệ số`. Mã bên họ đang hiệu lực cho một mã khác là 400 nêu mã đó. Chờ khóa ghi quá 10 giây là 409.
    """
    result = write_service.create_pair(db, data.model_dump(exclude_unset=True), user.id)
    return success(serialize_pair_detail(db, result.pair), "Đã thêm cặp mã", 201)


@router.patch("/{pair_id}")
def update_product_supplier_code(pair_id: int, data: PairUpdate, db: Session = Depends(get_db), user=Depends(require("product", "write"))):
    """Sửa cặp mã. Mã sản phẩm, nhà cung cấp, tình trạng hàng không sửa được (xóa rồi thêm lại).

    Quyền `product.write`. Sửa xong giữ nguyên trạng thái, không phải duyệt lại; mã bên họ đang hiệu lực cho một mã khác là 400.
    Gửi lại y nguyên thì không ghi gì. Trùng mã bên họ trong bộ là 400.
    """
    _writable_or_404(db, user, pair_id)
    result = write_service.update_pair(db, pair_id, data.model_dump(exclude_unset=True), user.id)
    return success(serialize_pair_detail(db, result.pair), result.message or "Đã cập nhật")


@router.delete("/{pair_id}")
def delete_product_supplier_code(pair_id: int, db: Session = Depends(get_db), user=Depends(require("product", "write"))):
    """Xóa cặp ở mọi trạng thái (không bảng nào trỏ vào cặp). Dòng mặc định bị xóa thì dòng chưa ngưng kế tiếp của bộ nhận cờ.

    Quyền `product.write`.
    """
    _writable_or_404(db, user, pair_id)
    write_service.delete_pair(db, pair_id, user.id)
    return success(None, "Đã xóa")
