"""Hàm kiểm pháp lý của mã — MỘT hàm, mọi nơi cùng gọi (duoc-CR-812, tệp 01 mục 6.8). KHÔNG BAO GIỜ chặn: chỉ nhãn và câu cảnh báo.

`check_product_legal(db, product_ids, company_id, processor_id, today, warn_days, detail)` -> `{product_id: LegalCheck}`.

Đúng MỘT truy vấn cho mọi mã (kể cả `detail=True`, vì danh sách hồ sơ và giấy tờ đi chung trong các dòng trả về): mỗi dòng là
(mã, hồ sơ đang dùng của tên, giấy đang dùng của hồ sơ). Hồ sơ không có giấy ra một dòng giấy rỗng, biểu thức tình trạng trả NULL cho
dòng đó nên hồ sơ không giấy có tình trạng 0, KHÔNG thành *thiếu ngày*. Điều kiện phạm vi bốn chiều (mã, thương hiệu, công ty, nơi
gia công) viết bằng `EXISTS` đặt thẳng trong danh sách chọn (không `LATERAL`: bộ kiểm chạy SQLite). Chiều đầu vào trống (công ty,
nơi làm chưa biết; thương hiệu của mã trống) thì bỏ qua chiều đó, không loại hồ sơ.

Ba số của mỗi mã (đúng `03-truy-xuat.py`): `n_rec` hồ sơ đang dùng của tên; `n_app` hồ sơ áp cho mã, ĐẾM CẢ hồ sơ không giấy;
`best` = tình trạng nhỏ nhất CHỈ trên hồ sơ áp có tình trạng > 0 (hồ sơ không giấy không được lấn hồ sơ hết hạn).
Hiện trên mã: không id hay `n_rec = 0` -> `legal_status`; `n_app = 0` -> 8; `best` trống -> `legal_status`; còn lại `best + 2`.
Chỉ xét hồ sơ và giấy `is_active`; `biz_status` của hồ sơ và `is_active` của tên KHÔNG ảnh hưởng.
"""
from dataclasses import dataclass, field
from datetime import date

from sqlalchemy import and_, case, exists, or_, select, true
from sqlalchemy.orm import Session

from app.core import legal_codes as lc
from app.modules.product.model import Product

from .legal_state import DEFAULT_WARN_DAYS, doc_state_expr, today_and_warn_until
from .model import LegalDocument, LegalName, LegalNameProduct, LegalRecord, LegalRecordScope

DIMS = ("product", "brand", "company", "processor")
DIM_LABELS = {"product": "mã", "brand": "thương hiệu", "company": "công ty", "processor": "nơi gia công"}
_DIM_COLUMN = {"product": LegalRecordScope.product_id, "brand": LegalRecordScope.brand_id,
               "company": LegalRecordScope.company_id, "processor": LegalRecordScope.supplier_id}


@dataclass
class LegalCheck:
    product_id: int
    display: int
    label: str
    warning: str = ""
    records: list[dict] | None = field(default=None)       # chỉ có khi `detail=True`
    decided_record_id: int | None = None                   # hồ sơ máy lấy để kết luận; chỉ có khi `detail=True` (duoc-CR-896)

    def to_dict(self) -> dict:
        out = {"product_id": self.product_id, "display": self.display, "label": self.label, "warning": self.warning}
        if self.records is not None:
            out["records"] = self.records
            out["decided_record_id"] = self.decided_record_id
        return out


def _dim_ok(dim: str, value):
    """Điều kiện KHÔNG loại hồ sơ ở một chiều: đầu vào trống, hoặc hồ sơ không có dòng chiều đó, hoặc giá trị nằm trong các dòng."""
    if value is None:
        return true()
    col = _DIM_COLUMN[dim]
    has_any = exists().where(LegalRecordScope.legal_record_id == LegalRecord.id, col.is_not(None))
    has_value = exists().where(LegalRecordScope.legal_record_id == LegalRecord.id, col == value)
    ok = or_(~has_any, has_value)
    return or_(value.is_(None), ok) if hasattr(value, "is_") else ok


def dimension_flags(company_id: int | None = None, processor_id: int | None = None) -> dict:
    """Điều kiện bốn chiều áp hồ sơ cho mã (dùng chung với `allowed_processor`, duoc-CR-816): mỗi chiều một biểu thức SQL.

    Đầu vào trống (công ty, nơi làm chưa biết) thì chiều đó không loại hồ sơ."""
    P = Product
    return {"product": _dim_ok("product", P.id), "brand": _dim_ok("brand", P.brand_id),
            "company": _dim_ok("company", company_id), "processor": _dim_ok("processor", processor_id)}


def record_state(documents: list[dict]) -> int:
    """Tình trạng hạn của một hồ sơ = tình trạng xấu nhất trong các giấy có tình trạng (không giấy: 0)."""
    states = [d["state"] for d in documents if d["state"] is not None]
    return max(states) if states else 0


def _fmt(day: date | None) -> str:
    return day.strftime("%d/%m/%Y") if day else ""


def _worst_document_sentence(rec: dict) -> str:
    """Câu nói rõ giấy xấu nhất của hồ sơ: loại giấy, số, ngày hết hạn, của pháp lý nào."""
    docs = [d for d in rec["documents"] if d["state"] is not None]
    doc = max(docs, key=lambda d: (d["state"], -(d["valid_to"] or date.max).toordinal()))
    name = lc.LEGAL_DOC_TYPE_SET.label_of(str(doc["doc_type"])) + (f" {doc['doc_no']}" if doc["doc_no"] else "")
    lead = "" if name.startswith("Giấy") else "Giấy "      # nhãn loại 2 đã mở đầu bằng "Giấy" (rà mã N4): không lặp chữ
    where = f"(pháp lý {rec['legal_name']})"
    state = doc["state"]
    if state == lc.LegalExpiryState.EXPIRING_SOON:
        return f"{lead}{name} sắp hết hạn ngày {_fmt(doc['valid_to'])} {where}"
    if state == lc.LegalExpiryState.MISSING_DATE:
        return f"{lead}{name} chưa có ngày hết hạn {where}"
    if state == lc.LegalExpiryState.EXPIRED_RENEWING:
        return f"{lead}{name} đã hết hạn ngày {_fmt(doc['valid_to'])}, đang gia hạn {where}"
    return f"{lead}{name} đã hết hạn ngày {_fmt(doc['valid_to'])} {where}"


def _assemble(product_id: int, name_id, legal_status: int, records: list[dict], detail: bool) -> LegalCheck:
    """Bước 3 và 4 của mục 6.8 trên các hồ sơ của MỘT mã (đã có tình trạng từng hồ sơ và cờ áp dụng)."""
    for rec in records:
        rec["state"] = record_state(rec["documents"])
        rec["applies"] = all(rec["ok"].values())
        rec["excluded_by"] = [d for d in DIMS if not rec["ok"][d]]
    applying = [r for r in records if r["applies"]]
    best_pool = [r for r in applying if r["state"] > 0]
    best_rec = min(best_pool, key=lambda r: (r["state"], r["id"])) if best_pool else None
    if name_id is None or not records:
        display, warning = legal_status, ""
    elif not applying:
        display = int(lc.ProductLegalDisplay.NO_APPLICABLE_RECORD)
        dims = sorted({d for r in records for d in r["excluded_by"]}, key=DIMS.index)
        warning = "Chưa có hồ sơ pháp lý nào áp dụng cho mã này (loại bởi: " + ", ".join(DIM_LABELS[d] for d in dims) + ")"
    elif best_rec is None:
        display, warning = legal_status, ""
    else:
        display = best_rec["state"] + 2
        warning = _worst_document_sentence(best_rec) if display >= int(lc.ProductLegalDisplay.EXPIRING_SOON) else ""
    if display == int(lc.ProductLegalDisplay.MISSING_DOCS) and not warning:
        warning = "Mã đang được đánh dấu thiếu giấy tờ pháp lý"
    out = LegalCheck(product_id, display, lc.PRODUCT_LEGAL_DISPLAY_SET.label_of(str(display)), warning)
    if detail:
        out.decided_record_id = best_rec["id"] if best_rec else None
        out.records = [{"id": r["id"], "legal_name_id": r["legal_name_id"], "legal_name": r["legal_name"],
                        "legal_name_code": r["legal_name_code"], "record_no": r["record_no"], "biz_status": r["biz_status"],
                        "state": r["state"], "state_label": lc.LEGAL_EXPIRY_STATE_SET.label_of(str(r["state"])),
                        "applies": r["applies"], "excluded_by": r["excluded_by"],
                        "documents": [{**d, "state_label": lc.LEGAL_EXPIRY_STATE_SET.label_of(str(d["state"] or 0)),
                                       "valid_to": d["valid_to"].isoformat() if d["valid_to"] else None}
                                      for d in r["documents"]]} for r in records]
    return out


def check_product_legal(db: Session, product_ids: list[int], company_id: int | None = None, processor_id: int | None = None,
                        today: date | None = None, warn_days: int = DEFAULT_WARN_DAYS, detail: bool = False) -> dict[int, LegalCheck]:
    """Tình trạng pháp lý của các mã; mã không tồn tại thì vắng mặt trong kết quả. Một truy vấn, không ném lỗi chặn."""
    ids = sorted({int(i) for i in product_ids})
    if not ids:
        return {}
    day, warn_until = today_and_warn_until(warn_days, today)
    P, L, N, R, D = Product, LegalNameProduct, LegalName, LegalRecord, LegalDocument
    oks = dimension_flags(company_id, processor_id)
    stmt = (select(P.id, L.legal_name_id, N.name.label("legal_name"), N.code.label("legal_name_code"), P.legal_status, R.id.label("rid"), R.record_no, R.biz_status,
                   *[case((ok, 1), else_=0).label(f"ok_{dim}") for dim, ok in oks.items()],
                   D.id.label("did"), D.doc_type, D.doc_no, D.valid_to, D.is_renewing, D.is_perpetual,
                   doc_state_expr(day, warn_until, D).label("dstate"))
            .select_from(P)
            .outerjoin(L, L.product_id == P.id).outerjoin(N, N.id == L.legal_name_id)
            .outerjoin(R, and_(R.legal_name_id == L.legal_name_id, R.is_active.is_(True)))
            .outerjoin(D, and_(D.legal_record_id == R.id, D.is_active.is_(True)))
            .where(P.id.in_(ids)).order_by(P.id, L.id, R.id, D.id))
    products: dict[int, dict] = {}
    for row in db.execute(stmt):
        prod = products.setdefault(row.id, {"name_id": row.legal_name_id, "status": int(row.legal_status or 0), "records": {}})
        if row.rid is None:
            continue
        rec = prod["records"].setdefault(row.rid, {
            "id": row.rid, "legal_name_id": row.legal_name_id, "legal_name": row.legal_name, "legal_name_code": row.legal_name_code, "record_no": row.record_no, "biz_status": row.biz_status, "documents": [],
            "ok": {dim: bool(getattr(row, f"ok_{dim}")) for dim in DIMS}})
        if row.did is not None:
            rec["documents"].append({"id": row.did, "doc_type": row.doc_type, "doc_no": row.doc_no, "valid_to": row.valid_to,
                                     "is_renewing": bool(row.is_renewing), "is_perpetual": bool(row.is_perpetual),
                                     "state": row.dstate})
    return {pid: _assemble(pid, p["name_id"], p["status"], list(p["records"].values()), detail) for pid, p in products.items()}
