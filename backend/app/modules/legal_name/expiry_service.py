"""T7: danh sách giấy pháp lý sắp hết hạn / đã hết hạn / đang gia hạn (duoc-CR-812, tệp 01 mục 10.3 T7, nghiệm thu D8, báo cáo B11 phần lõi).

Năm truy vấn CỐ ĐỊNH bất kể số giấy: trang giấy (nối hồ sơ, tên), tổng số, và ba truy vấn nhỏ cho SỐ MÃ BỊ ẢNH HƯỞNG của các hồ sơ trong trang.
Chỉ giấy và hồ sơ đang dùng; mặc định chỉ hồ sơ `biz_status = 1` (đang kinh doanh), bỏ được bằng `only_in_business=False`.
Dùng lại biểu thức tình trạng và tham số ngưỡng của `legal_state` (ngưỡng là `within_days`, truyền vào; không đọc cấu hình ở đây).

Số mã bị ảnh hưởng của một hồ sơ = mã mang tên đó, hồ sơ áp cho mã (chiều mã và thương hiệu; công ty, nơi làm chưa biết nên bỏ qua),
VÀ tình trạng tốt nhất của mã qua MỌI hồ sơ áp dụng có giấy vẫn xấu hơn còn hạn (B11: còn một hồ sơ khác còn hạn thì mã không tính).
Phạm vi dữ liệu: nơi gọi truyền `scope_filter` (controller bọc `apply_scope` thật lên truy vấn trang giấy).
"""
from datetime import date
from typing import Callable

from sqlalchemy import and_, func, or_, select
from sqlalchemy.orm import Session

from app.core import legal_codes as lc
from app.core.sort_order import build_blank_last_order, with_stable_tiebreak
from app.modules.product.model import Product

from .legal_state import doc_state_expr, today_and_warn_until
from .model import LegalDocument, LegalName, LegalNameProduct, LegalRecord, LegalRecordScope
from .record_applicability import applies_to_product, load_product_scopes
from .record_filters import MIN_SEARCH_CHARS, has_scope, match_name_text

STATE_FILTERS = {"soon": lc.LegalExpiryState.EXPIRING_SOON, "missing_date": lc.LegalExpiryState.MISSING_DATE,
                 "renewing": lc.LegalExpiryState.EXPIRED_RENEWING, "expired": lc.LegalExpiryState.EXPIRED}
_DEFAULT_STATES = (int(lc.LegalExpiryState.EXPIRING_SOON), int(lc.LegalExpiryState.EXPIRED_RENEWING), int(lc.LegalExpiryState.EXPIRED))


def _affected_products(db: Session, record_ids: list[int], today: date, warn_until: date) -> dict[int, int]:
    """{id hồ sơ: số mã bị ảnh hưởng} cho các hồ sơ của trang. Bốn truy vấn nhỏ rồi tính trong Python.

    Bản đầu viết một truy vấn SQL với `best` là truy vấn con tương quan trên bảng dẫn xuất: trung vị 223 ms trên dữ liệu tổng hợp D8
    (bảng dẫn xuất không có chỉ mục nên mỗi mã quét lại cả bảng). Tách ra bốn truy vấn (các mã gắn pháp lý trong trang kèm MỌI
    pháp lý khác của chúng, tình trạng hồ sơ của các pháp lý đó, dòng phạm vi chiều mã / thương hiệu) rồi ghép trong bộ nhớ: số truy vấn vẫn cố định, chỉ vài ms.
    """
    if not record_ids:
        return {}
    D, R, L = LegalDocument, LegalRecord, LegalNameProduct
    page_names = [n for (n,) in db.execute(select(R.legal_name_id).where(R.id.in_(record_ids)))]
    on_page = select(L.product_id).where(L.legal_name_id.in_(page_names))
    products: dict[int, tuple[int | None, list[int]]] = {}         # mã -> (thương hiệu, mọi pháp lý của mã)
    for product_id, brand_id, nid in db.execute(select(Product.id, Product.brand_id, L.legal_name_id)
                                                .join(L, L.product_id == Product.id).where(Product.id.in_(on_page))):
        products.setdefault(product_id, (brand_id, []))[1].append(nid)
    names = {n for _, nids in products.values() for n in nids}
    records = db.execute(
        select(R.id, R.legal_name_id, func.coalesce(func.max(doc_state_expr(today, warn_until, D)), 0))
        .select_from(R).outerjoin(D, and_(D.legal_record_id == R.id, D.is_active.is_(True)))
        .where(R.is_active.is_(True), R.legal_name_id.in_(names)).group_by(R.id, R.legal_name_id)).all()
    by_name: dict[int, list[tuple[int, int]]] = {}
    for rid, nid, state in records:
        by_name.setdefault(nid, []).append((rid, int(state)))
    scope_of = load_product_scopes(db, [rid for rows in by_name.values() for rid, _ in rows])
    page_ids, out = set(record_ids), dict.fromkeys(record_ids, 0)
    bad = int(lc.LegalExpiryState.VALID)
    for product_id, (brand_id, nids) in products.items():
        hits = [(rid, st) for nid in nids for rid, st in by_name.get(nid, []) if applies_to_product(scope_of.get(rid), product_id, brand_id)]
        best = min((st for _, st in hits if st > 0), default=None)
        if best is not None and best > bad:
            for rid, _ in hits:
                if rid in page_ids:
                    out[rid] += 1
    return out


def _count_by_state(base, state_expr) -> dict[str, int]:
    """Số giấy của bốn tình trạng cần chú ý, cùng tên khóa với `counts` của `/api/processor-documents/due`."""
    found = {int(state): n for state, n in base.order_by(None).with_entities(state_expr, func.count()).group_by(state_expr).all()}
    return {key: found.get(int(code), 0) for key, code in STATE_FILTERS.items()}


def list_expiring(db: Session, scope_filter: Callable, within_days: int, states: list[str] | None, doc_type: int | None,
                  only_in_business: bool, page: int, size: int, today: date | None = None, *, processor_id: int | None = None,
                  brand_id: int | None = None, q: str = "", exclude_doc_type: int | None = None, with_counts: bool = False) -> dict:
    """Trang giấy pháp lý cần chú ý. `states` rỗng thì lấy sắp hết hạn, đang gia hạn, hết hạn (không lấy *thiếu ngày*).

    `processor_id`: giấy ghi chính nơi gia công đó, hoặc giấy của hồ sơ có nơi đó trong phạm vi; `brand_id`: hồ sơ có thương hiệu đó
    trong phạm vi. Hồ sơ không giới hạn KHÔNG tính là khớp. `q`: tên, mã tên, hoạt chất, số giấy (dưới 2 ký tự bỏ qua).
    `with_counts`: thêm khóa `counts` = số giấy theo từng tình trạng của cùng bộ lọc, không kể ô tình trạng (thêm một truy vấn).
    """
    day, warn_until = today_and_warn_until(within_days, today)
    D, R, N = LegalDocument, LegalRecord, LegalName
    state_expr = doc_state_expr(day, warn_until, D)
    wanted = tuple(int(STATE_FILTERS[s]) for s in states) if states else _DEFAULT_STATES
    base = (db.query(D, R.record_no, R.legal_name_id, R.biz_status, N.name, N.code, state_expr.label("state"))
            .join(R, R.id == D.legal_record_id).join(N, N.id == R.legal_name_id)
            .filter(D.is_active.is_(True), R.is_active.is_(True)))
    if only_in_business:
        base = base.filter(R.biz_status == int(lc.LegalBizStatus.IN_BUSINESS))
    if doc_type is not None:
        base = base.filter(D.doc_type == doc_type)
    if exclude_doc_type is not None:
        base = base.filter(D.doc_type != exclude_doc_type)
    if processor_id is not None:
        base = base.filter(or_(D.supplier_id == processor_id, has_scope(LegalRecordScope.supplier_id, processor_id)))
    if brand_id is not None:
        base = base.filter(has_scope(LegalRecordScope.brand_id, brand_id))
    if len(q.strip()) >= MIN_SEARCH_CHARS:
        base = base.filter(or_(match_name_text(q), D.doc_no.contains(q.strip(), autoescape=True)))
    base = scope_filter(base)
    counts = _count_by_state(base, state_expr) if with_counts else None
    base = base.filter(state_expr.in_(wanted))
    total = base.order_by(None).count()
    order = with_stable_tiebreak(build_blank_last_order(D.valid_to, "asc"), D.id)
    rows = base.order_by(*order).offset((page - 1) * size).limit(size).all()
    affected = _affected_products(db, sorted({r[0].legal_record_id for r in rows}), day, warn_until)
    items = [{"id": d.id, "legal_record_id": d.legal_record_id, "record_no": record_no, "record_biz_status": biz,
              "legal_name_id": name_id, "legal_name": name, "legal_name_code": code,
              "doc_type": d.doc_type, "doc_type_label": lc.LEGAL_DOC_TYPE_SET.label_of(str(d.doc_type)), "doc_no": d.doc_no,
              "valid_from": d.valid_from.isoformat() if d.valid_from else None,
              "valid_to": d.valid_to.isoformat() if d.valid_to else None, "is_renewing": d.is_renewing,
              "renewal_note": d.renewal_note, "state": int(state), "state_label": lc.LEGAL_EXPIRY_STATE_SET.label_of(str(int(state))),
              "days_left": (d.valid_to - day).days if d.valid_to else None,
              "affected_products": affected.get(d.legal_record_id, 0)}
             for d, record_no, name_id, biz, name, code, state in rows]
    data = {"total": total, "page": page, "size": size, "within_days": within_days, "items": items}
    return data if counts is None else {**data, "counts": counts}
