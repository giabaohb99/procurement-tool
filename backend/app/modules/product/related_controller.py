"""Đường API của các khối liên quan trên trang sản phẩm (kế hoạch 261207, 08/12/2026): Bao bì và định mức, Tồn kho, Nhận
hàng gia công.

- Bao bì và định mức gác bằng `product.read`: mã chai / nắp / nhãn / thùng và quy cách thùng là thông tin của chính sản phẩm
  (bảng yêu cầu xếp vào nhóm Bao bì và nhãn, Định mức), KHÔNG kèm giá — giá bao bì vẫn chỉ ở cụm Giá bao bì với khóa riêng.
- Tồn kho gác bằng `inventory.read` và lọc phạm vi `inventory` (tồn tách theo pháp nhân): người xem được trang sản phẩm chưa
  chắc được xem tồn. Giao diện ẩn khối khi người xem thiếu khóa đó.
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import apply_scope

from . import related_service
from .service import get_product

router = APIRouter(prefix="/api/products", tags=["product"])


@router.get("/{pid}/packaging")
def get_product_packaging(pid: int, db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Bao bì và định mức của một mã: thành phần định mức bao bì, vật tư liên kết, thành phẩm đang dùng mã này.

    Quyền: `product.read` (không trả giá). Không lọc phạm vi theo dòng: sản phẩm và định mức bao bì đều là danh mục chung.
    404 nếu không có mã.
    """
    return success(related_service.get_packaging(db, get_product(db, pid)))


@router.get("/{pid}/stock")
def get_product_stock(pid: int, month: str = Query("", max_length=7, description="Tháng dạng YYYY-MM, trống = tháng này"),
                      db: Session = Depends(get_db), user=Depends(require("inventory", "read"))):
    """Tồn kho của một mã: tồn hiện tại theo pháp nhân và kho, tồn đầu kỳ / nhập / xuất / cuối kỳ của tháng chọn.

    Quyền: `inventory.read`, lọc theo phạm vi `inventory` của người xem (cùng luật màn Tồn kho). 400 nếu tháng sai dạng.
    """
    from app.modules.inventory.model import Inventory, InventoryMove

    profile = get_perm_profile(db, user)
    inventory_query = apply_scope(db.query(Inventory), Inventory, "inventory", user, profile)
    move_query = apply_scope(db.query(InventoryMove), InventoryMove, "inventory", user, profile)
    return success(related_service.get_stock(db, get_product(db, pid), inventory_query, move_query, month or None))


@router.get("/{pid}/outsource-history")
def get_product_outsource_history(pid: int, db: Session = Depends(get_db),
                                  user=Depends(require("outsource_order", "read"))):
    """Nhận hàng gia công của một mã thành phẩm: các lệnh gia công, NCC, SL đặt / có hàng / đã nhập kho, ngày nhận, lô.

    Là phần "mua" của thành phẩm gia công — sổ Lịch sử mua hàng của Thu mua không có vì hàng không đi qua đơn mua hàng.
    Quyền: `outsource_order.read`, lọc theo phạm vi `outsource_order` (theo công ty sở hữu lệnh). Không trả giá. 404 nếu không có mã.
    """
    from app.modules.outsource_order.model import OutsourceOrder

    profile = get_perm_profile(db, user)
    query = apply_scope(db.query(OutsourceOrder), OutsourceOrder, "outsource_order", user, profile)
    return success(related_service.get_outsource_history(db, get_product(db, pid), query))
