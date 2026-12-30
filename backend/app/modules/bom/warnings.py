"""Cảnh báo của một bản định mức, TÍNH LÚC ĐỌC và lúc lưu, KHÔNG lưu (duoc-CR-814, phase-01 mục 4, plan quyết 14, 15).

`collect_bom_warnings(db, bom, lines)` -> `[{code, message, line_no?}]`. Không cảnh báo nào chặn lưu. Số truy vấn CỐ ĐỊNH (tối đa sáu):
bảng đơn vị, mã (mã được làm ra và thành phần), các bản của thành phần (tỷ trọng, ghim), giá trị tính chất cổ chai / số chai một
thùng, nơi làm, hàm kiểm pháp lý (P3). Thiếu giá trị tính chất thì KHÔNG cảnh báo (dữ liệu cổ chai mới có một phần).

Tên file trùng tên thư viện chuẩn `warnings` nhưng chỉ được nạp bằng `from .warnings import ...` (nhập tương đối), không ảnh hưởng.
"""
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import bom_codes as bc
from app.core.product_codes import AttributeSourceType, ItemRole, ProductBizStatus
from app.core.legal_codes import ProductLegalDisplay
from app.modules.legal_name.legal_check import check_product_legal
from app.modules.product.model import Product
from app.modules.product_attribute.model import Attribute, AttributeValue
from app.modules.supplier.model import Supplier

from .model import Bom, BomLine
from .pick import BomRow, load_bom_rows, select_bom
from .quantity_math import convert, load_units

NECK = "co_chai"
BOTTLES_PER_CARTON = "so_chai_mot_thung"

TEXT = {
    "missing_container": "Thành phẩm chưa có dòng bao bì chứa (chai, can, xô, túi)",
    "pack_qty_zero": "Có dòng tính theo thùng / hộp nhưng quy cách thùng / hộp của bản đang bằng 0, dòng đó không ra lượng",
    "internal_processor_line": "Nơi làm là nhà máy riêng nhưng có dòng do nơi gia công lo",
    "processor_out_of_legal_scope": "Hồ sơ pháp lý của mã không áp dụng cho nơi làm của bản này",
    "unit_category_mismatch": "Đơn vị của dòng không đổi được sang đơn vị tồn kho của mã, chọn lại đơn vị",
    "missing_density": "Thiếu tỷ trọng để đổi giữa thể tích và khối lượng",
    "unit_no_factor": "Đơn vị chưa có hệ số quy đổi",
    "component_no_stock_unit": "Thành phần chưa có đơn vị tồn",
    "product_no_stock_unit": "Mã được làm ra chưa có đơn vị tồn",
    "neck_mismatch": "Cổ chai và cổ nắp khác nhau",
    "carton_count_mismatch": "Số chai một thùng của thùng khác quy cách thùng của bản",
    "component_inactive": "Thành phần đã ngưng dùng",
    "component_paused": "Mã đang ở trạng thái Tạm ngưng, đổi mã khác hoặc mở lại mã",
    "pinned_bom_retired": "Bản ghim đã hết hiệu lực",
}


def _w(code: str, line_no: int | None = None, detail: str = "") -> dict:
    out = {"code": code, "message": TEXT[code] + (f" ({detail})" if detail else "")}
    if line_no is not None:
        out["line_no"] = line_no
    return out


def _attribute_values(db: Session, product_ids: set[int]) -> dict[str, dict[int, Decimal | int]]:
    """`{mã tính chất: {id mã: option id (cổ chai) hay số (số chai một thùng)}}`: một truy vấn."""
    out: dict[str, dict[int, Decimal | int]] = {NECK: {}, BOTTLES_PER_CARTON: {}}
    if not product_ids:
        return out
    stmt = (select(Attribute.code, AttributeValue.source_id, AttributeValue.value_option_id, AttributeValue.value_num)
            .join(AttributeValue, AttributeValue.attribute_id == Attribute.id)
            .where(Attribute.code.in_(tuple(out)), AttributeValue.source_type == int(AttributeSourceType.PRODUCT),
                   AttributeValue.source_id.in_(product_ids)))
    for code, pid, option_id, num in db.execute(stmt):
        if code == NECK and option_id:
            out[NECK][int(pid)] = int(option_id)
        elif code == BOTTLES_PER_CARTON and num is not None:
            out[BOTTLES_PER_CARTON][int(pid)] = Decimal(num)
    return out


def _legal_scope_warning(db: Session, bom: Bom) -> bool:
    """Luật 13: mã có hồ sơ pháp lý nhưng không hồ sơ nào áp cho nơi làm này (chiều bị loại có *nơi gia công*)."""
    chk = check_product_legal(db, [bom.product_id], processor_id=bom.processor_id, detail=True).get(bom.product_id)
    if chk is None or chk.display != int(ProductLegalDisplay.NO_APPLICABLE_RECORD) or not chk.records:
        return False
    return any("processor" in rec["excluded_by"] for rec in chk.records)


def collect_bom_warnings(db: Session, bom: Bom, lines: list[BomLine]) -> list[dict]:
    """Mọi cảnh báo của bản `bom` với các dòng `lines` (đã sắp theo `line_no`)."""
    out: list[dict] = []
    units = load_units(db)
    comp_ids = {int(ln.component_id) for ln in lines if ln.component_id}
    products = {r.id: r for r in db.execute(
        select(Product.id, Product.code, Product.stock_unit_id, Product.item_role, Product.is_active, Product.biz_status)
        .where(Product.id.in_(comp_ids | {bom.product_id}))).all()}
    owner = products.get(bom.product_id)
    boms_of: dict[int, list[BomRow]] = load_bom_rows(db, comp_ids) if comp_ids else {}
    role_ids = {int(ln.component_id) for ln in lines if ln.component_id and ln.line_role in
                (bc.BomLineRole.CONTAINER, bc.BomLineRole.CAP, bc.BomLineRole.CARTON)}
    attrs = _attribute_values(db, role_ids)

    if owner is not None and int(owner.item_role or 0) == int(ItemRole.FINISHED) \
            and not any(ln.line_role == bc.BomLineRole.CONTAINER for ln in lines):
        out.append(_w("missing_container"))                                                        # quyết 14
    if owner is not None and not owner.stock_unit_id:
        out.append(_w("product_no_stock_unit"))
    if any(ln.qty_basis == bc.BomQtyBasis.PER_CARTON for ln in lines) and not bom.carton_qty \
            or any(ln.qty_basis == bc.BomQtyBasis.PER_BOX for ln in lines) and not bom.box_qty:
        out.append(_w("pack_qty_zero"))                                                            # luật 12
    if bom.processor_id is not None:
        sup = db.execute(select(Supplier.is_internal).where(Supplier.id == bom.processor_id)).first()
        if sup is not None and sup.is_internal and any(ln.supplied_by == bc.BomSupplier.PROCESSOR for ln in lines):
            out.append(_w("internal_processor_line"))                                              # luật 13
        if _legal_scope_warning(db, bom):
            out.append(_w("processor_out_of_legal_scope"))

    for ln in lines:
        if not ln.component_id:
            continue
        comp = products.get(int(ln.component_id))
        if comp is None:
            continue
        if not comp.is_active or comp.biz_status == int(ProductBizStatus.STOPPED):
            out.append(_w("component_inactive", ln.line_no, comp.code))
        elif comp.biz_status == int(ProductBizStatus.SUSPENDED):
            out.append(_w("component_paused", ln.line_no, comp.code))
        dest = units.get(comp.stock_unit_id) if comp.stock_unit_id else None
        src = units.get(ln.unit_id) if ln.unit_id else dest
        rows = boms_of.get(int(ln.component_id), [])
        pin = next((r for r in rows if r.id == ln.component_bom_id), None) if ln.component_bom_id else None
        if pin is not None and pin.status == bc.BomStatus.RETIRED:
            out.append(_w("pinned_bom_retired", ln.line_no, comp.code))
        if dest is None:
            out.append(_w("component_no_stock_unit", ln.line_no, comp.code))
            continue
        density = ln.density if ln.density is not None else _default_density(rows, bom, pin)
        conv = convert(Decimal(1), src, dest, Decimal(density) if density is not None else None)
        if not conv.ok and conv.warning in TEXT:
            pair = f": dòng khai {src.name}, kho tính {dest.name}" if src is not None else ""
            out.append(_w(conv.warning, ln.line_no, comp.code + pair))

    containers = {attrs[NECK][int(ln.component_id)] for ln in lines if ln.component_id and ln.line_role == bc.BomLineRole.CONTAINER
                  and int(ln.component_id) in attrs[NECK]}
    caps = {attrs[NECK][int(ln.component_id)] for ln in lines if ln.component_id and ln.line_role == bc.BomLineRole.CAP
            and int(ln.component_id) in attrs[NECK]}
    if containers and caps and not containers & caps:
        out.append(_w("neck_mismatch"))                                                            # luật 17
    for ln in lines:
        if ln.component_id and ln.line_role == bc.BomLineRole.CARTON:
            per = attrs[BOTTLES_PER_CARTON].get(int(ln.component_id))
            if per is not None and per != Decimal(bom.carton_qty or 0):
                out.append(_w("carton_count_mismatch", ln.line_no))
    return out


def _default_density(rows: list[BomRow], parent: Bom, pin: BomRow | None):
    """Tỷ trọng của bản thành phần đã chọn: bản ghim (còn hiệu lực), không thì bản mặc định theo bộ của bản cha (như lúc bung)."""
    pick = select_bom(rows, parent.processor_id, parent.purpose, parent.company_id, pin.id if pin else None)
    return pick.row.density if pick.row is not None else None
