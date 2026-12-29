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
from app.modules.catalog.keeper_controller import KeeperIn
from app.modules.product.model import Product

from . import item_detail, stock_matrix, warehouse_admin
from .warehouse_schema import SiteCreate, SiteUpdate, SubCreate, SubUpdate

router = APIRouter(prefix="/api/stock", tags=["stock"])

ENTITY = "warehouse"
STOCK = "stock"


def _viewer(db: Session, user) -> stock_matrix.Viewer:
    return stock_matrix.Viewer.of(db, user, get_perm_profile(db, user))


def _params(request: Request) -> dict:
    """Tham số đường dẫn; bỏ khóa bắt đầu bằng `_` (khóa nội bộ như `_serial_hits`, rà máy chủ quét seri M1)."""
    return {k: v for k, v in request.query_params.items() if not k.startswith("_")}


@router.get("/warehouse-tree")
def warehouse_tree(db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Cây kho: Kho tổng, các kho vật lý kèm kho con, hai kho hệ thống; số mã còn hàng, số mã thiếu của mỗi kho."""
    return success(stock_matrix.build_tree(_viewer(db, user)))


@router.post("/sites")
def create_site(body: SiteCreate, db: Session = Depends(get_db), user=Depends(require(ENTITY, "create"))):
    """Tạo kho vật lý; không gửi kho con thì máy tạo kho con theo mẫu của loại địa điểm.

    Quyền `warehouse.create`. Plan 261216 rút gọn kho con: mỗi kho vật lý đúng một ngăn Dùng được; gói kho con thiếu ngăn đó thì máy
    thêm ngăn *Dùng được* đứng đầu, gửi hai ngăn Dùng được trở lên: 400. Phân loại hàng của kho con gửi lên thì bỏ qua.
    """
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
    """Thêm một kho con vào kho vật lý; mã trống thì máy gợi ý theo mã kho vật lý và loại.

    Quyền `warehouse.create`. Kho vật lý đã có ngăn Dùng được đang dùng mà thêm ngăn Dùng được nữa: 400 (plan 261216 rút gọn kho
    con mục 3.4).
    """
    site = warehouse_admin.load_site(db, site_id)
    sub = warehouse_admin.create_sub(db, site, body.model_dump(), user.id)
    record(db, user.id, ENTITY, sub.id, "create", f"Thêm ngăn {sub.code} vào {site.code}")
    db.commit()
    return success(stock_matrix.sub_out(_viewer(db, user), sub))


@router.patch("/subs/{sub_id}")
def update_sub(sub_id: int, body: SubUpdate, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    """Sửa kho con: tên, thứ tự, ngừng dùng; mã và loại chỉ đổi khi chưa có phiếu.

    Quyền `warehouse.write`. 400 khi tắt hoặc đổi loại ngăn Dùng được đang dùng, khi đổi loại sang Dùng được hay bật lại ngăn Dùng
    được đã tắt mà kho đã có ngăn Dùng được đang dùng (plan 261216 rút gọn kho con mục 3.4). Phân loại hàng gửi lên thì bỏ qua.
    """
    sub = warehouse_admin.load_sub(db, sub_id)
    warehouse_admin.update_sub(db, sub, body.model_dump(exclude_unset=True), user.id)
    record(db, user.id, ENTITY, sub.id, "update", f"Sửa ngăn {sub.code}")
    db.commit()
    return success(stock_matrix.sub_out(_viewer(db, user), sub))


@router.delete("/subs/{sub_id}")
def delete_sub(sub_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "delete"))):
    """Xóa kho con chưa có phiếu; có phiếu rồi thì chỉ ngừng dùng.

    Quyền `warehouse.delete`. Ngăn Dùng được đang dùng không xóa được (400, plan 261216 rút gọn kho con mục 3.4).
    """
    sub = warehouse_admin.load_sub(db, sub_id)
    code = sub.code
    warehouse_admin.delete_sub(db, sub)
    record(db, user.id, ENTITY, sub_id, "delete", f"Xóa ngăn {code}")
    db.commit()
    return success({"id": sub_id})


# ── Thủ kho của kho vật lý (cụm b, 05-man-hinh D9) ─────────────────────────────────────────────────────────────────

def _keeper_warehouse_ids(db: Session, site_id: int) -> tuple:
    """Kho vật lý và các kho con của nó: dòng gán cũ còn nằm ở kho con (chờ script dời) vẫn hiện và gỡ được ở đây."""
    from app.modules.catalog.model import Warehouse

    site = warehouse_admin.load_site(db, site_id)
    subs = [i for (i,) in db.query(Warehouse.id).filter(Warehouse.parent_id == site.id).all()]
    return site, [site.id, *subs]


@router.get("/sites/{site_id}/keepers")
def list_site_keepers(site_id: int, db: Session = Depends(get_db), user=Depends(require("role", "read"))):
    """Thủ kho của một kho vật lý (thấy mọi kho con), kể cả dòng gán cũ còn ở kho con.

    Quyền `role.read`. Mỗi dòng: `id, warehouse_id, warehouse_name, user_id, user_name, company_id, company_name, note`. Không phải
    kho vật lý: 404.
    """
    from app.modules.catalog.keeper_service import keeper_rows

    _, ids = _keeper_warehouse_ids(db, site_id)
    return success(keeper_rows(db, ids))


@router.post("/sites/{site_id}/keepers")
def add_site_keeper(site_id: int, data: KeeperIn, db: Session = Depends(get_db), user=Depends(require("role", "write"))):
    """Gán một tài khoản làm thủ kho của kho vật lý (gồm mọi kho con); công ty trống là nhận hàng của mọi công ty.

    Quyền `role.write`. Kho hệ thống: 400. Tài khoản, công ty không có, tài khoản ngưng: 400. Trùng người, kho, công ty: 409.
    """
    from app.modules.catalog.keeper_service import add_keeper, ensure_assignable, keeper_rows

    site, ids = _keeper_warehouse_ids(db, site_id)
    ensure_assignable(db, site)
    add_keeper(db, site, data.user_id, data.company_id, data.note, user.id)
    return success(keeper_rows(db, ids), "Đã gán thủ kho", 201)


@router.delete("/sites/{site_id}/keepers/{keeper_id}")
def remove_site_keeper(site_id: int, keeper_id: int, db: Session = Depends(get_db), user=Depends(require("role", "write"))):
    """Gỡ một dòng gán thủ kho của kho vật lý hoặc của một kho con của nó.

    Quyền `role.write`. Dòng gán không thuộc kho vật lý này: 404.
    """
    from app.modules.catalog.keeper_service import keeper_rows, remove_keeper

    _, ids = _keeper_warehouse_ids(db, site_id)
    remove_keeper(db, ids, keeper_id, user.id)
    return success(keeper_rows(db, ids), "Đã gỡ thủ kho")


@router.get("/sites/{site_id}/matrix")
def site_matrix(site_id: int, request: Request, db: Session = Depends(get_db), user=Depends(require(STOCK, "read"))):
    """Tồn một kho vật lý: mỗi mã một dòng, số theo từng kho con; `sub_id` thì tồn riêng một kho con.

    Quyền `stock.read`. Lọc `item_role` (Loại mã, 0 là chưa phân loại) và `item_group` (chữ Phân loại, không phân biệt hoa
    thường); thay tham số cũ `product_group`. Trả thêm `role_summary`: số dùng được cộng theo Loại mã, Phân loại và đơn vị (plan
    261216 rút gọn kho con mục 3.5). Cột kho con bỏ ngăn đã tắt mà không còn tồn. `q` khớp mã, tên hoặc đúng một số seri (dòng khớp nhờ seri có `matched_serial` đúng).
    """
    site = warehouse_admin.load_site(db, site_id)
    return success(stock_matrix.build_site_matrix(_viewer(db, user), site, _params(request)))


@router.get("/total-matrix")
def total_matrix(request: Request, db: Session = Depends(get_db), user=Depends(require(STOCK, "read"))):
    """Tồn Kho tổng: mỗi mã một dòng, số theo từng kho vật lý, Đang vận chuyển, Kho cảng, thiếu so với mức.

    `q` khớp mã, tên hoặc đúng một số seri (dòng khớp nhờ seri có `matched_serial` đúng).
    """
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
    """Tra tồn: `mode=item` mỗi mã một dòng, `mode=sub` mỗi mã mỗi kho con một dòng (có giữ hộ, hủy). `q` khớp mã, tên hoặc đúng một số seri (dòng khớp nhờ seri có `matched_serial` đúng)."""
    return success(stock_matrix.build_lookup(_viewer(db, user), _params(request)))


@router.get("/items/{product_code}")
def item_detail_view(product_code: str, request: Request, db: Session = Depends(get_db),
                     user=Depends(require(STOCK, "read"))):
    """Chi tiết một mã ở một kho vật lý (`site_id`) hoặc Kho tổng: số theo kho con, tiền trong kỳ, nhập xuất, ĐMH.

    `brand_id` trống là mọi thương hiệu, 0 là hàng chưa có thương hiệu; lọc mọi khối trừ bảng ĐMH.
    """
    return success(item_detail.build_item_detail(_viewer(db, user), product_code, _params(request)))


@router.get("/items/{product_code}/lots")
def item_lots_view(product_code: str, request: Request, db: Session = Depends(get_db),
                   user=Depends(require(STOCK, "read"))):
    """Thẻ *Các lô của mã này* (màn Lô hàng đợt 1, mục 3.3 và 6): mỗi lô mỗi kho một dòng, hạn gần nhất trước; `no_lot_qty`
    (phần chưa ghi lô) và `total_qty` để tổng của thẻ bằng tồn của mã. Lọc `warehouse_id` (hoặc `site_id`), `company_id`,
    `brand_id`; `page`, `page_size` (mặc định 10, tối đa 100). Không trả tiền."""
    from . import item_lots

    return success(item_lots.build_item_lots(_viewer(db, user), product_code, _params(request)))


@router.get("/items/{product_code}/moves")
def item_moves_view(product_code: str, request: Request, db: Session = Depends(get_db),
                    user=Depends(require(STOCK, "read"))):
    """Bảng phiếu của chi tiết mã có trang (màn Lô hàng đợt 1): `site_id`, `company_id`, `brand_id`, `date_from`, `date_to`,
    `serial`, `sort` (date, doc_code, in_qty, out_qty; mặc định -date), `page`, `page_size` (mặc định 10, tối đa 100).
    *Tồn sau* luôn theo thứ tự thời gian; `opening_qty` chỉ có khi xếp theo ngày và không lọc seri."""
    from . import item_moves

    return success(item_moves.build_item_moves(_viewer(db, user), product_code, _params(request)))


@router.get("/items/{product_code}/purchase-orders")
def item_purchase_orders_view(product_code: str, request: Request, db: Session = Depends(get_db),
                              user=Depends(require(STOCK, "read"))):
    """Bảng ĐMH của chi tiết mã có trang (màn Lô hàng đợt 1): `site_id`, `company_id`, `date_from`, `date_to` (Ngày đặt),
    `sort` (order_date, po_code, remaining_qty; mặc định -order_date), `page`, `page_size`. Thiếu quyền xem tiền, ĐMH hoặc
    yêu cầu thanh toán thì `visible` false, không có dòng."""
    from . import item_moves

    return success(item_moves.build_item_purchase_orders(_viewer(db, user), product_code, _params(request)))


@router.get("/items/{product_code}/flow")
def item_flow_view(product_code: str, request: Request, db: Session = Depends(get_db),
                   user=Depends(require(STOCK, "read"))):
    """Hàng vào ra của một mã theo tuần hoặc tháng (`site_id`, `company_id`, `brand_id`, `date_from`, `date_to`,
    `bucket` auto/week/month).

    Cùng quyền và phạm vi với chi tiết mã. Mặc định 90 ngày gần nhất. Chuyển nội bộ không tính; phiếu hủy trừ đúng chiều phiếu gốc.
    """
    from . import item_flow

    return success(item_flow.build_item_flow(_viewer(db, user), product_code, _params(request)))
