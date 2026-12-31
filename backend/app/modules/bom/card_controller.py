"""Thẻ sản phẩm (duoc-CR-814, T4, báo cáo B03): `GET /api/products/{pid}/card`, gác `product.read` (quyết 17); kiểm nhãn giữa các định mức
của mã (duoc-CR-928): `GET /api/products/{pid}/bom-label-check`, gác `bom.read`."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require, user_has_permission
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import get_scoped
from app.modules.product.model import Product

from .card_service import get_product_card
from .content_access import ensure_product_bom_allowed, resolve_access
from .formula_view_log import log_detail_views
from .label_check import check_product_labels

router = APIRouter(prefix="/api/products", tags=["bom"])


@router.get("/{product_id}/card")
def get_card(product_id: int,
             processor_id: int | None = Query(None, description="Nơi làm cần xem; trống thì mọi bản mặc định (nhiều bản thì trả danh sách chọn)"),
             bom_id: int | None = Query(None, description="Xem đúng bản này (phải thuộc mã)"),
             db: Session = Depends(get_db), user=Depends(require("product", "read"))):
    """Thẻ một mã: thương hiệu, đơn vị, bản định mức đang dùng kèm dòng, tình trạng pháp lý.

    Quyền `product.read`. Dòng và cảnh báo của định mức chỉ trả khi người gọi xem được bản đó (không thì chỉ quy cách thùng, hộp); nhãn và câu
    cảnh báo pháp lý trả cho mọi người, danh sách hồ sơ chỉ khi có `legal_name.read`. Nơi được phép (`allowed_processors`) chỉ trả khi có
    `allowed_processor.read`. Trả dòng bán thành phẩm, nguyên liệu, phụ gia thì ghi dấu *Xem công thức*. Số truy vấn cố định bất kể số dòng.
    """
    product = get_scoped(db, Product, "product", product_id, user, get_perm_profile(db, user), "read")
    if product is None:
        raise HTTPException(404, "Không tìm thấy mã")
    card = get_product_card(db, product, processor_id=processor_id if processor_id and processor_id > 0 else None, bom_id=bom_id,
                            access=resolve_access(db, user),
                            can_read_legal=user_has_permission(db, user, "legal_name", "read"),
                            can_read_processors=user_has_permission(db, user, "allowed_processor", "read"))
    if card.get("bom") and card["bom"].get("lines"):
        log_detail_views(db, user.id, card["bom"], "thẻ sản phẩm")      # duoc-CR-816: chỉ khi thẻ trả dòng (đã có `bom.read`)
    return success(card)


@router.get("/{product_id}/bom-label-check")
def check_bom_labels(product_id: int, db: Session = Depends(get_db), user=Depends(require("bom", "read"))):
    """Các định mức của mã đang thiếu nhãn hoặc có nhãn khác tên với những bản còn lại.

    Quyền `bom.read`; mã nguyên liệu, bán thành phẩm cần thêm quyền xem loại đó (403). Chỉ xét bản người gọi xem được, bản nháp, chờ duyệt, hiệu lực. `items` rỗng
    là mọi bản đã khớp; mỗi phần tử có mã bản, dòng nhãn và tên đang ghi để người dùng vào sửa. Chỉ cảnh báo, không chặn lưu.
    """
    ensure_product_bom_allowed(db, user, product_id)
    access = resolve_access(db, user)
    cond = access.bom_condition()
    return success(check_product_labels(db, product_id, *([] if cond is None else [cond]), line_conds=access.shown_lines()))
