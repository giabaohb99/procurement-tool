"""Màn Kho > Mã chưa có đơn vị: gợi ý đơn vị tồn theo các lần đã mua, người dùng tick rồi ghi (bao-CR-810, plan
`doc/erp/kho/plans/261224-goi-y-don-vi-theo-dmh/plan.md` bản 0.4).

- Tập mã: `stock_unit_id` trống (đúng cách Kho đọc đơn vị tồn), quản tồn, không phải phí / dịch vụ; mã ngưng dùng chỉ khi xin.
- Nguồn: dòng ĐMH (bỏ ĐMH hủy / từ chối / nháp và dòng hủy) và sổ giá nguồn 1 (lịch sử mua Excel cũ), 3 (sổ Misa). Sổ giá
  nguồn 2 chính là dòng ĐMH nên không đọc. KHÔNG BAO GIỜ đọc `PODelivery.ship_unit` (Kiện, Chuyến chỉ để tính cước).
- Tên đơn vị trên chứng từ quy về danh mục bằng `normalize_name_key`, đơn vị có trước thắng khi trùng khóa (như bộ đồng bộ
  Sản phẩm). Đơn vị nhóm đóng gói, hoặc mã có cặp mã NCC khai quy cách, thì cảnh báo và không chọn sẵn.
- Ghi: `stock_unit_id` qua ORM (bộ đồng bộ chép tên chuẩn vào chữ), từng mã một savepoint, chỉ khi mã còn trống id; mỗi mã một
  dòng nhật ký. Máy không tự ghi.
"""
import unicodedata
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from io import BytesIO

from fastapi import HTTPException
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.core.auth import user_has_permission
from app.core.product_codes import ItemRole, UnitCategory
from app.modules.catalog.model import Unit
from app.modules.catalog.name_key import normalize_name_key
from app.modules.product.model import Product

MAX_APPLY = 500
MAX_PAGE_SIZE = 200
MAX_EXPORT_ROWS = 10000
MAX_IMPORT_ROWS = 10000
MAX_IMPORT_BYTES = 5 * 1024 * 1024
PURCHASES_SHOWN = 20
SQL_FILTER_CODES = 300   # tập mã nhỏ hơn (chi tiết một mã, ghi tối đa MAX_APPLY... phần lớn) thì lọc mã ở SQL thay vì quét cả bảng
TWIN_DAYS = 3   # lệch ngày tối đa giữa dòng lịch sử mua cũ và dòng Misa của cùng một lần mua
KINDS = ("one", "many", "packaging", "none")
_PO_SKIPPED = ("cancelled", "rejected", "draft")
_LEDGER_SOURCES = {1: "legacy", 3: "misa"}
_SOURCE_LABELS = {"legacy": "lịch sử mua cũ", "misa": "sổ Misa"}
NO_PURCHASE = "Chưa mua lần nào trên hệ thống"
_KIND_ORDER = {"one": 0, "many": 1, "none": 2}


@dataclass
class Viewer:
    can_po: bool
    can_supplier: bool
    user: object = None         # để lọc ĐMH theo phạm vi của người xem (rà chéo 25/12 S1); None: không lọc (bài kiểm dựng tay)


@dataclass
class Purchase:
    source: str                 # po | legacy | misa
    doc_no: str | None
    day: date | None
    unit: str
    qty: Decimal
    supplier_code: str
    supplier_name: str | None
    po_id: int | None = None


def unit_key(text: str | None) -> str:
    """Khóa gộp tên đơn vị trên chứng từ: bỏ mọi dấu tổ hợp rời trước, rồi `normalize_name_key`.

    Lịch sử mua cũ có chữ *Cá́i* (á dựng sẵn + dấu sắc rời U+0301, kiểm dev U2). `text_fold.fold_char` giữ nguyên dấu rời
    (phải trả đúng một ký tự cho mỗi ký tự để giữ vị trí cắt đoạn trích tìm kiếm), nên `normalize_name_key` coi đó là đơn vị
    khác. Gộp ở đây, không sửa hàm dùng chung của phần Sản phẩm."""
    text = "".join(c for c in unicodedata.normalize("NFD", text or "") if not unicodedata.combining(c))
    return normalize_name_key(text)


def viewer_of(db: Session, user) -> Viewer:
    return Viewer(can_po=user_has_permission(db, user, "purchase_order", "read"),
                  can_supplier=user_has_permission(db, user, "supplier", "read"), user=user)


def _visible_po_ids(db: Session, viewer: Viewer, po_ids: set[int]) -> set[int]:
    """ĐMH người xem được đọc trong tập `po_ids` (rà chéo 25/12 S1, A1 chốt): lần mua từ ĐMH ngoài tập này vẫn tính vào gợi ý
    và số lần mua, nhưng không hiện số đơn, ngày, nhà cung cấp, số lượng; không có `purchase_order.read` thì mọi ĐMH đều ngoài."""
    if not viewer.can_po or not po_ids:
        return set()
    if viewer.user is None:
        return set(po_ids)
    from app.core.auth import get_perm_profile
    from app.core.scoping import apply_scope
    from app.modules.purchase_order.model import PurchaseOrder

    query = db.query(PurchaseOrder.id).filter(PurchaseOrder.id.in_(po_ids))
    query = apply_scope(query, PurchaseOrder, "purchase_order", viewer.user, get_perm_profile(db, viewer.user))
    return {int(pid) for (pid,) in query.all()}


def _code_key(code) -> str:
    return (code or "").strip().upper()


def _day(value) -> date | None:
    if isinstance(value, date):
        return value
    try:
        return date.fromisoformat(str(value or "")[:10])
    except ValueError:
        return None


def _unit_catalog(db: Session) -> tuple[dict[str, Unit], dict[int, Unit]]:
    """Khóa so -> đơn vị (đơn vị có trước thắng, như `sync_rules._build_lookup`) và id -> đơn vị."""
    by_key: dict[str, Unit] = {}
    by_id: dict[int, Unit] = {}
    for unit in db.query(Unit).order_by(Unit.id):
        by_id[unit.id] = unit
        if (unit.name or "").strip():
            by_key.setdefault(unit_key(unit.name), unit)
    return by_key, by_id


def _missing_products(db: Session, *, include_inactive: bool, ids: set[int] | None = None) -> list:
    query = (db.query(Product.id, Product.code, Product.name, Product.item_group, Product.is_active, Product.unit)
             .filter(Product.stock_unit_id.is_(None), Product.is_stock_item.is_(True),
                     or_(Product.item_role.is_(None), Product.item_role != int(ItemRole.FEE_SERVICE))))
    if not include_inactive:
        query = query.filter(Product.is_active.is_(True))
    if ids is not None:
        query = query.filter(Product.id.in_(ids))
    return query.order_by(Product.code).all()


def _code_filter(column, codes: set[str], raw_codes: set[str] | None):
    """Điều kiện SQL lọc mã khi tập mã nhỏ (rà chéo 25/12 S2), None khi phải quét cả bảng (tập mã thiếu đơn vị có thể vài nghìn).

    So bằng IN trên cột gốc để dùng được chỉ mục: gửi cả khóa viết hoa lẫn chữ gốc; MySQL so không phân biệt hoa thường và bỏ khoảng
    trắng cuối. Kết quả vẫn lọc lại bằng `_code_key` ở Python. Chỗ hở: mã có khoảng trắng ĐẦU hoặc NBSP thì IN sót (thiếu một dòng
    gợi ý, không lộ dữ liệu); bản chép dev 24/12 đếm 0 dòng như vậy ở po_item và sổ giá nên giữ IN (Agent 4 đồng ý)."""
    if len(codes) > SQL_FILTER_CODES:
        return None
    return column.in_(sorted(codes | {c.strip() for c in raw_codes or () if c and c.strip()}))


def _purchases(db: Session, codes: set[str], raw_codes: set[str] | None = None) -> dict[str, list[Purchase]]:
    """Các lần mua của tập mã (khóa `_code_key`). Tập mã nhỏ thì lọc ở SQL, lớn thì quét rồi lọc bằng Python."""
    from app.modules.product_price.model import ProductPriceLedger
    from app.modules.purchase_order.model import POItem, PurchaseOrder

    out: dict[str, list[Purchase]] = defaultdict(list)
    if not codes:
        return out
    po_rows = (db.query(POItem.product_code, POItem.unit, POItem.qty_order, PurchaseOrder.code, PurchaseOrder.order_date,
                        PurchaseOrder.supplier_code, PurchaseOrder.id)
               .join(PurchaseOrder, PurchaseOrder.id == POItem.po_id)
               .filter(PurchaseOrder.status.notin_(_PO_SKIPPED),
                       or_(POItem.progress_status.is_(None), POItem.progress_status != "cancelled"),
                       func.trim(POItem.unit) != ""))
    if (cond := _code_filter(POItem.product_code, codes, raw_codes)) is not None:
        po_rows = po_rows.filter(cond)
    for code, unit, qty, po_code, day, supplier_code, po_id in po_rows:
        key = _code_key(code)
        if key in codes:
            out[key].append(Purchase("po", po_code or None, _day(day), unit.strip(), Decimal(qty or 0), supplier_code or "",
                                     None, int(po_id)))
    ledger_rows = (db.query(ProductPriceLedger.product_code, ProductPriceLedger.unit, ProductPriceLedger.qty,
                            ProductPriceLedger.price_date, ProductPriceLedger.supplier_code, ProductPriceLedger.supplier_name,
                            ProductPriceLedger.source_type)
                   .filter(ProductPriceLedger.source_type.in_(tuple(_LEDGER_SOURCES)),
                           func.trim(ProductPriceLedger.unit) != ""))
    if (cond := _code_filter(ProductPriceLedger.product_code, codes, raw_codes)) is not None:
        ledger_rows = ledger_rows.filter(cond)
    for code, unit, qty, day, supplier_code, supplier_name, source_type in ledger_rows:
        key = _code_key(code)
        if key in codes:
            out[key].append(Purchase(_LEDGER_SOURCES[int(source_type)], None, _day(day), unit.strip(), Decimal(qty or 0),
                                     supplier_code or "", supplier_name or None))
    for key, bought in out.items():
        out[key] = _drop_legacy_twins(bought)
    return out


def _drop_legacy_twins(bought: list[Purchase]) -> list[Purchase]:
    """Một lần mua có ở CẢ lịch sử mua cũ (nguồn 1) và sổ Misa (nguồn 3) thì chỉ đếm một lần, giữ dòng Misa (có tên NCC).

    Hai sổ ghi NCC khác kiểu (sổ cũ ghi tên tắt hoặc mã KS, Misa ghi mã NCC Misa) và giá khác nhau (trước / sau thuế) nên không
    so được; ghép theo cùng đơn vị, cùng số lượng, ngày lệch tối đa `TWIN_DAYS` (dữ liệu dev: CHT0169 sổ cũ 06/12, Misa 09/12).
    Mỗi dòng Misa ghép tối đa một dòng sổ cũ, ưu tiên ngày gần nhất."""
    misa = [p for p in bought if p.source == "misa"]
    if not misa:
        return bought
    taken: set[int] = set()
    dropped: set[int] = set()
    for index, old in enumerate(bought):
        if old.source != "legacy" or old.day is None:
            continue
        best = None
        for m_index, new in enumerate(bought):
            if (new.source != "misa" or m_index in taken or new.day is None or new.qty != old.qty
                    or unit_key(new.unit) != unit_key(old.unit)):
                continue
            gap = abs((new.day - old.day).days)
            if gap <= TWIN_DAYS and (best is None or gap < best[0]):
                best = (gap, m_index)
        if best is not None:
            taken.add(best[1])
            dropped.add(index)
    return [p for index, p in enumerate(bought) if index not in dropped]


def _supplier_warnings(db: Session, product_ids: set[int], by_id: dict[int, Unit], show_code: bool = True) -> dict[int, list[str]]:
    """Cặp mã NCC khai quy cách (1 đơn vị bên họ = N đơn vị tồn): bằng chứng đơn vị mua lớn hơn đơn vị tồn."""
    from app.modules.product_supplier_code.model import ProductSupplierCode

    out: dict[int, list[str]] = defaultdict(list)
    if not product_ids:
        return out
    rows = (db.query(ProductSupplierCode.product_id, ProductSupplierCode.supplier_item_code, ProductSupplierCode.supplier_unit_id,
                     ProductSupplierCode.conversion_factor)
            .filter(ProductSupplierCode.product_id.in_(product_ids), ProductSupplierCode.supplier_unit_id.isnot(None)))
    for product_id, item_code, unit_id, factor in rows:
        unit = by_id.get(unit_id)
        factor = Decimal(factor or 1)
        if unit is None or factor == 1:
            continue
        label = f"Mã NCC {item_code}" if item_code and show_code else "Một cặp mã NCC"
        out[product_id].append(f"{label} khai 1 {unit.name} = {factor.normalize():f} đơn vị tồn: {unit.name} có thể là đơn vị mua.")
    return out


HIDDEN_LAST = "một đơn ngoài phạm vi xem của bạn"


def _hidden(purchase: Purchase, visible_po: set[int]) -> bool:
    return purchase.source == "po" and purchase.po_id not in visible_po


def _last_text(purchase: Purchase, visible_po: set[int]) -> str:
    day = purchase.day.strftime("%d/%m/%Y") if purchase.day else ""
    if purchase.source == "po":
        if _hidden(purchase, visible_po):
            return HIDDEN_LAST
        if purchase.doc_no:
            return f"{purchase.doc_no} ({day})" if day else purchase.doc_no
        return f"ngày {day}" if day else "không rõ ngày"
    label = _SOURCE_LABELS[purchase.source]
    return f"{label} {day}".strip()


def _options(purchases: list[Purchase], by_key: dict[str, Unit]) -> list[dict]:
    groups: dict[str, dict] = {}
    for p in purchases:
        key = unit_key(p.unit)
        unit = by_key.get(key)
        group = groups.setdefault(key, {"unit": unit, "name": unit.name if unit else p.unit, "count": 0, "last": None})
        group["count"] += 1
        last = group["last"]
        if last is None or (p.day and (last.day is None or p.day > last.day)):
            group["last"] = p
    return sorted(groups.values(), key=lambda g: (-g["count"], -(g["last"].day.toordinal() if g["last"].day else 0)))


def build_rows(db: Session, viewer: Viewer, products: list, *, with_purchases: bool = False) -> list[dict]:
    by_key, by_id = _unit_catalog(db)
    purchases = _purchases(db, {_code_key(p.code) for p in products}, {p.code for p in products})
    supplier_warnings = _supplier_warnings(db, {p.id for p in products}, by_id, viewer.can_supplier)
    visible_po = _visible_po_ids(db, viewer, {b.po_id for bought in purchases.values() for b in bought if b.po_id})
    rows = []
    for product in products:
        bought = purchases.get(_code_key(product.code), [])
        groups = _options(bought, by_key)
        warnings = [f"{g['name']} là đơn vị đóng gói, có thể là đơn vị mua. Kiểm lại Kho đếm theo gì."
                    for g in groups if g["unit"] is not None and int(g["unit"].category or 0) == int(UnitCategory.PACKAGING)]
        warnings += supplier_warnings.get(product.id, [])
        kind = "none" if not groups else "one" if len(groups) == 1 else "many"
        if kind == "none":
            reason = NO_PURCHASE
        elif kind == "one":
            g = groups[0]
            ghi = "đều ghi" if g["count"] > 1 else "ghi"
            reason = f"{g['count']} lần mua {ghi} {g['name']}; gần nhất {_last_text(g['last'], visible_po)}"
        else:
            reason = " · ".join(f"{g['name']} ({g['count']} lần, gần nhất {_last_text(g['last'], visible_po)})" for g in groups)
        hidden = sum(1 for p in bought if _hidden(p, visible_po))
        if hidden:
            reason += f" (trong đó {hidden} lần ngoài phạm vi xem của bạn)"
        top = groups[0]["unit"] if groups else None
        row = {
            "product_id": product.id, "code": product.code, "name": product.name or "",
            "item_group": (product.item_group or "").strip() or None, "is_active": bool(product.is_active),
            "unit_text": (product.unit or "").strip() or None, "kind": kind,
            "options": [{"unit_id": g["unit"].id if g["unit"] else None, "name": g["name"], "count": g["count"],
                         "last_date": g["last"].day.isoformat() if g["last"].day and not _hidden(g["last"], visible_po)
                         else None} for g in groups],
            "suggested_unit_id": top.id if kind == "one" and top is not None and not warnings else None,
            "reason": reason, "warnings": warnings,
        }
        if with_purchases:
            shown = [p for p in bought if not _hidden(p, visible_po)]
            recent = sorted(shown, key=lambda p: p.day or date.min, reverse=True)[:PURCHASES_SHOWN]
            row["hidden_purchases"] = len(bought) - len(shown)
            names = _supplier_names(db, {p.supplier_code for p in recent}) if viewer.can_supplier else {}
            row["purchases"] = [{
                "source": p.source, "doc_no": p.doc_no,
                "date": p.day.isoformat() if p.day else None, "unit": p.unit, "qty": float(p.qty),
                "supplier_name": (p.supplier_name or names.get(p.supplier_code) or p.supplier_code or None)
                if viewer.can_supplier else None,
            } for p in recent]
        rows.append(row)
    return rows


#  Đuôi câu theo đường ghi (Agent 6 rà, A1 chốt 25/12). Thủ kho bấm Ghi lần nhận: chưa lưu gì, chọn đơn vị xong ghi lại là đúng.
#  Thu mua gõ số nhận trên ĐMH: số trên đơn ĐÃ lưu, chỉ phần sang sổ kho chờ; ghi lại lần nhận sẽ cộng hai lần. Ghi đơn vị ở màn
#  Mã chưa có đơn vị thì máy tự thử lại phần chờ (`retry_pending_receipts`); nút Thử ghi lại sổ kho, lần lưu đơn, lần nhận kế
#  của đơn (`sync_po`) là đường dự phòng.
UNIT_SCREEN = "Kho › Mã chưa có đơn vị"
WHY_MAX = 180
RETRY_RECORD = f"Lần nhận này chưa được lưu: vào {UNIT_SCREEN} chọn đơn vị tồn cho mã, rồi ghi lại lần nhận."
RETRY_SYNC = (f"Số nhận trên đơn đã lưu, chỉ phần sang sổ kho đang chờ: vào {UNIT_SCREEN} chọn đơn vị tồn cho mã, máy tự "
              "sang sổ phần chờ (nút Thử ghi lại sổ kho ở màn Nhận hàng chỉ để dự phòng). Không ghi lại lần nhận, kẻo số nhận bị cộng "
              "hai lần.")


def receipt_auto_unit(db: Session, product, retry: str = RETRY_RECORD) -> tuple[Unit | None, str | None]:
    """Việc B (A1 chốt 25/12): lúc nhận hàng, máy chỉ tự điền đơn vị tồn cho mã chưa có đơn vị khi màn *Mã chưa có đơn vị* cũng
    chọn sẵn đúng một đơn vị (`build_rows`: kind *one*, không cảnh báo). Một luật cho hai nơi, không viết luật thứ hai. Trả
    (đơn vị, None) khi được điền; (None, câu báo nêu mã, lý do, chỗ bấm) khi không. Câu báo không nêu số đơn, nhà cung cấp."""
    row = build_rows(db, Viewer(can_po=False, can_supplier=False), [product])[0]
    if row["suggested_unit_id"]:
        unit = db.query(Unit).filter(Unit.id == row["suggested_unit_id"]).first()
        if unit is not None:
            return unit, None
    names = ", ".join(o["name"] for o in row["options"])
    if row["kind"] == "many":
        why = f"các lần mua ghi nhiều đơn vị khác nhau ({names})."
    elif row["warnings"]:
        why = row["warnings"][0]
    elif row["kind"] == "none":
        why = "chưa có lần mua nào ghi đơn vị có trong danh mục."
    else:
        why = f"đơn vị {names} trên các lần mua chưa có trong danh mục đơn vị."
    if len(why) > WHY_MAX:
        why = why[:WHY_MAX - 3] + "..."     # dòng chờ giữ 500 ký tự: phần việc phải làm ở cuối câu không được bị cắt
    return None, f"Mã {product.code} chưa có đơn vị tồn và máy không tự điền: {why} {retry}"


def _supplier_names(db: Session, codes: set[str]) -> dict[str, str]:
    from app.modules.supplier.model import Supplier

    codes = {c for c in codes if c}
    if not codes:
        return {}
    return dict(db.query(Supplier.code, Supplier.name).filter(Supplier.code.in_(codes)).all())


def _matches(row: dict, *, q: str, item_group: str) -> bool:
    if q:
        text = q.strip().casefold()
        if text not in row["code"].casefold() and text not in row["name"].casefold():
            return False
    if item_group and (row["item_group"] or "").casefold() != item_group.strip().casefold():
        return False
    return True


def _kind_match(row: dict, kind: str | None) -> bool:
    if kind == "packaging":
        return bool(row["warnings"])
    return kind is None or row["kind"] == kind


def item_groups(db: Session, *, include_inactive: bool) -> list[str]:
    """Tên phân loại hàng đang có trên các mã chưa có đơn vị (ô lọc của màn), không theo bộ lọc nào khác; trùng thì so không phân
    biệt hoa thường, giữ cách viết gặp trước; xếp theo chữ cái."""
    seen: dict[str, str] = {}
    for product in _missing_products(db, include_inactive=include_inactive):
        name = (product.item_group or "").strip()
        if name:
            seen.setdefault(name.casefold(), name)
    return sorted(seen.values(), key=lambda n: (unit_key(n), n))


def summary_of(rows: list[dict]) -> dict:
    return {"missing": len(rows), "one": sum(r["kind"] == "one" for r in rows), "many": sum(r["kind"] == "many" for r in rows),
            "packaging": sum(bool(r["warnings"]) for r in rows), "none": sum(r["kind"] == "none" for r in rows)}


def filtered(db: Session, viewer: Viewer, filters: dict) -> tuple[list[dict], dict]:
    """Dòng theo đủ bộ lọc, và dòng đếm theo bộ lọc trừ `kind` (đầu màn: còn N mã, a một đơn vị...)."""
    products = _missing_products(db, include_inactive=bool(filters.get("include_inactive")))
    base = [r for r in build_rows(db, viewer, products)
            if _matches(r, q=filters.get("q") or "", item_group=filters.get("item_group") or "")]
    unit_id = filters.get("unit_id")
    if unit_id:
        base = [r for r in base if r["options"] and r["options"][0]["unit_id"] == unit_id]
    # Mã có gợi ý lên trước (một đơn vị, rồi nhiều đơn vị, rồi chưa mua), trong nhóm theo mã: trang đầu là việc làm được ngay.
    rows = sorted((r for r in base if _kind_match(r, filters.get("kind"))), key=lambda r: (_KIND_ORDER[r["kind"]], r["code"]))
    return rows, summary_of(base)


def quick_pick(rows: list[dict]) -> dict:
    ready = [{"product_id": r["product_id"], "unit_id": r["suggested_unit_id"]} for r in rows if r["suggested_unit_id"]]
    return {"items": ready[:MAX_APPLY], "total": len(ready)}


def detail(db: Session, viewer: Viewer, product_id: int) -> dict:
    products = _missing_products(db, include_inactive=True, ids={product_id})
    if not products:
        raise HTTPException(404, "Mã không có hoặc đã có đơn vị tồn")
    return build_rows(db, viewer, products, with_purchases=True)[0]


def apply(db: Session, user_id: int, items: list[tuple[int, int]], viewer: Viewer) -> dict:
    """Ghi đơn vị cho từng mã trong một savepoint riêng: mã lỗi vào `skipped`, mã khác vẫn ghi. Chỉ ghi khi mã còn trống id. Ghi
    xong tự thử lại phần nhận đang chờ sang sổ kho của các mã vừa ghi (`retry_pending_receipts`); `message` là câu kết quả cho màn."""
    from app.core.audit import record

    seen: set[int] = set()
    pairs = [(pid, uid) for pid, uid in items if not (pid in seen or seen.add(pid))]
    _, by_id = _unit_catalog(db)
    reasons = {r["product_id"]: r["reason"]
               for r in build_rows(db, viewer, _missing_products(db, include_inactive=True, ids={p for p, _ in pairs}))}
    written, skipped, written_codes = 0, [], []
    for product_id, unit_id in pairs:
        savepoint = db.begin_nested()
        code = f"#{product_id}"
        try:
            product = db.query(Product).filter(Product.id == product_id).with_for_update().first()
            unit = by_id.get(unit_id)
            if product is not None:
                code = product.code
            if product is None:
                problem = "Không tìm thấy mã"
            elif product.stock_unit_id is not None:
                current = by_id.get(product.stock_unit_id)
                problem = f"Mã vừa được người khác ghi đơn vị {current.name if current else product.unit}, không ghi đè"
            elif not product.is_stock_item:
                problem = "Mã không quản tồn"
            elif int(product.item_role or 0) == int(ItemRole.FEE_SERVICE):
                problem = "Mã là phí, dịch vụ: không vào sổ kho"
            elif unit is None:
                problem = "Đơn vị không còn trong danh mục"
            else:
                problem = None
                product.stock_unit_id = unit.id
                product.updated_by = user_id
                db.flush()
                why = reasons.get(product_id)
                record(db, user_id, "product", product.id, "update",
                       f"Ghi đơn vị tồn {unit.name} từ màn Mã chưa có đơn vị" + (f" ({why})" if why else ""), commit=False)
            savepoint.commit()
            if problem:
                skipped.append({"code": code, "reason": problem})
            else:
                written += 1
                written_codes.append(code)
        except HTTPException as err:
            savepoint.rollback()
            skipped.append({"code": code, "reason": str(err.detail)})
    db.commit()
    sync = retry_pending_receipts(db, written_codes, user_id)
    return {"written": written, "skipped": skipped, "receipt_sync": sync, "message": apply_message(written, sync)}


def retry_pending_receipts(db: Session, codes: list[str], actor_id: int) -> dict:
    """A1 chốt 25/12: ghi đơn vị xong thì máy tự thử lại phần nhận đang chờ sang sổ kho (chiều ĐMH sang kho) của các mã vừa ghi,
    từng đơn một (`sync_po` tự commit, tự nuốt lỗi): đơn lỗi không làm mất đơn vị vừa ghi, không chặn đơn khác; dòng còn chờ giữ
    lại kèm lỗi mới. Trả số lần nhận đã sang sổ, số còn chờ và lý do đầu tiên của phần còn chờ."""
    from app.core.stock_codes import ReceiptDeltaDirection, ReceiptDeltaState

    from . import po_receipt_sync
    from .model import PoReceiptDelta, StockDoc

    out = {"posted": 0, "pending": 0, "reason": ""}
    if not codes:
        return out
    pending = int(ReceiptDeltaState.PENDING)
    rows = (db.query(PoReceiptDelta.id, PoReceiptDelta.po_id)
            .filter(PoReceiptDelta.product_code.in_(codes), PoReceiptDelta.state == pending,
                    PoReceiptDelta.direction == int(ReceiptDeltaDirection.PO_TO_STOCK)).all())
    if not rows:
        return out
    for po_id in sorted({po_id for _, po_id in rows}):
        po_receipt_sync.sync_po(db, po_id, actor_id)
    ids = [row_id for row_id, _ in rows]
    left = (db.query(PoReceiptDelta.error).filter(PoReceiptDelta.id.in_(ids), PoReceiptDelta.state == pending)
            .order_by(PoReceiptDelta.id).all())
    out["pending"] = len(left)
    #  Chỉ đếm dòng đã ghi xong; dòng bị người khác Bỏ qua trong lúc chạy không tính là đã sang sổ (Agent 4 rà mục 16).
    done_docs = {doc_id for (doc_id,) in db.query(PoReceiptDelta.stock_doc_id).filter(
        PoReceiptDelta.id.in_(ids), PoReceiptDelta.state == int(ReceiptDeltaState.DONE)).all() if doc_id}
    out["posted"] = db.query(PoReceiptDelta.id).filter(PoReceiptDelta.id.in_(ids),
                                                        PoReceiptDelta.state == int(ReceiptDeltaState.DONE)).count()
    if done_docs:
        #  A1 chốt 25/12: phiếu máy lập ở đây để người lập trống (người chọn đơn vị không phải người nhận hàng); nhật ký Ghi đơn vị
        #  vẫn ghi ai bấm.
        (db.query(StockDoc).filter(StockDoc.id.in_(done_docs), StockDoc.is_auto.is_(True), StockDoc.created_by == actor_id)
         .update({StockDoc.created_by: 0}, synchronize_session=False))
        db.commit()
    out["reason"] = next((e for (e,) in left if (e or "").strip()), "")
    return out


def apply_message(written: int, sync: dict) -> str:
    """Câu kết quả cho màn: đã ghi bao nhiêu mã, và phần nhận đang chờ của các mã đó đã sang sổ kho hay còn chờ vì sao."""
    text = f"Đã ghi đơn vị cho {written} mã."
    if sync["posted"]:
        text += f" {sync['posted']} lần nhận đang chờ đã sang sổ kho."
    if sync["pending"]:
        text += f" {sync['pending']} lần nhận còn chờ" + (f": {sync['reason']}" if sync["reason"] else ".")
    return text


def parse_import(db: Session, raw: bytes) -> list[dict]:
    """Đọc cột *Mã* và *Đơn vị chọn* của tệp Excel thành bảng xem trước. KHÔNG ghi gì."""
    from openpyxl import load_workbook

    if len(raw) > MAX_IMPORT_BYTES:
        raise HTTPException(400, "Tệp lớn quá 5 MB")
    header_at = code_col = unit_col = None
    body: list[tuple[int, tuple]] = []
    try:
        sheet = load_workbook(BytesIO(raw), read_only=True, data_only=True).active
        #  Rà chéo 25/12 S3: đọc từng dòng, quá trần thì dừng ngay, không nạp hết tệp vào bộ nhớ rồi mới đếm.
        for index, row in enumerate(sheet.iter_rows(values_only=True)):
            if header_at is None:
                if index >= 20:
                    break
                labels = [str(v or "").strip().casefold() for v in row]
                if "mã" in labels and "đơn vị chọn" in labels:
                    header_at, code_col, unit_col = index, labels.index("mã"), labels.index("đơn vị chọn")
                continue
            if len(row) > code_col and str(row[code_col] or "").strip():
                body.append((index + 1, row))
                if len(body) > MAX_IMPORT_ROWS:
                    break
    except Exception:
        raise HTTPException(400, "Không đọc được tệp: cần tệp Excel .xlsx") from None
    if header_at is None:
        raise HTTPException(400, "Không thấy dòng tiêu đề có cột Mã và cột Đơn vị chọn")
    if len(body) > MAX_IMPORT_ROWS:
        raise HTTPException(400, f"Tệp có quá {MAX_IMPORT_ROWS} dòng, tách tệp")
    by_key, _ = _unit_catalog(db)
    products = {_code_key(code): (pid, code, name, unit_id) for pid, code, name, unit_id in
                db.query(Product.id, Product.code, Product.name, Product.stock_unit_id)}
    out = []
    for row_no, row in body:
        code = str(row[code_col]).strip()
        unit_text = str(row[unit_col] or "").strip() if len(row) > unit_col else ""
        hit = products.get(_code_key(code))
        unit = by_key.get(unit_key(unit_text)) if unit_text else None
        if hit is None:
            status = "not_found"
        elif hit[3] is not None:
            status = "has_unit"
        elif not unit_text:
            status = "empty"
        elif unit is None:
            status = "unit_unknown"
        else:
            status = "ready"
        out.append({"row_no": row_no, "code": code, "unit_text": unit_text, "product_id": hit[0] if hit else None,
                    "name": hit[2] if hit else None, "unit_id": unit.id if unit is not None and hit else None, "status": status})
    return out


def export_rows(rows: list[dict]) -> list[dict]:
    if len(rows) > MAX_EXPORT_ROWS:
        raise HTTPException(400, f"Quá {MAX_EXPORT_ROWS} mã, thu hẹp bộ lọc rồi xuất lại")
    out = []
    for r in rows:
        names = [o["name"] for o in r["options"]]
        chosen = next((o["name"] for o in r["options"] if o["unit_id"] == r["suggested_unit_id"]), "") if r["suggested_unit_id"] else ""
        out.append({"code": r["code"], "name": r["name"], "item_group": r["item_group"] or "",
                    "suggested": names[0] if names else "", "others": ", ".join(names[1:]), "reason": r["reason"],
                    "warnings": " ".join(r["warnings"]), "chosen": chosen})
    return out
