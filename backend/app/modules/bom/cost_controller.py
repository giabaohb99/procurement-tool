"""Giá thành của bản định mức và phí gia công (duoc-CR-876). Khóa quyền riêng `bom_cost`: có `bom.read` chưa đủ để thấy tiền."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require, user_has_permission
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import get_scoped, scope_condition
from app.modules.product_price.model import ProductPriceLedger

from .common import NOT_FOUND
from .cost_service import compute_bom_cost
from .cost_source import attach_price_sources
from .cost_types import serialize_cost
from .fee_service import save_fees
from .formula_view_log import log_lines_views
from .model import Bom
from .quantity_math import BomExplodeError
from .schema import BomFeesSave

router = APIRouter(prefix="/api/boms", tags=["bom"])
ENTITY = "bom_cost"


def _ensure_bom_readable(db: Session, user, bom_id: int) -> None:
    if not user_has_permission(db, user, "bom", "read"):
        raise HTTPException(403, "Không có quyền: read bom")
    if get_scoped(db, Bom, "bom", bom_id, user, get_perm_profile(db, user), "read") is None:
        raise HTTPException(404, NOT_FOUND)


def _build_cost(db: Session, user, bom_id: int) -> dict:
    profile = get_perm_profile(db, user)
    scope = scope_condition(ProductPriceLedger, ENTITY, user, profile, "read")
    try:
        cost, row, unit_name = compute_bom_cost(db, bom_id, scope_cond=scope)
    except BomExplodeError as exc:
        raise HTTPException(400, str(exc)) from None
    attach_price_sources(db, user, profile, cost)
    return serialize_cost(cost, row, unit_name)


@router.get("/{bom_id}/cost")
def get_bom_cost(bom_id: int, db: Session = Depends(get_db), user=Depends(require(ENTITY, "read"))):
    """Giá thành cho 1 đơn vị đầu ra của bản, chưa VAT: vật tư, ruột (nguyên liệu) và phí gia công.

    Quyền `bom_cost.read` VÀ `bom.read`. Thiếu một trong hai là 403. Giá mua chỉ lấy trên các dòng sổ giá trong phạm vi công ty của khóa
    `bom_cost`. Thiếu giá thì dòng mang `status = missing` kèm lý do, `is_complete = false`, không coi là 0. Ghi dấu *Xem công thức*.
    """
    _ensure_bom_readable(db, user, bom_id)
    data = _build_cost(db, user, bom_id)
    log_lines_views(db, user.id, [(bom_id, ln["line_role"]) for ln in data["lines"]], "giá thành")
    return success(data)


@router.put("/{bom_id}/fees")
def put_bom_fees(bom_id: int, data: BomFeesSave, db: Session = Depends(get_db), user=Depends(require(ENTITY, "write"))):
    """Lưu phí gia công của bản (tiền cho 1 đơn vị đầu ra, chưa VAT) rồi trả giá thành tính lại.

    Quyền `bom_cost.write`, `bom_cost.read` VÀ `bom.read`. Bản đang hiệu lực vẫn sửa được; bản hết hiệu lực là 400. `amount` trống là xóa phí,
    0 là khai không có phí; loại phí không gửi thì giữ nguyên.
    """
    if not user_has_permission(db, user, ENTITY, "read"):
        raise HTTPException(403, "Không có quyền: read bom_cost")
    _ensure_bom_readable(db, user, bom_id)
    save_fees(db, bom_id, {i.fee_role: i.amount for i in data.items}, user.id)
    return success(_build_cost(db, user, bom_id), "Đã lưu phí gia công")
