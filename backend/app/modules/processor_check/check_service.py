"""Hàm kiểm nơi gia công dùng chung (bao-CR-818, HGP-08, phase-01 mục 4). KHÔNG BAO GIỜ chặn: chỉ trả các dòng cảnh báo.

`check_processor(db, user, supplier_id, product_ids=[], company_id=None, on_date=None)` -> dict.

Năm bước: nơi gia công, hợp đồng gia công (nguồn hạn DUY NHẤT là `tab_contract`, quyết 18), giấy phép, pháp lý sản phẩm (gọi P3,
bỏ giấy loại 7), nơi được phép (gọi `allowed_processor`). Số truy vấn có trần cố định, không tăng theo số mã (N5).

Che theo quyền (C2, N6): pháp lý chi tiết chỉ khi có `legal_name.read`; nơi được phép chỉ khi có `bom.read` hoặc `legal_name.read`;
hợp đồng ngoài phạm vi đọc của người gọi thì câu không kèm mã hợp đồng, `ref` trống.
"""
from datetime import date

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core import legal_codes as lc
from app.core.auth import get_perm_profile, user_has_permission
from app.core.scoping import apply_scope
from app.core.supplier_license_codes import license_label
from app.core.vn_time import vn_today
from app.modules.allowed_processor.service import list_allowed_processors
from app.modules.contract.model import Contract
from app.modules.legal_name.legal_check import DIM_LABELS, DIMS, LegalCheck, check_product_legal, record_state
from app.modules.legal_name.legal_state import read_legal_warn_days
from app.modules.product.model import Product
from app.modules.supplier.model import Supplier

from . import expiry
from .model import SupplierLicense

LEVELS = ("ok", "info", "warn", "danger")

#  Bộ mã cố định của dòng cảnh báo (giao diện dựa vào `code`, không dựa vào câu).
CODES = (
    "supplier_not_processor",
    "contract_missing", "contract_expiring", "contract_no_end", "contract_renewing", "contract_expired",
    "contract_other_company", "contract_company_unknown",
    "license_none", "license_expiring", "license_no_date", "license_renewing", "license_expired",
    "product_legal_missing_docs", "product_legal_expiring", "product_legal_no_date", "product_legal_renewing",
    "product_legal_expired", "product_legal_no_record",
    "processor_not_allowed", "legal_hidden",
)

#  Hợp đồng không tính hiệu lực (quyết 10, N7): chưa ký, hoặc người dùng đã đánh dấu hết hiệu lực / thanh lý / hủy.
NOT_EFFECTIVE_STATUSES = {"expired": "đã đánh dấu hết hiệu lực", "liquidated": "đã thanh lý", "cancelled": "đã hủy"}

_D = lc.ProductLegalDisplay
#  Nhãn hiện trên mã -> (mã dòng, mức). Nhãn 0, 2, 3 (không áp dụng, đủ giấy tờ, còn hạn) không ra dòng.
PRODUCT_LEGAL_LINES = {
    int(_D.MISSING_DOCS): ("product_legal_missing_docs", "warn"),
    int(_D.EXPIRING_SOON): ("product_legal_expiring", "warn"),
    int(_D.MISSING_DATE): ("product_legal_no_date", "warn"),
    int(_D.EXPIRED_RENEWING): ("product_legal_renewing", "warn"),
    int(_D.EXPIRED): ("product_legal_expired", "danger"),
    int(_D.NO_APPLICABLE_RECORD): ("product_legal_no_record", "warn"),
}
PROCESSOR_CONTRACT_DOC_TYPES = frozenset({int(lc.LegalDocType.PROCESSOR_CONTRACT)})


def _item(group: str, level: str, code: str, message: str, ref: dict | None = None, days_left: int | None = None) -> dict:
    return {"group": group, "level": level, "code": code, "message": message, "ref": ref, "days_left": days_left}


#  ── Bỏ giấy loại 7 khỏi pháp lý sản phẩm (phase-01 mục 4.1, quyết 18) ─────────────────────────────────────────────────────
#  NGUỒN LUẬT: `legal_name/legal_check._assemble` và `_worst_document_sentence`. Hàm dưới chép ĐỦ mọi nhánh, đúng thứ tự xét của P3,
#  vì CR này không sửa mã P3. Bài canh C24 ép mọi mã qua hàm này với `drop_types` rỗng và so với `check_product_legal`: P3 đổi luật
#  thì bài đỏ. Khi P3 có tham số bỏ loại giấy thì XÓA hàm này.

def _fmt(day: date | None) -> str:
    return day.strftime("%d/%m/%Y") if day else ""


def _worst_document_sentence(rec: dict) -> str:
    """Bản chép `legal_check._worst_document_sentence` cho kết quả `detail` (ở đó `valid_to` đã là chuỗi ISO)."""
    docs = [{**d, "valid_to": date.fromisoformat(d["valid_to"]) if d["valid_to"] else None}
            for d in rec["documents"] if d["state"] is not None]
    doc = max(docs, key=lambda d: (d["state"], -(d["valid_to"] or date.max).toordinal()))
    name = lc.LEGAL_DOC_TYPE_SET.label_of(str(doc["doc_type"])) + (f" {doc['doc_no']}" if doc["doc_no"] else "")
    lead = "" if name.startswith("Giấy") else "Giấy "
    where = f"(hồ sơ số {rec['record_no']})"
    state = doc["state"]
    if state == lc.LegalExpiryState.EXPIRING_SOON:
        return f"{lead}{name} sắp hết hạn ngày {_fmt(doc['valid_to'])} {where}"
    if state == lc.LegalExpiryState.MISSING_DATE:
        return f"{lead}{name} chưa có ngày hết hạn {where}"
    if state == lc.LegalExpiryState.EXPIRED_RENEWING:
        return f"{lead}{name} đã hết hạn ngày {_fmt(doc['valid_to'])}, đang gia hạn {where}"
    return f"{lead}{name} đã hết hạn ngày {_fmt(doc['valid_to'])} {where}"


def has_doc_types(check: LegalCheck, doc_types: frozenset[int]) -> bool:
    return any(d["doc_type"] in doc_types for r in (check.records or []) for d in r["documents"])


def _drop_processor_contract_docs(check: LegalCheck, legal_status: int, drop_types: frozenset[int]) -> LegalCheck:
    """Tính lại nhãn và câu của một mã sau khi bỏ các giấy thuộc `drop_types` (kết quả `detail=True` của P3)."""
    records = []
    for r in check.records or []:
        docs = [d for d in r["documents"] if d["doc_type"] not in drop_types]
        records.append({**r, "documents": docs, "state": record_state(docs)})
    applying = [r for r in records if r["applies"]]
    best_pool = [r for r in applying if r["state"] > 0]
    best_rec = min(best_pool, key=lambda r: (r["state"], r["record_no"])) if best_pool else None
    if not records:                                                    # nhánh 1: chưa có hồ sơ nào
        display, warning = legal_status, ""
    elif not applying:                                                 # nhánh 2: có hồ sơ mà không hồ sơ nào áp dụng
        display = int(_D.NO_APPLICABLE_RECORD)
        dims = sorted({d for r in records for d in r["excluded_by"]}, key=DIMS.index)
        warning = "Chưa có hồ sơ pháp lý nào áp dụng cho mã này (loại bởi: " + ", ".join(DIM_LABELS[d] for d in dims) + ")"
    elif best_rec is None:                                             # nhánh 3: hồ sơ áp dụng mà không giấy có tình trạng
        display, warning = legal_status, ""
    else:                                                              # nhánh 4
        display = best_rec["state"] + 2
        warning = _worst_document_sentence(best_rec) if display >= int(_D.EXPIRING_SOON) else ""
    if display == int(_D.MISSING_DOCS) and not warning:                # nhánh 5, áp mọi nhánh
        warning = "Mã đang được đánh dấu thiếu giấy tờ pháp lý"
    return LegalCheck(check.product_id, display, lc.PRODUCT_LEGAL_DISPLAY_SET.label_of(str(display)), warning, records)


#  ── Năm bước ───────────────────────────────────────────────────────────────────────────────────────────────────────────

def _contract_items(db: Session, user, supplier: Supplier, company_id: int | None, day: date, warn_until: date) -> list[dict]:
    rows = (db.query(Contract)
            .filter(Contract.party_type == "supplier", Contract.party_code == supplier.code,
                    Contract.is_processing.is_(True), Contract.is_deleted.is_(False))
            .order_by(Contract.id).all())
    visible: set[int] = set()
    if rows and user_has_permission(db, user, "contract", "read"):
        q = apply_scope(db.query(Contract.id).filter(Contract.id.in_([c.id for c in rows])), Contract, "contract", user,
                        get_perm_profile(db, user), "read")
        visible = {i for (i,) in q}
    effective = [c for c in rows if c.signed and c.status not in NOT_EFFECTIVE_STATUSES]

    def state_of(c: Contract) -> int:
        return expiry.compute_contract_expiry_state(c.end_date, bool(c.is_renewing), day, warn_until)

    def best(cands: list[Contract]) -> Contract:
        #  Tốt nhất = tình trạng tốt nhất (còn hạn < sắp hết < thiếu ngày < đang gia hạn < hết hạn), rồi hạn xa nhất.
        def far(c: Contract) -> int:
            end = expiry.parse_contract_date(c.end_date)
            return -end.toordinal() if end else 0
        return min(cands, key=lambda c: (state_of(c), far(c), c.id))

    def name(c: Contract) -> tuple[str, dict | None]:
        if c.id in visible:
            return f"Hợp đồng {c.code}", {"type": "contract", "id": c.id}
        return "Hợp đồng gia công (ngoài phạm vi xem)", None

    items: list[dict] = []
    if company_id is None:
        same, unknown, other = effective, [], []
    else:
        same = [c for c in effective if c.company_id == company_id]
        unknown = [c for c in effective if not c.company_id]
        other = [c for c in effective if c.company_id and c.company_id != company_id]
    pool = same or unknown
    if pool:
        c = best(pool)
        label, ref = name(c)
        state = state_of(c)
        end = expiry.parse_contract_date(c.end_date)
        left = expiry.days_left(end, day)
        #  Ghi chú tự do lộ nhiều hơn mã hợp đồng: chỉ nối khi người xem đọc được hợp đồng đó (rà cụm 1, N5).
        note = f" ({c.renewal_note})" if c.renewal_note and c.id in visible else ""
        if state == expiry.SOON:
            items.append(_item("contract", "warn", "contract_expiring",
                               f"{label} hết hạn ngày {_fmt(end)}, {expiry.days_text(left)}", ref, left))
        elif state == expiry.NO_DATE:
            items.append(_item("contract", "info", "contract_no_end", f"{label} chưa có ngày hết hạn", ref))
        elif state == expiry.RENEWING:
            items.append(_item("contract", "warn", "contract_renewing",
                               f"{label} đã hết hạn ngày {_fmt(end)}, đang gia hạn{note}", ref, left))
        elif state == expiry.EXPIRED:
            items.append(_item("contract", "danger", "contract_expired",
                               f"{label} đã hết hạn ngày {_fmt(end)}, {expiry.days_text(left)}", ref, left))
        if not c.company_id:
            items.append(_item("contract", "info", "contract_company_unknown",
                               f"{label} chưa ghi công ty ký, nên kiểm lại hợp đồng đứng tên công ty nào", ref))
        return items
    if other:
        c = best(other)
        end = expiry.parse_contract_date(c.end_date)
        left = expiry.days_left(end, day)
        until = f", còn hạn tới {_fmt(end)}" if end and state_of(c) in (expiry.VALID, expiry.SOON) else (
            f", đã hết hạn ngày {_fmt(end)}" if end else "")
        if c.id in visible:
            message, ref = f"Hợp đồng {c.code} đứng tên công ty khác{until}", {"type": "contract", "id": c.id}
        else:
            message, ref = f"Có hợp đồng gia công đứng tên công ty khác{until}", None
        items.append(_item("contract", "warn", "contract_other_company", message, ref, left))
        return items
    reasons = []
    unsigned = sum(1 for c in rows if not c.signed and c.status not in NOT_EFFECTIVE_STATUSES)
    if unsigned:
        reasons.append(f"{unsigned} hợp đồng chưa ký")
    for status, text in NOT_EFFECTIVE_STATUSES.items():
        n = sum(1 for c in rows if c.status == status)
        if n:
            reasons.append(f"{n} hợp đồng {text}")
    tail = f" (có {', '.join(reasons)})" if reasons else ""
    items.append(_item("contract", "warn", "contract_missing", f"Chưa có hợp đồng gia công còn hiệu lực{tail}"))
    return items


def _license_items(db: Session, supplier: Supplier, day: date, warn_until: date) -> list[dict]:
    rows = (db.query(SupplierLicense)
            .filter(SupplierLicense.supplier_id == supplier.id, SupplierLicense.is_active.is_(True))
            .order_by(SupplierLicense.license_type, SupplierLicense.id).all())
    if not rows:
        return [_item("license", "info", "license_none", "Nơi gia công chưa khai giấy phép nào")]
    items = []
    for lic in rows:
        state = expiry.compute_expiry_state(lic.valid_to, lic.is_perpetual, lic.is_renewing, day, warn_until)
        left = None if lic.is_perpetual else expiry.days_left(lic.valid_to, day)
        label = license_label(lic.license_type, lic.license_name) + (f" số {lic.license_no}" if lic.license_no else "")
        ref = {"type": "supplier_license", "id": lic.id}
        if state == expiry.SOON:
            items.append(_item("license", "warn", "license_expiring",
                               f"{label} hết hạn ngày {_fmt(lic.valid_to)}, {expiry.days_text(left)}", ref, left))
        elif state == expiry.NO_DATE:
            items.append(_item("license", "warn", "license_no_date", f"{label} chưa có ngày hết hạn", ref))
        elif state == expiry.RENEWING:
            note = f" ({lic.renewal_note})" if lic.renewal_note else ""
            items.append(_item("license", "warn", "license_renewing",
                               f"{label} đã hết hạn ngày {_fmt(lic.valid_to)}, đang gia hạn{note}", ref, left))
        elif state == expiry.EXPIRED:
            items.append(_item("license", "danger", "license_expired",
                               f"{label} đã hết hạn ngày {_fmt(lic.valid_to)}, {expiry.days_text(left)}", ref, left))
    return items


def _lower_first(text: str) -> str:
    return text[:1].lower() + text[1:] if text else text


def _product_items(db: Session, user, supplier: Supplier, product_ids: list[int], company_id: int | None,
                   on_date: date) -> list[dict]:
    ids = sorted({int(i) for i in product_ids})
    if not ids:
        return []
    products = {p.id: p for p in apply_scope(
        db.query(Product.id, Product.code, Product.legal_status).filter(Product.id.in_(ids)), Product, "product", user,
        get_perm_profile(db, user), "read")}
    ids = sorted(products)
    if not ids:
        return []
    can_legal = user_has_permission(db, user, "legal_name", "read")
    can_allowed = can_legal or user_has_permission(db, user, "bom", "read")
    warn_days = read_legal_warn_days()
    checks = check_product_legal(db, ids, company_id=company_id, processor_id=supplier.id, today=on_date,
                                 warn_days=warn_days, detail=True)
    not_allowed: set[int] = set()
    allowed_items: list[dict] = []
    if can_allowed:
        allowed = list_allowed_processors(db, ids, company_id, warn_days=warn_days)
        for pid in ids:
            info = allowed.get(pid)
            if info is None or info.unrestricted or any(p["supplier_id"] == supplier.id for p in info.processors):
                continue
            not_allowed.add(pid)
            names = ", ".join(sorted({p["code"] or p["name"] for p in info.processors}))
            allowed_items.append(_item("allowed_processor", "warn", "processor_not_allowed",
                                       f"Mã {products[pid].code}: nơi này chưa có trong danh sách nơi gia công được phép"
                                       f" của hồ sơ pháp lý (được phép: {names})", {"type": "product", "id": pid}))
    items: list[dict] = []
    for pid in ids:
        check = checks.get(pid)
        if check is None:
            continue
        if has_doc_types(check, PROCESSOR_CONTRACT_DOC_TYPES):
            check = _drop_processor_contract_docs(check, int(products[pid].legal_status or 0), PROCESSOR_CONTRACT_DOC_TYPES)
        line = PRODUCT_LEGAL_LINES.get(int(check.display))
        if line is None:
            continue
        if int(check.display) == int(_D.NO_APPLICABLE_RECORD) and pid in not_allowed:
            dims = {d for r in (check.records or []) for d in r["excluded_by"]}
            if dims == {"processor"}:          # N4: một nguyên nhân một dòng
                continue
        code, level = line
        if can_legal:
            message, ref = f"Mã {products[pid].code}: {check.warning or check.label}", {"type": "product", "id": pid}
        else:
            message, ref = f"Mã {products[pid].code}: pháp lý sản phẩm {_lower_first(check.label)}", None
        items.append(_item("product_legal", level, code, message, ref))
    items += allowed_items
    if not can_allowed:
        items.append(_item("allowed_processor", "info", "legal_hidden", "Không đủ quyền xem nơi được phép của hồ sơ pháp lý"))
    return items


def check_processor(db: Session, user, supplier_id: int, product_ids: list[int] | None = None, company_id: int | None = None,
                    on_date: date | None = None) -> dict:
    """Kiểm một nơi gia công (và các mã định gửi làm, nếu có); luôn trả kết quả, không chặn."""
    supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
    if supplier is None:
        raise HTTPException(404, "Không tìm thấy nhà cung cấp")
    day = on_date or vn_today()
    day, warn_until = expiry.window(expiry.read_processor_warn_days(), day)
    items: list[dict] = []
    if not supplier.is_processor:
        items.append(_item("supplier", "info", "supplier_not_processor",
                           f"{supplier.code} chưa được đánh dấu là nơi gia công"))
    items += _contract_items(db, user, supplier, company_id, day, warn_until)
    items += _license_items(db, supplier, day, warn_until)
    items += _product_items(db, user, supplier, product_ids or [], company_id, day)
    level = max((i["level"] for i in items), key=LEVELS.index, default="ok")
    return {"supplier": {"id": supplier.id, "code": supplier.code, "name": supplier.name, "is_processor": bool(supplier.is_processor)},
            "on_date": day.isoformat(), "level": level, "items": items}
