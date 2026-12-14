"""Nạp sheet *Data VTBB* của DRIVE ĐẦU VÀO SX vào danh mục mã hàng + thuộc tính (QLSX 261128 P1 mục 1.8).

Đọc THẲNG tệp gốc của phòng Sản xuất (không qua tệp mẫu): sheet có bốn khối đặt cạnh nhau, dòng tiêu đề ở hàng 4, dữ liệu từ hàng
5 (dòng có STT "VD" là dòng ví dụ, bỏ qua).

**Tìm cột theo TIÊU ĐỀ, không theo chữ cái cột** (sửa 30/11/2026): mỗi khối bắt đầu ở một cột tiêu đề *STT* và kéo tới trước cột
*STT* kế tiếp; khối nào là khối nào nhận theo tên khối ở hàng 1 (chai / túi, nhãn / thùng / khác), không có tên khối thì theo thứ
tự trái sang phải. Trong khối, mỗi cột nhận theo tiêu đề hàng 4 (`COLUMNS`). Phòng SX chèn, đổi chỗ hay thêm cột (vd *Thể tích*,
*Đơn vị thể tích*) thì bộ nạp vẫn đọc đúng; cột không nhận ra tiêu đề thì bỏ qua. Nhật ký lô ghi mỗi khối đã đọc những cột nào.

**Thể tích** (cột *Thể tích*, *Dung tích* hoặc *Thể tích/ trọng lượng*): ô ghi liền đơn vị như `500ml`, `1kg`, `1 lít` thì tách
thành số + *Đơn vị thể tích* (đơn vị tách ra chỉ dùng khi cột *Đơn vị thể tích* để trống hoặc không có). Ô ghi khoảng
`450ml-500ml` thì lấy số lớn nhất và ghi nhật ký *cần rà soát*.

Luật (câu E3, E4 chốt 30/11/2026):
- Mã ĐÃ CÓ trên ERP: **giữ tên ERP**; chỉ điền thuộc tính và các ô Mã HH / Tên pháp lý / Tên trên hóa đơn / Thông số / ĐVT khi ô đó
  trên ERP đang TRỐNG. Ô lệch giữa sheet và ERP, giá trị không có trong danh sách chọn, thuộc tính bắt buộc còn thiếu: ghi nhật
  ký mức *cần rà soát* để QLDL xem, không ghi đè.
- Mã CHƯA CÓ: tạo khi xác định được loại mã theo tiền tố và **đủ thuộc tính bắt buộc** của loại; thiếu thì báo lỗi dòng, không
  tạo.
- Chỉ ghi thuộc tính THUỘC bộ thuộc tính của loại mã; cột của sheet không thuộc loại thì bỏ qua.
- Hoàn tác: mã tạo mới thì xóa (từ chối cả lượt nếu mã đã có chứng từ dùng); mã cũ thì xóa đúng các giá trị lô này đã điền và trả
  các ô sản phẩm về trống.
"""
import json
import re
import unicodedata

from sqlalchemy.orm import Session

from app.core.item_master_codes import AttributeDataType as T

SHEET = "Data VTBB"
TITLE_ROW = 1
HEADER_ROW = 4
DATA_START = 5
MAX_ROWS = 20000

#  Bốn khối. Khi nhận tên khối ở hàng 1 thì xét theo đúng thứ tự danh sách này (tên khối *VTBB khác* có chữ "túi", "nhãn" nên
#  phải xét trước khối túi / nhãn). `order` = vị trí trái sang phải, dùng khi sheet không có tên khối.
BLOCK_SPECS = [
    {"key": "khac", "label": "VTBB khác", "title_words": ("khac",), "order": 3},
    {"key": "thung", "label": "Thùng, hộp", "title_words": ("thung",), "order": 2},
    {"key": "chai", "label": "Chai, nắp, xô, can, cốc", "title_words": ("chai",), "order": 0},
    {"key": "nhan", "label": "Túi, nhãn", "title_words": ("tui", "nhan"), "order": 1},
]

#  Cột nhận theo tiêu đề hàng 4 (đã bỏ dấu, chữ thường, gộp khoảng trắng). Tiêu đề khớp khi BẰNG bí danh hoặc BẮT ĐẦU bằng bí
#  danh rồi tới một ký tự không phải chữ / số; bí danh mở đầu "=" thì phải bằng hẳn. Mỗi cột chỉ gán cho một đích, xét theo thứ
#  tự danh sách (đích cụ thể đứng trước đích chung, vd *Tên pháp lý* trước *Tên*).
#  Đích: ("core", stt | code | name | unit) · ("field", thuộc tính model Product) · ("attr", các mã thuộc tính, lấy mã đầu tiên
#  có trong bộ thuộc tính của loại).
COLUMNS = [
    (("core", "stt"), ("=stt",)),
    (("core", "code"), ("ma vtbb",)),
    (("field", "hh_code"), ("ma hh",)),
    (("field", "legal_name"), ("ten phap ly",)),
    (("field", "invoice_name"), ("ten tren hoa don",)),
    (("attr", ("ncc_gc_nhan",)), ("ten ncc gc",)),
    (("core", "name"), ("ten vat tu", "ten thung", "=ten")),
    (("attr", ("don_vi_the_tich",)), ("don vi the tich",)),
    (("core", "unit"), ("don vi tinh",)),
    (("field", "specs"), ("thong so ky thuat",)),
    (("attr", ("the_tich",)), ("the tich", "dung tich")),
    (("attr", ("chat_lieu",)), ("chat lieu",)),
    (("attr", ("hinh_dang",)), ("hinh dang",)),
    (("attr", ("trong_luong",)), ("trong luong",)),
    (("attr", ("co_chai",)), ("co chai",)),
    (("attr", ("mau",)), ("mau sac", "mau chinh", "=mau")),
    (("attr", ("nhan_dien_rieng",)), ("nhan dien rieng",)),
    (("attr", ("kich_thuoc_nhan",)), ("kich thuoc nhan",)),
    (("attr", ("kich_thuoc_phu_bi",)), ("kich thuoc phu bi",)),
    (("attr", ("kich_thuoc_lot_long",)), ("kich thuoc lot long",)),
    (("attr", ("thuong_hieu",)), ("khach hang / thuong hieu", "khach hang/thuong hieu", "thuong hieu")),
    (("attr", ("quy_cach_sp", "quy_cach_hop")), ("quy cach san pham",)),
    (("attr", ("so_lop",)), ("so lop",)),
    (("attr", ("can_mang",)), ("can mang",)),
]
FIELD_LABEL = {"hh_code": "Mã HH", "legal_name": "Tên pháp lý", "invoice_name": "Tên trên hóa đơn", "specs": "Thông số",
               "unit": "Đơn vị tính"}
_NUM = re.compile(r"-?\d+(?:[.,]\d+)?")
#  Đơn vị thể tích viết tay -> giá trị trong danh sách chọn (g, kg, L, ml).
_UNIT_ALIAS = {"ml": "ml", "cc": "ml", "l": "L", "lit": "L", "kg": "kg", "g": "g", "gr": "g", "gram": "g"}
_UNIT_RE = re.compile(r"\d\s*(ml|cc|lit|l|kg|gram|gr|g)\b")


def _fold(value) -> str:
    s = unicodedata.normalize("NFD", str(value or "").strip().lower()).replace("đ", "d")
    return " ".join("".join(c for c in s if unicodedata.category(c) != "Mn").split())


def _text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return str(value).strip()


def _prefix(code: str) -> str:
    m = re.match(r"^[^\d]+", code.upper())
    return m.group(0) if m else ""


def _letter(idx: int) -> str:
    from openpyxl.utils import get_column_letter
    return get_column_letter(idx + 1)


def _header_matches(header: str, alias: str) -> bool:
    if alias.startswith("="):
        return header == alias[1:]
    return header == alias or (header.startswith(alias) and not header[len(alias)].isalnum())


def _row_values(ws, row_no: int) -> list:
    return list(next(ws.iter_rows(min_row=row_no, max_row=row_no, values_only=True), ()))


def locate_blocks(ws) -> tuple[list[dict], list[str]]:
    """Dò bố cục sheet theo tiêu đề: trả (các khối đã nhận, nhãn các khối không tìm thấy). Chỉ số cột đếm từ 0."""
    folded = [_fold(h) for h in _row_values(ws, HEADER_ROW)]
    title = _row_values(ws, TITLE_ROW)
    starts = [i for i, h in enumerate(folded) if h == "stt"]
    ranges = [(s, starts[k + 1] if k + 1 < len(starts) else len(folded)) for k, s in enumerate(starts)]

    taken: dict[str, tuple[int, int]] = {}
    for lo, hi in ranges:
        name = " ".join(_fold(t) for t in title[lo:hi] if t)
        spec = next((sp for sp in BLOCK_SPECS if sp["key"] not in taken
                     and any(re.search(rf"\b{w}\b", name) for w in sp["title_words"])), None)
        if spec:
            taken[spec["key"]] = (lo, hi)
    # Khối không nhận được qua tên (sheet bỏ tên khối, hoặc tên nằm lệch ra ngoài cột STT): ghép phần còn lại theo thứ tự trái
    # sang phải, chỉ khi số khối còn thiếu bằng số vùng còn trống.
    free = [rg for rg in ranges if rg not in taken.values()]
    left = sorted((sp for sp in BLOCK_SPECS if sp["key"] not in taken), key=lambda x: x["order"])
    if left and len(free) == len(left):
        taken.update({sp["key"]: rg for sp, rg in zip(left, free)})

    blocks, missing = [], []
    for sp in sorted(BLOCK_SPECS, key=lambda x: x["order"]):
        if sp["key"] not in taken:
            missing.append(sp["label"])
            continue
        lo, hi = taken[sp["key"]]
        b = {"key": sp["key"], "label": sp["label"], "stt": None, "code": None, "name": None, "unit": None,
             "attrs": [], "fields": []}
        used: set[int] = set()
        for (kind, target), aliases in COLUMNS:
            idx = next((i for i in range(lo, hi) if i not in used and folded[i]
                        and any(_header_matches(folded[i], a) for a in aliases)), None)
            if idx is None:
                continue
            used.add(idx)
            if kind == "core":
                b[target] = idx
            elif kind == "field":
                b["fields"].append((target, idx))
            else:
                b["attrs"].append((target, idx))
        if b["code"] is None:
            missing.append(sp["label"])
            continue
        blocks.append(b)
    return blocks, missing


def describe_block(b: dict, head: list) -> str:
    """Một dòng nhật ký: khối đọc những cột nào (để phòng SX kiểm cột mới thêm đã được nhận)."""
    cols = [b["code"], b["name"], b["unit"], *(i for _, i in b["fields"]), *(i for _, i in b["attrs"])]
    names = [f"{_letter(i)} {(_text(head[i]).splitlines() or [''])[0].strip()}" for i in cols if i is not None]
    return f"Khối {b['label']}: đọc {len(names)} cột — " + "; ".join(names)


def precheck(wb) -> None:
    """Chặn ngay lúc tải lên nếu không phải tệp DRIVE ĐẦU VÀO SX: phải có sheet Data VTBB và đủ bốn khối có cột *Mã VTBB*."""
    from .catalog_import import ImportValidationError

    if SHEET not in wb.sheetnames:
        raise ImportValidationError(f"Tệp không có sheet '{SHEET}' — chọn tệp DRIVE ĐẦU VÀO SX của phòng Sản xuất.")
    _, missing = locate_blocks(wb[SHEET])
    if missing:
        raise ImportValidationError(
            f"Sheet '{SHEET}' khác bố cục đã biết (hàng {HEADER_ROW} không tìm thấy cột STT và Mã VTBB của khối: "
            f"{', '.join(missing)}) — báo DX Team trước khi nạp.")


def split_volume(raw) -> tuple[str, str, str]:
    """Ô thể tích -> (số, đơn vị, ghi chú). `500ml` -> ('500', 'ml', ''); `450ml-500ml` -> ('500', 'ml', 'ô ghi khoảng ...')."""
    text = _text(raw)
    nums = [float(n.replace(",", ".")) for n in _NUM.findall(text)]
    if not nums:
        return "", "", ""
    units = _UNIT_RE.findall(_fold(text))
    unit = _UNIT_ALIAS.get(units[-1], "") if units else ""
    top = max(abs(n) for n in nums)
    value = str(int(top)) if top.is_integer() else str(top)
    note = f"ô ghi khoảng '{text}', lấy {value}" if len(set(nums)) > 1 else ""
    return value, unit, note


class _Ctx:
    """Danh mục nạp sẵn một lần cho cả lô."""

    def __init__(self, db: Session):
        from app.modules.item_master import service as im
        from app.modules.item_master.model import ItemCodeType
        from app.modules.product.model import Product

        self.types = {t.code.upper(): t for t in db.query(ItemCodeType).all()}
        self.type_defs: dict[int, list[dict]] = {}
        for t in self.types.values():
            self.type_defs[t.id] = im.list_type_attributes(db, t.id)
        self.products = {p.code.upper(): p for p in db.query(Product).all()}


def _convert(defn: dict, raw) -> tuple[tuple | None, str]:
    """Giá trị ô sheet -> (value_text, value_num, value_option_id) theo kiểu thuộc tính; (None, lý do) khi không đổi được."""
    from fastapi import HTTPException

    from app.modules.item_master.service import _normalize

    text = _text(raw)
    dtype = defn["data_type"]
    try:
        if dtype == T.SELECT:
            opt = next((o for o in defn["options"]
                        if _fold(o["value"]) == _fold(text) or (o["short_code"] and _fold(o["short_code"]) == _fold(text))),
                       None)
            if opt is None:
                return None, f"'{text}' không có trong danh sách chọn"
            return _normalize(defn, opt["id"]), ""
        if dtype == T.NUMBER:
            m = _NUM.search(text)
            if not m:
                return None, f"'{text}' không đọc được thành số"
            return _normalize(defn, m.group(0)), ""
        if dtype == T.BOOL:
            return _normalize(defn, not _fold(text).startswith("khong")), ""
        return _normalize(defn, text[:255]), ""
    except HTTPException as e:
        return None, str(e.detail)


def run(db: Session, batch, wb, apply: bool) -> None:
    from app.modules.item_master.model import ProductAttribute
    from app.modules.item_master.service import ensure_can_create
    from app.modules.product.model import Product

    from .catalog_import import ImportValidationError, _persist
    from .model import LogLevel

    precheck(wb)
    ws = wb[SHEET]
    blocks, _ = locate_blocks(ws)
    ctx = _Ctx(db)
    counts = {"created": 0, "updated": 0, "deleted": 0, "skipped": 0, "warning": 0, "review": 0, "error": 0}
    logs: list[dict] = []
    changes: list[dict] = []
    seen: dict[str, int] = {}
    user = batch.created_by or 0

    def log(row_no, level, category, message, code=""):
        logs.append({"sheet": SHEET, "row_no": row_no, "level": int(level), "category": category, "message": message,
                     "ref_key": code, "target_code": code})
        key = {LogLevel.WARNING: "warning", LogLevel.REVIEW: "review", LogLevel.ERROR: "error"}.get(level)
        if key:
            counts[key] += 1

    head = _row_values(ws, HEADER_ROW)
    for b in blocks:
        log(HEADER_ROW, LogLevel.INFO, "layout", describe_block(b, head))

    rows = list(ws.iter_rows(min_row=DATA_START, values_only=True))
    total = 0
    for offset, row in enumerate(rows):
        r = DATA_START + offset

        def cell(idx, _row=row):
            return _row[idx] if idx is not None and idx < len(_row) else None

        for b in blocks:
            code = _text(cell(b["code"]))
            if not code or _fold(cell(b["stt"])) == "vd":
                continue
            total += 1
            if total > MAX_ROWS:
                raise ImportValidationError(f"Sheet có hơn {MAX_ROWS} mã — tách tệp trước khi nạp.")
            key = code.upper()
            if key in seen:
                log(r, LogLevel.WARNING, "duplicate_in_file", f"Mã {code} đã gặp ở hàng {seen[key]} — bỏ qua lần này", code)
                counts["skipped"] += 1
                continue
            seen[key] = r
            _apply_row(db, ctx, b, r, code, cell, log, counts, changes, user, Product, ProductAttribute, ensure_can_create)

    if apply:
        db.commit()
    else:
        db.rollback()
    _persist(db, batch, counts, logs, changes if apply else [], total, SHEET)


def _read_attr_cells(b, cell, defs, code, r, log) -> list[tuple[tuple, object]]:
    """Giá trị thô của các cột thuộc tính trong khối; tách *Thể tích* ghi liền đơn vị thành số + *Đơn vị thể tích*."""
    from .model import LogLevel

    pairs = [(codes, cell(idx)) for codes, idx in b["attrs"]]
    if "the_tich" not in defs:
        return pairs
    vol_unit = ""
    for k, (codes, raw) in enumerate(pairs):
        if "the_tich" in codes and _text(raw):
            num, vol_unit, note = split_volume(raw)
            if note:
                log(r, LogLevel.REVIEW, "attribute_value", f"{code}: {defs['the_tich']['name']} {note}", code)
            if num:
                pairs[k] = (codes, num)
    k_unit = next((k for k, (codes, _) in enumerate(pairs) if "don_vi_the_tich" in codes), None)
    if k_unit is None:
        if vol_unit:
            pairs.append((("don_vi_the_tich",), vol_unit))
        return pairs
    codes, raw = pairs[k_unit]
    pairs[k_unit] = (codes, _UNIT_ALIAS.get(_fold(raw), _text(raw)) if _text(raw) else vol_unit)
    return pairs


def _apply_row(db, ctx, b, r, code, cell, log, counts, changes, user, Product, ProductAttribute, ensure_can_create):
    from fastapi import HTTPException

    from .model import LogLevel

    product = ctx.products.get(code.upper())
    is_new = product is None
    sheet_name = _text(cell(b["name"]))[:255]
    ct = ctx.types.get(_prefix(code)) if is_new else next(
        (t for t in ctx.types.values() if t.id == product.code_type_id), None)
    defs = {d["code"]: d for d in ctx.type_defs.get(ct.id, [])} if ct else {}

    # Giá trị thuộc tính đọc được từ sheet, chỉ thuộc tính có trong bộ của loại mã.
    wanted: dict[int, tuple] = {}
    for codes, raw in _read_attr_cells(b, cell, defs, code, r, log):
        if _text(raw) == "":
            continue
        defn = next((defs[c] for c in codes if c in defs), None)
        if defn is None:
            continue
        val, why = _convert(defn, raw)
        if val is None:
            log(r, LogLevel.REVIEW, "attribute_value", f"{code}: {defn['name']} {why} — chưa ghi", code)
            continue
        wanted[defn["attribute_id"]] = val
    field_vals = {attr: _text(cell(idx))[:255] for attr, idx in b["fields"] if _text(cell(idx))}
    unit = _text(cell(b["unit"]))[:25]

    if is_new:
        if ct is None:
            log(r, LogLevel.ERROR, "no_code_type", f"{code}: không xác định được loại mã theo tiền tố — chưa tạo", code)
            counts["skipped"] += 1
            return
        missing = [d["name"] for d in defs.values() if d["is_required"] and d["attribute_id"] not in wanted]
        if missing:
            log(r, LogLevel.ERROR, "missing_required", f"{code}: thiếu thuộc tính bắt buộc {', '.join(missing)} — chưa tạo",
                code)
            counts["skipped"] += 1
            return
        if not sheet_name:
            log(r, LogLevel.ERROR, "missing_required", f"{code}: thiếu tên vật tư — chưa tạo", code)
            counts["skipped"] += 1
            return
        try:
            ensure_can_create(ct)
        except HTTPException as e:
            log(r, LogLevel.ERROR, "code_type_closed", f"{code}: {e.detail}", code)
            counts["skipped"] += 1
            return
        product = Product(code=code, name=sheet_name, unit=unit, code_type_id=ct.id, created_by=user, updated_by=user,
                          **field_vals)
        db.add(product)
        db.flush()
        ctx.products[code.upper()] = product
        for aid, (text, num, oid) in wanted.items():
            db.add(ProductAttribute(product_id=product.id, attribute_id=aid, value_text=text, value_num=num,
                                    value_option_id=oid, created_by=user, updated_by=user))
        db.flush()
        counts["created"] += 1
        changes.append({"target_id": product.id, "was_new": True, "snapshot": ""})
        log(r, LogLevel.INFO, "created", f"Tạo mã {code} ({ct.code}) kèm {len(wanted)} thuộc tính", code)
        return

    # Mã đã có: giữ tên ERP, chỉ lấp ô trống.
    if sheet_name and _fold(sheet_name) != _fold(product.name):
        log(r, LogLevel.REVIEW, "name_mismatch", f"{code}: tên ERP '{product.name}' khác tên sheet '{sheet_name}' — giữ tên ERP",
            code)
    if unit:
        field_vals["unit"] = unit
    filled_fields = {}
    for attr, val in field_vals.items():
        cur = getattr(product, attr) or ""
        if not cur:
            filled_fields[attr] = cur
            setattr(product, attr, val)
        elif _fold(cur) != _fold(val):
            log(r, LogLevel.REVIEW, "value_mismatch",
                f"{code}: {FIELD_LABEL[attr]} ERP '{cur}' khác sheet '{val}' — giữ ERP", code)
    if ct is None:
        if wanted or any(_text(cell(idx)) for _, idx in b["attrs"]):
            log(r, LogLevel.REVIEW, "no_code_type", f"{code}: mã chưa gắn loại mã — chưa ghi thuộc tính", code)
    saved = {pa.attribute_id: pa for pa in db.query(ProductAttribute).filter(ProductAttribute.product_id == product.id)}
    added = []
    by_id = {d["attribute_id"]: d for d in defs.values()}
    for aid, (text, num, oid) in wanted.items():
        pa = saved.get(aid)
        if pa is None:
            db.add(ProductAttribute(product_id=product.id, attribute_id=aid, value_text=text, value_num=num,
                                    value_option_id=oid, created_by=user, updated_by=user))
            added.append(aid)
        elif _fold(pa.value_text) != _fold(text):
            log(r, LogLevel.REVIEW, "value_mismatch",
                f"{code}: {by_id[aid]['name']} ERP '{pa.value_text}' khác sheet '{text}' — giữ ERP", code)
    if ct is not None:
        have = set(saved) | set(added)
        missing = [d["name"] for d in defs.values() if d["is_required"] and d["attribute_id"] not in have]
        if missing:
            log(r, LogLevel.REVIEW, "missing_required", f"{code}: còn thiếu thuộc tính bắt buộc {', '.join(missing)}", code)
    if not added and not filled_fields:
        log(r, LogLevel.INFO, "unchanged", f"Không đổi mã {code}", code)
        return
    product.updated_by = user
    db.flush()
    counts["updated"] += 1
    changes.append({"target_id": product.id, "was_new": False,
                    "snapshot": json.dumps({"fields": filled_fields, "attrs": added}, ensure_ascii=False)})
    log(r, LogLevel.INFO, "updated", f"Bổ sung mã {code}: {len(added)} thuộc tính"
        + (", " + ", ".join(FIELD_LABEL[f] for f in filled_fields) if filled_fields else ""), code)


def revert_blockers(db: Session, changes) -> list[str]:
    """Mã do lô tạo mà đã có chứng từ dùng (YCMH, ĐMH, tồn…) thì không xóa được — từ chối cả lượt."""
    from app.modules.product.model import Product
    from app.modules.product.service import count_references

    problems = []
    for ch in changes:
        if not ch.was_new:
            continue
        p = db.get(Product, ch.survey_id)
        if p is None:
            continue
        refs = count_references(db, p.code)
        if refs:
            problems.append(f"{p.code} đã có " + ", ".join(f"{n} {label}" for label, n in refs))
    return problems


def revert(db: Session, changes, user_id: int) -> tuple[int, int]:
    from app.modules.item_master.model import ProductAttribute
    from app.modules.product.model import Product

    deleted = restored = 0
    for ch in changes:
        p = db.get(Product, ch.survey_id)
        if p is None:
            continue
        if ch.was_new:
            db.query(ProductAttribute).filter(ProductAttribute.product_id == p.id).delete(synchronize_session=False)
            db.delete(p)
            deleted += 1
            continue
        snap = json.loads(ch.snapshot or "{}")
        ids = snap.get("attrs") or []
        if ids:
            (db.query(ProductAttribute)
             .filter(ProductAttribute.product_id == p.id, ProductAttribute.attribute_id.in_(ids))
             .delete(synchronize_session=False))
        for attr, old in (snap.get("fields") or {}).items():
            setattr(p, attr, old)
        p.updated_by = user_id
        restored += 1
    return deleted, restored
