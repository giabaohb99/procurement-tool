"""Nạp tồn ban đầu vào sổ kho sản xuất (bao-CR-810) — luật ở `doc/erp/kho/tai-lieu-ky-thuat/07-du-lieu-ban-dau-va-trien-khai.md`
mục 2 (luật của script) và mục 7 (quyết định ngày 11/12/2026).

Đầu vào là các dòng đã đọc từ tệp (`OpeningRow`); tệp nào đọc thế nào nằm ở script. Kết quả là phiếu NHÁP loại *Nhập tồn ban đầu*,
mỗi kho + công ty một phiếu; **không tự xác nhận**, người phụ trách xem rồi xác nhận.

- Tìm kho theo mã, tên, mã kho bên kế toán, hoặc tên gọi khác truyền vào; không phân biệt hoa thường, bỏ chữ *kho* ở đầu.
  Tên bắt đầu bằng `XL_` (kho hàng lỗi của phòng) nạp vào kho chính cùng tên với tình trạng *lỗi*.
- Thương hiệu trống thì lấy thương hiệu của mã, mã chưa có thì **DEGO** (chủ dự án chốt 11/12/2026; cùng hàm với mọi lối nhập:
  `receipt_brand.resolve_receipt_brand`, bản rà D18/D19 vòng 3 C4). Thương hiệu chưa có trong danh mục thì khai thêm khi `prepare`.
- Công ty: công ty mặc định của thương hiệu, không có thì công ty mặc định của tệp.
- Đơn vị (Việc C, A1 chốt 25/12): cột *Đơn vị* tùy chọn. Trống hoặc trùng đơn vị tồn thì số dùng thẳng; khác thì đổi theo hệ số
  chung (Kg ra Gram) hoặc quy cách đã có của mã (phiếu nhập đã xác nhận), dòng phiếu giữ số kiện + quy cách; không đổi được thì
  dòng vào danh sách không nạp kèm lý do.
- Giá: giá mua gần nhất chưa VAT trên đơn mua hàng (đã quy đổi tỷ giá), chỉ dòng đơn ghi đúng đơn vị tồn, không thì dòng đổi được
  theo hệ số chung (chia hệ số); không có thì *chưa có giá* (hàm xác nhận phiếu cảnh báo).
- Số âm không nạp; ra danh sách riêng *số âm cần kiểm kê lại* kèm số trên tệp (`OpeningPlan.recount`). Số 0 bỏ qua, chỉ đếm
  (`OpeningPlan.zero_rows`) để các số cộng đúng tổng dòng của tệp.
- Dòng không nạp được thì ghi vào danh sách lỗi kèm lý do, không dừng cả tệp.
"""
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.product_codes import StockCondition
from app.core.stock_codes import StockDocStatus, StockDocType, SubWarehouseKind
from app.modules.catalog.model import Warehouse
from app.modules.catalog.warehouse_rules import warehouse_label
from app.modules.product.model import Product, ProductBrand

from . import doc_service, lot_service, serial_service
from .lot_service import LOT_NO_MAX
from .model import StockDoc, StockReason
from .reason_seed import REASON_OPENING
from .receipt_brand import DEFAULT_BRAND_CODE, resolve_receipt_brand
from .warehouse_tree import is_physical_site, mergeable_site_of, parent_site, sub_of_kind, usable_sub_of

DEFECT_PREFIX = "xl_"
MAX_LINES_PER_DOC = 1500


@dataclass(frozen=True)
class OpeningRow:
    source: str                 # chỗ trong tệp, để báo lỗi (sheet và số dòng)
    warehouse: str
    brand: str
    product_code: str
    qty: Decimal
    condition: int = int(StockCondition.NORMAL)
    aged_from: date | None = None
    #  Ba cột lô của mẫu B (08 mục 3.7). Số lô trống thì nạp không lô, bỏ qua hai ô ngày.
    lot_no: str = ""
    mfg_date: date | None = None
    exp_date: date | None = None
    serial_text: str = ""        # cột *Số seri*: tách như chữ dán ở hộp nhập seri, nhận cả dải `A..B`
    serial_error: str = ""       # ô *Số seri* đọc không ra số đúng: cả dòng vào danh sách không nạp được
    unit: str = ""               # cột *Đơn vị* (Việc C): trống là số theo đơn vị tồn


@dataclass
class OpeningPlan:
    docs: dict[tuple[int, int], list[dict]] = field(default_factory=dict)   # (kho, công ty) -> các dòng
    errors: list[tuple[str, str]] = field(default_factory=list)              # (chỗ trong tệp, lý do)
    new_brands: dict[str, str] = field(default_factory=dict)                 # mã -> tên thương hiệu sẽ khai
    price_sources: dict[str, int] = field(default_factory=dict)              # nguồn giá -> số dòng
    unit_errors: int = 0                                                      # trong `errors`: số dòng vướng đơn vị
    recount: list[OpeningRow] = field(default_factory=list)                  # số âm: cần kiểm kê lại, không nạp
    zero_rows: int = 0                                                        # số 0: bỏ qua, không nạp, không liệt kê

    def summary(self) -> dict:
        return {
            "Phiếu nháp sẽ tạo (kho + công ty)": len(self.docs),
            "Dòng nạp được": sum(len(v) for v in self.docs.values()),
            "Dòng không nạp vì đơn vị": self.unit_errors,
            "Dòng không nạp vì lý do khác (kho, mã, công ty, lô, seri)": len(self.errors) - self.unit_errors,
            "Dòng số âm cần kiểm kê lại": len(self.recount),
            "Dòng bỏ qua vì số 0": self.zero_rows,
            "Dòng không nạp được": len(self.errors),
            "Thương hiệu sẽ khai thêm": dict(self.new_brands),
            "Nguồn giá": dict(self.price_sources),
        }


def fold(text: str) -> str:
    """Chuẩn hóa để so tên: bỏ dấu, chữ thường, bỏ chữ *kho* ở đầu, bỏ khoảng trắng và dấu câu."""
    text = unicodedata.normalize("NFD", (text or "").replace("đ", "d").replace("Đ", "D"))
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn").casefold().strip()
    text = re.sub(r"^kho\s+", "", text)
    return re.sub(r"[^a-z0-9]", "", text)


def brand_code_of(text: str) -> str:
    return fold(text).upper()[:25]


class WarehouseIndex:
    """Tìm kho theo mã, tên, mã kho bên kế toán, tên gọi khác (`alias`). Trùng nhau thì kho đang dùng, rồi id nhỏ nhất thắng;
    ngăn đã gộp tính như kho đang dùng (`warehouse_lookup_order`, plan 261216 mục 3.2), `route_opening_warehouse` đưa về ngăn giữ."""

    def __init__(self, db: Session, aliases: dict[str, str] | None = None):
        from .warehouse_tree import split_alias, warehouse_lookup_order

        self._by_key: dict[str, Warehouse] = {}
        for wh, _target in warehouse_lookup_order(db):
            for text in (wh.code, wh.name, wh.misa_code, *split_alias(wh.alias)):
                key = fold(text or "")
                if key:
                    self._by_key.setdefault(key, wh)
        for alias, target in (aliases or {}).items():
            wh = self._by_key.get(fold(target))
            if wh is not None:
                self._by_key[fold(alias)] = wh

    def find(self, text: str) -> tuple[Warehouse | None, bool]:
        """(kho, là kho hàng lỗi). Tên `XL_<tên>` trả kho chính cùng tên và cờ hàng lỗi."""
        raw = (text or "").strip()
        defect = raw.casefold().startswith(DEFECT_PREFIX)
        if defect:
            raw = raw[len(DEFECT_PREFIX):]
        return self._by_key.get(fold(raw)), defect


PRICE_DIRECT = "giá mua gần nhất"
PRICE_CONVERTED = "giá mua đổi theo hệ số chung"
PRICE_NONE = "chưa có giá"


class _UnitBook:
    """Danh mục đơn vị đọc một lần: tìm theo tên (khóa `unit_suggest.unit_key`, như lúc nhận hàng) và theo id."""

    def __init__(self, db: Session):
        from app.modules.catalog.model import Unit

        from .unit_suggest import unit_key

        self._key = unit_key
        self.by_id: dict[int, Unit] = {}
        self._by_name: dict[str, Unit] = {}
        for unit in db.query(Unit).order_by(Unit.id):
            self.by_id[unit.id] = unit
            self._by_name.setdefault(unit_key(unit.name), unit)

    def find(self, name: str | None):
        return self._by_name.get(self._key(name)) if (name or "").strip() else None


def last_purchase_prices(db: Session, products: dict[str, Product], units: _UnitBook | None = None
                         ) -> dict[str, tuple[Decimal, str]]:
    """Giá mua gần nhất chưa VAT (đã nhân tỷ giá) theo ĐƠN VỊ TỒN của từng mã, trên đơn mua hàng chưa hủy, theo ngày đặt rồi id dòng
    (Việc C b): chỉ dòng ghi đúng đơn vị tồn (dòng trống đơn vị coi như đơn vị tồn); dòng đơn vị khác mà có hệ số chung thì chia hệ
    số; dòng đơn vị đóng gói (Thùng) bỏ, vì quy cách mỗi lần một khác. Trả mã -> (giá, nguồn giá)."""
    from app.modules.purchase_order.model import POItem, PurchaseOrder

    from .po_receipt_sync import common_factor, in_stock_unit

    if not products:
        return {}
    units = units or _UnitBook(db)
    rows = (db.query(POItem.product_code, POItem.price, POItem.exchange_rate, PurchaseOrder.exchange_rate, POItem.unit)
            .join(PurchaseOrder, PurchaseOrder.id == POItem.po_id)
            .filter(POItem.product_code.in_(set(products)), POItem.price > 0,
                    PurchaseOrder.status.notin_(("draft", "cancelled")))
            .order_by(PurchaseOrder.order_date.desc(), POItem.id.desc()).all())
    prices: dict[str, tuple[Decimal, str]] = {}
    for code, price, line_rate, po_rate, po_unit in rows:
        product = products.get(code)
        if code in prices or product is None:
            continue
        stock_unit = units.by_id.get(product.stock_unit_id) if product.stock_unit_id else None
        rate = Decimal(str(line_rate or po_rate or 1)) or Decimal("1")
        amount = Decimal(str(price)) * rate
        if stock_unit is None or in_stock_unit(po_unit, stock_unit.name):
            prices[code] = (amount.quantize(Decimal("0.0001")), PRICE_DIRECT)
        elif (factor := common_factor(units.find(po_unit), stock_unit)):
            prices[code] = ((amount / factor).quantize(Decimal("0.0001")), PRICE_CONVERTED)
    return prices


def _stock_qty(db: Session, product: Product, row: OpeningRow, units: _UnitBook) -> tuple[dict | None, str]:
    """Số theo đơn vị tồn của một dòng tồn (Việc C a). Trả (phần dòng phiếu, lý do không nạp). Đơn vị trống hoặc trùng đơn vị tồn:
    {"qty"}; khác: số kiện + quy cách theo hệ số chung, không có thì quy cách gần nhất của mã (`pack_spec.latest_factors`)."""
    from . import pack_spec
    from .po_receipt_sync import common_factor, in_stock_unit

    stock_unit = units.by_id.get(product.stock_unit_id)
    if stock_unit is None or in_stock_unit(row.unit, stock_unit.name):
        return {"qty": row.qty}, ""
    unit = units.find(row.unit)
    if unit is None:
        return None, f"đơn vị \"{row.unit}\" không có trong danh mục đơn vị"
    factor = common_factor(unit, stock_unit) or pack_spec.latest_factors(db, {(product.id, unit.id): stock_unit.id}).get(
        (product.id, unit.id))
    if not factor:
        return None, (f"mã {product.code}: đơn vị trên tệp {unit.name} khác đơn vị tồn {stock_unit.name} mà chưa có hệ số chung hay "
                      f"quy cách đã dùng; đổi số trên tệp sang {stock_unit.name} rồi nạp lại")
    return {"qty": (row.qty * factor).quantize(pack_spec.QTY_STEP), "entry_unit_id": unit.id, "entry_qty": row.qty,
            "entry_factor": factor}, ""


def route_opening_warehouse(db: Session, warehouse: Warehouse, defect: bool) -> tuple[Warehouse, str]:
    """Kho nạp thật của một dòng tồn (plan 261216 rút gọn kho con mục 3.8): kho tìm được là kho vật lý, hoặc ngăn Dùng được / Chờ
    kiểm (kể cả ngăn đã tắt, ví dụ tên cũ *VTBB_DEGO*) của kho vật lý thường → ngăn Dùng được đang dùng của kho vật lý đó; tên
    `XL_...` → ngăn Lỗi của kho vật lý. Kho khác giữ nguyên. Trả (kho, câu lỗi dòng hoặc chuỗi rỗng)."""
    site = warehouse if is_physical_site(warehouse) else mergeable_site_of(db, warehouse)
    if site is None:
        return warehouse, ""
    target = sub_of_kind(db, site.id, int(SubWarehouseKind.DEFECT)) if defect else usable_sub_of(db, site.id)
    if target is None:
        return warehouse, f"kho \"{site.name}\" chưa có ngăn {'Lỗi' if defect else 'Dùng được'}"
    return target, ""


def plan_opening(db: Session, rows: list[OpeningRow], *, default_company_id: int | None, aliases: dict[str, str] | None = None,
                 brand_companies: dict[str, int] | None = None, suggest_price: bool = True) -> OpeningPlan:
    """Lập danh sách việc, CHƯA ghi. `brand_companies`: mã thương hiệu -> công ty, dùng khi thương hiệu chưa khai công ty."""
    plan = OpeningPlan()
    index = WarehouseIndex(db, aliases)
    brands: dict[str, ProductBrand] = {}
    brand_by_id: dict[int, ProductBrand] = {}
    for b in db.query(ProductBrand).all():
        brand_by_id[b.id] = b
        brands.setdefault(fold(b.code), b)
        brands.setdefault(fold(b.name), b)
    products = {p.code: p for p in db.query(Product).filter(
        Product.code.in_({r.product_code for r in rows if r.qty > 0})).all()}
    units = _UnitBook(db)
    prices = last_purchase_prices(db, products, units) if suggest_price else {}
    brand_companies = {brand_code_of(k): v for k, v in (brand_companies or {}).items()}
    default_id = next((b.id for b in brand_by_id.values() if b.code.upper() == DEFAULT_BRAND_CODE), None)

    for row in rows:
        if row.qty == 0:
            plan.zero_rows += 1               # Việc C (A1 chốt 25/12): số 0 đếm riêng, không vào danh sách kiểm kê lại
            continue
        if row.qty < 0:
            plan.recount.append(row)          # Việc C c1: không nạp, ra danh sách số âm cần kiểm kê lại kèm số trên tệp
            continue
        warehouse, defect = index.find(row.warehouse)
        if warehouse is None:
            plan.errors.append((row.source, f"không tìm ra kho \"{row.warehouse}\""))
            continue
        warehouse, route_error = route_opening_warehouse(db, warehouse, defect)
        if route_error:
            plan.errors.append((row.source, route_error))
            continue
        if warehouse.is_group:
            plan.errors.append((row.source, f"kho \"{warehouse.name}\" là kho tổng, chọn ngăn"))
            continue
        if not warehouse.uses_stock_ledger:
            #  Bản rà giá vòng 4 N16: gọi kho con kèm kho vật lý (*Kho vật lý › Kho con*) như mọi câu báo khác.
            plan.errors.append((row.source, f"kho \"{warehouse_label(db, warehouse)}\" chưa bật sổ kho sản xuất"))
            continue
        product = products.get(row.product_code)
        if product is None:
            plan.errors.append((row.source, f"mã {row.product_code} chưa có trên ERP"))
            continue
        if product.stock_unit_id is None:                              # đơn vị tồn theo id, như lúc ghi sổ (plan 261224)
            plan.errors.append((row.source, doc_service.missing_unit_message(row.product_code)))
            plan.unit_errors += 1
            continue
        amount, unit_error = _stock_qty(db, product, row, units)
        if unit_error:
            plan.errors.append((row.source, unit_error))
            plan.unit_errors += 1
            continue
        brand_text = (row.brand or "").strip()
        if not brand_text:
            #  Cùng luật mọi lối nhập: thương hiệu của mã, không có thì DEGO (DEGO chưa khai thì khai thêm như cũ).
            chosen = brand_by_id.get(resolve_receipt_brand(db, product, default_id=default_id or 0) or 0)
            brand_text = chosen.code if chosen is not None else DEFAULT_BRAND_CODE
        brand = brands.get(fold(brand_text))
        brand_key = brand_code_of(brand.code) if brand else brand_code_of(brand_text)
        if brand is None:
            plan.new_brands.setdefault(brand_key, brand_text if (row.brand or "").strip() else DEFAULT_BRAND_CODE)
        company_id = (brand.default_company_id if brand and brand.default_company_id else None) \
            or brand_companies.get(brand_key) or default_company_id
        if not company_id:
            plan.errors.append((row.source, f"không xác định được công ty (thương hiệu {brand_text} chưa có công ty mặc định)"))
            continue
        lot_no = (row.lot_no or "").strip()
        if len(lot_no) > LOT_NO_MAX:
            plan.errors.append((row.source, f"số lô dài quá {LOT_NO_MAX} ký tự"))
            continue
        if row.serial_error:
            plan.errors.append((row.source, row.serial_error))
            continue
        try:
            serials = _split_serials(row.serial_text)
        except ValueError as exc:
            plan.errors.append((row.source, str(exc)))
            continue
        price, price_source = prices.get(product.code, (None, PRICE_NONE))
        plan.price_sources[price_source] = plan.price_sources.get(price_source, 0) + 1
        condition = int(StockCondition.DEFECT) if defect else int(row.condition)
        plan.docs.setdefault((warehouse.id, company_id), []).append({
            "product_id": product.id, "brand_key": brand_key, "brand_id": brand.id if brand else None,
            "condition": condition, **amount, "unit_cost": price, "aged_from": row.aged_from,
            "note": f"Nạp từ {row.source}"[:255],
            #  Lô chỉ tạo ở `apply_opening`: chạy thử không ghi gì (08 bảng mục 9).
            "lot": {"lot_no": lot_no, "mfg_date": row.mfg_date, "exp_date": row.exp_date} if lot_no else None,
            "serial_nos": serials})
    return plan


def _split_serials(text: str) -> list[str]:
    """Số seri của một dòng tệp. Ô sai (dải hỏng, số quá dài, quá 5.000 số) thì ném `ValueError` để dòng vào danh sách lỗi: người
    làm tệp sửa ô rồi nạp lại, máy không lặng lẽ bỏ bớt số."""
    if not (text or "").strip():
        return []
    serials, errors = serial_service.split_text(text, serial_service.MAX_SERIALS_PER_LINE + 1)
    if len(serials) > serial_service.MAX_SERIALS_PER_LINE:
        raise ValueError("cột số seri quá 5.000 số một dòng")
    if errors:
        raise ValueError(f"cột số seri: {errors[0]}")
    return serial_service.clean_line_serials(serials, "Dòng")


def _chunks(lines: list[dict]) -> list[list[dict]]:
    """Chia dòng thành các phiếu: tối đa `MAX_LINES_PER_DOC` dòng và 20.000 số seri một phiếu (P5)."""
    out: list[list[dict]] = []
    count = 0
    for ln in lines:
        size = len(ln["serial_nos"])
        if not out or len(out[-1]) >= MAX_LINES_PER_DOC or count + size > serial_service.MAX_SERIALS_PER_DOC:
            out.append([])
            count = 0
        out[-1].append(ln)
        count += size
    return out


def _ensure_opening_lots(db: Session, lines: list[dict], actor_id: int) -> dict[int, int]:
    """Tìm hoặc tạo lô cho các dòng có số lô, trả id(dòng) -> id lô. Tồn ban đầu không có nơi làm ra (`supplier_id` trống).
    `ensure_lots` tự commit."""
    by_product: dict[int, list[dict]] = {}
    for ln in lines:
        if ln.get("lot"):
            by_product.setdefault(ln["product_id"], []).append(ln)
    if not by_product:
        return {}
    products = {p.id: p for p in db.query(Product).filter(Product.id.in_(by_product)).all()}
    out: dict[int, int] = {}
    for product_id, group in by_product.items():
        lots = lot_service.ensure_lots(db, products[product_id], None, [ln["lot"] for ln in group], actor_id)
        out.update({id(ln): lot.id for ln, lot in zip(group, lots, strict=True)})
    return out


def _ensure_brands(db: Session, plan: OpeningPlan, brand_companies: dict[str, int], actor_id: int) -> dict[str, int]:
    """Khai thương hiệu còn thiếu; trả mã thương hiệu -> id."""
    brand_companies = {brand_code_of(k): v for k, v in (brand_companies or {}).items()}
    ids = {brand_code_of(b.code): b.id for b in db.query(ProductBrand).all()}
    for code, name in plan.new_brands.items():
        if code in ids:
            continue
        brand = ProductBrand(code=code, name=name[:100], default_company_id=brand_companies.get(code), is_active=True,
                             created_by=actor_id, updated_by=actor_id)
        db.add(brand)
        db.flush()
        ids[code] = brand.id
    return ids


def apply_opening(db: Session, plan: OpeningPlan, *, as_of: date, actor_id: int = 0,
                  brand_companies: dict[str, int] | None = None) -> dict:
    """Ghi phiếu nháp theo kế hoạch. Kho + công ty đã có phiếu tồn ban đầu ĐÃ XÁC NHẬN thì bỏ qua; có phiếu nháp thì thay.

    TỰ COMMIT từng bước (thương hiệu, rồi từng phiếu): hàm tạo phiếu nháp lùi cả giao dịch khi đụng số tạm, nên không được để
    việc ghi khác nằm chung giao dịch với nó.
    """
    reason = db.query(StockReason).filter(StockReason.code == REASON_OPENING).one()
    brand_ids = _ensure_brands(db, plan, brand_companies or {}, actor_id)
    db.commit()
    result = {"tạo": 0, "thay phiếu nháp": 0, "bỏ qua vì đã xác nhận": 0, "số phiếu": []}
    for (warehouse_id, company_id), lines in sorted(plan.docs.items()):
        existing = (db.query(StockDoc).filter(StockDoc.reason_id == reason.id, StockDoc.warehouse_id == warehouse_id,
                                              StockDoc.company_id == company_id, StockDoc.reverses_doc_id.is_(None),
                                              StockDoc.status != int(StockDocStatus.CANCELLED)).all())
        if any(int(d.status) == int(StockDocStatus.POSTED) for d in existing):
            result["bỏ qua vì đã xác nhận"] += 1
            continue
        for draft in existing:
            doc_service.delete_doc(db, draft)     # gỡ cả tệp, bình luận của phiếu nháp cũ
            result["thay phiếu nháp"] += 1
        db.commit()
        lot_ids = _ensure_opening_lots(db, lines, actor_id)
        for chunk in _chunks(lines):
            doc = doc_service.create_doc(db, {
                "doc_type": int(StockDocType.RECEIPT), "company_id": company_id, "warehouse_id": warehouse_id,
                "reason_id": reason.id, "doc_date": as_of, "note": "Tồn ban đầu nạp bằng script",
                "lines": [{"product_id": ln["product_id"], "brand_id": ln["brand_id"] or brand_ids.get(ln["brand_key"]),
                           "condition": ln["condition"], "qty": ln["qty"], "unit_cost": ln["unit_cost"],
                           **{k: ln[k] for k in ("entry_unit_id", "entry_qty", "entry_factor") if k in ln},
                           "aged_from": ln["aged_from"], "note": ln["note"], "lot_id": lot_ids.get(id(ln)),
                           "serial_nos": ln["serial_nos"]}
                          for ln in chunk]}, actor_id)
            db.commit()
            result["tạo"] += 1
            result["số phiếu"].append(doc.code)
    return result


def _warehouse_type_of(definition: str) -> int:
    text = fold(definition)
    if "ncc" in text:
        return 2          # kho tại nơi gia công
    if "drxanh" in text or "mekong" in text:
        return 3          # kho thương mại
    if "nhamaydego" in text:
        return 1          # kho công ty
    return 0


FACTORY_SUFFIX = "_DEGO"


def factory_aliases(db: Session, catalog: list[tuple[str, str, str]], aliases: dict[str, str] | None = None,
                    factory_group: str = "Dego Cần Thơ") -> dict[str, str]:
    """Tên gọi khác cho các kho nhà máy chia theo loại hàng của tệp (`VTBB_DEGO`, `NL_DEGO`...): tên nào chưa tra ra kho thì trỏ về
    kho `factory_group`, để dòng tồn vào ngăn Dùng được (hay ngăn Lỗi với `XL_...`) của kho vật lý nhà máy. Plan 261216 rút gọn
    kho con: mỗi kho vật lý một ngăn Dùng được, phân biệt hàng bằng Loại mã, không tạo lại kho con theo loại hàng (đối chiếu vòng 2
    mục C1). Tên người chạy đã khai ở `aliases` giữ nguyên. Trả bản gộp, không sửa `aliases`."""
    out = dict(aliases or {})
    index = WarehouseIndex(db, out)
    if index.find(factory_group)[0] is None:
        return out
    for abbr, _misa, _definition in catalog:
        name = (abbr or "").strip()
        if name.casefold().startswith(DEFECT_PREFIX):
            name = name[len(DEFECT_PREFIX):]
        if name.upper().endswith(FACTORY_SUFFIX) and name not in out and index.find(name)[0] is None:
            out[name] = factory_group
    return out


def prepare_warehouses(db: Session, catalog: list[tuple[str, str, str]], used: set[str], *, aliases: dict[str, str] | None = None,
                       factory_group: str = "Dego Cần Thơ", actor_id: int = 0) -> dict:
    """Bù danh mục kho theo danh mục của phòng (sheet DATA MỚI: tên viết tắt, mã kho bên kế toán, định nghĩa). CHƯA commit.

    - Kho đã có: điền mã kho bên kế toán vào kho vật lý chứa nó (nếu kho vật lý trống mã) và loại kho (nếu chưa phân loại).
    - Kho nhà máy DEGO chia theo loại hàng (`VTBB_DEGO`...) KHÔNG tạo (đối chiếu vòng 2 mục C1, plan 261216): tên chưa có trỏ về
      kho `factory_group` qua `factory_aliases`, báo ở mục *về kho nhà máy*. Nơi gọi truyền cùng bản gộp đó cho `plan_opening`.
    - Kho hàng lỗi riêng (`XL_...`) không tạo: lỗi là ngăn Lỗi của kho vật lý.
    - Mã kế toán khác mã kho vật lý đang mang (thường do nhiều tên `*_DEGO` về một kho) không ghi đè, liệt kê ở mục
      *mã kế toán không điền*.
    - Kho nào được dòng tồn nhắc tới (`used`) thì bật sổ kho sản xuất.
    """
    report = {"điền mã kế toán": 0, "điền loại kho": 0, "về kho nhà máy": [], "mã kế toán không điền": [], "bật sổ kho sản xuất": [],
              "không khớp": []}
    merged = factory_aliases(db, catalog, aliases, factory_group)
    report["về kho nhà máy"] = sorted(set(merged) - set(aliases or {}))
    index = WarehouseIndex(db, merged)
    for abbr, misa_code, definition in catalog:
        if not abbr or abbr.casefold().startswith(DEFECT_PREFIX):
            continue
        warehouse, _ = index.find(abbr)
        if warehouse is None and misa_code:
            warehouse, _ = index.find(misa_code)
        if warehouse is None:
            report["không khớp"].append(abbr)
            continue
        #  Plan 261216 rút gọn kho con mục 3.7: mã Misa ghi vào KHO VẬT LÝ chứa kho tìm được (chỉ khi kho vật lý còn trống mã).
        misa_target = parent_site(db, warehouse) or warehouse
        if misa_code and not (misa_target.misa_code or "").strip():
            misa_target.misa_code = misa_code[:50]
            report["điền mã kế toán"] += 1
        elif misa_code and misa_code[:50].strip() != (misa_target.misa_code or "").strip():
            #  Nhiều tên `*_DEGO` cùng về một kho vật lý: chỉ mã đầu tiên được điền, mã sau báo ra để phòng chọn (Agent 4 mục 14 d).
            report["mã kế toán không điền"].append(
                f"{abbr} (mã {misa_code}): kho {warehouse_label(db, misa_target)} đã mang mã {misa_target.misa_code}")
        if not int(warehouse.warehouse_type or 0):
            kind = _warehouse_type_of(definition)
            if kind:
                warehouse.warehouse_type = kind
                report["điền loại kho"] += 1
    db.flush()
    for text in sorted(used):
        warehouse, _ = index.find(text)
        if warehouse is None or warehouse.is_group or warehouse.uses_stock_ledger:
            continue
        warehouse.uses_stock_ledger = True
        warehouse.updated_by = actor_id
        report["bật sổ kho sản xuất"].append(warehouse_label(db, warehouse))
    db.flush()
    return report


@dataclass(frozen=True)
class LevelRow:
    source: str
    warehouse: str
    brand: str
    product_code: str
    min_qty: Decimal
    moq: Decimal


def _level_place(tree, warehouse: Warehouse | None) -> Warehouse | None:
    """Nơi đặt mức của một kho tìm được trong tệp: kho vật lý / Kho tổng giữ nguyên; kho con đã xếp thì kho vật lý cha; kho cũ chưa
    xếp thì chính nó nếu không phải kho tổng cũ; còn lại None (bỏ qua)."""
    from app.core.stock_codes import WarehouseLevel

    if warehouse is None:
        return None
    level = int(warehouse.level if warehouse.level is not None else WarehouseLevel.SUB)
    if level in (int(WarehouseLevel.TOTAL), int(WarehouseLevel.SITE)):
        return warehouse
    site = tree.site_of(warehouse.id)
    if site is not None:
        return site
    return None if warehouse.is_group else warehouse


def apply_levels(db: Session, rows: list[LevelRow], *, aliases: dict[str, str] | None = None, actor_id: int = 0) -> dict:
    """Nạp mức tồn tối thiểu (mẫu C, tệp 07): có rồi thì cập nhật, chưa có thì tạo. Thương hiệu trống là mức chung cho mọi
    thương hiệu (không đưa về DEGO như tồn: mức tối thiểu khai theo mã + kho). Nơi gọi tự commit.

    Mức đặt ở **kho vật lý** hoặc Kho tổng (plan 261216 mục 7 điểm 11; báo cáo *Cần đặt thêm* và màn kho đọc mức ở đó): tên kho
    trong tệp trỏ vào một kho con (thường là mã Misa của kho con Dùng được) thì máy đặt mức ở kho vật lý chứa nó. Kho cũ chưa xếp
    ba cấp giữ luật cũ: nhận kho thường, bỏ kho tổng cũ (`is_group`)."""
    from .model import StockLevel
    from .warehouse_tree import load_tree

    tree = load_tree(db)
    index = WarehouseIndex(db, aliases)
    brands = {}
    for b in db.query(ProductBrand).all():
        brands.setdefault(fold(b.code), b.id)
        brands.setdefault(fold(b.name), b.id)
    products = {p.code: p for p in db.query(Product).filter(Product.code.in_({r.product_code for r in rows})).all()}
    result = {"tạo": 0, "cập nhật": 0, "bỏ qua": []}
    seen = set()
    for row in rows:
        warehouse, _ = index.find(row.warehouse)
        warehouse = _level_place(tree, warehouse)
        product = products.get(row.product_code)
        if warehouse is None or product is None or row.min_qty <= 0:
            result["bỏ qua"].append((row.source, "không tìm ra kho hoặc mã, hoặc mức tối thiểu bằng 0"))
            continue
        brand_id = brands.get(fold(row.brand)) if (row.brand or "").strip() else None
        key = (warehouse.id, product.id, brand_id)
        if key in seen:
            continue
        seen.add(key)
        query = db.query(StockLevel).filter(StockLevel.warehouse_id == warehouse.id, StockLevel.product_id == product.id)
        query = query.filter(StockLevel.brand_id.is_(None) if brand_id is None else StockLevel.brand_id == brand_id)
        level = query.first()
        if level is None:
            db.add(StockLevel(warehouse_id=warehouse.id, product_id=product.id, product_code=product.code, brand_id=brand_id,
                              min_qty=row.min_qty, moq=row.moq, created_by=actor_id, updated_by=actor_id))
            result["tạo"] += 1
        else:
            level.min_qty, level.moq, level.updated_by = row.min_qty, row.moq, actor_id
            result["cập nhật"] += 1
    db.flush()
    return result
