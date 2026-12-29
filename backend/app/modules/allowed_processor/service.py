"""Nơi gia công được phép làm một mã (duoc-CR-816, quyết 9; B12 lõi, thiết kế tệp 02).

`list_allowed_processors(db, product_ids, company_id=None)` -> `{product_id: AllowedProcessors}`. Cùng luật áp hồ sơ với
`legal_name/legal_check.py` (dùng chung `dimension_flags`, `record_state`, `doc_state_expr`) NHƯNG bỏ chiều nơi gia công: câu hỏi
ở đây là *"hồ sơ nào áp cho mã này, và các hồ sơ đó cho phép những nơi gia công nào"*. Chỉ thông tin, KHÔNG chặn (nguyên tắc chỉ cảnh báo):

* không hồ sơ nào áp cho mã -> `unrestricted = True`, `has_records = False` (không có luật thì không cấm ai);
* có hồ sơ áp mà một hồ sơ trong đó không có dòng phạm vi nơi gia công -> `unrestricted = True` (hồ sơ đó không giới hạn nơi làm);
* ngược lại -> `unrestricted = False`, `processors` là hợp các nơi gia công ở dòng phạm vi của các hồ sơ áp.

Hai truy vấn cố định cho cả lô mã: (1) mã x hồ sơ đang dùng x giấy đang dùng kèm cờ bốn chiều; (2) dòng phạm vi có nơi gia công của
các hồ sơ áp, nối nhà cung cấp.
"""
from dataclasses import dataclass, field

from sqlalchemy import and_, case, select
from sqlalchemy.orm import Session

from app.core import legal_codes as lc
from app.modules.legal_name.legal_check import DIMS, dimension_flags, record_state
from app.modules.legal_name.legal_state import DEFAULT_WARN_DAYS, doc_state_expr, today_and_warn_until
from app.modules.legal_name.model import LegalDocument, LegalName, LegalNameProduct, LegalRecord, LegalRecordScope
from app.modules.product.model import Product
from app.modules.supplier.model import Supplier

#  Bốn chiều trừ chiều nơi gia công (chính thứ ta đang liệt kê).
_APPLY_DIMS = tuple(d for d in DIMS if d != "processor")


@dataclass
class AllowedProcessors:
    has_records: bool = False
    unrestricted: bool = True
    processors: list[dict] = field(default_factory=list)


def list_allowed_processors(db: Session, product_ids: list[int], company_id: int | None = None, *,
                            warn_days: int = DEFAULT_WARN_DAYS) -> dict[int, AllowedProcessors]:
    """Nơi gia công được phép của từng mã. Mã không tồn tại thì vắng mặt. Đúng hai truy vấn, không ném lỗi chặn.

    `warn_days`: ngưỡng *sắp hết hạn*; nơi gọi đọc `read_legal_warn_days()` MỘT lần (cùng cấu hình với cảnh báo pháp lý của thẻ)."""
    ids = sorted({int(i) for i in product_ids})
    if not ids:
        return {}
    day, warn_until = today_and_warn_until(warn_days, None)
    P, L, N, R, D = Product, LegalNameProduct, LegalName, LegalRecord, LegalDocument
    oks = dimension_flags(company_id, None)
    stmt = (select(P.id, R.id.label("rid"), R.record_no, N.name.label("legal_name"),
                   *[case((oks[d], 1), else_=0).label(f"ok_{d}") for d in _APPLY_DIMS],
                   D.id.label("did"), D.is_renewing, doc_state_expr(day, warn_until, D).label("dstate"))
            .select_from(P)
            .outerjoin(L, L.product_id == P.id).outerjoin(N, N.id == L.legal_name_id)
            .outerjoin(R, and_(R.legal_name_id == L.legal_name_id, R.is_active.is_(True)))
            .outerjoin(D, and_(D.legal_record_id == R.id, D.is_active.is_(True)))
            .where(P.id.in_(ids)).order_by(P.id, L.id, R.id, D.id))
    result: dict[int, AllowedProcessors] = {}
    records: dict[int, dict[int, dict]] = {}          # product_id -> record_id -> {record_no, documents}
    for row in db.execute(stmt):
        result.setdefault(row.id, AllowedProcessors())
        recs = records.setdefault(row.id, {})
        if row.rid is None or not all(getattr(row, f"ok_{d}") for d in _APPLY_DIMS):
            continue
        rec = recs.setdefault(row.rid, {"record_no": row.record_no, "legal_name": row.legal_name, "documents": []})
        if row.did is not None:
            rec["documents"].append({"state": row.dstate, "is_renewing": bool(row.is_renewing)})
    record_ids = sorted({rid for recs in records.values() for rid in recs})
    scopes: dict[int, list] = {}
    if record_ids:
        srows = db.execute(
            select(LegalRecordScope.legal_record_id, LegalRecordScope.supplier_id, LegalRecordScope.relation_type,
                   Supplier.code, Supplier.name)
            .join(Supplier, Supplier.id == LegalRecordScope.supplier_id)
            .where(LegalRecordScope.legal_record_id.in_(record_ids))
            .order_by(LegalRecordScope.legal_record_id, Supplier.name, LegalRecordScope.id))
        for r in srows:
            scopes.setdefault(r.legal_record_id, []).append(r)
    for pid, out in result.items():
        recs = records.get(pid, {})
        out.has_records = bool(recs)
        out.unrestricted = (not recs) or any(rid not in scopes for rid in recs)
        seen: set[tuple[int, int]] = set()
        for rid, rec in recs.items():
            state = record_state(rec["documents"])
            renewing = any(d["state"] == int(lc.LegalExpiryState.EXPIRED_RENEWING) for d in rec["documents"])
            for s in scopes.get(rid, []):
                if (rid, s.supplier_id) in seen:
                    continue
                seen.add((rid, s.supplier_id))
                out.processors.append({
                    "supplier_id": s.supplier_id, "code": s.code, "name": s.name, "legal_record_id": rid,
                    "record_no": rec["record_no"], "legal_name": rec["legal_name"], "relation_type": s.relation_type,
                    "relation_label": lc.LEGAL_RELATION_SET.label_of(str(s.relation_type)),
                    "expiry_state": state, "is_renewing": renewing})
    return result
