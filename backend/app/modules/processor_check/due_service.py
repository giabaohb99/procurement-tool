"""Màn hạn gộp *Hạn giấy tờ nơi gia công* (bao-CR-818, HGP-06, phase-01 mục 5.1).

Gộp hai nguồn: hợp đồng gia công (`tab_contract`, khi người xem có `contract.read`, lọc `apply_scope`) và giấy phép nơi gia công
(khi có `supplier_license.read`). Số dòng nhỏ (vài trăm) nên gộp, xếp, phân trang trong Python sau hai truy vấn đã lọc; thêm hai truy
vấn tra tên nhà cung cấp và công ty. Bốn số đếm cho bốn ô đầu màn đếm trên cùng bộ lọc trừ ô Tình trạng (bấm ô là lọc).
"""
from datetime import date

from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, user_has_permission
from app.core.scoping import apply_scope
from app.core.supplier_license_codes import SUPPLIER_LICENSE_TYPE_SET, license_label
from app.modules.company.model import Company
from app.modules.contract.model import Contract
from app.modules.supplier.model import Supplier

from . import expiry
from .model import SupplierLicense

#  Mã tình trạng ở tham số `state` -> số `LegalExpiryState`.
STATE_CODES = {"valid": expiry.VALID, "soon": expiry.SOON, "missing_date": expiry.NO_DATE, "renewing": expiry.RENEWING,
               "expired": expiry.EXPIRED}
ATTENTION = ("soon", "missing_date", "renewing", "expired")
SORT_KEYS = ("end_date", "supplier", "kind", "state")
#  Hợp đồng đã thanh lý / hủy không cần nhắc hạn (cùng luật chuông bỏ hợp đồng thanh lý).
_CLOSED_CONTRACT_STATUSES = ("liquidated", "cancelled")


def _like(text: str) -> str:
    return "%" + text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"


def _parse_kind(kind: str | None) -> tuple[bool, bool, int | None]:
    """(lấy hợp đồng, lấy giấy phép, loại giấy) từ `kind`: trống = cả hai; `contract`; `license`; `license:<số loại>`."""
    kind = (kind or "").strip()
    if not kind:
        return True, True, None
    if kind == "contract":
        return True, False, None
    if kind == "license":
        return False, True, None
    if kind.startswith("license:") and kind[8:].isdigit():
        return False, True, int(kind[8:])
    return True, True, None


def _contract_rows(db: Session, user, q: str, supplier: Supplier | None, company_id: int | None, day: date,
                   warn_until: date) -> list[dict]:
    query = db.query(Contract).filter(Contract.is_processing.is_(True), Contract.is_deleted.is_(False),
                                      Contract.party_type == "supplier",
                                      Contract.status.notin_(_CLOSED_CONTRACT_STATUSES))
    if supplier is not None:
        query = query.filter(Contract.party_code == supplier.code)
    if company_id is not None:
        query = query.filter(Contract.company_id == company_id)
    if q:
        codes = db.query(Supplier.code).filter(or_(Supplier.name.ilike(_like(q)), Supplier.code.ilike(_like(q))))
        query = query.filter(or_(Contract.code.ilike(_like(q)), Contract.party_name.ilike(_like(q)),
                                 Contract.party_code.in_(codes)))
    query = apply_scope(query, Contract, "contract", user, get_perm_profile(db, user), "read")
    out = []
    for c in query.all():
        end = expiry.parse_contract_date(c.end_date)
        left = expiry.days_left(end, day)
        state = expiry.compute_contract_expiry_state(c.end_date, bool(c.is_renewing), day, warn_until)
        out.append({"kind": "contract", "id": c.id, "supplier_code": c.party_code, "supplier_name": c.party_name,
                    "type_label": "Hợp đồng gia công", "doc_label": c.code, "company_id": c.company_id or None,
                    "end_date": end.isoformat() if end else None, "days_left": left, "days_text": expiry.days_text(left),
                    "state": state, "state_label": expiry.state_label(state), "renewal_note": c.renewal_note or "",
                    "is_renewing": bool(c.is_renewing), "link": f"/contracts/{c.id}"})
    return out


def _license_rows(db: Session, q: str, supplier: Supplier | None, license_type: int | None, day: date,
                  warn_until: date) -> list[dict]:
    query = db.query(SupplierLicense, Supplier.code, Supplier.name).join(Supplier, Supplier.id == SupplierLicense.supplier_id) \
        .filter(SupplierLicense.is_active.is_(True))
    if supplier is not None:
        query = query.filter(SupplierLicense.supplier_id == supplier.id)
    if license_type is not None:
        query = query.filter(SupplierLicense.license_type == license_type)
    if q:
        query = query.filter(or_(SupplierLicense.license_no.ilike(_like(q)), SupplierLicense.license_name.ilike(_like(q)),
                                 Supplier.name.ilike(_like(q)), Supplier.code.ilike(_like(q))))
    out = []
    for lic, scode, sname in query.all():
        state = expiry.compute_expiry_state(lic.valid_to, lic.is_perpetual, lic.is_renewing, day, warn_until)
        left = None if lic.is_perpetual else expiry.days_left(lic.valid_to, day)
        name = license_label(lic.license_type, lic.license_name)
        out.append({"kind": "license", "id": lic.id, "supplier_id": lic.supplier_id, "supplier_code": scode, "supplier_name": sname,
                    "type_label": SUPPLIER_LICENSE_TYPE_SET.label_of(str(int(lic.license_type))),
                    "doc_label": name + (f" số {lic.license_no}" if lic.license_no else ""), "company_id": None,
                    "end_date": lic.valid_to.isoformat() if lic.valid_to else None, "days_left": left,
                    "days_text": expiry.days_text(left), "state": state, "state_label": expiry.state_label(state),
                    "renewal_note": lic.renewal_note or "", "is_renewing": bool(lic.is_renewing),
                    "link": f"/suppliers/{lic.supplier_id}?tab=licenses&license={lic.id}"})
    return out


def _sort_key(sort_by: str):
    def by_end(r):
        return (r["end_date"] is None, r["end_date"] or "")
    if sort_by == "supplier":
        return lambda r: ((r["supplier_name"] or "").lower(), *by_end(r), r["kind"], r["id"])
    if sort_by == "kind":
        return lambda r: (r["kind"], r["type_label"], *by_end(r), r["id"])
    if sort_by == "state":
        return lambda r: (-r["state"], *by_end(r), r["kind"], r["id"])
    return lambda r: (*by_end(r), r["kind"], r["id"])


#  Giá trị của CỘT ĐANG XẾP; rỗng thì dòng đó luôn xuống cuối ở cả hai chiều (luật duoc-CR-744, `core/sort_order.py`).
_PRIMARY = {
    "end_date": lambda r: r["end_date"] or "",
    "supplier": lambda r: (r["supplier_name"] or "").lower(),
    "kind": lambda r: (r["kind"], r["type_label"]),
    "state": lambda r: -r["state"],
}


def sort_rows(rows: list[dict], sort_by: str, sort_dir: str) -> list[dict]:
    """Xếp dòng màn hạn: cột chính theo chiều chọn, ô trống cuối ở cả hai chiều, khóa phụ (ngày, loại, id) luôn tăng dần.

    Đảo cả khóa bằng `reverse` là đưa ô trống lên đầu khi xếp giảm (rà cụm 1, N3). Ở đây xếp tăng đủ khóa trước, rồi xếp lại theo
    riêng cột chính (Python xếp ổn định nên khóa phụ giữ nguyên thứ tự), cuối cùng dồn dòng trống xuống dưới.
    """
    sort_by = sort_by if sort_by in SORT_KEYS else "end_date"
    primary = _PRIMARY[sort_by]
    rows = sorted(rows, key=_sort_key(sort_by))
    if sort_dir == "desc":
        rows.sort(key=primary, reverse=True)
    blank = [r for r in rows if primary(r) in ("", None)]
    return [r for r in rows if primary(r) not in ("", None)] + blank


def list_due(db: Session, user, *, q: str = "", states: list[str] | None = None, kind: str | None = None,
             supplier_id: int | None = None, company_id: int | None = None, within_days: int | None = None,
             page: int = 1, size: int = 50, sort_by: str = "end_date", sort_dir: str = "asc", today: date | None = None) -> dict:
    """Danh sách giấy tờ nơi gia công cần chú ý, kèm bốn số đếm; người xem chỉ thấy phần mình có quyền đọc."""
    day, warn_until = expiry.window(within_days or expiry.read_processor_warn_days(), today)
    want_contract, want_license, license_type = _parse_kind(kind)
    see_contract = user_has_permission(db, user, "contract", "read")
    see_license = user_has_permission(db, user, "supplier_license", "read")
    supplier = None
    if supplier_id is not None:
        supplier = db.query(Supplier).filter(Supplier.id == supplier_id).first()
        if supplier is None:
            return {"total": 0, "items": [], "counts": dict.fromkeys(ATTENTION, 0), "warn_days": (warn_until - day).days,
                    "sections": {"contract": see_contract, "license": see_license}}
    q = (q or "").strip()
    rows: list[dict] = []
    if want_contract and see_contract:
        rows += _contract_rows(db, user, q, supplier, company_id, day, warn_until)
    if want_license and see_license:
        rows += _license_rows(db, q, supplier, license_type, day, warn_until)
    codes = {r["supplier_code"] for r in rows if r["kind"] == "contract" and r["supplier_code"]}
    if codes:
        found = {code: (sid, name) for sid, code, name in
                 db.query(Supplier.id, Supplier.code, Supplier.name).filter(Supplier.code.in_(codes))}
        for r in rows:
            if r["kind"] == "contract" and r["supplier_code"] in found:
                r["supplier_id"], r["supplier_name"] = found[r["supplier_code"]][0], found[r["supplier_code"]][1] or r["supplier_name"]
    company_ids = {r["company_id"] for r in rows if r["company_id"]}
    names = ({cid: short or name for cid, short, name in
              db.query(Company.id, Company.short_name, Company.name).filter(Company.id.in_(company_ids))}
             if company_ids else {})
    for r in rows:
        r.setdefault("supplier_id", None)
        r["company_name"] = names.get(r["company_id"], "") if r["company_id"] else ""
    counts = {s: sum(1 for r in rows if r["state"] == STATE_CODES[s]) for s in ATTENTION}
    wanted = {STATE_CODES[s] for s in (states or ATTENTION) if s in STATE_CODES}
    rows = [r for r in rows if r["state"] in wanted]
    rows = sort_rows(rows, sort_by, sort_dir)
    start = (page - 1) * size
    return {"total": len(rows), "items": rows[start:start + size], "counts": counts, "warn_days": (warn_until - day).days,
            "sections": {"contract": see_contract, "license": see_license}}
