"""Kế hoạch NVL từ đơn sản xuất — bước *Kiểm tra NVL* + *Lập yêu cầu mua NVL* của MISA (kế hoạch 261207 P11, SX-DH-30…35).

**Định mức.** Có BĐM thành phẩm đã duyệt (`modules/finished_bom`, 08/12/2026) thì dùng bảng đó; chưa có thì dùng **định mức bao bì**
(`tab_packaging_bom`): chai, nắp, nhãn mỗi thành phẩm 1; nhãn thùng và thùng mỗi thùng 1, tức `1 / quy cách thùng` mỗi thành
phẩm. Mã chưa có định mức thì báo, nhóm NL/BTP tự xác nhận phần BTP ở bảng kiểm.

**Tồn khả dụng** của một vật tư (chỉ công ty sở hữu đơn, chốt 01/12/2026 — không trộn công ty):
`tồn thực tế mọi kho của công ty − hàng đang giữ cho lệnh gia công KHÁC`. **Hàng đang về**: dòng YCMH đã duyệt chưa lên ĐMH
(`line_status = no_po`) + dòng ĐMH đã duyệt chưa nhận đủ, cùng công ty. **Số thiếu** = phần còn cần (cần − đã chuyển sang NCC)
− khả dụng − đang về, âm thì 0. **Đề xuất mua** = số thiếu − phần đã lập YCMH từ đơn này mà chưa duyệt.

Không tự mua: lập YCMH tạo phiếu **nháp** để người lập trình như mọi YCMH (luồng chuẩn §5.2).
"""
from collections import defaultdict
from datetime import date
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.production_codes import OutsourceOrderStatus, SupplySource

from .model import ProductionMaterialRequest, ProductionOrder, ProductionOrderLine

_ROLE_LABELS = {1: "Chai / lọ", 2: "Nắp", 3: "Nhãn", 4: "Nhãn thùng", 5: "Thùng"}
_PER_CARTON_ROLES = (4, 5)
_ACTIVE_OUTSOURCE = (OutsourceOrderStatus.NOT_SENT, OutsourceOrderStatus.NO_SCHEDULE, OutsourceOrderStatus.IN_PRODUCTION,
                     OutsourceOrderStatus.READY, OutsourceOrderStatus.PAUSED)
_PR_OPEN = ("approved", "dispatched", "processing", "purchasing")
_PO_OPEN = ("approved", "partial")


def whole_pack_size(per_unit) -> int | None:
    """Số thành phẩm cho một đơn vị vật tư khi số dùng là 1 / n (thùng 400 gói = 0,0025 → 400); không phải dạng đó thì None.

    Dùng cho công tắc *Trừ theo thùng chẵn* của NCC: chỉ vật tư dạng 1 / n (nhãn thùng, thùng, thùng con) mới quy được ra số thùng
    chẵn; BTP 0,015 kg / gói không phải dạng đó nên vẫn trừ theo tỷ lệ.
    """
    per = Decimal(per_unit or 0)
    if per <= 0 or per >= 1:
        return None
    n = int((Decimal(1) / per).to_integral_value())
    if n <= 1:
        return None
    if abs(Decimal(n) * per - 1) <= Decimal("1e-9"):
        return n
    #  Số dùng lưu 6 số lẻ nên 1/24 về là 0,041667: chỉ chừa sai số làm tròn (nửa đơn vị số lẻ thứ 6) khi số đã dùng đủ 6
    #  số lẻ — số ngắn như 0,00015 phải khớp đúng, không thành 1/6667.
    sixth = int((per * 1_000_000).to_integral_value()) % 10
    return n if sixth != 0 and abs(per - Decimal(1) / n) <= Decimal("0.0000005") else None


def _finished_bom_lines(db: Session, fg_code: str) -> list[dict] | None:
    """Dòng của BĐM thành phẩm ĐÃ DUYỆT (BTP + mọi vật tư, có bên cấp); None khi chưa có bản duyệt."""
    from app.core.production_codes import label_of
    from app.modules.finished_bom.service import approved_lines
    from app.modules.product.model import Product

    lines = approved_lines(db, fg_code)
    if lines is None:
        return None
    names = dict(db.query(Product.code, Product.name).filter(Product.code.in_({ln.material_code for ln in lines})))         if lines else {}
    return [{"material_code": ln.material_code, "material_name": names.get(ln.material_code, ""), "unit": ln.unit,
             "role": label_of("finished_bom_role", ln.role), "qty_per_unit": Decimal(ln.qty_per_unit),
             "supply_source": int(ln.supply_source)} for ln in lines]


def bom_for(db: Session, fg_code: str) -> tuple[list[dict], list[str]]:
    """Định mức cho 1 thành phẩm: danh sách vật tư + cảnh báo.

    Ưu tiên BĐM thành phẩm đã duyệt (08/12/2026: có BTP, thùng con, bên cấp từng dòng); chưa có thì lùi về định mức bao bì.
    """
    from app.modules.packaging_cost.model import PackagingBom
    from app.modules.product.model import Product

    finished = _finished_bom_lines(db, fg_code)
    if finished is not None:
        return finished, []
    bom = db.query(PackagingBom).filter(PackagingBom.fg_code == fg_code).first()
    if bom is None:
        return [], [f"Mã {fg_code} chưa có định mức bao bì"]
    warnings = []
    codes = [p.part_code for p in bom.parts]
    products = {p.code: p for p in db.query(Product).filter(Product.code.in_(codes))} if codes else {}
    out = []
    for part in bom.parts:
        role = int(part.part_type)
        if role in _PER_CARTON_ROLES:
            if not bom.carton_qty:
                warnings.append(f"Mã {fg_code} chưa có quy cách thùng, bỏ qua {_ROLE_LABELS.get(role, '').lower()}")
                continue
            per = Decimal(1) / Decimal(bom.carton_qty)
        else:
            per = Decimal(1)
        p = products.get(part.part_code)
        out.append({"material_code": part.part_code, "material_name": p.name if p else "", "unit": (p.unit if p else "") or "",
                    "role": _ROLE_LABELS.get(role, ""), "qty_per_unit": per, "supply_source": int(SupplySource.COMPANY)})
    return out, warnings


def carton_qty_of(db: Session, fg_code: str) -> int:
    from app.modules.packaging_cost.model import PackagingBom

    bom = db.query(PackagingBom.carton_qty).filter(PackagingBom.fg_code == fg_code).first()
    return int(bom[0] or 0) if bom else 0


# ── Tồn, giữ hàng, đang về ─────────────────────────────────────────────────────

def stock_by_company(db: Session, company_id: int, codes: set[str]) -> dict[str, Decimal]:
    from app.modules.inventory.model import Inventory

    if not codes:
        return {}
    rows = (db.query(Inventory.product_code, func.sum(Inventory.qty))
            .filter(Inventory.company_id == company_id, Inventory.product_code.in_(codes))
            .group_by(Inventory.product_code))
    return {code: Decimal(q or 0) for code, q in rows}


def reserved_by_outsource(db: Session, company_id: int, codes: set[str], exclude_production_order_id: int = 0,
                          warehouse_code: str | None = None) -> dict[str, Decimal]:
    """Hàng đang giữ cho lệnh gia công còn chạy = đã chuyển sang kho NCC − đã tiêu hao (chưa dùng hết)."""
    from app.modules.outsource_order.model import OutsourceOrder, OutsourceOrderMaterial

    if not codes:
        return {}
    q = (db.query(OutsourceOrderMaterial.material_code,
                  func.sum(OutsourceOrderMaterial.qty_transferred - OutsourceOrderMaterial.qty_consumed))
         .join(OutsourceOrder, OutsourceOrder.id == OutsourceOrderMaterial.order_id)
         .filter(OutsourceOrder.company_id == company_id, OutsourceOrder.is_deleted.is_(False),
                 OutsourceOrder.status.in_([int(s) for s in _ACTIVE_OUTSOURCE]),
                 OutsourceOrderMaterial.material_code.in_(codes)))
    if exclude_production_order_id:
        q = q.filter(OutsourceOrder.production_order_id != exclude_production_order_id)
    if warehouse_code is not None:
        q = q.filter(OutsourceOrder.supplier_warehouse_code == warehouse_code)
    return {code: max(Decimal(q_ or 0), Decimal(0)) for code, q_ in q.group_by(OutsourceOrderMaterial.material_code)}


def in_transit(db: Session, company_id: int, codes: set[str]) -> dict[str, Decimal]:
    from app.modules.purchase_order.model import POItem, PurchaseOrder
    from app.modules.purchase_request.model import PurchaseRequest, PurchaseRequestItem

    out: dict[str, Decimal] = defaultdict(Decimal)
    if not codes:
        return out
    pr_rows = (db.query(PurchaseRequestItem.product_code, func.sum(PurchaseRequestItem.qty))
               .join(PurchaseRequest, PurchaseRequest.id == PurchaseRequestItem.pr_id)
               .filter(PurchaseRequest.company_id == company_id, PurchaseRequest.is_deleted.is_(False),
                       PurchaseRequest.status.in_(_PR_OPEN), PurchaseRequestItem.line_status == "no_po",
                       PurchaseRequestItem.product_code.in_(codes))
               .group_by(PurchaseRequestItem.product_code))
    for code, q in pr_rows:
        out[code] += Decimal(q or 0)
    po_rows = (db.query(POItem.product_code, func.sum(POItem.qty_order - POItem.qty_received))
               .join(PurchaseOrder, PurchaseOrder.id == POItem.po_id)
               .filter(PurchaseOrder.company_id == company_id, PurchaseOrder.is_deleted.is_(False),
                       PurchaseOrder.status.in_(_PO_OPEN), POItem.product_code.in_(codes))
               .group_by(POItem.product_code))
    for code, q in po_rows:
        out[code] += max(Decimal(q or 0), Decimal(0))
    return out


def other_companies_stock(db: Session, company_id: int, codes: set[str]) -> dict[str, list[dict]]:
    from app.modules.company.model import Company
    from app.modules.inventory.model import Inventory

    if not codes:
        return {}
    rows = (db.query(Inventory.product_code, Inventory.company_id, func.sum(Inventory.qty))
            .filter(Inventory.company_id != company_id, Inventory.product_code.in_(codes), Inventory.qty > 0)
            .group_by(Inventory.product_code, Inventory.company_id))
    names = {c.id: c.name for c in db.query(Company.id, Company.name)}
    out: dict[str, list[dict]] = defaultdict(list)
    for code, cid, q in rows:
        out[code].append({"company_id": cid, "company_name": names.get(cid, ""), "qty": float(q or 0)})
    return out


# ── Kế hoạch NVL của một đơn ───────────────────────────────────────────────────

def _requested(db: Session, order_id: int) -> tuple[dict[str, Decimal], dict[str, Decimal], dict[str, list[dict]]]:
    """(đã lập YCMH, phần YCMH chưa duyệt, theo dõi mua) theo mã vật tư."""
    from app.modules.purchase_request.model import PurchaseRequest, PurchaseRequestItem

    total: dict[str, Decimal] = defaultdict(Decimal)
    pending: dict[str, Decimal] = defaultdict(Decimal)
    track: dict[str, list[dict]] = defaultdict(list)
    links = db.query(ProductionMaterialRequest).filter(ProductionMaterialRequest.order_id == order_id).all()
    if not links:
        return total, pending, track
    prs = {p.id: p for p in db.query(PurchaseRequest).filter(PurchaseRequest.id.in_({x.pr_id for x in links}))}
    items = {i.id: i for i in db.query(PurchaseRequestItem).filter(PurchaseRequestItem.id.in_({x.pr_item_id for x in links}))}
    for x in links:
        pr = prs.get(x.pr_id)
        if pr is None or pr.is_deleted or pr.status in ("cancelled", "rejected"):
            continue
        total[x.material_code] += Decimal(x.qty)
        if pr.status in ("draft", "submitted"):
            pending[x.material_code] += Decimal(x.qty)
        item = items.get(x.pr_item_id)
        track[x.material_code].append({"pr_id": pr.id, "pr_code": pr.code, "pr_status": pr.status,
                                       "line_status": item.line_status if item else "", "qty": float(x.qty)})
    return total, pending, track


def plan_for_order(db: Session, po: ProductionOrder) -> dict:
    """Bảng vật tư của đơn sản xuất: cần / đã chuyển NCC / khả dụng / đang về / thiếu / đã YCMH / đề xuất mua."""
    from app.modules.outsource_order.model import OutsourceOrder, OutsourceOrderMaterial

    lines = db.query(ProductionOrderLine).filter(ProductionOrderLine.order_id == po.id).all()
    need: dict[str, Decimal] = defaultdict(Decimal)
    info: dict[str, dict] = {}
    warnings: list[str] = []
    used_by: dict[str, set] = defaultdict(set)
    for ln in lines:
        mats, warns = bom_for(db, ln.product_code)
        warnings += warns
        for m in mats:
            if m["supply_source"] != SupplySource.COMPANY:
                continue
            need[m["material_code"]] += Decimal(ln.qty_needed) * m["qty_per_unit"]
            info.setdefault(m["material_code"], m)
            used_by[m["material_code"]].add(ln.product_code)
    codes = set(need)
    transferred: dict[str, Decimal] = defaultdict(Decimal)
    for code, q in (db.query(OutsourceOrderMaterial.material_code, func.sum(OutsourceOrderMaterial.qty_transferred))
                    .join(OutsourceOrder, OutsourceOrder.id == OutsourceOrderMaterial.order_id)
                    .filter(OutsourceOrder.production_order_id == po.id, OutsourceOrder.is_deleted.is_(False),
                            OutsourceOrder.status != int(OutsourceOrderStatus.CANCELLED))
                    .group_by(OutsourceOrderMaterial.material_code)):
        transferred[code] += Decimal(q or 0)
    stock = stock_by_company(db, po.company_id, codes)
    reserved = reserved_by_outsource(db, po.company_id, codes, exclude_production_order_id=po.id)
    coming = in_transit(db, po.company_id, codes)
    requested, pending, track = _requested(db, po.id)
    others = other_companies_stock(db, po.company_id, codes)
    rows = []
    for code in sorted(codes):
        required = need[code].quantize(Decimal("0.001"))
        remaining = max(required - transferred[code], Decimal(0))
        available = max(stock.get(code, Decimal(0)) - reserved.get(code, Decimal(0)), Decimal(0))
        shortage = max(remaining - available - coming.get(code, Decimal(0)), Decimal(0))
        suggest = max(shortage - pending.get(code, Decimal(0)), Decimal(0))
        m = info[code]
        rows.append({"material_code": code, "material_name": m["material_name"], "unit": m["unit"], "role": m["role"],
                     "used_by": sorted(used_by[code]), "required": float(required), "transferred": float(transferred[code]),
                     "remaining": float(remaining), "stock": float(stock.get(code, 0)),
                     "reserved_other": float(reserved.get(code, 0)), "available": float(available),
                     "in_transit": float(coming.get(code, 0)), "shortage": float(shortage),
                     "requested": float(requested.get(code, 0)), "suggest_buy": float(suggest.quantize(Decimal("1."))
                                                                                       if suggest else 0),
                     "other_companies": others.get(code, []), "purchase_tracking": track.get(code, [])})
    return {"order_id": po.id, "company_id": po.company_id, "rows": rows, "warnings": sorted(set(warnings)),
            "enough": bool(rows) and all(r["shortage"] == 0 for r in rows)}


def create_purchase_request(db: Session, po: ProductionOrder, items: list, need_date: str, user) -> dict:
    """Lập MỘT YCMH nháp cho các dòng vật tư được chọn, nối ngược về đơn sản xuất. 422 khi mã không nằm trong nhu cầu."""
    from app.modules.product.model import Product
    from app.modules.purchase_request.edit_service import create_pr
    from app.modules.purchase_request.model import PurchaseRequestItem
    from app.modules.purchase_request.schema import PRCreate, PRItemIn
    from app.modules.stock_doc import approver_picker as picker

    plan = {r["material_code"]: r for r in plan_for_order(db, po)["rows"]}
    bad = [i.material_code for i in items if i.material_code not in plan]
    if bad:
        raise HTTPException(422, "Mã không nằm trong nhu cầu vật tư của đơn: " + ", ".join(bad[:10]))
    products = {p.code: p for p in db.query(Product).filter(Product.code.in_({i.material_code for i in items}))}
    me = picker.requester_snapshot(db, user)
    need = need_date or (po.production_due.isoformat() if po.production_due else "")
    data = PRCreate(company_id=po.company_id, requester=me.name[:255], requester_id=me.employee_id,
                    requester_position=me.position[:100], department_id=me.department_id,
                    department=me.department_name[:255], purpose=f"Vật tư cho đơn sản xuất {po.code}"[:355],
                    request_date=date.today().isoformat(), need_date=need,
                    note=f"Lập từ kế hoạch NVL của đơn sản xuất {po.code} (khách {po.customer_name})",
                    items=[PRItemIn(product_code=i.material_code,
                                    product_name=(products[i.material_code].name if i.material_code in products
                                                  else plan[i.material_code]["material_name"]) or i.material_code,
                                    unit=plan[i.material_code]["unit"], qty=float(i.qty), required_date=need,
                                    note=f"Đơn sản xuất {po.code}"[:355]) for i in items])
    pr = create_pr(db, data, user.id)
    pr_items = db.query(PurchaseRequestItem).filter(PurchaseRequestItem.pr_id == pr.id).all()
    by_code = {x.product_code: x for x in pr_items}
    for i in items:
        item = by_code.get(i.material_code)
        db.add(ProductionMaterialRequest(order_id=po.id, material_code=i.material_code, pr_id=pr.id,
                                         pr_item_id=item.id if item else 0, qty=i.qty, created_by=user.id,
                                         updated_by=user.id))
    db.flush()
    return {"pr_id": pr.id, "pr_code": pr.code}


def finished_stock_lookup(db: Session, codes: list[str]) -> list[dict]:
    """Tồn thành phẩm theo công ty × kho và số đang sản xuất (lệnh gia công còn chạy, phần chưa nhập kho)."""
    from app.modules.company.model import Company
    from app.modules.inventory.model import Inventory
    from app.modules.outsource_order.model import OutsourceOrder

    codes = sorted({c for c in codes if c})
    if not codes:
        return []
    names = {c.id: c.name for c in db.query(Company.id, Company.name)}
    stock = defaultdict(list)
    for r in (db.query(Inventory).filter(Inventory.product_code.in_(codes))
              .filter((Inventory.qty != 0) | (Inventory.qty_temp != 0))):
        stock[r.product_code].append({"company_id": r.company_id, "company_name": names.get(r.company_id, ""),
                                      "warehouse_code": r.warehouse_code, "qty": float(r.qty or 0),
                                      "qty_temp": float(r.qty_temp or 0)})
    wip = defaultdict(Decimal)
    for code, q in (db.query(OutsourceOrder.product_code, func.sum(OutsourceOrder.qty - OutsourceOrder.qty_stocked))
                    .filter(OutsourceOrder.product_code.in_(codes), OutsourceOrder.is_deleted.is_(False),
                            OutsourceOrder.status.in_([int(s) for s in _ACTIVE_OUTSOURCE]))
                    .group_by(OutsourceOrder.product_code)):
        wip[code] += max(Decimal(q or 0), Decimal(0))
    return [{"product_code": c, "stock": stock.get(c, []), "in_production": float(wip.get(c, 0))} for c in codes]
