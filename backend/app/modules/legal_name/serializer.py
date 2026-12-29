"""Dựng JSON trả về của pháp lý (duoc-CR-812): số truy vấn CỐ ĐỊNH, không tăng theo số hồ sơ / giấy.

Số kèm nhãn (R2): `category` + `category_label`... Giấy tờ và hồ sơ kèm `state` (tình trạng hạn, `legal_state`) khi nơi gọi cho ngưỡng.
"""
from collections import defaultdict
from datetime import date

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core import legal_codes as lc
from app.modules.company.model import Company
from app.modules.product.model import Product, ProductBrand
from app.modules.supplier.model import Supplier

from .lessee_names import load_lessee_names
from .legal_state import doc_state_value, read_legal_warn_days, today_and_warn_until
from .model import LegalDocument, LegalName, LegalNameProduct, LegalRecord, LegalRecordParty, LegalRecordScope


def _date(value) -> str | None:
    return value.isoformat() if value else None


def name_out(row: LegalName, record_count: int = 0, product_count: int = 0, lessee_names: str = "") -> dict:
    return {"id": row.id, "code": row.code, "name": row.name, "category": row.category,
            "category_label": lc.LEGAL_CATEGORY_SET.label_of(str(row.category)),
            "active_ingredient": row.active_ingredient, "note": row.note, "is_active": row.is_active,
            "record_count": record_count, "product_count": product_count, "lessee_names": lessee_names,
            "created_at": row.created_at, "updated_at": row.updated_at}


class NameMaps:
    """Tên theo id của thương hiệu, công ty, nơi gia công, mã (duoc-CR-824 BE-9). Thiếu thì chuỗi rỗng, không lỗi."""

    def __init__(self, brands=None, companies=None, suppliers=None, products=None):
        self.brands, self.companies, self.suppliers = brands or {}, companies or {}, suppliers or {}
        self.products = products or {}        # id -> (mã, tên)

    def supplier(self, sid) -> str:
        return self.suppliers.get(sid, "") if sid else ""

    def company(self, cid) -> str:
        return self.companies.get(cid, "") if cid else ""


def _names(db: Session, model, ids: set, *cols) -> dict:
    ids = {i for i in ids if i}
    if not ids:
        return {}
    rows = db.execute(select(model.id, *cols).where(model.id.in_(ids))).all()
    return {r[0]: (r[1] if len(cols) == 1 else tuple(r[1:])) for r in rows}


def load_name_maps(db: Session, parties: list, scopes: list, documents: list, extra_supplier_ids=()) -> NameMaps:
    """Bốn truy vấn gom (thương hiệu, công ty, nơi gia công, mã), số truy vấn không tăng theo số dòng."""
    return NameMaps(
        _names(db, ProductBrand, {s.brand_id for s in scopes}, ProductBrand.name),
        _names(db, Company, {s.company_id for s in scopes} | {p.company_id for p in parties}, Company.name),
        _names(db, Supplier, {s.supplier_id for s in scopes} | {p.supplier_id for p in parties}
               | {d.supplier_id for d in documents} | set(extra_supplier_ids), Supplier.name),
        _names(db, Product, {s.product_id for s in scopes}, Product.code, Product.name))


def party_out(p: LegalRecordParty, names: NameMaps | None = None) -> dict:
    names = names or NameMaps()
    return {"id": p.id, "party_role": p.party_role, "party_role_label": lc.LEGAL_PARTY_ROLE_SET.label_of(str(p.party_role)),
            "party_name": p.party_name, "company_id": p.company_id, "supplier_id": p.supplier_id, "note": p.note,
            "company_name": names.company(p.company_id), "supplier_name": names.supplier(p.supplier_id)}


def scope_out(s: LegalRecordScope, names: NameMaps | None = None) -> dict:
    names = names or NameMaps()
    code, name = names.products.get(s.product_id, ("", "")) if s.product_id else ("", "")
    return {"id": s.id, "brand_id": s.brand_id, "company_id": s.company_id, "supplier_id": s.supplier_id,
            "product_id": s.product_id, "relation_type": s.relation_type,
            "relation_type_label": lc.LEGAL_RELATION_SET.label_of(str(s.relation_type)), "note": s.note,
            "brand_name": names.brands.get(s.brand_id, "") if s.brand_id else "", "company_name": names.company(s.company_id),
            "supplier_name": names.supplier(s.supplier_id), "product_code": code, "product_name": name}


def document_out(d: LegalDocument, today: date | None = None, warn_until: date | None = None,
                 names: NameMaps | None = None) -> dict:
    """`today` và `warn_until` có thì kèm `state` (tình trạng hạn của giấy, `LegalExpiryState`); giấy ngưng vẫn tính được."""
    state = doc_state_value(d, today, warn_until) if today is not None and warn_until is not None else None
    out = {"id": d.id, "legal_record_id": d.legal_record_id, "doc_type": d.doc_type,
            "doc_type_label": lc.LEGAL_DOC_TYPE_SET.label_of(str(d.doc_type)), "doc_no": d.doc_no,
            "issued_date": _date(d.issued_date), "valid_from": _date(d.valid_from), "valid_to": _date(d.valid_to),
            "is_perpetual": d.is_perpetual, "is_renewing": d.is_renewing, "renewal_note": d.renewal_note,
            "supplier_id": d.supplier_id, "note": d.note, "is_active": d.is_active,
            "supplier_name": (names or NameMaps()).supplier(d.supplier_id)}
    if state is not None:
        out["state"], out["state_label"] = state, lc.LEGAL_EXPIRY_STATE_SET.label_of(str(state))
    return out


def record_out(r: LegalRecord, parties: list, documents: list, scopes: list, today: date | None = None,
               warn_until: date | None = None, names: NameMaps | None = None) -> dict:
    live = [doc_state_value(d, today, warn_until) for d in documents if d.is_active] if today is not None else []
    state = max(live) if live else 0
    return {"state": state, "state_label": lc.LEGAL_EXPIRY_STATE_SET.label_of(str(state)),"id": r.id, "legal_name_id": r.legal_name_id, "record_no": r.record_no,
            "biz_status": r.biz_status, "biz_status_label": lc.LEGAL_BIZ_STATUS_SET.label_of(str(r.biz_status)),
            "ownership_type": r.ownership_type,
            "ownership_type_label": lc.LEGAL_OWNERSHIP_SET.label_of(str(r.ownership_type)),
            "supply_mode": r.supply_mode, "supply_mode_label": lc.LEGAL_SUPPLY_MODE_SET.label_of(str(r.supply_mode)),
            "invoice_in_company_id": r.invoice_in_company_id, "document_url": r.document_url,
            "source_ref": r.source_ref, "note": r.note, "is_active": r.is_active,
            "parties": [party_out(p, names) for p in parties],
            "documents": [document_out(d, today, warn_until, names) for d in documents],
            "scopes": [scope_out(s, names) for s in scopes]}


def serialize_names(db: Session, rows: list[LegalName]) -> list[dict]:
    """Danh sách: ba truy vấn gom (số hồ sơ, số mã, bên được dùng tên) bất kể số tên."""
    ids = [r.id for r in rows]
    rec_counts = dict(db.query(LegalRecord.legal_name_id, func.count(LegalRecord.id))
                      .filter(LegalRecord.legal_name_id.in_(ids)).group_by(LegalRecord.legal_name_id).all()) if ids else {}
    prod_counts = dict(db.query(LegalNameProduct.legal_name_id, func.count(LegalNameProduct.id))
                       .filter(LegalNameProduct.legal_name_id.in_(ids)).group_by(LegalNameProduct.legal_name_id).all()) if ids else {}
    lessees = load_lessee_names(db, ids)
    return [name_out(r, int(rec_counts.get(r.id, 0)), int(prod_counts.get(r.id, 0)), lessees.get(r.id, "")) for r in rows]


def serialize_name_detail(db: Session, row: LegalName, warn_days: int | None = None) -> dict:
    """Một tên kèm hồ sơ, xem `serialize_name_details`."""
    return serialize_name_details(db, [row], warn_days)[0]


def serialize_name_details(db: Session, rows: list[LegalName], warn_days: int | None = None) -> list[dict]:
    """Các tên kèm hồ sơ, bên, giấy tờ (cả giấy ngưng), phạm vi: số truy vấn cố định bất kể số tên. Mỗi giấy và hồ sơ kèm `state` (tình trạng hạn)
    theo ngưỡng `warn_days` (mặc định đọc sổ cấu hình MỘT lần)."""
    today, warn_until = today_and_warn_until(read_legal_warn_days() if warn_days is None else warn_days)
    records = db.query(LegalRecord).filter(LegalRecord.legal_name_id.in_([r.id for r in rows])).order_by(LegalRecord.id).all()
    ids = [r.id for r in records]
    groups: dict[str, dict[int, list]] = {}
    for key, model in (("parties", LegalRecordParty), ("documents", LegalDocument), ("scopes", LegalRecordScope)):
        bucket: dict[int, list] = defaultdict(list)
        if ids:
            for item in db.query(model).filter(model.legal_record_id.in_(ids)).order_by(model.id).all():
                bucket[item.legal_record_id].append(item)
        groups[key] = bucket
    out = serialize_names(db, rows)
    flat = {k: [i for items in groups[k].values() for i in items] for k in groups}
    names = load_name_maps(db, flat["parties"], flat["scopes"], flat["documents"])
    for item in out:
        item["records"] = [record_out(r, groups["parties"][r.id], groups["documents"][r.id], groups["scopes"][r.id], today, warn_until, names)
                           for r in records if r.legal_name_id == item["id"]]
    return out


def serialize_record_detail(db: Session, rec: LegalRecord, warn_days: int | None = None) -> dict:
    today, warn_until = today_and_warn_until(read_legal_warn_days() if warn_days is None else warn_days)
    parties = db.query(LegalRecordParty).filter(LegalRecordParty.legal_record_id == rec.id).order_by(LegalRecordParty.id).all()
    documents = db.query(LegalDocument).filter(LegalDocument.legal_record_id == rec.id).order_by(LegalDocument.id).all()
    scopes = db.query(LegalRecordScope).filter(LegalRecordScope.legal_record_id == rec.id).order_by(LegalRecordScope.id).all()
    return record_out(rec, parties, documents, scopes, today, warn_until, load_name_maps(db, parties, scopes, documents))


def serialize_document(db: Session, doc: LegalDocument) -> dict:
    """Một giấy (thêm / sửa) kèm tình trạng hạn và tên nơi gia công."""
    return document_out(doc, *today_and_warn_until(read_legal_warn_days()), load_name_maps(db, [], [], [doc]))
