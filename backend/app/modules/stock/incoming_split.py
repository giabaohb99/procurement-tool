"""Phần còn phải nhận của dòng ĐMH thuộc kho nào (Y5, Y6 biên bản `doc/erp/kho/kiem-thu/261221-ra-ma-lo-cum-a-b.md` mục 22).

Một dòng ĐMH có thể giao về nhiều kho: kho của lần giao trước, trống thì kho của dòng, cùng luật với màn Nhận hàng
(`receiving_service._effective_code`). Phần chưa lập lần giao tính về kho của dòng. Thẻ *ĐMH đang về*, bảng *Đơn mua hàng có mã này* và
*Cần đặt thêm* đều lấy số ở đây.
"""
from collections import defaultdict
from dataclasses import dataclass, field
from decimal import Decimal

from sqlalchemy import func

ZERO = Decimal("0")


def normalize_code(value) -> str:
    """Mã kho, mã hàng để so: bỏ dấu cách hai đầu và hoa thường, vì MySQL coi *kva* và *KVA* là một còn Python thì không."""
    return (value or "").strip().lower()


def normalized(column):
    """`normalize_code` ở phía SQL."""
    return func.lower(func.trim(column))


@dataclass
class Incoming:
    """Hàng đang về của một mã: `qty` theo đơn vị tồn; `other` là phần đặt theo đơn vị chưa đổi được sang đơn vị tồn, theo từng đơn vị
    (10 Thùng của mã chưa từng nhận theo Thùng). `other` không cộng vào `qty` và không trừ vào *Cần đặt thêm* (N11)."""
    qty: Decimal = ZERO
    other: dict[str, Decimal] = field(default_factory=lambda: defaultdict(lambda: ZERO))

    def add(self, qty: Decimal, unit: str, factor: Decimal | None) -> None:
        if factor is None:
            self.other[(unit or "").strip()] += qty
        else:
            self.qty += qty * factor

    def merge(self, more: "Incoming") -> None:
        self.qty += more.qty
        for unit, qty in more.other.items():
            self.other[unit] += qty


def unconverted_rows(other: dict[str, Decimal]) -> list[dict]:
    return [{"unit_name": unit, "qty": qty} for unit, qty in sorted(other.items()) if qty]


def stock_factors(db, keys) -> dict[tuple[str, str, str], Decimal | None]:
    """1 đơn vị ĐMH bằng bao nhiêu đơn vị tồn, cho các bộ (mã hàng, đơn vị ĐMH, mã nhà cung cấp của ĐMH); mã hàng và đơn vị đã
    `normalize_code`, mã nhà cung cấp đã cắt hai đầu. 1 khi trùng đơn vị hoặc mã chưa có đơn vị tồn; rồi hệ số chung (Kg với Gram);
    rồi quy cách của phiếu nhập đã xác nhận gần nhất của mã với đơn vị đó, CÙNG nhà cung cấp (`pack_spec.supplier_factors`, A1 chốt
    25/12: thùng 24 của nhà A không áp cho ĐMH nhà B); không có thì None."""
    from app.modules.catalog.model import Unit
    from app.modules.product.model import Product
    from app.modules.supplier.model import Supplier

    from .pack_spec import supplier_factors
    from .po_receipt_sync import common_factor

    keys = {(normalize_code(p), normalize_code(u), (s or "").strip()) for p, u, s in keys}
    if not keys:
        return {}
    #  Đơn vị tồn theo `stock_unit_id`, không theo chữ `unit` (plan Kho `261224-don-vi-ton-theo-id` bước 5): cùng nguồn với
    #  `previous_factor`, chữ có bị sửa thẳng thì hai nơi vẫn tính như nhau.
    products = {normalize_code(code): (pid, normalize_code(unit or "")) for pid, code, unit in
                db.query(Product.id, Product.code, Unit.name).outerjoin(Unit, Unit.id == Product.stock_unit_id)
                .filter(normalized(Product.code).in_({p for p, _, _ in keys}))}
    out: dict = {}
    ask = {}
    for code, unit, supplier in keys:
        pid, stock_unit = products.get(code, (0, ""))
        #  Dòng đơn trống đơn vị là theo đơn vị tồn (biên bản rà đợt 1 V2), như lần giao trống đơn vị vận chuyển là theo đơn vị dòng.
        out[(code, unit, supplier)] = Decimal("1") if not unit or not stock_unit or unit == stock_unit else None
        if out[(code, unit, supplier)] is None and unit:
            ask[(code, unit, supplier)] = (pid, stock_unit)
    if not ask:
        return out
    units = {normalize_code(u.name): u for u in db.query(Unit).filter(
        normalized(Unit.name).in_({u for _, u, _ in ask} | {s for _, s in ask.values()}))}
    supplier_codes = {s for _, _, s in ask if s}
    suppliers = dict(db.query(Supplier.code, Supplier.id).filter(Supplier.code.in_(supplier_codes))) if supplier_codes else {}
    left = {}
    for key, (pid, stock_unit) in ask.items():
        _, unit, supplier = key
        out[key] = common_factor(units.get(unit), units.get(stock_unit))
        if out[key] is None and unit in units and suppliers.get(supplier):
            left[(pid, units[unit].id, suppliers[supplier])] = key
    if left:
        stock_ids = {triple: units[ask[key][1]].id for triple, key in left.items() if ask[key][1] in units}
        for triple, factor in supplier_factors(db, stock_ids).items():
            out[left[triple]] = factor
    return out


def split_remaining(remaining: Decimal, line_code: str, deliveries) -> dict[str, Decimal]:
    """Chia `remaining` (theo đơn vị dòng) theo kho. `deliveries`: (mã kho, số giao, số đã nhận) theo thứ tự lần giao; số giao None là
    lần giao gửi theo đơn vị khác dòng (12 Kiện của dòng 2.000 Cái), không so được với số nhận.

    Tổng luôn đúng bằng `remaining`. Các lần giao hẹn nhiều hơn phần còn lại thì:
    - kho nhận vượt số giao (kể cả lần nhận ngoài kế hoạch, số giao 0): phần vượt trừ vào phần còn thiếu của lần giao khác cùng kho (Y10);
    - lần chưa nhận gì tính trước, rồi lần giao sau trước lần giao trước: lần nhận thiếu rồi lập lần mới sang kho khác thì phần còn lại
      thuộc kho của lần mới, kể cả khi kho đó đã nhận một ít (Y9).
    Phần còn lại sau các lần giao cùng đơn vị thuộc lần giao khác đơn vị: lần đầu tiên chưa nhận gì, không có thì lần cuối cùng (N1).
    Phần không lần giao nào giữ thì về kho của dòng."""
    line = normalize_code(line_code)
    out: dict[str, Decimal] = defaultdict(lambda: ZERO)
    over: dict[str, Decimal] = defaultdict(lambda: ZERO)
    waiting = []
    foreign = []
    for code, ship, received in deliveries:
        key = normalize_code(code) or line
        if ship is None:
            foreign.append((key, received))
            continue
        if received > ship:
            over[key] += received - ship
        elif ship > received:
            waiting.append([key, ship - received, received > 0])
    waiting.reverse()
    waiting.sort(key=lambda w: w[2])  # chưa nhận gì trước; trong mỗi nhóm lần giao sau trước
    for entry in waiting[::-1]:  # phần nhận vượt bù cho lần giao xếp cuối trước
        cut = min(entry[1], over[entry[0]])
        over[entry[0]] -= cut
        entry[1] -= cut
    left = remaining
    for key, qty, _ in waiting:
        take = min(left, qty)
        if take > 0:
            out[key] += take
            left -= take
    if left > 0:
        rest = next((key for key, received in foreign if received <= 0), foreign[-1][0] if foreign else line)
        out[rest] += left
    return dict(out)


def load_deliveries(db, item_ids) -> dict[int, list[tuple[str, Decimal | None, Decimal]]]:
    """Lần giao của các dòng ĐMH, theo thứ tự lần giao; số giao None khi gửi theo đơn vị khác dòng. `item_ids`: danh sách id hoặc câu
    truy vấn con."""
    from app.modules.purchase_order.base_service import is_shipped_in_line_unit
    from app.modules.purchase_order.model import PODelivery, POItem

    out: dict[int, list] = defaultdict(list)
    for item_id, code, ship, received, ship_unit, unit in (
            db.query(PODelivery.po_item_id, PODelivery.warehouse_code, PODelivery.ship_qty, PODelivery.received_qty,
                     PODelivery.ship_unit, POItem.unit)
            .join(POItem, POItem.id == PODelivery.po_item_id).filter(PODelivery.po_item_id.in_(item_ids)).order_by(PODelivery.po_item_id, PODelivery.delivery_no, PODelivery.id)):
        planned = Decimal(str(ship or 0)) if is_shipped_in_line_unit(ship_unit, unit) else None
        out[item_id].append((code, planned, Decimal(str(received or 0))))
    return out


def delivers_to(codes):
    """Điều kiện SQL: dòng ĐMH ghi một trong các kho `codes` (đã qua `normalize_code`), ở dòng hoặc ở lần giao."""
    from sqlalchemy import or_, select

    from app.modules.purchase_order.model import PODelivery, POItem

    return or_(normalized(POItem.warehouse_code).in_(codes),
               POItem.id.in_(select(PODelivery.po_item_id).where(normalized(PODelivery.warehouse_code).in_(codes))))
