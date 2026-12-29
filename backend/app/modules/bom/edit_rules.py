"""Luật *được sửa gì ở trạng thái nào* của bản định mức, dùng chung cho sửa đầu phiếu và sửa dòng (duoc-CR-921, 926).

Bản nháp, chờ duyệt sửa hết. Bản ĐANG HIỆU LỰC sửa thẳng được như một bản sửa nháp khi người sửa có quyền duyệt định mức và không còn
đơn sản xuất chưa đóng dùng tới nó; ba cột nơi làm, mục đích, công ty luôn khóa. Không đủ điều kiện thì vẫn sửa được `note`, `valid_to`.
Bản hết hiệu lực chỉ sửa `note`. Gọi trong `bom_write_guard`, sau `lock_row` của bản.
"""
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core import bom_codes as bc

from .model import Bom
from .production_usage import is_in_production

ACTIVE_ALWAYS_EDITABLE = frozenset({"note", "valid_to"})
RETIRED_EDITABLE = frozenset({"note"})
SET_COLUMNS = frozenset({"processor_id", "purpose", "company_id"})      # bộ của bản hiệu lực và bản thay không đổi
LABELS = {"code": "mã định mức", "processor_id": "nơi làm", "carton_qty": "quy cách thùng", "box_qty": "quy cách hộp",
          "base_qty": "định mức cho bao nhiêu đơn vị", "base_unit_id": "đơn vị của định mức", "density": "tỷ trọng",
          "purpose": "mục đích", "company_id": "công ty", "valid_from": "ngày bắt đầu", "valid_to": "ngày kết thúc", "note": "ghi chú"}


def check_active_edit(db: Session, bom: Bom, can_edit_active: bool, what: str) -> None:
    """Điều kiện sửa thẳng `what` của bản đang hiệu lực: quyền duyệt (thiếu là 403) và không còn đơn sản xuất chưa đóng (400)."""
    if not can_edit_active:
        raise HTTPException(403, f"Sửa {what} của bản đang hiệu lực cần quyền duyệt định mức; hãy lập bản thay")
    if is_in_production(db, bom, lock=True):
        raise HTTPException(400, f"Còn đơn hàng sản xuất chưa đóng dùng định mức này nên không sửa {what}; hãy lập bản thay")


def check_header_edit(db: Session, bom: Bom, changed: set[str], can_edit_active: bool) -> None:
    """Các cột đầu phiếu ĐỔI THẬT (`changed`) có được sửa ở trạng thái hiện tại của bản không."""
    if bom.status == bc.BomStatus.RETIRED and changed - RETIRED_EDITABLE:
        raise HTTPException(400, f"Bản đang hết hiệu lực không sửa được: {_name_columns(changed - RETIRED_EDITABLE)}")
    if bom.status == bc.BomStatus.ACTIVE:
        if changed & SET_COLUMNS:
            raise HTTPException(400, f"Bản đang hiệu lực không sửa được: {_name_columns(changed & SET_COLUMNS)} (hãy lập bản mới hẳn)")
        if changed - ACTIVE_ALWAYS_EDITABLE:
            check_active_edit(db, bom, can_edit_active, _name_columns(changed - ACTIVE_ALWAYS_EDITABLE))
    if bom.replaces_bom_id and changed & SET_COLUMNS:
        raise HTTPException(400, "Bản thay giữ nguyên nơi làm, mục đích, công ty của bản bị thay; muốn đổi hãy lập bản mới hẳn")


def _name_columns(columns: set[str]) -> str:
    return ", ".join(LABELS[k] for k in sorted(columns))
