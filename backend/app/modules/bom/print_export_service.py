"""Dữ liệu in phiếu (B04) và xuất Excel một bản định mức (duoc-CR-816, quyết 7).

Một tầng (`levels = 1`): dòng của chính bản (`serialize_bom_detail`). Mọi tầng (`levels = all`): bung `qty` (đơn vị tồn của mã đầu ra) qua
`explode_bom`, nhân lượng theo `qty`. Hai dạng cùng bộ cột Excel. Hàm ở đây KHÔNG ghi nhật ký: đường API ghi `print` / `tab_export_log` và
dấu `formula_view`.
"""
import dataclasses
import re
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import bom_codes as bc
from app.core.export_xlsx import Col
from app.modules.product.model import Product

from .explode import explode_bom
from .formula_access import prune_exploded
from .formula_view_log import formula_bom_ids_from_lines
from .material_need_service import calculate_extra
from .model import Bom
from .quantity_math import BomExplodeError
from .serializer import serialize_bom_detail

COLUMNS = [
    Col("level", "Tầng", kind="int", width=8), Col("parent_code", "Mã cha", width=18), Col("component_code", "Mã thành phần", width=20),
    Col("component_name", "Thành phần", width=34), Col("role_label", "Vai", width=18), Col("qty", "Lượng", kind="qty", width=14),
    Col("unit_name", "Đơn vị", width=12), Col("supplied_by_label", "Bên lo", width=16), Col("loss_pct", "Hao hụt (%)", kind="qty", width=12),
    Col("note", "Ghi chú", width=30),
]


def safe_file_stem(code: str) -> str:
    """Tên tệp an toàn (không ký tự lạ, không xuống dòng) từ mã bản."""
    return re.sub(r"[^A-Za-z0-9_-]+", "_", code or "") or "dinh-muc"


def _head(detail: dict) -> dict:
    """Đầu phiếu: bỏ `lines`, `warnings` (đã nằm ở khóa riêng của câu trả, không gửi hai lần)."""
    return {k: v for k, v in detail.items() if k not in ("lines", "warnings")}


def _load_component_names(db: Session, product_ids: set[int]) -> dict[int, str]:
    """Tên các thành phần của kết quả bung (hàm bung chỉ trả mã, tên lấy một lượt ở đây cho phiếu in và Excel)."""
    if not product_ids:
        return {}
    return {r.id: r.name or "" for r in db.execute(select(Product.id, Product.name).where(Product.id.in_(product_ids)))}


def build_bom_sheet(db: Session, bom: Bom, levels: str, qty: Decimal, *, with_waste: bool = False, with_formula: bool) -> dict:
    """`{mode, qty, bom, lines, warnings, formula_bom_ids, rows}`.

    `lines` là dòng thô cho phiếu in; `rows` là dòng phẳng cho Excel (đã dựng sẵn cho cả hai dạng); `formula_bom_ids` là các bản có dòng
    nguyên liệu, phụ gia trong dữ liệu vừa dựng (để ghi `formula_view`). `with_waste`: số của phần *Tính vật tư* (duoc-CR-924), tức một
    tầng cũng nhân theo `qty`, và `qty` cộng số làm thêm từ các khoản hao hụt.
    """
    detail = serialize_bom_detail(db, bom, with_formula=with_formula)
    if levels == "1" and not with_waste:
        rows = [{"level": 1, "parent_code": bom.product_code, "component_code": ln["component_code"],
                 "component_name": ln["component_name"] or ln["component_text"], "role_label": ln["line_role_label"],
                 "qty": ln["qty"], "unit_name": ln["unit_name"], "supplied_by_label": ln["supplied_by_label"],
                 "loss_pct": ln["loss_pct"], "note": ln["note"]} for ln in detail["lines"]]
        ids = formula_bom_ids_from_lines((ln["bom_id"], ln["line_role"]) for ln in detail["lines"])
        return {"mode": "levels_1", "qty": None, "bom": _head(detail), "lines": detail["lines"], "warnings": detail["warnings"],
                "formula_bom_ids": ids, "rows": rows}
    try:
        if with_waste:
            qty += calculate_extra(db, bom.id, qty)[0]
        result = explode_bom(db, bom.id, qty, levels=1 if levels == "1" else None)
        if not with_formula:
            result = prune_exploded(db, bom.id, result)
    except BomExplodeError as exc:
        raise HTTPException(400, str(exc)) from None
    names = _load_component_names(db, {ln.component_id for ln in result.lines if ln.component_id})
    lines = [{**dataclasses.asdict(ln), "component_name": names.get(ln.component_id, "")} for ln in result.lines]
    rows = [{"level": ln["level"], "parent_code": ln["parent_product_code"], "component_code": ln["component_code"],
             "component_name": ln["component_name"] or ln["component_text"], "role_label": ", ".join(bc.BOM_LINE_ROLE_SET.label_of(str(r)) for r in ln["line_roles"]),
             "qty": ln["qty"], "unit_name": ln["unit_name"], "supplied_by_label": bc.BOM_SUPPLIER_SET.label_of(str(ln["effective_supplied_by"])),
             "loss_pct": None, "note": ""} for ln in lines]
    ids = formula_bom_ids_from_lines((ln["parent_bom_id"], r) for ln in lines for r in ln["line_roles"])
    return {"mode": "levels_1" if levels == "1" else "all", "qty": qty, "bom": _head(detail), "lines": lines,
            "warnings": result.warnings, "formula_bom_ids": ids, "rows": rows}
