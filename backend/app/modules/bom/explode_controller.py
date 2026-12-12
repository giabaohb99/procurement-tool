"""Bung lượng một bản định mức theo số cần làm (duoc-CR-814, tệp 01 mục 6.7). HÀM CHỈ ĐỌC: không ghi, không khóa."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require
from app.core.database import get_db
from app.core.response import success
from app.core.scoping import get_scoped

from .common import NOT_FOUND
from .explode import explode_bom
from .model import Bom
from .quantity_math import BomExplodeError
from .schema import BomExplodeRequest

router = APIRouter(prefix="/api/boms", tags=["bom"])


@router.post("/{bom_id}/explode")
def explode(bom_id: int, data: BomExplodeRequest, db: Session = Depends(get_db), user=Depends(require("bom", "read"))):
    """Bung `qty` (đơn vị tồn của mã đầu ra, 0 đến 10^9) thành vật tư từng tầng, kèm số tầng, mã cha, bên lo.

    Quyền `bom.read`. `levels` trống là mọi tầng (tối đa 10); `levels=1` chỉ tầng trực tiếp. Cộng theo (bản cha, mã thành phần, bên
    lo) rồi mới làm tròn. Tràn số, quá 5.000 dòng đầu ra hay quá 10 tầng là 400. Không ghi gì.
    """
    if get_scoped(db, Bom, "bom", bom_id, user, get_perm_profile(db, user), "read") is None:
        raise HTTPException(404, NOT_FOUND)
    try:
        result = explode_bom(db, bom_id, data.qty, levels=data.levels, order_brand_id=data.order_brand_id)
    except BomExplodeError as exc:
        raise HTTPException(400, str(exc)) from None
    return success({"bom_id": bom_id, "qty": data.qty, "levels": data.levels, "lines": result.lines, "warnings": result.warnings})
