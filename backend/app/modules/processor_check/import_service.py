"""Nhập Excel hợp đồng gia công (đối tượng 7) và giấy phép nơi gia công (đối tượng 8) trên khung `import_tool` (bao-CR-818).

Kế hoạch: phase-01 mục 9.1, quyết 14, 15, 16. Khung lo tải tệp, chạy nền, chạy thử, nhật ký lô, ghi thật, hoàn tác; tệp này lo đọc
dòng, gác từng dòng theo quyền và phạm vi của NGƯỜI TẢI TỆP, chụp ảnh để hoàn tác và chặn hoàn tác.

Hợp đồng: mã chưa có thì tạo hợp đồng gia công (cần `contract.create`, trong phạm vi lập). Mã đã có đúng một hợp đồng thì CHỈ đánh
dấu gia công: đổi ba cột mới và `end_date` (cần `supplier_license.write` và hợp đồng trong phạm vi đọc); tên, công ty, loại, ngày bắt
đầu, đã ký, ghi chú giữ nguyên. Hoàn tác: dòng tạo thì xóa mềm, dòng cập nhật trả bốn cột về như cũ; có một dòng bị sửa sau lô, đã
gắn tệp, đổi trạng thái ký hoặc ngoài phạm vi người bấm thì từ chối cả lượt.

Giấy phép: khóa (nhà cung cấp, loại, số giấy) của giấy đang dùng; trùng thì cập nhật giấy đó, không thì thêm giấy mới. Hoàn tác: dòng
thêm thì xóa, dòng cập nhật trả lại như cũ; giấy đã gắn tệp, đã được gia hạn, bị sửa sau lô thì từ chối cả lượt.

"Sửa sau lô" so giá trị hiện tại với ảnh chụp SAU khi ghi (không so `updated_at`: giờ máy chủ DB và giờ Python có thể lệch múi).
Không dùng `begin_nested` (SQLite của bộ kiểm không lùi savepoint đã nhả): lỗi phạm vi phát hiện sau `flush` thì gỡ dòng vừa thêm.
"""
import json
import unicodedata
from dataclasses import dataclass, field
from datetime import date, datetime
from io import BytesIO
from typing import Callable

from sqlalchemy.orm import Session

from app.core.audit import record_many
from app.core.auth import get_perm_profile, user_has_permission
from app.core.base_model import mark_deleted
from app.core.contract_types import CONTRACT_TYPE_SET
from app.core.scoping import apply_scope
from app.core.supplier_license_codes import NO_EXPIRY_LICENSE_TYPES, SUPPLIER_LICENSE_TYPE_LABELS, SupplierLicenseType
from app.modules.attachment.model import FileLink
from app.modules.contract.model import Contract
from app.modules.import_tool.catalog_import import (DATA_START, ImportValidationError, _f, _persist, _s, build_field_col,
                                                    ensure_file_matches, resolve_ref_obj)
from app.modules.import_tool.model import ImportBatch, ImportModule, LogLevel
from app.modules.supplier.model import Supplier
from app.modules.user.model import User

from .contract_flag_service import apply_new_end_date
from .model import SupplierLicense
from .schema import MAX_YEAR, MIN_YEAR

MAX_ROWS = 2000
#  Gặp chừng này dòng trống liền nhau thì coi như hết dữ liệu (rà cụm 3, N8).
BLANK_RUN_STOP = 500
CONTRACT_FILE_ENTITY = "contract"
LICENSE_FILE_ENTITY = "supplier_license"

CONTRACT_FIELDS = [
    _f("Mã hợp đồng *", "code", required=True),
    _f("Tên hợp đồng *", "title", required=True),
    _f("Mã nơi gia công *", "party_code", required=True),
    _f("Công ty ký (mã) *", "company", required=True),
    _f("Loại hợp đồng", "contract_type"),
    _f("Ngày bắt đầu", "start_date"),
    _f("Ngày hết hạn", "end_date"),
    _f("Đã ký (1/0)", "signed"),
    _f("Đang gia hạn (1/0)", "is_renewing"),
    _f("Ghi chú gia hạn", "renewal_note"),
    _f("Ghi chú", "note"),
]
LICENSE_FIELDS = [
    _f("Mã nơi gia công *", "supplier_code", required=True),
    _f("Loại giấy *", "license_type", required=True),
    _f("Tên giấy", "license_name"),
    _f("Số giấy *", "license_no", required=True),
    _f("Nơi cấp", "issuer"),
    _f("Ngày cấp", "issued_date"),
    _f("Ngày hết hạn", "valid_to"),
    _f("Không thời hạn (1/0)", "is_perpetual"),
    _f("Đang gia hạn (1/0)", "is_renewing"),
    _f("Ghi chú", "note"),
]

#  Trần độ dài theo cột của bảng (SQLite bộ kiểm và MySQL chế độ lỏng không tự chặn).
_CONTRACT_LIMITS = {"code": 50, "title": 255, "party_code": 50, "renewal_note": 255, "note": 5000}
_LICENSE_LIMITS = {"supplier_code": 50, "license_name": 255, "license_no": 100, "issuer": 255, "note": 500}

#  Cột hợp đồng chụp SAU khi ghi để biết có ai sửa sau lô; bốn cột cuối là phần dòng cập nhật được đổi.
_CONTRACT_TRACKED = ("code", "title", "party_code", "company_id", "contract_type", "start_date", "end_date", "signed", "status",
                     "note", "is_processing", "is_renewing", "renewal_note")
_CONTRACT_IMPORT_COLS = ("is_processing", "is_renewing", "renewal_note", "end_date")
_LICENSE_TRACKED = ("supplier_id", "license_type", "license_name", "license_no", "issuer", "issued_date", "valid_to",
                    "is_perpetual", "is_renewing", "renewal_note", "note", "is_active", "replaces_id")
_LICENSE_DATE_COLS = ("issued_date", "valid_to")

TEMPLATE_NOTES = {
    ImportModule.PROCESSOR_CONTRACT: [
        ("Mã hợp đồng *", "Mã chưa có: tạo hợp đồng gia công mới (cần quyền tạo hợp đồng). Mã đã có: CHỈ đánh dấu gia công, đổi "
                          "đang gia hạn, ghi chú gia hạn và ngày hết hạn; các cột khác của hợp đồng giữ nguyên."),
        ("Tên hợp đồng *", "Tối đa 255 ký tự."),
        ("Mã nơi gia công *", "Mã nhà cung cấp trong danh mục. Hợp đồng đã có thì mã này phải khớp bên ký của hợp đồng."),
        ("Công ty ký (mã) *", "Mã, tên hoặc mã số thuế của công ty mình đứng tên ký; phải trong phạm vi được lập hợp đồng của bạn."),
        ("Loại hợp đồng", "Bỏ trống hoặc một trong: " + ", ".join(CONTRACT_TYPE_SET.labels.values()) + "."),
        ("Ngày bắt đầu, Ngày hết hạn", "dd/mm/yyyy hoặc ô ngày của Excel. Hợp đồng đã có: ô trống thì giữ ngày hết hạn cũ."),
        ("Đã ký (1/0)", "1 là đã ký, 0 hoặc bỏ trống là chưa ký. Chỉ dùng khi tạo mới."),
        ("Đang gia hạn (1/0)", "1 là đang làm thủ tục gia hạn (cần có ngày hết hạn). Bỏ trống: tạo mới là 0; hợp đồng đã có mà ghi "
                               "ngày hết hạn mới thì bỏ đang gia hạn (đã ký lại xong), không thì giữ như cũ."),
        ("Ghi chú gia hạn", "Tối đa 255 ký tự; chỉ giữ khi đang gia hạn."),
        ("Tệp hợp đồng quét", "Không nhập qua Excel; đính kèm sau ở chi tiết hợp đồng."),
    ],
    ImportModule.SUPPLIER_LICENSE: [
        ("Mã nơi gia công *", "Mã nhà cung cấp trong danh mục."),
        ("Loại giấy *", "Chọn trong danh sách (sheet Loai giay). Loại Khác phải ghi Tên giấy."),
        ("Số giấy *", "Tối đa 100 ký tự. Cùng nơi gia công, cùng loại, cùng số với giấy đang dùng thì cập nhật giấy đó."),
        ("Ngày cấp, Ngày hết hạn", "dd/mm/yyyy hoặc ô ngày của Excel."),
        ("Không thời hạn (1/0)", "1 thì bỏ qua ngày hết hạn. Bỏ trống: đăng ký doanh nghiệp là 1, loại khác là 0."),
        ("Đang gia hạn (1/0)", "1 là đang làm thủ tục cấp lại."),
        ("Giấy mới thay giấy cũ", "Nên dùng nút Gia hạn trên màn để nối giấy cũ; nhập Excel giấy khác số sẽ thêm giấy mới, giấy cũ "
                                  "vẫn dùng."),
        ("Tệp giấy quét", "Không nhập qua Excel; đính kèm sau ở chi tiết giấy phép."),
    ],
}


class RowError(Exception):
    """Lỗi của một dòng: bỏ dòng, ghi nhật ký mức Lỗi."""


@dataclass
class _Ctx:
    db: Session
    batch: ImportBatch
    user: User | None
    apply: bool
    sheet: str
    counts: dict = field(default_factory=lambda: dict.fromkeys(
        ("created", "updated", "skipped", "deleted", "warning", "review", "error"), 0))
    logs: list = field(default_factory=list)
    changes: list = field(default_factory=list)
    seen: dict = field(default_factory=dict)       # khóa dòng -> số dòng gặp đầu tiên (N9)
    perms: dict = field(default_factory=dict)
    audits: list = field(default_factory=list)     # (id hợp đồng, hành động, câu) ghi nhật ký sau khi lưu (N2)

    def first_seen(self, key: str, row_no: int) -> int | None:
        """Số dòng đã gặp khóa này (None = lần đầu, và ghi nhận dòng hiện tại)."""
        if key in self.seen:
            return self.seen[key]
        self.seen[key] = row_no
        return None

    def can(self, entity: str, action: str) -> bool:
        key = (entity, action)
        if key not in self.perms:
            self.perms[key] = bool(self.user) and user_has_permission(self.db, self.user, entity, action)
        return self.perms[key]

    def log(self, row_no: int, level: int, message: str, ref_key: str = "", target_code: str = "", category: str = "") -> None:
        self.logs.append({"sheet": self.sheet, "row_no": row_no, "level": int(level), "category": category, "message": message,
                          "ref_key": ref_key or "", "target_code": target_code or ""})
        counter = {LogLevel.WARNING: "warning", LogLevel.REVIEW: "review", LogLevel.ERROR: "error"}.get(level)
        if counter:
            self.counts[counter] += 1


@dataclass(frozen=True)
class _Spec:
    sheet: str
    fields: list
    row: Callable
    blockers: Callable
    revert: Callable


# ── Đọc ô ─────────────────────────────────────────────────────────────────────────
def _fold(text: str) -> str:
    """Chữ thường, bỏ dấu, gộp khoảng trắng: so nhãn loại giấy và loại hợp đồng không vấp dấu."""
    raw = unicodedata.normalize("NFD", _s(text).lower().replace("đ", "d"))
    return " ".join("".join(ch for ch in raw if unicodedata.category(ch) != "Mn").split())


def _text(raw: dict, attr: str, limits: dict, label: str) -> str:
    value = _s(raw.get(attr))
    cap = limits.get(attr)
    if cap and len(value) > cap:
        raise RowError(f"{label} dài quá {cap} ký tự")
    return value


def _flag(raw: dict, attr: str, label: str) -> bool | None:
    """1/0 (nhận cả có/không, true/false); ô trống là `None` (nơi gọi tự quyết mặc định)."""
    value = _fold(raw.get(attr))
    if value == "":
        return None
    if value in ("1", "1.0", "co", "true", "yes", "x"):
        return True
    if value in ("0", "0.0", "khong", "false", "no"):
        return False
    raise RowError(f"{label} chỉ nhận 1 hoặc 0")


def _day(raw: dict, attr: str, label: str) -> date | None:
    value = raw.get(attr)
    if value is None or _s(value) == "":
        return None
    if isinstance(value, datetime):
        day = value.date()
    elif isinstance(value, date):
        day = value
    else:
        text = _s(value)[:10]
        day = None
        for fmt in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y", "%d.%m.%Y"):
            try:
                day = datetime.strptime(text, fmt).date()
                break
            except ValueError:
                continue
        if day is None:
            raise RowError(f"{label} không đọc được ({text}); ghi dd/mm/yyyy")
    if not (MIN_YEAR <= day.year <= MAX_YEAR):
        raise RowError(f"{label} phải trong khoảng năm {MIN_YEAR} đến {MAX_YEAR}")
    return day


def _contract_type(raw: dict) -> str:
    value = _s(raw.get("contract_type"))
    if not value:
        return ""
    folded = _fold(value)
    for code, label in CONTRACT_TYPE_SET.labels.items():
        if folded in (_fold(code), _fold(label)):
            return code
    raise RowError(f"Loại hợp đồng không có trong danh sách: {value}")


def _license_type(raw: dict) -> int:
    value = _s(raw.get("license_type"))
    folded = _fold(value)
    for kind, label in SUPPLIER_LICENSE_TYPE_LABELS.items():
        if folded in (str(int(kind)), f"{int(kind)}.0", _fold(label)):
            return int(kind)
    raise RowError(f"Loại giấy không có trong danh sách: {value or '(trống)'}")


def _supplier(db: Session, code: str) -> Supplier:
    sup = db.query(Supplier).filter(Supplier.code == code).first()
    if sup is None:
        raise RowError(f"Không có nhà cung cấp mã {code}")
    return sup


def _processor_warnings(ctx: _Ctx, r: int, sup: Supplier, ref: str) -> None:
    if not sup.is_processor:
        ctx.log(r, LogLevel.WARNING, f"{sup.code} chưa đánh dấu là nơi gia công; dòng vẫn ghi, bật cờ ở màn Nhà cung cấp.", ref)
    if not sup.is_active:
        ctx.log(r, LogLevel.WARNING, f"Nhà cung cấp {sup.code} đang ngưng dùng.", ref)


def _snap(obj, cols: tuple) -> dict:
    out = {}
    for col in cols:
        value = getattr(obj, col)
        out[col] = value.isoformat() if isinstance(value, date) else (bool(value) if isinstance(value, bool) else value)
    return out


def _in_scope(db: Session, user, model, entity: str, row_id: int, action: str) -> bool:
    if user is None:
        return False
    q = apply_scope(db.query(model.id).filter(model.id == row_id), model, entity, user, get_perm_profile(db, user), action)
    return q.first() is not None


# ── Đối tượng 7: hợp đồng gia công ────────────────────────────────────────────────
def _contract_row(ctx: _Ctx, r: int, raw: dict) -> None:
    db = ctx.db
    code = _text(raw, "code", _CONTRACT_LIMITS, "Mã hợp đồng")
    if not code:
        raise RowError("Thiếu mã hợp đồng")
    earlier = ctx.first_seen(code.upper(), r)
    if earlier is not None:
        raise RowError(f"Mã hợp đồng {code} trùng dòng {earlier} trong tệp")
    party_code = _text(raw, "party_code", _CONTRACT_LIMITS, "Mã nơi gia công")
    if not party_code:
        raise RowError("Thiếu mã nơi gia công")
    end_day = _day(raw, "end_date", "Ngày hết hạn")
    renewing = _flag(raw, "is_renewing", "Đang gia hạn")
    renewal_note = _text(raw, "renewal_note", _CONTRACT_LIMITS, "Ghi chú gia hạn")
    found = db.query(Contract).filter(Contract.code == code, Contract.is_deleted.is_(False)).limit(2).all()
    if len(found) > 1:
        raise RowError(f"Mã {code} trùng nhiều hợp đồng; sửa mã trên màn Hợp đồng rồi nhập lại")
    if found:
        _mark_existing_contract(ctx, r, found[0], party_code, end_day, renewing, renewal_note)
    else:
        _create_contract(ctx, r, raw, code, party_code, end_day, renewing, renewal_note)


def _mark_existing_contract(ctx: _Ctx, r: int, c: Contract, party_code: str, end_day: date | None, renewing: bool | None,
                            renewal_note: str) -> None:
    db = ctx.db
    if not ctx.can("supplier_license", "write"):
        raise RowError(f"Hợp đồng {c.code} đã có; đánh dấu gia công cần quyền của phòng Sản xuất (sửa giấy phép nơi gia công)")
    if not _in_scope(db, ctx.user, Contract, "contract", c.id, "read"):
        raise RowError(f"Hợp đồng {c.code} ngoài phạm vi của bạn")
    if c.party_type != "supplier":
        raise RowError(f"Hợp đồng {c.code} không phải hợp đồng với nhà cung cấp, không đánh dấu gia công được")
    if (c.party_code or "").upper() != party_code.upper():
        raise RowError(f"Mã nơi gia công {party_code} khác bên ký của hợp đồng {c.code} ({c.party_code or 'trống'})")
    before = _snap(c, _CONTRACT_IMPORT_COLS)
    if end_day:
        #  Cùng luật với nút Gia hạn hợp đồng (rà cụm 3, C1 C2): ngày từ ngày bắt đầu trở đi; ngày đổi mà ô Đang gia hạn trống thì
        #  bỏ cờ đang gia hạn và ghi chú cũ.
        problem = apply_new_end_date(c, end_day.isoformat(), renewing is not None)
        if problem:
            db.expire(c)
            raise RowError(problem)
    c.is_processing = True
    if renewing is not None:
        c.is_renewing = renewing
    if c.is_renewing and not (c.end_date or ""):
        db.expire(c)
        if renewing is None:       # rà cụm 3 vòng 2, R2: cờ có sẵn trên hợp đồng, ô trong tệp đã trống
            raise RowError(f"Hợp đồng {c.code} đang gia hạn mà chưa có ngày hết hạn; điền Ngày hết hạn, hoặc ghi 0 ở ô Đang gia hạn")
        raise RowError("Đang gia hạn chỉ dùng cho hợp đồng có ngày hết hạn; điền Ngày hết hạn hoặc để trống ô Đang gia hạn")
    if renewal_note:
        c.renewal_note = renewal_note
    if not c.is_renewing:
        c.renewal_note = ""
    after = _snap(c, _CONTRACT_IMPORT_COLS)
    if after == before:
        db.expire(c)
        ctx.counts["skipped"] += 1
        ctx.log(r, LogLevel.INFO, "Hợp đồng đã là hợp đồng gia công, không có gì thay đổi.", c.code, c.code)
        return
    c.updated_by = ctx.user.id
    message = "Chỉ đánh dấu gia công, không đổi nội dung hợp đồng"
    if after["end_date"] != before["end_date"]:
        message += f"; ngày hết hạn: {before['end_date'] or 'trống'} → {after['end_date']}"
    ctx.log(r, LogLevel.INFO, message + ".", c.code, c.code)
    ctx.counts["updated"] += 1
    ctx.audits.append((c.id, "update", message))
    if ctx.apply:
        db.flush()
        ctx.changes.append({"target_id": c.id, "was_new": 0,
                            "snapshot": json.dumps({"before": before, "after": _snap(c, _CONTRACT_TRACKED)}, ensure_ascii=False)})
    else:
        db.expire(c)


def _create_contract(ctx: _Ctx, r: int, raw: dict, code: str, party_code: str, end_day: date | None, renewing: bool | None,
                     renewal_note: str) -> None:
    db = ctx.db
    if not ctx.can("contract", "create"):
        raise RowError("Bạn chưa được tạo hợp đồng mới")
    title = _text(raw, "title", _CONTRACT_LIMITS, "Tên hợp đồng")
    if not title:
        raise RowError("Thiếu tên hợp đồng")
    sup = _supplier(db, party_code)
    company = resolve_ref_obj(db, "company", raw.get("company"))
    if company is None:
        raise RowError(f"Không có công ty {_s(raw.get('company')) or '(trống)'}")
    start_day = _day(raw, "start_date", "Ngày bắt đầu")
    if start_day and end_day and end_day < start_day:
        raise RowError("Ngày hết hạn phải sau ngày bắt đầu")
    if renewing and not end_day:
        raise RowError("Đang gia hạn chỉ dùng cho hợp đồng có ngày hết hạn; điền Ngày hết hạn hoặc để trống ô Đang gia hạn")
    c = Contract(code=code, party_type="supplier", party_code=sup.code, party_name=sup.name, company_id=company.id, title=title,
                 contract_type=_contract_type(raw), start_date=start_day.isoformat() if start_day else "",
                 end_date=end_day.isoformat() if end_day else "", signed=bool(_flag(raw, "signed", "Đã ký")), status="active",
                 note=_text(raw, "note", _CONTRACT_LIMITS, "Ghi chú"), is_processing=True, is_renewing=bool(renewing),
                 renewal_note=renewal_note if renewing else "", created_by=ctx.user.id, updated_by=ctx.user.id)
    db.add(c)
    db.flush()
    if not _in_scope(db, ctx.user, Contract, "contract", c.id, "create"):
        db.delete(c)
        db.flush()
        raise RowError(f"Ngoài phạm vi được phép lập hợp đồng (công ty {company.code or company.name})")
    _processor_warnings(ctx, r, sup, code)
    ctx.log(r, LogLevel.INFO, "Thêm hợp đồng gia công mới.", code, code)
    ctx.counts["created"] += 1
    ctx.audits.append((c.id, "create", "Thêm hợp đồng gia công"))
    ctx.changes.append({"target_id": c.id, "was_new": 1,
                        "snapshot": json.dumps({"after": _snap(c, _CONTRACT_TRACKED)}, ensure_ascii=False)})


def _contract_blockers(db: Session, changes, user) -> list[str]:
    problems: list[str] = []
    can_mark = bool(user) and user_has_permission(db, user, "supplier_license", "write")
    for ch in changes:
        c = db.get(Contract, ch.survey_id)
        if c is None or c.is_deleted:
            continue
        snap = json.loads(ch.snapshot or "{}")
        after = snap.get("after", {})
        now = _snap(c, _CONTRACT_TRACKED)
        if ch.was_new:
            if not _in_scope(db, user, Contract, "contract", c.id, "write"):
                problems.append(f"{c.code}: ngoài phạm vi của bạn")
            elif now.get("signed") != after.get("signed"):
                problems.append(f"{c.code}: trạng thái ký đã đổi sau lô")
            elif now != after:
                problems.append(f"{c.code}: đã sửa sau lô")
            elif db.query(FileLink.id).filter(FileLink.entity == CONTRACT_FILE_ENTITY, FileLink.entity_id == c.id).first():
                problems.append(f"{c.code}: đã gắn tệp")
        elif not can_mark or not _in_scope(db, user, Contract, "contract", c.id, "read"):
            problems.append(f"{c.code}: ngoài phạm vi của bạn")
        elif now != after:
            problems.append(f"{c.code}: đã sửa sau lô")
    return problems


def _contract_revert(db: Session, changes, user_id: int) -> tuple[int, int]:
    deleted = restored = 0
    for ch in changes:
        c = db.get(Contract, ch.survey_id)
        if c is None or c.is_deleted:
            continue
        if ch.was_new:
            mark_deleted(c, user_id)
            deleted += 1
            continue
        for col, value in json.loads(ch.snapshot or "{}").get("before", {}).items():
            setattr(c, col, value)
        c.updated_by = user_id
        restored += 1
    return deleted, restored


# ── Đối tượng 8: giấy phép ────────────────────────────────────────────────────────
def _license_row(ctx: _Ctx, r: int, raw: dict) -> None:
    db = ctx.db
    supplier_code = _text(raw, "supplier_code", _LICENSE_LIMITS, "Mã nơi gia công")
    if not supplier_code:
        raise RowError("Thiếu mã nơi gia công")
    sup = _supplier(db, supplier_code)
    kind = _license_type(raw)
    name = _text(raw, "license_name", _LICENSE_LIMITS, "Tên giấy")
    number = _text(raw, "license_no", _LICENSE_LIMITS, "Số giấy")
    if not number:
        raise RowError("Thiếu số giấy")
    if kind == SupplierLicenseType.OTHER and not name:
        raise RowError("Loại Khác phải ghi tên giấy")
    issuer = _text(raw, "issuer", _LICENSE_LIMITS, "Nơi cấp")
    note = _text(raw, "note", _LICENSE_LIMITS, "Ghi chú")
    issued = _day(raw, "issued_date", "Ngày cấp")
    valid_to = _day(raw, "valid_to", "Ngày hết hạn")
    if issued and valid_to and valid_to < issued:
        raise RowError("Ngày hết hạn phải sau ngày cấp")
    perpetual = _flag(raw, "is_perpetual", "Không thời hạn")
    renewing = _flag(raw, "is_renewing", "Đang gia hạn")
    key = (sup.id, kind, _fold(number))
    earlier = ctx.first_seen(key, r)
    if earlier is not None:
        raise RowError(f"Giấy số {number} trùng dòng {earlier} trong tệp")
    ref = f"{sup.code} / {number}"
    active = (db.query(SupplierLicense)
              .filter(SupplierLicense.supplier_id == sup.id, SupplierLicense.license_type == kind,
                      SupplierLicense.is_active.is_(True)).all())
    same = next((x for x in active if _fold(x.license_no) == _fold(number)), None)
    if same is not None:
        if not ctx.can("supplier_license", "write"):
            raise RowError(f"Giấy số {number} đã có; cập nhật cần quyền sửa giấy phép nơi gia công")
        before = _snap(same, _LICENSE_TRACKED)
        for col, value in (("license_name", name), ("issuer", issuer), ("note", note), ("issued_date", issued),
                           ("valid_to", valid_to)):
            if value:
                setattr(same, col, value)
        if perpetual is not None:
            same.is_perpetual = perpetual
        if renewing is not None:
            same.is_renewing = renewing
        if same.is_perpetual:
            same.valid_to = None
        if not same.is_renewing:
            same.renewal_note = ""
        if same.issued_date and same.valid_to and same.valid_to < same.issued_date:
            db.expire(same)
            raise RowError("Ngày hết hạn phải sau ngày cấp")
        if _snap(same, _LICENSE_TRACKED) == before:
            db.expire(same)
            ctx.counts["skipped"] += 1
            ctx.log(r, LogLevel.INFO, "Giấy đã có, không có gì thay đổi.", ref, number)
            return
        same.updated_by = ctx.user.id
        ctx.log(r, LogLevel.INFO, "Cập nhật giấy đang dùng cùng số.", ref, number)
        ctx.counts["updated"] += 1
        if ctx.apply:
            db.flush()
            ctx.changes.append({"target_id": same.id, "was_new": 0, "snapshot": json.dumps(
                {"before": before, "after": _snap(same, _LICENSE_TRACKED)}, ensure_ascii=False)})
        else:
            db.expire(same)
        return
    if perpetual is None:
        perpetual = SupplierLicenseType(kind) in NO_EXPIRY_LICENSE_TYPES
    lic = SupplierLicense(supplier_id=sup.id, license_type=kind, license_name=name, license_no=number, issuer=issuer,
                          issued_date=issued, valid_to=None if perpetual else valid_to, is_perpetual=perpetual,
                          is_renewing=bool(renewing), renewal_note="", note=note, is_active=True,
                          created_by=ctx.user.id, updated_by=ctx.user.id)
    db.add(lic)
    db.flush()
    _processor_warnings(ctx, r, sup, ref)
    if active:
        ctx.log(r, LogLevel.WARNING, f"{sup.code} đã có giấy cùng loại đang dùng (số {', '.join(x.license_no for x in active)}); "
                                     "giấy mới ghi thêm, nên dùng Gia hạn trên màn để nối giấy cũ.", ref, number)
    ctx.log(r, LogLevel.INFO, "Thêm giấy phép mới.", ref, number)
    ctx.counts["created"] += 1
    ctx.changes.append({"target_id": lic.id, "was_new": 1,
                        "snapshot": json.dumps({"after": _snap(lic, _LICENSE_TRACKED)}, ensure_ascii=False)})


def _license_blockers(db: Session, changes, user) -> list[str]:
    problems: list[str] = []
    for ch in changes:
        lic = db.get(SupplierLicense, ch.survey_id)
        if lic is None:
            continue
        label = f"Giấy số {lic.license_no}"
        after = json.loads(ch.snapshot or "{}").get("after", {})
        if ch.was_new and not _in_scope(db, user, SupplierLicense, "supplier_license", lic.id, "delete"):
            problems.append(f"{label}: ngoài phạm vi của bạn")
        elif db.query(SupplierLicense.id).filter(SupplierLicense.replaces_id == lic.id).first():
            problems.append(f"{label}: đã được gia hạn bằng giấy mới")
        elif _snap(lic, _LICENSE_TRACKED) != after:
            problems.append(f"{label}: đã sửa sau lô")
        elif ch.was_new and db.query(FileLink.id).filter(FileLink.entity == LICENSE_FILE_ENTITY,
                                                          FileLink.entity_id == lic.id).first():
            problems.append(f"{label}: đã gắn tệp")
    return problems


def _license_revert(db: Session, changes, user_id: int) -> tuple[int, int]:
    deleted = restored = 0
    for ch in changes:
        lic = db.get(SupplierLicense, ch.survey_id)
        if lic is None:
            continue
        if ch.was_new:
            db.query(FileLink).filter(FileLink.entity == LICENSE_FILE_ENTITY,
                                      FileLink.entity_id == lic.id).delete(synchronize_session=False)
            db.delete(lic)
            deleted += 1
            continue
        for col, value in json.loads(ch.snapshot or "{}").get("before", {}).items():
            if col in _LICENSE_DATE_COLS and value:
                value = date.fromisoformat(value)
            setattr(lic, col, value)
        lic.updated_by = user_id
        restored += 1
    return deleted, restored


_SPECS = {
    ImportModule.PROCESSOR_CONTRACT: _Spec("Hop dong gia cong", CONTRACT_FIELDS, _contract_row, _contract_blockers,
                                           _contract_revert),
    ImportModule.SUPPLIER_LICENSE: _Spec("Giay phep noi gia cong", LICENSE_FIELDS, _license_row, _license_blockers,
                                         _license_revert),
}


def is_processor_module(module: int) -> bool:
    return module in _SPECS


# ── Khung gọi ─────────────────────────────────────────────────────────────────────
def _sheet(wb, spec: _Spec):
    return wb[spec.sheet] if spec.sheet in wb.sheetnames else wb.worksheets[0]


def _rows(ws, spec: _Spec) -> list[tuple[int, dict]]:
    field_col = build_field_col(ws, spec.fields)
    ensure_file_matches(spec.sheet, spec.fields, field_col)
    cols = {attr: col for attr, col in field_col.items() if col}
    out = []
    blank_run = 0
    for r in range(DATA_START, (ws.max_row or 0) + 1):
        raw = {attr: ws.cell(row=r, column=col).value for attr, col in cols.items()}
        if not any(_s(v) for v in raw.values()):
            #  Rà cụm 3, N8: tệp định dạng sẵn tới dòng 1 048 576 làm `max_row` rất lớn; gặp một khúc dài toàn dòng trống thì dừng.
            blank_run += 1
            if blank_run >= BLANK_RUN_STOP:
                break
            continue
        blank_run = 0
        out.append((r, raw))
        if len(out) > MAX_ROWS:
            raise ImportValidationError(f"Tệp có hơn {MAX_ROWS} dòng dữ liệu; tách thành nhiều tệp (mỗi tệp tối đa {MAX_ROWS} dòng).")
    return out


def precheck(module: int, wb) -> None:
    spec = _SPECS[module]
    _rows(_sheet(wb, spec), spec)


def run(db: Session, batch: ImportBatch, wb, apply: bool) -> None:
    """Chạy thử (`apply=False`): làm trọn từng dòng rồi lùi hết, chỉ giữ nhật ký và số đếm. Ghi thật: giữ dòng và ảnh chụp."""
    spec = _SPECS[batch.module]
    ws = _sheet(wb, spec)
    rows = _rows(ws, spec)
    ctx = _Ctx(db=db, batch=batch, user=db.get(User, batch.created_by), apply=apply, sheet=ws.title[:40])
    for r, raw in rows:
        ref = _s(raw.get("code") or raw.get("license_no") or "")
        try:
            if ctx.user is None:
                raise RowError("Không tìm thấy tài khoản người tải tệp")
            spec.row(ctx, r, raw)
        except RowError as err:
            ctx.log(r, LogLevel.ERROR, str(err), ref)
    if not apply:
        db.rollback()
    _persist(db, batch, ctx.counts, ctx.logs, ctx.changes if apply else [], len(rows), ctx.sheet)
    if apply and ctx.audits:
        #  Rà cụm 3, N2: lịch sử từng hợp đồng ghi rõ đổi do nhập Excel lô nào; một câu chèn cho mỗi loại hành động.
        notes = {target_id: f"Nhập Excel lô #{batch.id}: {message}" for target_id, _, message in ctx.audits}
        created = [t for t, action, _ in ctx.audits if action == "create"]
        updated = [t for t, action, _ in ctx.audits if action == "update"]
        record_many(db, ctx.user.id, "contract", created, "create", notes.get)
        record_many(db, ctx.user.id, "contract", updated, "update", notes.get)
        db.commit()


def revert_blockers(db: Session, module: int, changes, user_id: int) -> list[str]:
    return _SPECS[module].blockers(db, changes, db.get(User, user_id))


def revert(db: Session, module: int, changes, user_id: int) -> tuple[int, int]:
    return _SPECS[module].revert(db, changes, user_id)


def build_template(module: int) -> tuple[str, bytes]:
    """(tên tệp, nội dung .xlsx): sheet dữ liệu (một dòng tiêu đề), sheet *Huong dan*; giấy phép thêm ô chọn loại giấy."""
    import openpyxl
    from openpyxl.worksheet.datavalidation import DataValidation

    from app.core.export_xlsx import guard_workbook
    spec = _SPECS[module]
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = spec.sheet
    for i, f in enumerate(spec.fields, start=1):
        cell = ws.cell(row=1, column=i, value=f["header"])
        ws.column_dimensions[cell.column_letter].width = max(16, len(f["header"]) + 2)
    guide = wb.create_sheet("Huong dan")
    guide.append(["Cột", "Giá trị nhận / ghi chú"])
    for name, note in TEMPLATE_NOTES[module]:
        guide.append([name, note])
    guide.column_dimensions["A"].width = 30
    guide.column_dimensions["B"].width = 110
    if module == ImportModule.SUPPLIER_LICENSE:
        kinds = wb.create_sheet("Loai giay")
        for label in SUPPLIER_LICENSE_TYPE_LABELS.values():
            kinds.append([label])
        kinds.column_dimensions["A"].width = 60
        col = next(i for i, f in enumerate(spec.fields, start=1) if f["attr"] == "license_type")
        letter = ws.cell(row=1, column=col).column_letter
        rule = DataValidation(type="list", formula1=f"'Loai giay'!$A$1:$A${len(SUPPLIER_LICENSE_TYPE_LABELS)}", allow_blank=True)
        ws.add_data_validation(rule)
        rule.add(f"{letter}2:{letter}{MAX_ROWS + 1}")
    bio = BytesIO()
    guard_workbook(wb).save(bio)
    name = "mau_nhap_hop_dong_gia_cong" if module == ImportModule.PROCESSOR_CONTRACT else "mau_nhap_giay_phep_noi_gia_cong"
    return f"{name}.xlsx", bio.getvalue()
