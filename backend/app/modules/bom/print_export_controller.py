"""In phiếu và xuất Excel MỘT bản định mức (duoc-CR-816, quyết 7). Gác `bom.read` VÀ `bom.print` / `bom.export` (cùng ranh giới với
chính sách che nhật ký: người in được là người đọc được công thức)."""
from decimal import Decimal
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.auth import get_perm_profile, require, user_has_permission
from app.core.database import get_db
from app.core.export_xlsx import response_filename, xlsx_response
from app.core.response import success
from app.core.scoping import get_scoped
from app.modules.export_log.model import ExportLog

from .common import NOT_FOUND
from .formula_access import can_read_formula, ensure_bom_visible
from .formula_view_log import log_formula_views
from .model import Bom
from .print_export_service import COLUMNS, build_bom_sheet, safe_file_stem

router = APIRouter(prefix="/api/boms", tags=["bom"])

_Levels = Query("1", description="1: chỉ dòng của bản; all: bung mọi tầng")
_Qty = Query(Decimal(1), gt=0, le=Decimal(10) ** 9, max_digits=20, decimal_places=6, description="Lượng cần làm (chỉ dùng khi levels=all)")


def _bom_for(db: Session, user, bom_id: int, action: str) -> Bom:
    """`bom.read` kiểm trong thân (dependency chỉ gác một khóa), rồi lấy bản theo phạm vi của hành động."""
    if not user_has_permission(db, user, "bom", "read"):
        raise HTTPException(403, "Không có quyền: read bom")
    row = get_scoped(db, Bom, "bom", bom_id, user, get_perm_profile(db, user), action)
    if row is None:
        raise HTTPException(404, NOT_FOUND)
    return ensure_bom_visible(db, user, row)


@router.get("/{bom_id}/print")
def print_bom(bom_id: int, levels: Literal["1", "all"] = _Levels, qty: Decimal = _Qty,
              db: Session = Depends(get_db), user=Depends(require("bom", "print"))):
    """Dữ liệu phiếu in một bản định mức (B04): đầu phiếu, dòng một tầng hoặc kết quả bung mọi tầng, cảnh báo.

    Quyền `bom.print` VÀ `bom.read`. `levels=all` bung `qty` theo đơn vị tồn của mã đầu ra (1 đến 10^9, tối đa 6 số lẻ). Ghi dòng
    nhật ký `print` và dấu *Xem công thức* khi có dòng nguyên liệu, phụ gia.
    """
    bom = _bom_for(db, user, bom_id, "print")
    sheet = build_bom_sheet(db, bom, levels, qty, with_formula=can_read_formula(db, user))
    record(db, user.id, "bom", bom_id, "print", f"In bản {bom.code} ({'một tầng' if levels == '1' else 'mọi tầng'})", doc_code=bom.code)
    log_formula_views(db, user.id, sheet["formula_bom_ids"], "in")
    return success({k: v for k, v in sheet.items() if k not in ("formula_bom_ids", "rows")})


@router.get("/{bom_id}/export")
def export_bom(bom_id: int, levels: Literal["1", "all"] = _Levels, qty: Decimal = _Qty,
               with_waste: bool = Query(False, description="Ra đúng số của phần Tính vật tư: nhân theo qty kể cả một tầng, qty cộng số làm thêm từ các khoản hao hụt"),
               db: Session = Depends(get_db), user=Depends(require("bom", "export"))):
    """Xuất Excel một bản định mức (một tầng hoặc mọi tầng), tên tệp `dinh-muc-<mã bản>`.

    Quyền `bom.export` VÀ `bom.read`. Ghi `tab_export_log` (mã bản, số tầng, lượng) và dấu *Xem công thức* khi có dòng nguyên liệu, phụ gia.
    """
    bom = _bom_for(db, user, bom_id, "export")
    sheet = build_bom_sheet(db, bom, levels, qty, with_waste=with_waste, with_formula=can_read_formula(db, user))
    response = xlsx_response(f"dinh-muc-{safe_file_stem(bom.code)}", COLUMNS, sheet["rows"], "Dinh muc")
    summary = f"bản={bom.code}; tầng={'1' if levels == '1' else 'tất cả'}" + (f"; lượng={sheet['qty']}" if sheet["qty"] is not None else "")
    db.add(ExportLog(entity="bom", fmt="xlsx", row_count=len(sheet["rows"]), filename=response_filename(response),
                     file_size=len(response.body), file_id=0, filter_summary=summary, created_by=user.id, updated_by=user.id))
    db.commit()
    log_formula_views(db, user.id, sheet["formula_bom_ids"], "xuất tệp")
    return response
