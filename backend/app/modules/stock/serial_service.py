"""Số seri (bao-CR-810): tách chữ dán, sinh dải số, lưu seri của dòng phiếu nháp, tra chỗ đứng cho hộp nhập seri.

Thiết kế `doc/erp/kho/tai-lieu-ky-thuat/08-lo-han-dung-so-seri.md` mục 3.6, 6, 7; hợp đồng API
`doc/erp/kho/plans/261221-lo-han-dung-so-seri/hop-dong-api-seri.md` (mục 1, 3 và các điểm chốt P1..P5, N1..N7 ở mục 8.3).

Seri chỉ CẢNH BÁO, không chặn, không bắt khớp số lượng. Tệp này không ghi `tab_stock_serial` (sổ seri): việc đó thuộc hàm xác
nhận, hủy phiếu (`serial_posting`). Lưu nháp chỉ ghi bảng nối `tab_stock_serial_line` theo `serial_nos` của dòng:
- không gửi `serial_nos` thì giữ nguyên, gửi `[]` thì xóa hết (P4);
- chuẩn hóa như số lô: cắt khoảng trắng hai đầu, giữ hoa thường như gõ; trùng trong một dòng giữ lần đầu, bỏ lặp;
- trần 80 ký tự một số, 5.000 số một dòng, 20.000 số một phiếu (P5): vượt là 422, câu báo có số dòng.
"""
import re
import unicodedata

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.stock_codes import StockSerialStatus, SubWarehouseKind, TransferKind

from .model import StockDocLine, StockSerial, StockSerialLine

MAX_SERIAL_LEN = 80
MAX_SERIALS_PER_LINE = 5000
MAX_SERIALS_PER_DOC = 20000          # cũng là trần một lần nhận ĐMH (P5)
MAX_RANGE = 5000
MAX_PARSE_TEXT = 200 * 1024
#  Một mẩu là chuỗi không chứa dấu tách (08 mục 3.6). Chữ có phẩy, chấm phẩy, tab hay xuống dòng thì chỉ tách theo các dấu đó, giữ
#  khoảng trắng nằm trong số (*SN 001, SN 002* là hai số); không có dấu nào mới tách theo khoảng trắng.
_MARK = re.compile(r"[,;\t\r\n]")
_TOKEN_BY_MARK = re.compile(r"[^,;\t\r\n]+")
_TOKEN_BY_SPACE = re.compile(r"\S+")
_RANGE_MARK = ".."
_TAIL_DIGITS = re.compile(r"^(.*?)(\d+)$")


def _fmt_count(n: int) -> str:
    return f"{n:,}".replace(",", ".")


# ── Chuẩn hóa và so trùng ────────────────────────────────────────────────────────────────────────────

def drop_hidden(value: str) -> str:
    """Bỏ ký tự ẩn (nhóm Unicode `Cf`: khoảng trắng rộng 0, dấu BOM...). Mắt không thấy, `strip()` không cắt, còn MySQL bỏ qua khi so:
    để lại thì hai dạng của một số đụng khóa duy nhất (rà cụm 8, V3)."""
    return value if value.isascii() else "".join(ch for ch in value if unicodedata.category(ch) != "Cf")


def normalize_serial(value) -> str:
    """Bỏ ký tự ẩn, cắt khoảng trắng hai đầu, giữ hoa thường như gõ."""
    return drop_hidden(value or "").strip()


def serial_key(value: str) -> str:
    """Khóa so trùng, gần đúng cách MySQL so cột chữ (`_ci`: không phân biệt hoa thường, không phân biệt dấu). So bằng khóa này
    thì hai số MySQL coi là một không lọt vào cùng một dòng (đụng khóa duy nhất dòng + seri), N5 ở hợp đồng mục 8.2."""
    text = unicodedata.normalize("NFKD", normalize_serial(value).replace("đ", "d").replace("Đ", "D"))
    return "".join(ch for ch in text if not unicodedata.combining(ch)).casefold()


def clean_line_serials(values, where: str) -> list[str]:
    """Danh sách seri của một dòng đã chuẩn hóa: bỏ số rỗng, bỏ lặp (giữ lần đầu), giữ thứ tự gõ. Vượt trần: 422."""
    out: list[str] = []
    seen: set[str] = set()
    for raw in values or []:
        serial = normalize_serial(raw)
        if not serial:
            continue
        if len(serial) > MAX_SERIAL_LEN:
            raise HTTPException(422, f"{where}: số seri {serial[:20]}... dài quá {MAX_SERIAL_LEN} ký tự")
        key = serial_key(serial)
        if key in seen:
            continue
        seen.add(key)
        out.append(serial)
    if len(out) > MAX_SERIALS_PER_LINE:
        raise HTTPException(422, f"{where}: quá {_fmt_count(MAX_SERIALS_PER_LINE)} số seri ({_fmt_count(len(out))} số)")
    return out


# ── Tách chữ dán, sinh dải số ────────────────────────────────────────────────────────────────────────

def expand_range(start: str, end: str) -> tuple[list[str], str | None]:
    """Dải `SN-24001` đến `SN-24005`: giữ phần chữ và số chữ số của số đầu. Trả (các số, câu lỗi hoặc None)."""
    start, end = normalize_serial(start), normalize_serial(end)
    head, tail = _TAIL_DIGITS.match(start), _TAIL_DIGITS.match(end)
    if not start or not end:
        return [], "Dải số cần cả số đầu và số cuối"
    if head is None or tail is None:
        return [], f"{start} và {end} phải kết thúc bằng chữ số để sinh dải"
    if serial_key(head.group(1)) != serial_key(tail.group(1)):
        return [], f"{start} và {end} khác phần chữ"
    first, last = int(head.group(2)), int(tail.group(2))
    if last < first:
        return [], f"Số cuối {end} nhỏ hơn số đầu {start}"
    count = last - first + 1
    if count > MAX_RANGE:
        return [], f"Dải {start} đến {end} có {_fmt_count(count)} số, quá {_fmt_count(MAX_RANGE)} số"
    prefix, width = head.group(1), len(head.group(2))
    return [f"{prefix}{n:0{width}d}" for n in range(first, last + 1)], None


RANGES_SHOWN = 3     # dải gọn: số dải trả về tối đa, còn lại đếm (plan 261223 bản 0.4, R6)


def compact_ranges(serials, limit: int = RANGES_SHOWN) -> dict:
    """Gộp các số liền nhau thành dải gọn cho cột *Có seri* (S3) và cột *Số seri* của bảng phiếu (S5).

    Liền nhau như `expand_range`: cùng phần chữ (so `serial_key`), đuôi số tăng đúng 1 và viết theo số chữ số của số đầu dải (*IT009*
    rồi *IT010*; *SN-9* rồi *SN-10*). Số không có đuôi số đứng một mình. Xếp theo phần chữ rồi theo giá trị đuôi số; trả tối đa
    `limit` dải đầu đã viết sẵn (*IT004 → IT010*, một số thì chỉ số đó): `{"ranges": [...], "more": số seri không nằm trong các
    dải đã trả}` (tên khóa Agent 2 chốt 23/12/2026)."""
    parsed = []
    for serial in serials:
        match = _TAIL_DIGITS.match(serial)
        if match is None:
            parsed.append((serial_key(serial), -1, serial, "", 0))
        else:
            parsed.append((serial_key(match.group(1)), int(match.group(2)), serial, match.group(1), len(match.group(2))))
    parsed.sort(key=lambda p: (p[0], p[1], serial_key(p[2])))
    runs: list[dict] = []
    for key, number, serial, prefix, _width in parsed:
        run = runs[-1] if runs else None
        if (run is not None and number >= 0 and run["key"] == key and run["number"] + 1 == number
                and serial_key(f"{run['prefix']}{number:0{run['width']}d}") == serial_key(serial)):
            run.update(last=serial, number=number, count=run["count"] + 1)
        else:
            runs.append({"key": key, "number": number, "prefix": prefix, "width": _width, "first": serial, "last": serial,
                         "count": 1})
    shown = runs[:limit]
    return {"ranges": [r["first"] if r["count"] == 1 else f"{r['first']} → {r['last']}" for r in shown],
            "more": len(parsed) - sum(r["count"] for r in shown)}


def _cut_note(limit: int) -> str:
    return f"Danh sách quá {_fmt_count(limit)} số, chỉ lấy {_fmt_count(limit)} số đầu"


def split_text(text: str, limit: int | None = None) -> tuple[list[str], list[str]]:
    """Tách chữ dán thành các số (mẩu `A..B` là một dải). Trả (các số theo thứ tự, câu lỗi). Mẩu dài quá 80 ký tự bị bỏ.

    `limit`: đủ số thì DỪNG, không sinh tiếp dải sau (rà K1: 200 KB toàn dải 5.000 số là gần 79 triệu chuỗi); kết quả có thể
    vượt `limit` tối đa một dải, nơi gọi tự cắt."""
    serials: list[str] = []
    errors: list[str] = []
    text = normalize_serial(text)
    for match in (_TOKEN_BY_MARK if _MARK.search(text) else _TOKEN_BY_SPACE).finditer(text):
        if limit is not None and len(serials) >= limit:
            errors.append(_cut_note(limit))
            break
        token = match.group(0).strip()
        if not token:
            continue
        if _RANGE_MARK in token:
            start, _, end = token.partition(_RANGE_MARK)
            part, error = expand_range(start, end.lstrip("."))
            if error:
                errors.append(error)
            serials.extend(part)
            continue
        if len(token) > MAX_SERIAL_LEN:
            errors.append(f"Số seri {token[:20]}... dài quá {MAX_SERIAL_LEN} ký tự, đã bỏ")
            continue
        serials.append(token)
    return serials, errors


def parse(db: Session, user, *, product_id: int | None, text: str | None, range_from: str | None,
          range_to: str | None) -> dict:
    """Thân của `POST /api/stock/serials/parse` (hợp đồng mục 3). Lỗi không chặn: phần hợp lệ vẫn trả về."""
    limit = MAX_SERIALS_PER_LINE
    serials, errors = split_text(text or "", limit)
    cut = bool(errors) and errors[-1] == _cut_note(limit)
    if (range_from or range_to) and len(serials) < limit:
        part, error = expand_range(range_from or "", range_to or "")
        if error:
            errors.append(error)
        serials.extend(part)
    elif range_from or range_to:
        cut = True          # đã đủ số từ chữ dán: không sinh dải số đầu, số cuối
    if len(serials) > limit:
        cut = True
        serials = serials[:limit]
    if cut and _cut_note(limit) not in errors:
        errors.append(_cut_note(limit))
    counts: dict[str, int] = {}
    for serial in serials:
        key = serial_key(serial)
        counts[key] = counts.get(key, 0) + 1
    ledger = _ledger_rows(db, user, product_id, serials) if product_id and serials else {}
    items = []
    for serial in serials:
        key = serial_key(serial)
        row = ledger.get(key)
        items.append({"serial_no": serial, "duplicate": counts[key] > 1,
                      "location": row["location"] if row else None, "status": row["status"] if row else None})
    return {"serial_nos": serials, "items": items, "errors": errors}


def _ledger_rows(db: Session, user, product_id: int, serials: list[str]) -> dict[str, dict]:
    """Trạng thái trong sổ seri của các số (khóa `serial_key`). Chỗ đứng chỉ điền khi seri đang Trong kho và người gọi có
    `stock.read` phủ dòng đó (cùng điều kiện phạm vi với dòng tồn); trạng thái *Chưa nhập* coi như chưa có trong sổ (N7)."""
    from app.core.auth import get_perm_profile, user_has_permission
    from app.core.scoping import scope_condition

    wanted = {serial_key(s) for s in serials}
    rows = []
    unique = list(dict.fromkeys(serials))
    for start in range(0, len(unique), 500):
        chunk = unique[start:start + 500]
        rows.extend(db.query(StockSerial).filter(StockSerial.product_id == product_id, StockSerial.serial_no.in_(chunk)).all())
    visible: set[int] = set()
    in_stock = [r for r in rows if int(r.status) == int(StockSerialStatus.IN_STOCK) and r.warehouse_id]
    if in_stock and user_has_permission(db, user, "stock", "read"):
        query = db.query(StockSerial.id).filter(StockSerial.id.in_([r.id for r in in_stock]))
        cond = scope_condition(StockSerial, "stock", user, get_perm_profile(db, user), "read")
        if cond is not None:
            query = query.filter(cond)
        visible = {row[0] for row in query.all()}
    names = location_names(db, {r.warehouse_id for r in in_stock if r.id in visible})
    out: dict[str, dict] = {}
    for r in rows:
        key = serial_key(r.serial_no)
        if key not in wanted or int(r.status) == int(StockSerialStatus.NOT_IN):
            continue
        out[key] = {"status": int(r.status), "location": names.get(r.warehouse_id) if r.id in visible else None}
    return out


def location_names(db: Session, warehouse_ids) -> dict[int, str]:
    """Tên chỗ đứng: ngăn Dùng được ghi tên kho vật lý; ngăn khác ghi tên kho vật lý kèm tên ngăn; kho không có kho cha ghi tên
    của nó."""
    from app.modules.catalog.model import Warehouse

    ids = {i for i in warehouse_ids if i}
    if not ids:
        return {}
    rows = {w.id: w for w in db.query(Warehouse).filter(Warehouse.id.in_(ids)).all()}
    parent_ids = {w.parent_id for w in rows.values() if w.parent_id}
    parents = {w.id: w for w in db.query(Warehouse).filter(Warehouse.id.in_(parent_ids)).all()} if parent_ids else {}
    out = {}
    for wid, w in rows.items():
        parent = parents.get(w.parent_id)
        if parent is None:
            out[wid] = w.name
        elif int(w.sub_kind or 0) == int(SubWarehouseKind.USABLE):
            out[wid] = parent.name
        else:
            out[wid] = f"{parent.name}, {w.name}"
    return out


# ── Lô theo sổ seri, ghi chú lúc lưu ─────────────────────────────────────────────────────────────────

def site_ids(db: Session, warehouse_ids) -> dict[int, int]:
    """Kho -> kho vật lý chứa nó; kho cũ chưa xếp ba cấp là chính nó."""
    from app.modules.catalog.model import Warehouse

    from .warehouse_tree import parent_site

    out = {}
    for wid in {i for i in warehouse_ids if i}:
        site = parent_site(db, db.get(Warehouse, wid))
        out[wid] = site.id if site is not None else wid
    return out


def lots_in_ledger(db: Session, doc, product_id: int, serials: list[str]) -> dict[str, int | None]:
    """Lô theo sổ seri (khóa `serial_key`) của các số đang *Trong kho* ở đúng pháp nhân và kho vật lý của phiếu. Số ở nơi khác, đã ra
    khỏi kho, chưa có trong sổ thì vắng mặt: lô của nó không nói gì về hàng ở kho này (luật 42 cảnh báo lúc xác nhận)."""
    rows = []
    for start in range(0, len(serials), 500):
        rows.extend(db.query(StockSerial).filter(StockSerial.product_id == product_id,
                                                 StockSerial.serial_no.in_(serials[start:start + 500]),
                                                 StockSerial.status == int(StockSerialStatus.IN_STOCK),
                                                 StockSerial.company_id == doc.company_id).all())
    sites = site_ids(db, {r.warehouse_id for r in rows} | {doc.warehouse_id})
    return {serial_key(r.serial_no): r.lot_id for r in rows if sites.get(r.warehouse_id) == sites.get(doc.warehouse_id)}


def add_save_warning(doc, text: str) -> None:
    """Ghi chú không chặn của lần lưu nháp; đường tạo, sửa phiếu trả ở `save_warnings`. Chỉ ở bộ nhớ, không lưu DB."""
    notes = list(getattr(doc, "save_warnings", None) or [])
    if text not in notes:
        notes.append(text)
    doc.save_warnings = notes


def drop_transit_serials(db: Session, doc) -> None:
    """T1 (A1 chốt 22/12): phiếu gửi của chuyển hai bước không ghi seri. Phiếu có thể thành hai bước lúc lưu (luật 33) nên giao diện
    không chặn hết được: máy bỏ seri và ghi chú, không chặn."""
    if int(doc.transfer_kind or 0) != int(TransferKind.SEND):
        return
    lines = dict(db.query(StockDocLine.id, StockDocLine.line_no).filter(StockDocLine.doc_id == doc.id).all())
    dropped = line_ids_with_serials(db, lines)
    if not dropped:
        return
    delete_for_lines(db, dropped)
    numbers = ", ".join(str(n) for n in sorted(lines[i] for i in dropped))
    add_save_warning(doc, f"Chuyển giữa hai kho vật lý đi hai bước chưa ghi số seri: đã bỏ số seri của dòng {numbers}")


# ── Seri của dòng phiếu nháp ─────────────────────────────────────────────────────────────────────────

def serials_by_line(db: Session, line_ids) -> dict[int, list[str]]:
    """Seri của từng dòng, theo thứ tự đã lưu."""
    ids = sorted({i for i in line_ids if i})
    out: dict[int, list[str]] = {}
    for start in range(0, len(ids), 1000):
        rows = (db.query(StockSerialLine.doc_line_id, StockSerialLine.serial_no)
                .filter(StockSerialLine.doc_line_id.in_(ids[start:start + 1000]))
                .order_by(StockSerialLine.doc_line_id, StockSerialLine.id).all())
        for line_id, serial in rows:
            out.setdefault(line_id, []).append(serial)
    return out


def moved_on_serials(db: Session, doc_id: int) -> set[str]:
    """Khóa (`serial_key`) của các seri trong phiếu đã xác nhận mà nay đã đi tiếp bằng phiếu khác. *Sửa số nhận* không chép các số này
    sang lần ghi mới: chép thì hàng đã xuất lại hiện *Trong kho*."""
    return {serial_key(serial) for (serial,) in db.query(StockSerialLine.serial_no)
            .join(StockDocLine, StockDocLine.id == StockSerialLine.doc_line_id)
            .join(StockSerial, StockSerial.id == StockSerialLine.serial_id)
            .filter(StockDocLine.doc_id == doc_id, StockSerial.last_doc_id != doc_id)}


def line_ids_with_serials(db: Session, line_ids) -> set[int]:
    ids = sorted({i for i in line_ids if i})
    if not ids:
        return set()
    return {row[0] for row in db.query(StockSerialLine.doc_line_id).filter(StockSerialLine.doc_line_id.in_(ids)).distinct()}


def delete_for_lines(db: Session, line_ids) -> None:
    """Gỡ seri của các dòng sắp xóa (MySQL tự xóa theo khóa ngoài; gỡ tay để mọi cơ sở dữ liệu như nhau)."""
    ids = sorted({i for i in line_ids if i})
    if ids:
        db.query(StockSerialLine).filter(StockSerialLine.doc_line_id.in_(ids)).delete(synchronize_session=False)


def save_line_serials(db: Session, line: StockDocLine, serials: list[str], actor_id: int) -> None:
    """Thay cả bộ seri của một dòng nháp (đã chuẩn hóa bằng `clean_line_serials`). Dòng phải đã có id."""
    delete_for_lines(db, [line.id])
    db.add_all([StockSerialLine(doc_line_id=line.id, serial_no=serial, created_by=actor_id, updated_by=actor_id)
                for serial in serials])


def check_doc_total(db: Session, doc_id: int) -> None:
    """Trần 20.000 số seri một phiếu (P5): đếm sau khi lưu, vượt là 422 (nơi gọi cuộn giao dịch)."""
    total = (db.query(func.count(StockSerialLine.id)).join(StockDocLine, StockDocLine.id == StockSerialLine.doc_line_id)
             .filter(StockDocLine.doc_id == doc_id).scalar() or 0)
    if total > MAX_SERIALS_PER_DOC:
        raise HTTPException(422, f"Phiếu có {_fmt_count(total)} số seri, quá {_fmt_count(MAX_SERIALS_PER_DOC)} số một phiếu")
