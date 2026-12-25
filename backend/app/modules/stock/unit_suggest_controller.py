"""Đường API màn Kho > Mã chưa có đơn vị (bao-CR-810, plan `doc/erp/kho/plans/261224-goi-y-don-vi-theo-dmh/plan.md`
bản 0.4 mục 7; khóa thống nhất với Agent 2).

Quyền xem (danh sách, chọn nhanh, popup, xuất Excel): `product` write HOẶC `stock` read. Không gác bằng `product` read: vai
*Nhân sự* của mọi nhân viên có quyền đó. Số ĐMH theo `purchase_order` read, tên NCC theo `supplier` read. Ghi cần `product`
write, nhập Excel (chỉ xem trước) cần `product` import.

Đường chữ (`quick-pick`, `export`, `import`, `apply`) khai TRƯỚC `/{product_id}`, kẻo FastAPI hiểu chữ là id và trả 422.
"""
from typing import Literal

from fastapi import APIRouter, Depends, File, Query, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.core.auth import require, require_any
from app.core.database import get_db
from app.core.response import success

from . import unit_suggest
from .schema import RefId

router = APIRouter(prefix="/api/stock/unit-suggestions", tags=["stock"])
_VIEW = require_any(("product", "write"), ("stock", "read"))


class ApplyItem(BaseModel):
    product_id: RefId
    unit_id: RefId


class ApplyIn(BaseModel):
    items: list[ApplyItem] = Field(..., min_length=1, max_length=unit_suggest.MAX_APPLY)


def _filters(q: str = Query("", max_length=100), item_group: str = Query("", max_length=100),
             kind: Literal["one", "many", "packaging", "none"] | None = None, unit_id: RefId | None = None,
             include_inactive: bool = False) -> dict:
    """`item_group` là TÊN nhóm hàng (không phân biệt hoa thường), như ô Phân loại của Tồn kho / Kho tổng."""
    return {"q": q, "item_group": item_group, "kind": kind, "unit_id": unit_id, "include_inactive": include_inactive}


@router.get("")
def list_suggestions(filters: dict = Depends(_filters), page: int = Query(1, ge=1, le=100000),
                     page_size: int = Query(50, ge=1, le=unit_suggest.MAX_PAGE_SIZE), db: Session = Depends(get_db),
                     user=Depends(_VIEW)):
    """Mã chưa có đơn vị tồn, xếp theo mã, kèm đơn vị gợi ý, lý do, cảnh báo. `summary` đếm theo bộ lọc trừ `kind`."""
    rows, summary = unit_suggest.filtered(db, unit_suggest.viewer_of(db, user), filters)
    start = (page - 1) * page_size
    groups = unit_suggest.item_groups(db, include_inactive=bool(filters.get("include_inactive")))
    return success({"items": rows[start:start + page_size], "total": len(rows), "page": page, "page_size": page_size,
                    "summary": summary, "item_groups": groups})


@router.get("/quick-pick")
def quick_pick(filters: dict = Depends(_filters), db: Session = Depends(get_db), user=Depends(_VIEW)):
    """Chọn nhanh: tối đa 500 mã một đơn vị, không cảnh báo, theo bộ lọc (mọi trang); `total` là số mã đủ điều kiện."""
    rows, _ = unit_suggest.filtered(db, unit_suggest.viewer_of(db, user), filters)
    return success(unit_suggest.quick_pick(rows))


@router.get("/export")
def export_suggestions(filters: dict = Depends(_filters), db: Session = Depends(get_db), user=Depends(_VIEW)):
    """Tệp Excel theo bộ lọc; cột *Đơn vị chọn* điền sẵn như trên màn, sửa rồi nhập lại được. Không có giá."""
    from app.core.export_xlsx import Col, xlsx_response

    rows, _ = unit_suggest.filtered(db, unit_suggest.viewer_of(db, user), filters)
    cols = [Col("code", "Mã", width=14), Col("name", "Tên", width=36), Col("item_group", "Phân loại hàng", width=16),
            Col("suggested", "Đơn vị gợi ý", width=14), Col("others", "Các đơn vị khác", width=18),
            Col("reason", "Lý do", width=48), Col("warnings", "Cảnh báo", width=40), Col("chosen", "Đơn vị chọn", width=14)]
    return xlsx_response("ma-chua-co-don-vi", cols, unit_suggest.export_rows(rows), "Mã chưa có đơn vị")


@router.post("/import")
def import_preview(file: UploadFile = File(...), db: Session = Depends(get_db), user=Depends(require("product", "import"))):
    """Đọc cột *Mã* và *Đơn vị chọn*, trả bảng xem trước từng dòng. KHÔNG ghi: người dùng xem rồi bấm Ghi (đường `apply`)."""
    raw = file.file.read(unit_suggest.MAX_IMPORT_BYTES + 1)
    return success({"rows": unit_suggest.parse_import(db, raw)})


@router.post("/apply")
def apply_units(body: ApplyIn, filters: dict = Depends(_filters), db: Session = Depends(get_db),
                user=Depends(require("product", "write"))):
    """Ghi đơn vị tồn cho tối đa 500 mã; mã đã có đơn vị thì bỏ qua (không ghi đè). `remaining` là dòng đếm mới theo bộ lọc.

    Ghi xong máy tự thử lại phần nhận đang chờ sang sổ kho của các mã vừa ghi: `receipt_sync` = {posted, pending, reason};
    `message` là câu kết quả cho màn (đã ghi N mã; M lần nhận đã sang sổ kho, K lần còn chờ: lý do)."""
    viewer = unit_suggest.viewer_of(db, user)
    out = unit_suggest.apply(db, user.id, [(i.product_id, i.unit_id) for i in body.items], viewer)
    _, out["remaining"] = unit_suggest.filtered(db, viewer, filters)
    return success(out, out["message"])


@router.get("/{product_id}")
def suggestion_detail(product_id: RefId, db: Session = Depends(get_db), user=Depends(_VIEW)):
    """Popup một mã: đủ cột và 20 lần mua gần nhất (nguồn, số chứng từ, ngày, đơn vị, số lượng, NCC theo quyền)."""
    return success(unit_suggest.detail(db, unit_suggest.viewer_of(db, user), product_id))
