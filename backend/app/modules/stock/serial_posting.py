"""Sổ seri lúc xác nhận và hủy phiếu (bao-CR-810): khóa seri, cảnh báo luật 41, 42, đổi chỗ đứng, trả lại khi hủy.

Thiết kế `doc/erp/kho/tai-lieu-ky-thuat/08-lo-han-dung-so-seri.md` mục 6.2, 6.3, 7.1; hợp đồng seri mục 8.3 (P1..P5, N1..N7).
TỆP DUY NHẤT ghi `tab_stock_serial`; chỉ `posting_service` gọi, trong giao dịch xác nhận / hủy của nó. Hàm ở đây không commit.

Ba điều phải giữ khi sửa:
- Khóa SAU dòng tồn, theo thứ tự cố định (mã hàng, số seri). Đọc có khóa rồi mới tính cảnh báo; xem trước thì đọc không khóa.
- Seri không chặn gì: chỉ sinh cảnh báo. Câu nêu kho mang `warehouse_id` + `masked_message` để che theo phạm vi `stock.read`.
- Trước khi đổi chỗ phải chụp `prev_snapshot`: hủy phiếu dựa vào đó để trả về.
"""
from dataclasses import dataclass, field

from sqlalchemy.orm import Session

from app.core.stock_codes import StockDocStatus, StockDocType, StockSerialStatus, TransferKind

from .model import StockDoc, StockDocLine, StockLot, StockSerial, StockSerialLine
from .rules import WARN, Issue, _warn
from .serial_service import delete_for_lines, serial_key, site_ids

_PLACE = ("warehouse_id", "brand_id", "condition", "owner_type", "owner_id")
SNAPSHOT_FIELDS = ("status", "lot_id", "company_id", *_PLACE, "last_doc_id", "last_doc_line_id", "last_partner_id")
_IN_STOCK, _OUT, _NOT_IN = int(StockSerialStatus.IN_STOCK), int(StockSerialStatus.OUT), int(StockSerialStatus.NOT_IN)
_CHUNK = 500
_SHOWN = 3               # câu cảnh báo nêu tối đa mấy số, còn lại đếm


@dataclass
class SerialPlan:
    """Seri của phiếu đang xác nhận: cặp (dòng, dòng nối) theo thứ tự dòng, sổ seri theo (mã hàng, khóa so)."""

    links: list[tuple[StockDocLine, StockSerialLine]] = field(default_factory=list)
    rows: dict[tuple[int, str], StockSerial] = field(default_factory=dict)
    warnings: list[Issue] = field(default_factory=list)


# ── Đọc, khóa ────────────────────────────────────────────────────────────────────────────────────────

def _load_links(db: Session, lines: list[StockDocLine]) -> list[tuple[StockDocLine, StockSerialLine]]:
    by_id = {ln.id: ln for ln in lines}
    ids, found = sorted(by_id), []
    for start in range(0, len(ids), _CHUNK):
        found.extend(db.query(StockSerialLine).filter(StockSerialLine.doc_line_id.in_(ids[start:start + _CHUNK])).all())
    order = {ln.id: index for index, ln in enumerate(lines)}
    return [(by_id[link.doc_line_id], link) for link in sorted(found, key=lambda x: (order[x.doc_line_id], x.id))]


def _read_serials(db: Session, product_id: int, serials: dict[str, str], *, lock: bool) -> dict[str, StockSerial]:
    """Sổ seri của một mã, khóa là `serial_key`. Tìm bằng cột ở SQL (N5): số nào MySQL coi là một mà `serial_key` coi là khác thì hỏi
    lại từng số, để không chèn rồi đụng khóa duy nhất."""
    def fetch(values):
        query = (db.query(StockSerial).filter(StockSerial.product_id == product_id, StockSerial.serial_no.in_(values))
                 .order_by(StockSerial.serial_no))
        return (query.with_for_update().populate_existing() if lock else query).all()

    values = sorted(serials.values())
    rows = [row for start in range(0, len(values), _CHUNK) for row in fetch(values[start:start + _CHUNK])]
    out = {serial_key(row.serial_no): row for row in rows}
    if set(out) - set(serials):
        for key, serial in serials.items():
            if key not in out:
                same = fetch([serial])
                if same:
                    out[key] = same[0]
    return out


def prepare(db: Session, doc: StockDoc, lines: list[StockDocLine], actor_id: int, *, lock: bool) -> SerialPlan:
    """Đọc seri của phiếu và tính cảnh báo. `lock=True` (xác nhận): khóa các dòng sổ seri, chèn số chưa có ở trạng thái *Chưa nhập*;
    hai phiếu cùng chèn một số thì ném `IntegrityError` để nơi gọi làm lại. `lock=False` (xem trước): không ghi, không khóa."""
    links = _load_links(db, lines)
    if not links:
        return SerialPlan()
    if int(doc.transfer_kind or 0) == int(TransferKind.SEND):
        #  T1: phiếu gửi hai bước không ghi seri. Lúc lưu đã bỏ rồi; còn sót là phiếu nháp lưu trước khi có luật này.
        if lock:
            delete_for_lines(db, [line.id for line, _ in links])
        return SerialPlan(warnings=[_warn(42, "Phiếu chuyển giữa hai kho vật lý chưa ghi số seri: máy bỏ số seri của phiếu này")])
    wanted: dict[int, dict[str, str]] = {}
    for line, link in links:
        wanted.setdefault(line.product_id, {}).setdefault(serial_key(link.serial_no), link.serial_no)
    codes = {line.product_id: line.product_code for line, _ in links}
    rows: dict[tuple[int, str], StockSerial] = {}
    for product_id in sorted(wanted):
        serials = wanted[product_id]
        found = _read_serials(db, product_id, serials, lock=lock)
        rows.update({(product_id, key): found[key] for key in serials if key in found})
        if not lock:
            continue
        missing = [StockSerial(product_id=product_id, product_code=codes[product_id] or "", serial_no=serials[key], status=_NOT_IN,
                               company_id=doc.company_id, created_by=actor_id, updated_by=actor_id)
                   for key in sorted(serials) if key not in found]
        if missing:
            db.add_all(missing)
            db.flush()
            rows.update({(product_id, serial_key(row.serial_no)): row for row in missing})
    plan = SerialPlan(links=links, rows=rows)
    plan.warnings = _duplicate_warnings(links) + _place_warnings(db, doc, plan)
    return plan


# ── Cảnh báo (luật 41, 42) ───────────────────────────────────────────────────────────────────────────

def _names(serials: list[str]) -> str:
    unique = list(dict.fromkeys(serials))
    if len(unique) <= _SHOWN:
        return ", ".join(unique)
    return f"{', '.join(unique[:_SHOWN])} và {len(unique) - _SHOWN} số khác"


def _duplicate_warnings(links) -> list[Issue]:
    where: dict[tuple[int, str], list[tuple[int, str]]] = {}
    for line, link in links:
        where.setdefault((line.product_id, serial_key(link.serial_no)), []).append((int(line.line_no or 0), link.serial_no))
    groups: dict[tuple[int, ...], list[str]] = {}
    for places in where.values():
        if len(places) > 1:
            groups.setdefault(tuple(no for no, _ in places), []).append(places[0][1])
    out = []
    for numbers, serials in groups.items():
        text = [f"dòng {no}" for no in numbers]
        out.append(_warn(41, f"{_names(serials)} có ở {', '.join(text[:-1])} và {text[-1]}", numbers[-1]))
    return out


def _direction(doc: StockDoc, line: StockDocLine) -> str | None:
    """*in* vào kho, *out* ra khỏi kho, *move* đổi chỗ trong phiếu chuyển; dòng chỉ đổi giá trị, dòng đếm thì không đụng seri."""
    doc_type = int(doc.doc_type)
    if doc_type == int(StockDocType.RECEIPT):
        return "in"
    if doc_type == int(StockDocType.ISSUE):
        return "out"
    if doc_type == int(StockDocType.TRANSFER):
        return "move"
    if line.book_qty is not None:
        return None         # dòng đếm của kiểm kê: ngoài phạm vi seri bản cơ bản (plan 0.5)
    qty = line.qty or 0
    return "in" if qty > 0 else "out" if qty < 0 else None


def _place_warnings(db: Session, doc: StockDoc, plan: SerialPlan) -> list[Issue]:
    """Luật 41 vế *đang trong kho* chỉ cho dòng vào (P3); luật 42 so KHO VẬT LÝ và lô, không so ngăn, tình trạng (N1)."""
    from app.modules.catalog.warehouse_rules import warehouse_labels

    warehouse_ids = {r.warehouse_id for r in plan.rows.values() if r.warehouse_id}
    labels = warehouse_labels(db, warehouse_ids)
    sites = site_ids(db, warehouse_ids | {doc.warehouse_id})
    lot_ids = {r.lot_id for r in plan.rows.values() if r.lot_id} | {ln.lot_id for ln, _ in plan.links if ln.lot_id}
    lots = dict(db.query(StockLot.id, StockLot.lot_no).filter(StockLot.id.in_(lot_ids)).all()) if lot_ids else {}
    #  Gom theo (luật, dòng, vế câu): 5.000 số cùng một lý do ra một câu.
    groups: dict[tuple, list[str]] = {}
    for line, link in plan.links:
        direction = _direction(doc, line)
        if direction is None:
            continue
        row = plan.rows.get((line.product_id, serial_key(link.serial_no)))
        status = int(row.status) if row is not None else _NOT_IN
        tail = masked = ""
        warehouse_id = None
        if status == _IN_STOCK and int(row.company_id or 0) != int(doc.company_id or 0):
            tail = "theo sổ seri đang thuộc pháp nhân khác"
        elif status == _IN_STOCK and (direction == "in" or sites.get(row.warehouse_id) != sites.get(doc.warehouse_id)):
            tail = f"theo sổ seri đang ở {labels.get(row.warehouse_id, 'kho khác')}"
            masked, warehouse_id = "theo sổ seri đang ở một kho khác", row.warehouse_id
            if direction == "in":
                masked = "theo sổ seri đang ở trong kho"
        elif direction == "in":
            continue
        elif status == _NOT_IN:
            tail = "chưa có trong sổ seri"
        elif status == _OUT:
            tail = "theo sổ seri đã ra khỏi kho"
        elif (row.lot_id or None) != (line.lot_id or None):
            have = f"thuộc lô {lots.get(row.lot_id, '')}" if row.lot_id else "không có lô"
            said = f"dòng ghi lô {lots.get(line.lot_id, '')}" if line.lot_id else "dòng không ghi lô"
            tail = f"theo sổ seri {have}, {said}"
        if tail:
            groups.setdefault((41 if direction == "in" else 42, int(line.line_no or 0), tail, masked, warehouse_id),
                              []).append(link.serial_no)
    out = []
    for (rule, line_no, tail, masked, warehouse_id), serials in groups.items():
        names = _names(serials)
        out.append(Issue(rule, WARN, f"{names} {tail}", line_no, warehouse_id, f"{names} {masked}" if masked else ""))
    return out


# ── Ghi sổ seri ──────────────────────────────────────────────────────────────────────────────────────

def _snapshot(row: StockSerial) -> dict:
    return {name: getattr(row, name) for name in SNAPSHOT_FIELDS}


def apply(db: Session, doc: StockDoc, plan: SerialPlan, actor_id: int) -> None:
    """Phiếu thường đã qua mọi luật: chụp trạng thái cũ rồi đổi chỗ đứng từng seri, theo thứ tự dòng."""
    from .posting_service import _line_key

    for line, link in plan.links:
        direction = _direction(doc, line)
        if direction is None:
            continue
        row = plan.rows[(line.product_id, serial_key(link.serial_no))]
        link.serial_id, link.prev_snapshot = row.id, _snapshot(row)
        if direction == "out":
            row.status, row.company_id, row.lot_id = _OUT, doc.company_id, line.lot_id or row.lot_id
            for name in _PLACE:
                setattr(row, name, None)
        else:
            key = _line_key(doc, line, receiving=direction == "move")
            row.status, row.company_id, row.lot_id = _IN_STOCK, key.company_id, key.lot_id
            for name in _PLACE:
                setattr(row, name, getattr(key, name))
        row.last_doc_id, row.last_doc_line_id, row.last_partner_id = doc.id, line.id, doc.partner_id
        row.updated_by = actor_id
    if plan.links:
        db.flush()


# ── Hủy phiếu ────────────────────────────────────────────────────────────────────────────────────────

def copy_links_for_reversal(db: Session, reversal_id: int, actor_id: int) -> None:
    """Phiếu hủy chép dòng nối của phiếu gốc (theo `ref_line_id`) để lịch sử seri thấy lần hủy."""
    lines = dict(db.query(StockDocLine.ref_line_id, StockDocLine.id).filter(StockDocLine.doc_id == reversal_id).all())
    ids = sorted(i for i in lines if i)
    for start in range(0, len(ids), _CHUNK):
        for link in (db.query(StockSerialLine).filter(StockSerialLine.doc_line_id.in_(ids[start:start + _CHUNK]),
                                                      StockSerialLine.serial_id.isnot(None)).order_by(StockSerialLine.id)):
            db.add(StockSerialLine(doc_line_id=lines[link.doc_line_id], serial_no=link.serial_no, serial_id=link.serial_id,
                                   created_by=actor_id, updated_by=actor_id))
    db.flush()


def revert(db: Session, reversal: StockDoc, lines: list[StockDocLine], actor_id: int) -> list[Issue]:
    """Phiếu hủy: seri mà phiếu gốc là phiếu gần nhất thì trả về trước phiếu gốc; seri đã đi tiếp bằng phiếu sau thì giữ chỗ mới,
    trả cảnh báo. Gọi sau khi khóa dòng tồn."""
    ids = sorted({link.serial_id for _, link in _load_links(db, lines) if link.serial_id})
    rows: list[StockSerial] = []
    for start in range(0, len(ids), _CHUNK):
        rows.extend(db.query(StockSerial).filter(StockSerial.id.in_(ids[start:start + _CHUNK]))
                    .order_by(StockSerial.product_id, StockSerial.serial_no).with_for_update().populate_existing().all())
    moved: dict[int, list[str]] = {}
    mine = []
    for row in rows:
        if row.last_doc_id == reversal.reverses_doc_id:
            mine.append(row)
        else:
            moved.setdefault(int(row.last_doc_id or 0), []).append(row.serial_no)
    _unwind(db, mine, actor_id)
    docs = {d.id: d.doc_no or d.code for d in db.query(StockDoc).filter(StockDoc.id.in_(moved)).all()} if moved else {}
    return [_warn(42, f"{_names(serials)} đã đi tiếp bằng {docs.get(doc_id, 'phiếu sau')}, sổ seri giữ chỗ mới")
            for doc_id, serials in moved.items()]


def _unwind(db: Session, rows: list[StockSerial], actor_id: int) -> None:
    """Trả từng seri về ảnh chụp trước phiếu gần nhất, chừng nào phiếu đó còn là phiếu ĐÃ HỦY. Lặp vì một phiếu có thể ghi trùng seri ở
    hai dòng, và phiếu ở giữa có thể đã hủy trước (lúc đó seri đi tiếp nên chưa trả)."""
    pending = rows
    while pending:
        doc_ids = {r.last_doc_id for r in pending if r.last_doc_id}
        cancelled = {i for (i,) in db.query(StockDoc.id).filter(StockDoc.id.in_(doc_ids), StockDoc.status
                                                                 == int(StockDocStatus.CANCELLED)).all()} if doc_ids else set()
        pending = [r for r in pending if r.last_doc_id in cancelled]
        snapshots: dict[tuple[int, int], dict] = {}
        ids = sorted(r.id for r in pending)
        for start in range(0, len(ids), _CHUNK):
            #  Đọc có khóa chia sẻ: thấy ảnh chụp mới nhất, không phải ảnh đọc lúc mở giao dịch (MySQL).
            for link in (db.query(StockSerialLine).filter(StockSerialLine.serial_id.in_(ids[start:start + _CHUNK]),
                                                          StockSerialLine.prev_snapshot.isnot(None)).with_for_update(read=True)):
                snapshots[(link.doc_line_id, link.serial_id)] = link.prev_snapshot
        restored = []
        for row in pending:
            snapshot = snapshots.get((row.last_doc_line_id, row.id))
            if not snapshot:
                continue
            for name in SNAPSHOT_FIELDS:
                setattr(row, name, snapshot.get(name))
            row.updated_by = actor_id
            restored.append(row)
        pending = restored
    db.flush()
