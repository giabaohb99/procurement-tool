"""Hai khối liên quan trên trang sản phẩm (kế hoạch 261207, đợt 08/12/2026): **Bao bì và định mức**, **Tồn kho**.

Nguồn yêu cầu: bảng *Thông tin có trên trang Sản phẩm (hàng hóa)* của bộ câu hỏi vòng 2 — nhóm Bao bì và nhãn, Định mức, Tồn
kho. Không thêm bảng mới: đọc định mức bao bì (`tab_packaging_bom`, duoc-CR-784), ô Mã HH liên kết của vật tư
(`tab_product.hh_code`) và sổ tồn (`tab_inventory`, `tab_inventory_move`). Mọi nối về mã đều bằng chuỗi `product_code`.
"""
from datetime import date, datetime
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.packaging_price_codes import PACKAGING_ROLE_LABELS, PackagingRole
from app.core.stock_codes import StockBucket

from .model import Product

#  Số dòng tối đa mỗi danh sách của khối Bao bì (một vật tư dùng chung như thùng có thể nằm trong vài trăm định mức).
MAX_USED_IN = 200
MAX_LINKED = 100


def _num(v) -> float:
    return float(v or 0)


def _thumbnails(db: Session, ids: list[int]) -> dict[int, str]:
    """Ảnh đầu tiên (sort_order nhỏ nhất) của từng mã — cùng cách danh sách sản phẩm lấy ảnh đại diện."""
    from app.modules.attachment.model import FileLink, StoredFile

    if not ids:
        return {}
    out: dict[int, str] = {}
    q = (db.query(FileLink.entity_id, StoredFile.url)
         .join(StoredFile, StoredFile.id == FileLink.file_id)
         .filter(FileLink.entity == "product", FileLink.entity_id.in_(ids))
         .order_by(FileLink.entity_id, FileLink.sort_order.asc(), FileLink.id.desc()))
    for eid, url in q:
        out.setdefault(eid, url)
    return out


def _specs(db: Session, products: list[Product]) -> dict[int, list[str]]:
    """Thông số chính của từng vật tư: các thuộc tính THEO LOẠI MÃ đã có giá trị, đúng thứ tự khai ở loại mã.
    Ví dụ chai: "Cổ chai 24 mm", "Thể tích / khối lượng chứa 450", "Màu Trắng"."""
    from app.modules.item_master.model import Attribute, CodeTypeAttribute, ProductAttribute

    ids = [p.id for p in products]
    type_ids = {p.code_type_id for p in products if p.code_type_id}
    if not ids or not type_ids:
        return {}
    order = {(link.code_type_id, link.attribute_id): link.sort_order for link in
             db.query(CodeTypeAttribute).filter(CodeTypeAttribute.code_type_id.in_(type_ids))}
    attrs = {a.id: a for a in db.query(Attribute).filter(Attribute.id.in_({aid for _, aid in order}))} if order else {}
    type_of = {p.id: p.code_type_id for p in products}
    rows: dict[int, list[tuple[int, str]]] = {}
    for pa in db.query(ProductAttribute).filter(ProductAttribute.product_id.in_(ids)):
        key = (type_of.get(pa.product_id), pa.attribute_id)
        a = attrs.get(pa.attribute_id)
        if key not in order or a is None or not (pa.value_text or "").strip():
            continue
        text = f"{a.name} {pa.value_text}" + (f" {a.unit_label}" if a.unit_label else "")
        rows.setdefault(pa.product_id, []).append((order[key], text))
    return {pid: [t for _, t in sorted(items)] for pid, items in rows.items()}


def _cards(db: Session, codes: list[str]) -> dict[str, dict]:
    """Thông tin gọn của các mã vật tư (theo chuỗi mã, không phân biệt hoa thường): id để mở trang, tên, loại mã, ảnh, thông số."""
    from app.modules.item_master.model import ItemCodeType

    wanted = {c.strip().lower() for c in codes if c and c.strip()}
    if not wanted:
        return {}
    products = db.query(Product).filter(func.lower(Product.code).in_(wanted)).all()
    types = {t.id: t for t in db.query(ItemCodeType).filter(ItemCodeType.id.in_({p.code_type_id for p in products}))}
    thumbs = _thumbnails(db, [p.id for p in products])
    specs = _specs(db, products)
    out = {}
    for p in products:
        t = types.get(p.code_type_id)
        out[p.code.lower()] = {
            "product_id": p.id, "code": p.code, "name": p.name, "unit": p.unit or "",
            "code_type_name": t.name if t else "", "thumbnail_url": thumbs.get(p.id, ""),
            "specs": specs.get(p.id, []),
        }
    return out


def _labels_per_carton(card: dict | None) -> Decimal:
    """Số nhãn dán trên một thùng, đọc từ thuộc tính của mã nhãn dán thùng; chưa khai thì coi là 1."""
    for s in (card or {}).get("specs", []):
        if s.startswith("Số nhãn dán trên thùng "):
            try:
                n = Decimal(s.rsplit(" ", 1)[-1].replace(",", "."))
                return n if n > 0 else Decimal(1)
            except Exception:  # noqa: BLE001 — chữ lạ thì coi như chưa khai
                return Decimal(1)
    return Decimal(1)


def _qty_per_unit(role: int, carton_qty: int, card: dict | None) -> float | None:
    """Số dùng cho MỘT thành phẩm: chai, nắp, nhãn = 1; thùng = 1 / quy cách thùng; nhãn thùng = số nhãn / quy cách thùng.
    Quy cách thùng chưa khai (0) thì không tính được phần theo thùng — trả None."""
    if role in (PackagingRole.CARTON, PackagingRole.CARTON_LABEL):
        if carton_qty <= 0:
            return None
        per_carton = _labels_per_carton(card) if role == PackagingRole.CARTON_LABEL else Decimal(1)
        return round(float(per_carton / Decimal(carton_qty)), 6)
    return 1.0


def get_packaging(db: Session, product: Product) -> dict:
    """Khối Bao bì và định mức của một mã.

    - `parts`: thành phần định mức bao bì của mã này (khi mã là hàng hóa thành phẩm), kèm số dùng cho một thành phẩm;
    - `linked`: vật tư khác khai ô Mã HH liên kết trỏ về mã này mà định mức chưa có (túi, hộp, nhãn phụ...);
    - `used_in`: các thành phẩm đang dùng mã này (khi mã là vật tư bao bì) — theo định mức và theo ô Mã HH liên kết.
    """
    from app.modules.packaging_cost.model import PackagingBom, PackagingBomPart

    bom = db.query(PackagingBom).filter(func.lower(PackagingBom.fg_code) == product.code.lower()).first()
    carton_qty = int(bom.carton_qty or 0) if bom else 0
    bom_parts = sorted(bom.parts, key=lambda x: x.part_type) if bom else []

    linked_rows = (db.query(Product.code).filter(func.lower(Product.hh_code) == product.code.lower(), Product.id != product.id)
                   .order_by(Product.code).limit(MAX_LINKED).all())
    part_codes = {p.part_code.lower() for p in bom_parts}
    linked_codes = [c for (c,) in linked_rows if c.lower() not in part_codes]

    used_rows = (db.query(PackagingBom.fg_code, PackagingBom.fg_name, PackagingBomPart.part_type)
                 .join(PackagingBomPart, PackagingBomPart.bom_id == PackagingBom.id)
                 .filter(func.lower(PackagingBomPart.part_code) == product.code.lower())
                 .order_by(PackagingBom.fg_code).limit(MAX_USED_IN).all())
    used_codes = [r.fg_code for r in used_rows]
    if product.hh_code and product.hh_code.lower() not in {c.lower() for c in used_codes}:
        used_codes.append(product.hh_code)

    cards = _cards(db, [p.part_code for p in bom_parts] + linked_codes + used_codes)

    def card(code: str) -> dict:
        return cards.get(code.lower()) or {"product_id": 0, "code": code, "name": "", "unit": "", "code_type_name": "",
                                           "thumbnail_url": "", "specs": []}

    parts = []
    for p in bom_parts:
        role = PackagingRole(p.part_type) if p.part_type in PackagingRole._value2member_map_ else None
        c = cards.get(p.part_code.lower())
        parts.append({**card(p.part_code), "role": p.part_type,
                      "role_label": PACKAGING_ROLE_LABELS.get(role, "Khác") if role else "Khác",
                      "qty_per_unit": _qty_per_unit(p.part_type, carton_qty, c)})

    used_in = []
    seen: set[str] = set()
    for r in used_rows:
        if r.fg_code.lower() in seen:
            continue
        seen.add(r.fg_code.lower())
        role = PackagingRole(r.part_type) if r.part_type in PackagingRole._value2member_map_ else None
        c = card(r.fg_code)
        used_in.append({**c, "name": c["name"] or r.fg_name, "role_label": PACKAGING_ROLE_LABELS.get(role, "Khác") if role
                        else "Khác", "source": "bom"})
    if product.hh_code and product.hh_code.lower() not in seen:
        used_in.append({**card(product.hh_code), "role_label": "", "source": "hh_code"})

    return {
        "has_bom": bom is not None, "bom_id": bom.id if bom else 0, "carton_qty": carton_qty,
        "parts": parts, "linked": [card(c) for c in linked_codes], "used_in": used_in,
    }


def parse_month(value: str | None) -> tuple[datetime, datetime]:
    """Tháng dạng "YYYY-MM" -> (đầu tháng, đầu tháng sau). Bỏ trống = tháng hiện tại. Sai dạng -> 400."""
    if value:
        try:
            first = datetime.strptime(value, "%Y-%m")
        except ValueError:
            raise HTTPException(400, "Tháng phải có dạng YYYY-MM") from None
    else:
        today = date.today()
        first = datetime(today.year, today.month, 1)
    nxt = datetime(first.year + (first.month == 12), first.month % 12 + 1, 1)
    return first, nxt


def get_stock(db: Session, product: Product, inventory_query, move_query, month: str | None) -> dict:
    """Khối Tồn kho của một mã. `inventory_query` / `move_query` là truy vấn ĐÃ lọc phạm vi `inventory` của người xem.

    - `rows`: tồn hiện tại theo pháp nhân và kho (thực tế, tạm, lỗi);
    - `period`: tồn đầu kỳ, phát sinh nhập, phát sinh xuất, tồn cuối kỳ của tháng chọn — tính trên nhóm tồn THỰC TẾ: cuối kỳ =
      tồn hiện tại trừ phát sinh sau kỳ, đầu kỳ = cuối kỳ trừ nhập cộng xuất;
    - `carton_qty`: quy cách thùng ở định mức bao bì, để giao diện quy ra thùng; `min_stock` để so tồn tối thiểu.
    """
    from app.modules.catalog.model import Warehouse
    from app.modules.company.model import Company
    from app.modules.inventory.model import Inventory, InventoryMove
    from app.modules.packaging_cost.model import PackagingBom

    first, nxt = parse_month(month)
    inv = inventory_query.filter(Inventory.product_code == product.code).order_by(
        Inventory.company_id, Inventory.warehouse_code).all()
    companies = {c.id: c.name for c in db.query(Company.id, Company.name).filter(
        Company.id.in_({i.company_id for i in inv if i.company_id}))} if inv else {}
    warehouses = {w.code: w.name for w in db.query(Warehouse.code, Warehouse.name).filter(
        Warehouse.code.in_({i.warehouse_code for i in inv if i.warehouse_code}))} if inv else {}
    rows = [{
        "company_id": i.company_id, "company_name": companies.get(i.company_id, ""),
        "warehouse_code": i.warehouse_code, "warehouse_name": warehouses.get(i.warehouse_code, ""),
        "unit": i.unit or product.unit or "", "qty": _num(i.qty), "qty_temp": _num(i.qty_temp),
        "qty_defect": _num(i.qty_defect),
    } for i in inv]
    current = sum(r["qty"] for r in rows)

    moves = move_query.filter(InventoryMove.product_code == product.code,
                              InventoryMove.bucket == int(StockBucket.ACTUAL))
    after = _num(moves.filter(InventoryMove.created_at >= nxt).with_entities(func.sum(InventoryMove.qty)).scalar())
    in_period = moves.filter(InventoryMove.created_at >= first, InventoryMove.created_at < nxt)
    qty_in = _num(in_period.filter(InventoryMove.qty > 0).with_entities(func.sum(InventoryMove.qty)).scalar())
    qty_out = abs(_num(in_period.filter(InventoryMove.qty < 0).with_entities(func.sum(InventoryMove.qty)).scalar()))
    closing = current - after
    bom = db.query(PackagingBom.carton_qty).filter(func.lower(PackagingBom.fg_code) == product.code.lower()).first()
    return {
        "unit": product.unit or "",
        "rows": rows,
        "total": {"qty": current, "qty_temp": sum(r["qty_temp"] for r in rows),
                  "qty_defect": sum(r["qty_defect"] for r in rows)},
        "period": {"month": first.strftime("%Y-%m"), "opening": closing - qty_in + qty_out, "qty_in": qty_in,
                   "qty_out": qty_out, "closing": closing},
        "carton_qty": int(bom[0] or 0) if bom else 0,
        "min_stock": _num(product.min_stock) if product.min_stock is not None else None,
    }


# ── Nhận hàng gia công (phần "mua" của thành phẩm gia công) ─────────────────────

#  Số lệnh tối đa trả về — một mã thành phẩm chạy vài chục lệnh mỗi năm là nhiều.
MAX_OUTSOURCE = 200


def get_outsource_history(db: Session, product: Product, order_query) -> dict:
    """Các lần đặt gia công của một mã thành phẩm: lệnh, NCC, SL đặt / có hàng / đã nhập kho, ngày nhận, lô — mới nhất trước.

    Thành phẩm gia công không đi qua đơn mua hàng nên sổ Lịch sử mua hàng của Thu mua không có; khối này lấp phần đó. KHÔNG
    trả giá (phí gia công chưa có trên lệnh). `order_query` là truy vấn lệnh gia công đã lọc phạm vi của người xem.
    """
    from app.core.production_codes import label_of
    from app.modules.company.model import Company
    from app.modules.outsource_order.model import OutsourceOrder, OutsourceReceipt
    from app.modules.supplier.model import Supplier

    orders = (order_query.filter(func.lower(OutsourceOrder.product_code) == product.code.lower(),
                                 OutsourceOrder.is_deleted.is_(False))
              .order_by(OutsourceOrder.sent_at.is_(None), OutsourceOrder.sent_at.desc(), OutsourceOrder.id.desc())
              .limit(MAX_OUTSOURCE).all())
    ids = [o.id for o in orders]
    receipts: dict[int, list] = {}
    if ids:
        for r in db.query(OutsourceReceipt).filter(OutsourceReceipt.order_id.in_(ids)).order_by(OutsourceReceipt.id):
            receipts.setdefault(r.order_id, []).append(r)
    suppliers = dict(db.query(Supplier.id, Supplier.name).filter(Supplier.id.in_({o.supplier_id for o in orders}))) \
        if orders else {}
    companies = dict(db.query(Company.id, Company.name).filter(Company.id.in_({o.company_id for o in orders}))) \
        if orders else {}
    rows = []
    for o in orders:
        rs = receipts.get(o.id, [])
        ready = [r.report_date for r in rs if r.report_date]
        stocked = [r.stocked_at for r in rs if r.stocked_at]
        rows.append({
            "id": o.id, "code": o.code, "production_order_id": o.production_order_id,
            "production_order_code": o.production_order_code, "supplier_name": suppliers.get(o.supplier_id, ""),
            "company_name": companies.get(o.company_id, ""), "unit": o.unit,
            "sent_date": o.sent_at.date().isoformat() if o.sent_at else None,
            "due_date": o.due_date.isoformat() if o.due_date else None,
            "qty": _num(o.qty), "qty_sample": _num(o.qty_sample), "qty_produced": _num(o.qty_produced),
            "qty_stocked": _num(o.qty_stocked), "status": o.status, "status_label": label_of("outsource_order_status",
                                                                                              o.status),
            "last_ready_date": max(ready).isoformat() if ready else None,
            "last_stocked_at": max(stocked).isoformat() if stocked else None,
            "lots": ", ".join(dict.fromkeys(r.lot_no for r in rs if r.lot_no)),
        })
    return {"rows": rows, "carton_qty": max((o.carton_qty for o in orders), default=0),
            "total_stocked": sum(r["qty_stocked"] for r in rows), "truncated": len(orders) == MAX_OUTSOURCE}
