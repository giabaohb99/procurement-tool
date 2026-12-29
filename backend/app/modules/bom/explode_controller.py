"""Bung lượng một bản định mức theo số cần làm (duoc-CR-814, tệp 01 mục 6.7).

Hàm `explode_bom` CHỈ ĐỌC (không ghi, không khóa); đường API này ghi thêm dấu `formula_view` (duoc-CR-816).
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import get_scoped

from .common import NOT_FOUND
from .explode import explode_bom
from .formula_access import can_read_formula, ensure_bom_visible, prune_exploded
from .formula_view_log import log_lines_views
from .model import Bom
from .quantity_math import BomExplodeError
from .schema import BomExplodeRequest

router = APIRouter(prefix="/api/boms", tags=["bom"])


@router.post("/{bom_id}/explode")
def explode(bom_id: int, data: BomExplodeRequest, db: Session = Depends(get_db), user=Depends(require("bom", "read"))):
    """Bung `qty` (đơn vị tồn của mã đầu ra, 0 đến 10^9) thành vật tư từng tầng, kèm số tầng, mã cha, bên lo.

    Quyền `bom.read`. `levels` trống là mọi tầng (tối đa 10); `levels=1` chỉ tầng trực tiếp. Cộng theo (bản cha, mã thành phần, bên
    lo) rồi mới làm tròn. Tràn số, quá 5.000 dòng đầu ra hay quá 10 tầng là 400. Chỉ ghi dấu *Xem công thức*, không ghi dữ liệu.
    """
    bom = get_scoped(db, Bom, "bom", bom_id, user, get_perm_profile(db, user), "read")
    if bom is None:
        raise HTTPException(404, NOT_FOUND)
    ensure_bom_visible(db, user, bom)
    try:
        result = explode_bom(db, bom_id, data.qty, levels=data.levels, order_brand_id=data.order_brand_id)
    except BomExplodeError as exc:
        raise HTTPException(400, str(exc)) from None
    if not can_read_formula(db, user):
        result = prune_exploded(db, bom_id, result)
    #  duoc-CR-816: dấu "xem công thức" cho mọi bản (mọi tầng) có dòng nguyên liệu, phụ gia trong kết quả bung.
    log_lines_views(db, user.id, [(ln.parent_bom_id, role) for ln in result.lines for role in ln.line_roles], "bung lượng")
    return success({"bom_id": bom_id, "qty": data.qty, "levels": data.levels, "lines": result.lines, "warnings": result.warnings})
