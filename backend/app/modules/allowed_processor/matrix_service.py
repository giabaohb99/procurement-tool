"""Ma trận *nơi gia công được phép làm tên pháp lý nào* (B12 lõi) và ô chọn nơi gia công (duoc-CR-816, quyết 8, 9).

Mỗi dòng ma trận là một dòng phạm vi của hồ sơ pháp lý đang dùng trỏ tới một nhà cung cấp: (nơi gia công, tên pháp lý, số hồ sơ, quan hệ,
tình trạng hạn, ghi chú). Tình trạng hạn của hồ sơ = tình trạng XẤU NHẤT trong các giấy đang dùng (cùng luật `record_state`), tính bằng một
truy vấn con tương quan: số truy vấn cố định (một câu đếm, một câu trang, thêm một câu cho nhóm *hồ sơ không giới hạn*).
"""
from datetime import date

from sqlalchemy import String, func, or_, select
from sqlalchemy.orm import Session

from app.core import legal_codes as lc
from app.core.sort_order import build_blank_last_order, with_stable_tiebreak
from app.modules.legal_name.legal_state import DEFAULT_WARN_DAYS, doc_state_expr, today_and_warn_until
from app.modules.legal_name.lessee_names import load_lessee_names
from app.modules.legal_name.model import LegalDocument, LegalName, LegalRecord, LegalRecordScope
from app.modules.supplier.model import Supplier

SORT_KEYS = ("processor_name", "legal_name", "record_no")
MAX_PAGE_SIZE = 200
MAX_UNRESTRICTED = 200


def _fold_d(expr):
    """Đổi *đ* thành *d* trong SQL: MySQL tự bỏ qua dấu nhưng coi *đ* là chữ khác hẳn, nên gõ `dai tam` không ra *Đại Tâm*."""
    return func.replace(func.replace(expr, "đ", "d", type_=String), "Đ", "D", type_=String)


def _fold_key(text: str) -> str:
    return text.strip().replace("đ", "d").replace("Đ", "D")


def list_processor_options(db: Session, q: str, limit: int) -> list[dict]:
    """`[{id, code, name}]` của nhà cung cấp là nơi gia công đang dùng; `q` khớp mã (đầu chuỗi) hoặc tên."""
    stmt = select(Supplier.id, Supplier.code, Supplier.name).where(Supplier.is_processor.is_(True), Supplier.is_active.is_(True))
    key = _fold_key(q)
    if key:
        stmt = stmt.where(_fold_d(Supplier.code).startswith(key, autoescape=True) | _fold_d(Supplier.name).contains(key, autoescape=True))
    return [{"id": r.id, "code": r.code, "name": r.name}
            for r in db.execute(stmt.order_by(Supplier.name, Supplier.id).limit(limit))]


def list_allowed_matrix(db: Session, *, processor_id: int | None, legal_name_id: int | None, relation_type: int | None,
                        name_type: int | None, biz_status: int | None, page: int, page_size: int, sort_by: str | None,
                        sort_dir: str, q: str = "", today: date | None = None, warn_days: int = DEFAULT_WARN_DAYS) -> dict:
    """Một trang ma trận. `unrestricted_records` (hồ sơ của tên đang lọc không có dòng phạm vi nơi gia công) chỉ có khi lọc theo tên."""
    day, warn_until = today_and_warn_until(warn_days, today)
    D = LegalDocument
    state = (select(func.max(doc_state_expr(day, warn_until, D))).where(D.legal_record_id == LegalRecord.id, D.is_active.is_(True))
             .correlate(LegalRecord).scalar_subquery())
    conds = [LegalRecord.is_active.is_(True), LegalRecordScope.supplier_id.is_not(None)]
    for col, value in ((LegalRecordScope.supplier_id, processor_id), (LegalRecord.legal_name_id, legal_name_id),
                       (LegalRecordScope.relation_type, relation_type), (LegalName.category, name_type),
                       (LegalRecord.biz_status, biz_status)):
        if value is not None:
            conds.append(col == value)
    key = _fold_key(q)
    if key:
        conds.append(or_(*(_fold_d(col).contains(key, autoescape=True) for col in
                           (Supplier.code, Supplier.name, LegalName.code, LegalName.name, LegalRecordScope.note))))
    base = (select(LegalRecordScope.id).select_from(LegalRecordScope)
            .join(LegalRecord, LegalRecord.id == LegalRecordScope.legal_record_id)
            .join(LegalName, LegalName.id == LegalRecord.legal_name_id)
            .join(Supplier, Supplier.id == LegalRecordScope.supplier_id).where(*conds))
    total = db.scalar(select(func.count()).select_from(base.subquery())) or 0
    sort_expr = {"processor_name": Supplier.name, "legal_name": LegalName.name, "record_no": LegalRecord.record_no}[sort_by or "processor_name"]
    order = build_blank_last_order(sort_expr, sort_dir)
    if sort_by == "legal_name":
        order.append(LegalName.id.asc())             # pháp lý trùng tên: dòng của cùng một pháp lý đứng liền nhau
    order = with_stable_tiebreak(order, LegalRecordScope.id)
    stmt = (select(LegalRecordScope.id.label("scope_id"), Supplier.id.label("processor_id"), Supplier.code.label("processor_code"),
                   Supplier.name.label("processor_name"), LegalName.id.label("legal_name_id"), LegalName.code.label("legal_name_code"),
                   LegalName.name.label("legal_name"), LegalRecord.id.label("record_id"), LegalRecord.record_no,
                   LegalRecord.biz_status, LegalRecordScope.relation_type, LegalRecordScope.note, func.coalesce(state, 0).label("expiry_state"))
            .select_from(LegalRecordScope)
            .join(LegalRecord, LegalRecord.id == LegalRecordScope.legal_record_id)
            .join(LegalName, LegalName.id == LegalRecord.legal_name_id)
            .join(Supplier, Supplier.id == LegalRecordScope.supplier_id).where(*conds)
            .order_by(*order).offset((page - 1) * page_size).limit(page_size))
    items = [{"scope_id": r.scope_id, "processor_id": r.processor_id, "processor_code": r.processor_code,
              "processor_name": r.processor_name, "legal_name_id": r.legal_name_id, "legal_name_code": r.legal_name_code,
              "legal_name": r.legal_name, "record_id": r.record_id, "record_no": r.record_no,
              "relation_type": r.relation_type, "relation_label": lc.LEGAL_RELATION_SET.label_of(str(r.relation_type)),
              "expiry_state": int(r.expiry_state), "expiry_label": lc.LEGAL_EXPIRY_STATE_SET.label_of(str(int(r.expiry_state))),
              "biz_status": r.biz_status, "biz_status_label": lc.LEGAL_BIZ_STATUS_SET.label_of(str(r.biz_status)),
              "note": r.note} for r in db.execute(stmt)]
    lessees = load_lessee_names(db, sorted({i["legal_name_id"] for i in items}))
    for item in items:
        item["lessee_names"] = lessees.get(item["legal_name_id"], "")
    out = {"total": int(total), "items": items}
    if legal_name_id is not None:
        out["unrestricted_records"] = _unrestricted_records(db, legal_name_id)
    return out


def _unrestricted_records(db: Session, legal_name_id: int) -> list[dict]:
    """Hồ sơ đang dùng của tên mà KHÔNG có dòng phạm vi nhà cung cấp nào: không giới hạn nơi làm (nguyên tắc chỉ cảnh báo)."""
    has_scope = (select(LegalRecordScope.id)
                 .where(LegalRecordScope.legal_record_id == LegalRecord.id, LegalRecordScope.supplier_id.is_not(None)).exists())
    rows = db.execute(select(LegalRecord.id, LegalRecord.record_no)
                      .where(LegalRecord.legal_name_id == legal_name_id, LegalRecord.is_active.is_(True), ~has_scope)
                      .order_by(LegalRecord.record_no, LegalRecord.id).limit(MAX_UNRESTRICTED))
    return [{"record_id": r.id, "record_no": r.record_no} for r in rows]
