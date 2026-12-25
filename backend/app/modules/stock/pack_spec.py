"""Nhập theo quy cách (quy đổi đơn vị đợt 2, `doc/erp/kho/plans/261223-quy-doi-don-vi-tinh/hop-dong-api.md`).

Dòng phiếu kho lưu số kiện (`entry_qty`) theo đơn vị đếm (`entry_unit_id`), quy cách (`entry_factor`, 1 đơn vị đếm = ? đơn vị tồn) và
số vào kho (`qty`). Số vào kho sửa tay được nên có thể khác số kiện × quy cách; `entry_factor` = 0 là *không quy cách* (gõ thẳng
tổng). Không lưu cờ sửa tay, không lưu câu thiếu, thừa: mọi thứ ở đây tính lại từ số đang lưu.
"""
from decimal import ROUND_HALF_UP, Decimal

from sqlalchemy import and_, func, not_, or_, select
from sqlalchemy.orm import Session

from app.core.product_codes import PHYSICAL_UNIT_CATEGORIES, UnitCategory
from app.core.stock_codes import StockDocStatus

ZERO = Decimal("0")
QTY_STEP = Decimal("0.001")
#  Lệch dưới mức này coi là bằng (cột số lượng 3 số lẻ).
TOLERANCE = Decimal("0.0005")
CARTON = "thùng"
#  Gợi ý ngày đầu cho Thùng của mã tồn theo Chai, Cái (plan mục 9): số cố định, không phụ thuộc phần Định mức bao bì.
PRESET_FACTORS = (20, 30, 40, 50, 100)
MAX_FACTORS = 50


def _dec(value) -> Decimal:
    return Decimal(str(value)) if value is not None else ZERO


def fmt_qty(value: Decimal) -> str:
    """Số kiểu Việt: 2.150 và 3,5; bỏ số 0 thừa sau dấu phẩy."""
    value = _dec(value).quantize(QTY_STEP, rounding=ROUND_HALF_UP)
    whole, _, frac = f"{abs(value):f}".partition(".")
    text = f"{int(whole):,}".replace(",", ".")
    frac = frac.rstrip("0")
    return ("-" if value < 0 else "") + text + ("," + frac if frac else "")


def is_carton(unit_name: str | None) -> bool:
    return (unit_name or "").strip().casefold() == CARTON


def carton_fields(unit_name: str | None, entry_qty, factor) -> dict:
    """Hai ô in *Số thùng*, *Quy cách thùng* máy điền khi đơn vị đếm là Thùng (plan mục 9); quy cách lẻ thì để trống ô sau."""
    if not is_carton(unit_name) or entry_qty is None:
        return {}
    factor = _dec(factor)
    size = int(factor) if factor > 0 and factor == factor.to_integral_value() and factor <= 1_000_000 else None
    return {"pack_qty": _dec(entry_qty), "pack_size": size}


def has_pack(line) -> bool:
    return bool(line.entry_unit_id) and line.entry_qty is not None


def expected_qty(line) -> Decimal | None:
    """Số kiện × quy cách; None khi dòng không nhập theo quy cách hoặc không quy cách."""
    if not has_pack(line) or _dec(line.entry_factor) <= 0:
        return None
    return (_dec(line.entry_qty) * _dec(line.entry_factor)).quantize(QTY_STEP, rounding=ROUND_HALF_UP)


def is_overridden(line) -> bool:
    """Số vào kho do người gõ chứ không do máy nhân: không quy cách, hoặc lệch số kiện × quy cách."""
    if not has_pack(line):
        return False
    expected = expected_qty(line)
    return expected is None or abs(abs(_dec(line.qty)) - expected) > TOLERANCE


def diff_text(diff: Decimal, stock_unit: str, entry_qty, entry_unit: str, factor) -> str:
    """*Thiếu 2 Chai so với 10 Thùng × 24*; rỗng khi khớp."""
    if abs(diff) <= TOLERANCE:
        return ""
    word = "Thiếu" if diff < 0 else "Thừa"
    return f"{word} {fmt_qty(abs(diff))} {stock_unit} so với {fmt_qty(entry_qty)} {entry_unit} × {fmt_qty(factor)}"


def line_pack_info(line, units: dict[int, str]) -> dict:
    """Khóa đọc lại của một dòng phiếu (hợp đồng mục 7.1). `units`: id -> tên đơn vị."""
    expected = expected_qty(line)
    factor = _dec(line.entry_factor) if line.entry_unit_id else None
    info = {"entry_factor": (factor if factor and factor > 0 else None) if line.entry_unit_id else line.entry_factor,
            "qty_overridden": is_overridden(line), "pack_expected_qty": expected, "pack_diff_qty": None, "pack_diff_text": ""}
    if expected is not None:
        diff = abs(_dec(line.qty)) - expected
        info["pack_diff_qty"] = diff
        info["pack_diff_text"] = diff_text(diff, units.get(line.unit_id, ""), abs(_dec(line.entry_qty)),
                                           units.get(line.entry_unit_id, ""), factor)
    return info


def split_entry_qty(entry_qty: Decimal, stock_parts: list[Decimal]) -> list[Decimal]:
    """Chia số kiện cho các dòng (lô) theo tỷ lệ số vào kho của từng dòng; dòng cuối lấy phần dư để tổng đúng bằng `entry_qty`
    (bản rà N15: 10 Thùng / 238 chia lô 100 và 138 ra 4,202 và 5,798)."""
    total = sum(stock_parts, ZERO)
    if not stock_parts:
        return []
    if total <= 0:
        return [ZERO] * (len(stock_parts) - 1) + [entry_qty]
    out = [(entry_qty * part / total).quantize(QTY_STEP, rounding=ROUND_HALF_UP) for part in stock_parts[:-1]]
    return [*out, entry_qty - sum(out, ZERO)]


def posted_factor_query(db: Session):
    """Dòng phiếu đã xác nhận có quy cách: không tính phiếu nháp, phiếu đã hủy, phiếu hủy, phiếu máy tự sinh và dòng không quy cách
    (bản rà mục 3: số gõ nhầm rồi bỏ không vào danh sách). Riêng phiếu nhập tự sinh theo ĐMH có quy cách thì TÍNH (A1 chốt 25/12):
    hệ số của nó là hệ số người dùng chọn ở nút *Chọn quy cách* hoặc hệ số đã có trước, nên lần sau cùng nhà cung cấp dùng lại."""
    from app.core.stock_codes import PoSyncMode, StockDocType

    from .model import StockDoc, StockDocLine

    po_receipt = and_(StockDoc.po_sync_mode == int(PoSyncMode.FROM_PO), StockDoc.doc_type == int(StockDocType.RECEIPT))
    return (db.query(StockDocLine).join(StockDoc, StockDoc.id == StockDocLine.doc_id)
            .filter(StockDoc.status == int(StockDocStatus.POSTED), StockDoc.reverses_doc_id.is_(None),
                    or_(StockDoc.is_auto.is_(False), po_receipt), StockDocLine.entry_factor > 0))


def latest_factors(db: Session, wanted: dict[tuple[int, int], int]) -> dict[tuple[int, int], Decimal]:
    """Quy cách lần gần nhất của từng cặp (mã, đơn vị đếm), `wanted` trỏ tới id đơn vị tồn HIỆN NAY của mã. Một luật cho phiếu tự sinh,
    hệ số gợi ý của hộp Ghi lần nhận và ĐMH đang về (biên bản rà đợt 1 V1, N-c): chỉ phiếu NHẬP đã xác nhận (`posted_factor_query`), chỉ
    dòng có đơn vị tồn đúng đơn vị tồn hiện nay; mã đổi đơn vị tồn thì quy cách cũ bỏ. Danh sách gợi ý `pack_factors` lấy mọi loại phiếu."""
    from .model import StockDocLine

    from app.core.stock_codes import StockDocType

    from .model import StockDoc

    wanted = {k: v for k, v in wanted.items() if all(k) and v}
    if not wanted:
        return {}
    #  Chỉ phiếu NHẬP (biên bản rà lượt 2 V2-1): phiếu xuất 10 Thùng × 36 hàng hỗn hợp không đổi số tự sinh và ĐMH đang về.
    newest = (posted_factor_query(db).filter(StockDoc.doc_type == int(StockDocType.RECEIPT))
              .with_entities(func.max(StockDocLine.id))
              .filter(StockDocLine.product_id.in_({p for p, _ in wanted}), StockDocLine.entry_unit_id.in_({u for _, u in wanted}),
                      StockDocLine.unit_id.in_(set(wanted.values())))
              .group_by(StockDocLine.product_id, StockDocLine.entry_unit_id, StockDocLine.unit_id))
    out = {}
    for pid, uid, stock_id, factor in (db.query(StockDocLine.product_id, StockDocLine.entry_unit_id, StockDocLine.unit_id,
                                                 StockDocLine.entry_factor).filter(StockDocLine.id.in_(newest.scalar_subquery()))):
        if wanted.get((pid, uid)) == stock_id:
            out[(pid, uid)] = _dec(factor)
    return out


def purchase_receipt_clause():
    """Phiếu nhập MUA: nguồn ĐMH hoặc lý do Nhập mua (biên bản rà R5-1). Phiếu nhập khác, nhập trả, hàng nơi gia công trả về cũng mang
    `partner_id` nhưng không phải quy cách nhà cung cấp giao, nên chỉ vào danh sách gợi ý, không tự áp."""
    from app.core.stock_codes import StockSourceType

    from .model import StockDoc, StockReason
    from .reason_seed import REASON_PURCHASE

    return or_(StockDoc.source_type == int(StockSourceType.PURCHASE_ORDER),
               StockDoc.reason_id.in_(select(StockReason.id).where(StockReason.code == REASON_PURCHASE)))


def supplier_factors(db: Session, wanted: dict[tuple[int, int, int], int]) -> dict[tuple[int, int, int], Decimal]:
    """Quy cách lần gần nhất của từng bộ (mã, đơn vị đếm, nhà cung cấp), `wanted` trỏ tới id đơn vị tồn HIỆN NAY của mã. Cùng luật
    `latest_factors` nhưng chỉ tính phiếu nhập của CHÍNH nhà cung cấp đó (`StockDoc.partner_id`), A1 chốt 25/12: nhà A giao thùng 24,
    nhà B giao thùng 20 thì lần nhận của nhà B không mượn 24 của nhà A. Dùng cho ĐMH đang về, phiếu tự sinh, gợi ý hộp Ghi lần
    nhận. Chỉ phiếu nhập mua (`purchase_receipt_clause`, rà R5-1). Bộ thiếu nhà cung cấp thì không có quy cách."""
    from app.core.stock_codes import StockDocType

    from .model import StockDoc, StockDocLine

    wanted = {k: v for k, v in wanted.items() if all(k) and v}
    if not wanted:
        return {}
    newest = (posted_factor_query(db).filter(StockDoc.doc_type == int(StockDocType.RECEIPT))
              .with_entities(func.max(StockDocLine.id))
              .filter(StockDocLine.product_id.in_({p for p, _, _ in wanted}), StockDocLine.entry_unit_id.in_({u for _, u, _ in wanted}),
                      StockDocLine.unit_id.in_(set(wanted.values())), StockDoc.partner_id.in_({s for _, _, s in wanted}),
                      purchase_receipt_clause())
              .group_by(StockDocLine.product_id, StockDocLine.entry_unit_id, StockDocLine.unit_id, StockDoc.partner_id))
    out = {}
    rows = (db.query(StockDocLine.product_id, StockDocLine.entry_unit_id, StockDocLine.unit_id, StockDoc.partner_id,
                     StockDocLine.entry_factor).join(StockDoc, StockDoc.id == StockDocLine.doc_id)
            .filter(StockDocLine.id.in_(newest.scalar_subquery())))
    for pid, uid, stock_id, sid, factor in rows:
        if wanted.get((pid, uid, sid)) == stock_id:
            out[(pid, uid, sid)] = _dec(factor)
    return out


def previous_factor(db: Session, product, entry_unit_id: int, supplier_id: int | None) -> Decimal | None:
    """Quy cách lần gần nhất của mã với đơn vị đếm này, CÙNG nhà cung cấp (`supplier_factors`). Mã chưa có đơn vị tồn, hoặc không
    biết nhà cung cấp: None."""
    from .doc_service import resolve_stock_unit

    stock_unit = resolve_stock_unit(db, product)
    if stock_unit is None or not supplier_id:
        return None
    key = (product.id, entry_unit_id, supplier_id)
    return supplier_factors(db, {key: stock_unit.id}).get(key)


def _add_other_suppliers(db: Session, base, product, supplier_id: int | None, seen: dict, with_names: bool) -> None:
    """Nhóm `supplier_other` của `pack_factors`: quy cách mã này đã dùng với nhà cung cấp KHÁC (gần nhất trước), mỗi số một dòng."""
    from app.modules.supplier.model import Supplier

    from .model import StockDoc, StockDocLine

    query = (base.with_entities(StockDocLine.entry_factor, func.count(StockDocLine.id), func.max(StockDocLine.id), StockDoc.partner_id)
             .group_by(StockDocLine.entry_factor, StockDoc.partner_id)
             .filter(StockDocLine.product_id == product.id, StockDoc.partner_id.isnot(None)))
    if supplier_id:      # phiếu nhập mua của chính nhà này đã ở nhóm product; phiếu khác của nhà này (nhập trả...) chỉ gợi ý
        query = query.filter(not_(and_(StockDoc.partner_id == supplier_id, purchase_receipt_clause())))
    rows = query.order_by(func.max(StockDocLine.id).desc()).limit(MAX_FACTORS).all()
    names = (dict(db.query(Supplier.id, Supplier.name).filter(Supplier.id.in_({r[3] for r in rows})))
             if with_names and rows else {})
    for factor, count, _, partner in rows:
        key = _dec(factor).normalize()
        if key in seen:
            seen[key]["used_count"] += int(count)
            continue
        seen[key] = {"factor": _num(factor), "source": "supplier_other", "used_count": int(count),
                     "supplier_name": names.get(partner) or None}


def _collect(seen: dict, source: str, query) -> None:
    """Đưa từng quy cách của một nhóm vào `seen`; số đã có (nhóm đứng trước) chỉ cộng số lần dùng, giữ nguồn của nhóm trước."""
    for factor, count, _ in (query if query is not None else ()):
        key = _dec(factor).normalize()
        if key in seen:
            seen[key]["used_count"] += int(count)
        else:
            seen[key] = {"factor": _num(factor), "source": source, "used_count": int(count)}


def _num(value: Decimal) -> float | int:
    value = _dec(value)
    return int(value) if value == value.to_integral_value() else float(value)


def pack_factors(db: Session, product, unit_id: int | None, *, supplier_id: int | None = None, by_supplier: bool = False,
                 supplier_names: bool = True) -> dict:
    """Danh sách đơn vị và quy cách gợi ý cho một mã (hợp đồng mục 6, plan mục 5.3).

    `by_supplier` (hộp Ghi lần nhận gửi `po_item_id`, A1 chốt 25/12): nhóm `product` chỉ còn quy cách của CHÍNH nhà cung cấp
    `supplier_id`; quy cách của mã này với nhà cung cấp khác thành nhóm `supplier_other`, kèm `supplier_name` (rỗng khi người xem
    không có quyền xem nhà cung cấp), không chọn sẵn. ĐMH không có nhà cung cấp thì không có nhóm `product`."""
    from app.modules.catalog.model import Unit

    from .doc_service import resolve_stock_unit
    from .model import StockDoc, StockDocLine
    from .po_receipt_sync import common_factor

    stock_unit = resolve_stock_unit(db, product)
    rows = db.query(Unit).filter(Unit.is_active.is_(True)).all()
    units = [u for u in rows if stock_unit is None or u.id != stock_unit.id]
    units.sort(key=lambda u: (int(u.category or 0) != int(UnitCategory.PACKAGING), (u.name or "").casefold()))
    out = {"stock_unit": ({"id": stock_unit.id, "name": stock_unit.name, "category": int(stock_unit.category or 0)}
                          if stock_unit else None),
           "units": [{"id": u.id, "name": u.name, "category": int(u.category or 0),
                      "auto_factor": (_num(f) if (f := common_factor(u, stock_unit)) is not None else None)} for u in units],
           "items": [], "selected_factor": None}
    unit = next((u for u in rows if u.id == unit_id), None) if unit_id else None
    if stock_unit is None or unit is None or unit.id == stock_unit.id or common_factor(unit, stock_unit) is not None:
        return out
    base = (posted_factor_query(db).filter(StockDocLine.entry_unit_id == unit.id, StockDocLine.unit_id == stock_unit.id)
            .with_entities(StockDocLine.entry_factor, func.count(StockDocLine.id), func.max(StockDocLine.id))
            .group_by(StockDocLine.entry_factor))
    seen: dict[Decimal, dict] = {}
    newest_first = func.max(StockDocLine.id).desc()
    mine_base = base.filter(StockDocLine.product_id == product.id)
    mine = mine_base.order_by(newest_first).limit(MAX_FACTORS)
    others = (base.filter(StockDocLine.product_id != product.id)
              .order_by(func.count(StockDocLine.id).desc(), func.max(StockDocLine.id).desc()).limit(MAX_FACTORS))
    if by_supplier:
        #  Nhóm product (được chọn sẵn) chỉ lấy phiếu nhập mua của chính nhà cung cấp, và vào `seen` TRƯỚC nhóm nhà khác: nhà A và
        #  nhà B cùng giao thùng 24 thì 24 vẫn là quy cách của nhà B, không thành supplier_other (Agent 6 báo 25/12).
        mine = (mine_base.filter(StockDoc.partner_id == supplier_id, purchase_receipt_clause()).order_by(newest_first)
                .limit(MAX_FACTORS) if supplier_id else None)
    _collect(seen, "product", mine)
    if by_supplier:
        _add_other_suppliers(db, base, product, supplier_id, seen, supplier_names)
    _collect(seen, "other", others)
    if is_carton(unit.name) and int(stock_unit.category or 0) not in PHYSICAL_UNIT_CATEGORIES | {int(UnitCategory.PACKAGING)}:
        for factor in PRESET_FACTORS:
            seen.setdefault(Decimal(factor).normalize(), {"factor": factor, "source": "preset", "used_count": 0})
    items = list(seen.values())
    out["items"] = items[:MAX_FACTORS]
    first = out["items"][0] if out["items"] else None
    out["selected_factor"] = first["factor"] if first and first["source"] == "product" else None
    return out
