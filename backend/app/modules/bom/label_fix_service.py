"""Sửa thẳng MÃ NHÃN của bản định mức đang hiệu lực (duoc-CR-937), ngoại lệ duy nhất của luật *bản hiệu lực khóa hẳn* (duoc-CR-929).

Chỉ khi bản đang thiếu nhãn hoặc nhãn khác tên với các bản khác của mã, và chưa có đơn hàng sản xuất nào dùng tới. Chỉ đổi mã ở dòng
*Nhãn* (bản chưa có thì thêm dòng), lượng và mọi dòng khác giữ nguyên. Đã sản xuất thì lập bản sửa.
"""
from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core import bom_codes as bc
from app.core.bom_content import list_line_entities
from app.core.crud import commit_or_conflict, flush_or_conflict
from app.core.row_locking import lock_row, lock_rows
from app.modules.product.model import Product

from .common import NOT_FOUND, fresh_map
from .content_access import BomView, deny_content
from .cycle_check import check_bom_graph
from .label_check import check_product_labels
from .model import Bom, BomLine
from .production_usage import find_used_boms
from .write_guard import bom_write_guard, safe_record

CONFLICT = "Bản định mức vừa bị đổi bởi người khác, tải lại rồi thử lại"


def fix_labels(db: Session, bom_id: int, items: list[dict], user_id: int, *, view: BomView, name_chain: bool = False) -> Bom:
    """`items`: `{line_id, component_id}`; `line_id` trống là thêm dòng Nhãn. Dòng Nhãn không gửi lên thì giữ nguyên."""
    with bom_write_guard(db):
        bom = lock_row(db, Bom, bom_id, NOT_FOUND)
        _check_allowed(db, bom)
        lines = {ln.id: ln for ln in lock_rows(db, BomLine, BomLine.bom_id == bom.id)}
        products = fresh_map(db, Product, [i["component_id"] for i in items] + [ln.component_id for ln in lines.values()])
        changed = [ln.line_no for item in items if (ln := _apply_item(db, bom, item, lines, products, user_id, view))]
        if not changed:
            db.rollback()
            return bom
        bom.updated_by, bom.updated_at = user_id, func.now()
        flush_or_conflict(db, CONFLICT)
        check_bom_graph(db, bom.product_id, name_chain=name_chain)
        commit_or_conflict(db, CONFLICT)
    safe_record(db, user_id, bom_id, "bom_change", f"Sửa mã nhãn khi đang hiệu lực, dòng {', '.join(map(str, changed))}")
    return bom


def _check_allowed(db: Session, bom: Bom) -> None:
    if bom.status != bc.BomStatus.ACTIVE:
        raise HTTPException(400, "Chỉ dùng cho bản đang hiệu lực; bản nháp thì bấm Sửa")
    if bom.id not in {i["id"] for i in check_product_labels(db, bom.product_id)["items"]}:
        raise HTTPException(400, "Nhãn của bản này đã đúng tên nên không sửa thẳng được; muốn đổi hãy lập bản sửa")
    if find_used_boms(db, [bom], lock=True):
        raise HTTPException(400, "Đã có đơn hàng sản xuất dùng định mức này nên không sửa thẳng được; hãy lập bản sửa")


def _apply_item(db: Session, bom: Bom, item: dict, lines: dict[int, BomLine], products: dict[int, Product], user_id: int,
                view: BomView) -> BomLine | None:
    """Ghi một nhãn; trả dòng vừa đổi, `None` khi không đổi gì."""
    product = products.get(item["component_id"])
    if product is None or not product.is_active:
        raise HTTPException(400, "Mã nhãn không có hoặc đã ngưng dùng, hãy chọn mã khác")
    if product.id == bom.product_id:
        raise HTTPException(400, "Mã nhãn không được là chính sản phẩm này")
    line = lines.get(item["line_id"]) if item.get("line_id") else None
    if item.get("line_id") and (line is None or line.line_role != bc.BomLineRole.LABEL):
        raise HTTPException(400, "Dòng Nhãn vừa bị đổi, tải lại rồi thử lại")
    old = products.get(line.component_id) if line else None
    missing = (list_line_entities(bc.BomLineRole.LABEL, product.item_role) | (
        list_line_entities(bc.BomLineRole.LABEL, old.item_role) if old else frozenset())) - view.writes
    if missing:
        deny_content(missing, "sửa")
    if line is None:
        line = BomLine(bom_id=bom.id, line_no=max((ln.line_no for ln in lines.values()), default=0) + 1, line_role=bc.BomLineRole.LABEL,
                       qty=1, qty_basis=bc.BomQtyBasis.PER_OUTPUT, supplied_by=bc.BomSupplier.OWN, created_by=user_id)
        db.add(line)
        lines[-line.line_no] = line          # hai nhãn thêm cùng lúc thì dòng sau lấy số kế tiếp
    elif line.component_id == product.id:
        return None
    line.component_id, line.component_code, line.component_text = product.id, product.code, ""
    line.component_bom_id, line.unit_id, line.updated_by = None, product.stock_unit_id, user_id
    return line
