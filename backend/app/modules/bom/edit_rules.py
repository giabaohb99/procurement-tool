"""Luật *được sửa gì ở trạng thái nào* của bản định mức, dùng chung cho đầu phiếu, dòng và khoản hao hụt (duoc-CR-929).

Chỉ bản NHÁP sửa được. Đang hiệu lực khóa hẳn, kể cả ghi chú và ngày hết hạn: muốn đổi thì lập bản sửa, rồi người có `bom.approve` đổi bản
sửa sang hiệu lực. Hết hiệu lực chỉ còn sửa `note`.
Riêng khoản hao hụt thành phẩm chỉ dùng để tính vật tư, không thuộc công thức: bản đang hiệu lực vẫn thêm, sửa, xóa được (duoc-CR-942).
Gọi trong `bom_write_guard`, sau `lock_row` của bản.
"""
from fastapi import HTTPException

from app.core import bom_codes as bc

from .model import Bom

RETIRED_EDITABLE = frozenset({"note"})
SET_COLUMNS = frozenset({"processor_id", "purpose", "company_id"})      # bộ của bản thay không đổi
LABELS = {"code": "mã định mức", "processor_id": "nơi làm", "carton_qty": "quy cách thùng", "box_qty": "quy cách hộp",
          "base_qty": "định mức cho bao nhiêu đơn vị", "base_unit_id": "đơn vị của định mức", "density": "tỷ trọng",
          "purpose": "mục đích", "company_id": "công ty", "valid_from": "ngày bắt đầu", "valid_to": "ngày kết thúc", "note": "ghi chú"}
LOCKED_REASONS = {
    bc.BomStatus.PENDING: "Bản đang chờ duyệt nên không sửa được",
    bc.BomStatus.ACTIVE: "Bản đang hiệu lực không sửa được; hãy lập bản sửa",
    bc.BomStatus.RETIRED: "Bản đã hết hiệu lực không sửa được",
}


def check_draft(bom: Bom) -> None:
    """400 kèm việc cần làm khi bản không còn là nháp."""
    if bom.status != bc.BomStatus.DRAFT:
        raise HTTPException(400, LOCKED_REASONS.get(bom.status, "Bản này không sửa được"))


def check_waste_edit(bom: Bom) -> None:
    """Khoản hao hụt sửa được ở bản nháp và bản đang hiệu lực; trạng thái khác là 400."""
    if bom.status != bc.BomStatus.ACTIVE:
        check_draft(bom)


def check_header_edit(bom: Bom, changed: set[str]) -> None:
    """Các cột đầu phiếu ĐỔI THẬT (`changed`) có được sửa ở trạng thái hiện tại của bản không."""
    if not changed:
        return
    if bom.status == bc.BomStatus.RETIRED:
        if changed - RETIRED_EDITABLE:
            raise HTTPException(400, f"Bản đang hết hiệu lực không sửa được: {_name_columns(changed - RETIRED_EDITABLE)}")
        return
    check_draft(bom)
    if bom.replaces_bom_id and changed & SET_COLUMNS:
        raise HTTPException(400, "Bản thay giữ nguyên nơi làm, mục đích, công ty của bản bị thay; muốn đổi hãy lập bản mới hẳn")


def _name_columns(columns: set[str]) -> str:
    return ", ".join(LABELS[k] for k in sorted(columns))
