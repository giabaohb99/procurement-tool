"""Thẻ sản phẩm (T4, báo cáo B03, duoc-CR-814, plan quyết 8, 17): một mã kèm bản định mức đang dùng, tình trạng pháp lý.

Số truy vấn CỐ ĐỊNH (không tăng theo số dòng của bản): mã kèm thương hiệu, đơn vị, tên pháp lý (1) · mọi bản của mã kèm tên nơi làm (1) ·
chọn bản trong Python · nếu được xem công thức: dòng và cảnh báo của bản đã chọn (`serialize_bom_detail`, số truy vấn cố định) ·
hàm kiểm pháp lý (1).

Chọn bản: `bom_id` truyền vào thì lấy đúng bản đó (phải thuộc mã này); có `processor_id` thì chế độ `exact` (bản mặc định đúng nơi làm,
rồi dùng chung); không truyền gì thì chế độ `card`: một bản mặc định thì lấy, nhiều thì trả `candidates` (không dòng) để người xem chọn.

Quyền (quyết 17): route gác `product.read`. Dòng, cảnh báo của bản chỉ trả khi người xem mở được bản đó (`access`); không thì chỉ trả quy cách thùng,
hộp. Nhãn và câu cảnh báo pháp lý trả cho mọi người có `product.read`; danh sách hồ sơ chỉ khi `can_read_legal`. *Nơi được phép* (`allowed_processors`,
duoc-CR-816) chỉ trả khi `can_read_processors`: một lần gọi `list_allowed_processors`, hai truy vấn cố định.
"""
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import bom_codes as bc
from app.core.bom_content import list_product_entities
from app.core.product_codes import ITEM_ROLE_SET
from app.modules.allowed_processor.service import list_allowed_processors
from app.modules.catalog.model import Unit
from app.modules.legal_name.legal_check import check_product_legal
from app.modules.legal_name.legal_state import read_legal_warn_days
from app.modules.legal_name.model import LegalName, LegalNameProduct
from app.modules.product.model import Product, ProductBrand
from app.modules.supplier.model import Supplier

from .content_access import BomAccess
from .model import Bom
from .pick import _COLS, BomRow, row_from, select_bom
from .serializer import serialize_bom_detail


def _product_header(db: Session, product: Product) -> dict:
    brand = db.execute(select(ProductBrand.name).where(ProductBrand.id == product.brand_id)).scalar() if product.brand_id else ""
    unit = db.execute(select(Unit.name).where(Unit.id == product.stock_unit_id)).scalar() if product.stock_unit_id else ""
    names = db.execute(select(LegalName.name).join(LegalNameProduct, LegalNameProduct.legal_name_id == LegalName.id)
                       .where(LegalNameProduct.product_id == product.id).order_by(LegalNameProduct.id)).scalars()
    legal = ", ".join(dict.fromkeys(names))              # nhiều pháp lý trùng tên thì in một lần
    return {"id": product.id, "code": product.code, "name": product.name, "brand_id": product.brand_id, "brand_name": brand or "",
            "stock_unit_id": product.stock_unit_id, "stock_unit_name": unit or "", "item_role": product.item_role,
            "item_role_label": ITEM_ROLE_SET.label_of(str(product.item_role)), "legal_name_id": product.legal_name_id,
            "legal_name": legal or "", "is_active": product.is_active}


def get_product_card(db: Session, product: Product, *, processor_id: int | None = None, bom_id: int | None = None,
                     access: BomAccess, can_read_legal: bool = False,
                     can_read_processors: bool = False) -> dict:
    """Thẻ của `product` (đã qua `get_scoped`). `bom_id` không thuộc mã này thì 404."""
    can_read_bom = all(access.holds(e) for e in list_product_entities(product.item_role))
    heads = db.execute(select(*_COLS, Bom.code, Bom.company_id, Supplier.name.label("pname"))
                       .outerjoin(Supplier, Supplier.id == Bom.processor_id)
                       .where(Bom.product_id == product.id).order_by(Bom.version_no, Bom.id)).all()
    rows: list[BomRow] = [row_from(r) for r in heads]
    meta = {r.id: r for r in heads}
    views = access.load_views(db, meta)
    shown = {i for i, v in views.items() if v.visible}
    active = [r for r in rows if r.id in shown and r.status == bc.BomStatus.ACTIVE]
    if bom_id is not None:
        if not can_read_bom:
            raise HTTPException(403, "Không có quyền xem định mức: không chọn được bản cụ thể")        # rà N2
        chosen = next((r for r in rows if r.id == bom_id), None)
        if chosen is None:
            raise HTTPException(404, "Bản định mức không thuộc mã này")
        if chosen.id not in shown:
            raise HTTPException(403, "Bạn chưa được xem bản định mức này")
        candidates, reason = [], ""
    else:
        pick = select_bom(rows, processor_id, mode="exact" if processor_id else "card")
        chosen, candidates, reason = pick.row, pick.candidates, pick.reason
    out = {"product": _product_header(db, product),
           #  Bản không được xem: không lộ nơi làm, mục đích, công ty của các bản (rà N2); chỉ quy cách thùng, hộp của bản đã chọn.
           "boms": [{"id": r.id, "code": meta[r.id].code, "version_no": r.version_no, "is_default": r.is_default,
                     "processor_id": r.processor_id, "processor_name": meta[r.id].pname or "", "purpose": r.purpose,
                     "company_id": meta[r.id].company_id} for r in active],
           "selected_bom_id": chosen.id if chosen else None, "candidates": [i for i in candidates if i in shown], "reason": reason, "bom": None}
    if chosen is not None:
        if chosen.id in shown:
            bom = db.execute(select(Bom).where(Bom.id == chosen.id)).scalar_one()
            out["bom"] = serialize_bom_detail(db, bom, view=views[chosen.id])
        else:
            out["bom"] = {"id": chosen.id, "code": meta[chosen.id].code, "carton_qty": chosen.carton_qty, "box_qty": chosen.box_qty}
    proc = chosen.processor_id if chosen is not None else processor_id
    warn_days = read_legal_warn_days()      # MỘT lần: cảnh báo pháp lý và nơi được phép dùng cùng một ngưỡng
    check = check_product_legal(db, [product.id], processor_id=proc, warn_days=warn_days, detail=can_read_legal).get(product.id)
    out["legal"] = check.to_dict() if check is not None else None
    if can_read_processors:
        allowed = list_allowed_processors(db, [product.id], warn_days=warn_days).get(product.id)
        out["allowed_processors"] = ({"has_records": allowed.has_records, "unrestricted": allowed.unrestricted,
                                      "processors": allowed.processors} if allowed else None)
    return out
