"""Danh sách THEO HỒ SƠ (báo cáo B10, duoc-CR-915): một dòng một hồ sơ pháp lý, lọc và xếp tại máy chủ, kèm xuất Excel.

Số truy vấn CỐ ĐỊNH bất kể số hồ sơ: đếm, trang (nối tên, công ty nhận hóa đơn, bảng dẫn xuất gom giấy theo hồ sơ), rồi các truy vấn gom
bằng `IN` cho bên, phạm vi, tên đối tượng, số mã. Nhận `scope_filter` từ controller (`apply_scope` thật).
"""
from collections import defaultdict
from collections.abc import Callable
from datetime import date

from fastapi import HTTPException
from sqlalchemy import and_, case, func, select
from sqlalchemy.orm import Session

from app.core import legal_codes as lc
from app.core.export_xlsx import Col, check_row_limit
from app.core.sort_order import build_blank_last_order
from app.core.text_fold import fold
from app.modules.company.model import Company
from app.modules.export_log.xlsx_log import finish_xlsx_export

from .legal_state import doc_state_expr, read_legal_warn_days, today_and_warn_until
from .model import LegalDocument, LegalName, LegalRecord, LegalRecordParty, LegalRecordScope
from .record_applicability import count_applied_products
from .record_filters import RecordFilters, build_conditions
from .processor_visibility import HIDDEN_TEXT, hide_processors_for
from .serializer import load_name_maps, party_out, scope_out

UNLIMITED = "Mọi mã mang tên này"          # hồ sơ không có dòng phạm vi; cùng chữ với trang tên pháp lý
COLUMNS = [
    Col("legal_name", "Tên pháp lý", width=36), Col("legal_name_code", "Mã pháp lý", width=16),
    Col("parties_text", "Các bên", width=44), Col("category_label", "Loại", width=20), Col("active_ingredient", "Hoạt chất", width=30),
    Col("biz_status_label", "Hiện trạng", width=20), Col("ownership_type_label", "Hình thức sở hữu", width=24),
    Col("supply_mode_label", "Nguồn hàng", width=18), Col("state_label", "Tình trạng hạn", width=20),
    Col("nearest_valid_to", "Ngày hết hạn gần nhất", kind="date", width=16), Col("scopes_text", "Phạm vi", width=44),
    Col("invoice_company_name", "Công ty nhận hóa đơn", width=30), Col("product_count", "Số mã đang dùng", kind="int", width=14),
    Col("is_active", "Đang dùng", kind="bool", width=11),
]


def _summarize_documents(day: date, warn_until: date):
    """Bảng dẫn xuất: tình trạng xấu nhất và ngày hết hạn gần nhất của giấy ĐANG DÙNG, theo hồ sơ (giấy vô hạn không có ngày)."""
    D = LegalDocument
    return (select(D.legal_record_id.label("record_id"), func.max(doc_state_expr(day, warn_until, D)).label("state"),
                   func.min(case((D.is_perpetual.is_(True), None), else_=D.valid_to)).label("nearest"))
            .where(D.is_active.is_(True)).group_by(D.legal_record_id).subquery())


def _category_rank():
    """Loại xếp theo NHÃN đang hiện (chữ cái), không theo mã số."""
    ordered = sorted(lc.LEGAL_CATEGORY_LABELS, key=lambda c: fold(lc.LEGAL_CATEGORY_LABELS[c]))
    return case({int(c): i for i, c in enumerate(ordered)}, value=LegalName.category, else_=len(ordered))


def _sort_clauses(sort_by: str, sort_dir: str, state, nearest) -> list:
    """Trống là theo tên. Khóa lạ là 422. Ô trống luôn cuối; trùng giá trị thì theo tên rồi id (nhiều pháp lý trùng tên, duoc-CR-919)."""
    keys = {"legal_name": LegalName.name, "category": _category_rank(), "biz_status": LegalRecord.biz_status, "state": state,
            "nearest_valid_to": nearest}
    key = sort_by.strip() or "legal_name"
    if key not in keys:
        raise HTTPException(422, "Khóa xếp không hợp lệ: " + ", ".join(sorted(keys)))
    order = build_blank_last_order(keys[key], sort_dir)
    if key != "legal_name":
        order.append(LegalName.name.asc())
    return [*order, LegalRecord.id.asc()]


def _build_query(db: Session, scope_filter: Callable, filters: RecordFilters, sort_by: str, sort_dir: str):
    docs = _summarize_documents(*today_and_warn_until(read_legal_warn_days()))
    state = func.coalesce(docs.c.state, int(lc.LegalExpiryState.NO_DOCUMENT))
    query = (db.query(LegalRecord, LegalName, Company.name, state, docs.c.nearest)
             .join(LegalName, LegalName.id == LegalRecord.legal_name_id)
             .outerjoin(Company, Company.id == LegalRecord.invoice_in_company_id)
             .outerjoin(docs, docs.c.record_id == LegalRecord.id)
             .filter(and_(True, *build_conditions(filters, state))))
    return scope_filter(query), _sort_clauses(sort_by, sort_dir, state, docs.c.nearest)


def _group_children(db: Session, model, ids: list[int]) -> dict[int, list]:
    out: dict[int, list] = defaultdict(list)
    for row in db.query(model).filter(model.legal_record_id.in_(ids)).order_by(model.id):
        out[row.legal_record_id].append(row)
    return out


def _serialize_rows(db: Session, rows: list) -> list[dict]:
    if not rows:
        return []
    ids = [r[0].id for r in rows]
    parties, scopes = _group_children(db, LegalRecordParty, ids), _group_children(db, LegalRecordScope, ids)
    names = load_name_maps(db, [p for g in parties.values() for p in g], [s for g in scopes.values() for s in g], [])
    counts = count_applied_products(db, [r[0] for r in rows])
    return [{"id": r.id, "record_no": r.record_no, "legal_name_id": n.id, "legal_name": n.name, "legal_name_code": n.code,
             "category": n.category, "category_label": lc.LEGAL_CATEGORY_SET.label_of(str(n.category)),
             "active_ingredient": n.active_ingredient,
             "biz_status": r.biz_status, "biz_status_label": lc.LEGAL_BIZ_STATUS_SET.label_of(str(r.biz_status)),
             "ownership_type": r.ownership_type, "ownership_type_label": lc.LEGAL_OWNERSHIP_SET.label_of(str(r.ownership_type)),
             "supply_mode": r.supply_mode, "supply_mode_label": lc.LEGAL_SUPPLY_MODE_SET.label_of(str(r.supply_mode)),
             "invoice_in_company_id": r.invoice_in_company_id, "invoice_company_name": invoice_company or "",
             "is_active": r.is_active, "state": int(state), "state_label": lc.LEGAL_EXPIRY_STATE_SET.label_of(str(int(state))),
             "nearest_valid_to": nearest.isoformat() if nearest else None,
             "parties": [party_out(p, names) for p in parties[r.id]], "scopes": [scope_out(s, names) for s in scopes[r.id]],
             "product_count": counts.get(r.id, 0)}
            for r, n, invoice_company, state, nearest in rows]


def list_records(db: Session, scope_filter: Callable, filters: RecordFilters, sort_by: str, sort_dir: str, offset: int, limit: int) -> dict:
    """`{total, items}` của trang."""
    query, order = _build_query(db, scope_filter, filters, sort_by, sort_dir)
    total = query.count()
    return {"total": total, "items": _serialize_rows(db, query.order_by(*order).offset(offset).limit(limit).all())}


def _describe_scope(s: dict) -> str:
    for label, name in (("Thương hiệu", s["brand_name"]), ("Công ty", s["company_name"]), ("Nơi gia công", s["supplier_name"]),
                        ("Mã", s["product_code"])):
        if name:
            return f"{label}: {name}"
    return ""


def _to_export_row(item: dict) -> dict:
    parties = [f"{p['party_role_label']}: {p['company_name'] or p['supplier_name'] or p['party_name']}" for p in item["parties"]]
    scopes = [text for text in map(_describe_scope, item["scopes"]) if text]
    if item.get("processors_hidden"):
        scopes.append(HIDDEN_TEXT)
    nearest = item["nearest_valid_to"]
    return {**item, "parties_text": "; ".join(parties), "scopes_text": "; ".join(scopes) if item["scopes"] or scopes else UNLIMITED,
            "nearest_valid_to": date.fromisoformat(nearest) if nearest else None}


def export_records(db: Session, user, scope_filter: Callable, filters: RecordFilters, sort_by: str, sort_dir: str):
    """Cùng bộ lọc, thứ tự với danh sách. Quá 5.000 dòng thì 400. Ghi `tab_export_log`."""
    query, order = _build_query(db, scope_filter, filters, sort_by, sort_dir)
    check_row_limit(query.count())
    items = _serialize_rows(db, query.order_by(*order).all())
    hide_processors_for(db, user, items)
    rows = [_to_export_row(i) for i in items]
    return finish_xlsx_export(db, user, "legal_name", "ho-so-phap-ly", COLUMNS, rows, "Ho so phap ly",
                              {**filters.as_log(), "sort_by": sort_by, "sort_dir": sort_dir if sort_by else ""})
