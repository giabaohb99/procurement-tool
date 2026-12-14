"""Đường API của bộ màn kho ba cấp (bao-CR-810 phần A). Hợp đồng: `doc/erp/kho/tai-lieu-ky-thuat/api.md` mục 2.

Quyền: danh mục kho theo `warehouse.*`; các bảng tồn theo `stock.read`, phạm vi theo công ty của dòng tồn. Mọi trường tiền là
`null` khi người xem không được xem tiền (`stock_value.read`) của mọi công ty trong dòng.
"""
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import get_perm_profile, require
from app.core.database import get_db
from app.core.response import success
from app.modules.product.model import Product

from . import item_detail, stock_matrix, warehouse_admin
from .warehouse_schema import SiteCreate, SiteUpdate, SubCreate, SubUpdate

router = APIRouter(prefix="/api/stock", tags=["stock"])

ENTITY = "warehouse"
STOCK = "stock"


def _viewer(db: Session, user) -> stock_matrix.Viewer:
    return stock_matrix.Viewer.of(db, user, get_perm_profile(db, user))


def _params(request: Request) -> dict:
    return dict(request.query_params)


@router.get("/warehouse-tree")
def warehouse_tree(db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Cây kho: Kho tổng, các kho vật lý kèm kho con, hai kho hệ thống; số mã còn hàng, số mã thiếu của mỗi kho."""
    return success(stock_matrix.build_tree(_viewer(db, user)))


@router.post("/sites")
def create_site(body: SiteCreate, db: Session = Depends(get_db), user=Depends(require(ENTITY, "create"))):
    """Tạo kho vật lý; không gửi kho con thì máy tạo kho con theo mẫu của loại địa điểm."""
    site = warehouse_admin.create_site(db, body.model_dump(), user.id)
    record(db, user.id, ENTITY, site.id, "create", f"Tạo kho vật lý {site.code}")
    db.commit()
    return success(stock_matrix.site_out(_viewer(db, user), site))


@router.patch("/sites/{site_id}")
def update_site(site_id: int, body: SiteUpdate, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    """Sửa thông tin, địa chỉ, liên hệ của kho vật lý; kho con chép theo công ty, nơi gia công."""
    site = warehouse_admin.load_site(db, site_id)
    warehouse_admin.update_site(db, site, body.model_dump(exclude_unset=True), user.id)
    record(db, user.id, ENTITY, site.id, "update", f"Sửa kho vật lý {site.code}")
    db.commit()
    return success(stock_matrix.site_out(_viewer(db, user), site))


@router.post("/sites/{site_id}/subs")
def create_sub(site_id: int, body: SubCreate, db: Session = Depends(get_db), user=Depends(require(ENTITY, "create"))):
    """Thêm một kho con vào kho vật lý; mã trống thì máy gợi ý theo mã kho vật lý và loại."""
    site = warehouse_admin.load_site(db, site_id)
    sub = warehouse_admin.create_sub(db, site, body.model_dump(), user.id)
    record(db, user.id, ENTITY, sub.id, "create", f"Thêm kho con {sub.code} vào {site.code}")
    db.commit()
    return success(stock_matrix.sub_out(_viewer(db, user), sub))


@router.patch("/subs/{sub_id}")
def update_sub(sub_id: int, body: SubUpdate, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    """Sửa kho con: tên, thứ tự, ngừng dùng, phân loại hàng nhận; mã và loại chỉ đổi khi chưa có phiếu."""
    sub = warehouse_admin.load_sub(db, sub_id)
    warehouse_admin.update_sub(db, sub, body.model_dump(exclude_unset=True), user.id)
    record(db, user.id, ENTITY, sub.id, "update", f"Sửa kho con {sub.code}")
    db.commit()
    return success(stock_matrix.sub_out(_viewer(db, user), sub))


@router.delete("/subs/{sub_id}")
def delete_sub(sub_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "delete"))):
    """Xóa kho con chưa có phiếu; có phiếu rồi thì chỉ ngừng dùng."""
    sub = warehouse_admin.load_sub(db, sub_id)
    code = sub.code
    warehouse_admin.delete_sub(db, sub)
    record(db, user.id, ENTITY, sub_id, "delete", f"Xóa kho con {code}")
    db.commit()
    return success({"id": sub_id})


@router.get("/sites/{site_id}/matrix")
def site_matrix(site_id: int, request: Request, db: Session = Depends(get_db), user=Depends(require(STOCK, "read"))):
    """Tồn một kho vật lý: mỗi mã một dòng, số theo từng kho con; `sub_id` thì tồn riêng một kho con."""
    site = warehouse_admin.load_site(db, site_id)
    return success(stock_matrix.build_site_matrix(_viewer(db, user), site, _params(request)))


@router.get("/total-matrix")
def total_matrix(request: Request, db: Session = Depends(get_db), user=Depends(require(STOCK, "read"))):
    """Tồn Kho tổng: mỗi mã một dòng, số theo từng kho vật lý, Đang vận chuyển, Kho cảng, thiếu so với mức."""
    return success(stock_matrix.build_total_matrix(_viewer(db, user), _params(request)))


@router.get("/total-matrix/expand")
def total_matrix_expand(request: Request, db: Session = Depends(get_db), user=Depends(require(STOCK, "read"))):
    """Mở một dòng của Kho tổng: số theo kho con và các phiếu đang chuyển của một mã."""
    params = _params(request)
    code = (params.get("product_code") or "").strip()
    product = db.query(Product).filter(Product.code == code).first() if code else None
    if product is None:
        raise HTTPException(404, "Không thấy mã hàng")
    brand_id = stock_matrix.param_int(params, "brand_id")
    return success(stock_matrix.build_expand(_viewer(db, user), product, brand_id, params))


@router.get("/transit-docs")
def transit_docs(request: Request, db: Session = Depends(get_db), user=Depends(require(STOCK, "read"))):
    """Phiếu gửi còn hàng ở Đang vận chuyển, số ngày trên đường; `only_late=1` chỉ phiếu quá `late_days` (mặc định 7)."""
    return success(stock_matrix.build_transit_docs(_viewer(db, user), _params(request)))


@router.get("/lookup")
def lookup(request: Request, db: Session = Depends(get_db), user=Depends(require(STOCK, "read"))):
    """Tra tồn: `mode=item` mỗi mã một dòng, `mode=sub` mỗi mã mỗi kho con một dòng (có giữ hộ, hủy)."""
    return success(stock_matrix.build_lookup(_viewer(db, user), _params(request)))


@router.get("/items/{product_code}")
def item_detail_view(product_code: str, request: Request, db: Session = Depends(get_db),
                     user=Depends(require(STOCK, "read"))):
    """Chi tiết một mã ở một kho vật lý (`site_id`) hoặc Kho tổng: số theo kho con, tiền trong kỳ, nhập xuất, ĐMH."""
    return success(item_detail.build_item_detail(_viewer(db, user), product_code, _params(request)))
