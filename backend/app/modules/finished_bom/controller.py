"""Đường API của Định mức thành phẩm (BĐM) trên trang sản phẩm — kế hoạch 261207, đợt 08/12/2026.

Không có khóa quyền riêng: xem theo `product.read`, sửa theo `product.write`, duyệt theo `product.approve` (cùng khóa duyệt đổi
trạng thái mã hàng). Sản phẩm là danh mục chung (`PUBLIC`) nên không lọc phạm vi theo dòng.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.auth import require
from app.core.database import get_db
from app.core.response import success
from app.modules.product.service import get_product

from . import service
from .schema import FinishedBomIn

router = APIRouter(prefix="/api/products", tags=["product"])


@router.get("/{pid}/finished-bom")
def get_finished_bom(pid: int, db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Định mức thành phẩm của một mã: BTP ruột + vật tư bao bì, số dùng cho 1 thành phẩm, bên cấp, trạng thái duyệt.

    Chưa lập thì `exists = false` và `lines` là gợi ý (BTP từ thuộc tính Mã BTP ruột + thành phần định mức bao bì). 404 nếu không
    có mã.
    """
    return success(service.serialize(db, get_product(db, pid)))


@router.put("/{pid}/finished-bom")
def save_finished_bom(pid: int, body: FinishedBomIn, db: Session = Depends(get_db),
                      user=Depends(require("product", "write"))):
    """Lưu định mức thành phẩm (thay toàn bộ dòng), về trạng thái Nháp. Bản đã duyệt sửa xong phải duyệt lại.

    422 khi vật tư lặp, không có trên danh mục, hoặc là chính mã thành phẩm.
    """
    product = get_product(db, pid)
    service.save(db, product, body, user)
    db.commit()
    return success(service.serialize(db, product), "Đã lưu định mức thành phẩm")


@router.post("/{pid}/finished-bom/approve")
def approve_finished_bom(pid: int, db: Session = Depends(get_db), user=Depends(require("product", "approve"))):
    """Duyệt định mức thành phẩm. Từ lúc duyệt, lệnh gia công lập mới và kế hoạch NVL lấy vật tư theo bảng này.

    400 khi chưa có định mức hoặc đã duyệt.
    """
    product = get_product(db, pid)
    service.approve(db, product, user)
    db.commit()
    return success(service.serialize(db, product), "Đã duyệt định mức thành phẩm")
