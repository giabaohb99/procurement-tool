"""Dụng cụ dùng chung cho bài kiểm P3 phần Sản phẩm (duoc-CR-812). Dữ liệu GIẢ: tên *Tên thử L9001*, bên *Bên nhận A (giả)*."""
from datetime import date

from app.modules.legal_name.model import LegalDocument, LegalName, LegalNameProduct, LegalRecord
from app.modules.product.model import Product
from app.modules.supplier.model import Supplier
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import add_brand, add_product, fk_db, no_sync  # noqa: F401

LEGAL_FULL = ("read", "create", "write", "delete")


def legal_client(world, client_as, actions=LEGAL_FULL, key="a1"):  # noqa: F811
    """Client đăng nhập một người có khóa `legal_name` với các hành động cho trước."""
    world.grant(key, "legal_name", "all", actions=actions)
    world.grant(key, "product", "all", actions=("read",))     # mọi tài khoản có `product.read` (đường gắn tên lọc mã bằng nó)
    return client_as(world.actor(key))


def add_supplier(db, code: str, name: str | None = None, **over) -> Supplier:
    row = Supplier(code=code, name=name or f"Bên nhận {code} (giả)", **over)
    db.add(row)
    db.commit()
    return row


def add_name(db, name: str = "Tên thử L9001", code: str | None = None, **over) -> LegalName:
    row = LegalName(code=code or name.upper().replace(" ", "-"), name=name, **over)
    db.add(row)
    db.commit()
    return row


def add_record(db, name_id: int, no: int = 1, **over) -> LegalRecord:
    """Hồ sơ của một pháp lý. Pháp lý đã có hồ sơ thì hồ sơ sang một pháp lý CÙNG TÊN, các mã đang gắn cũng gắn thêm (duoc-CR-919)."""
    if db.query(LegalRecord.id).filter_by(legal_name_id=name_id).first():
        first = db.get(LegalName, name_id)
        twin = add_name(db, first.name, code=f"{first.code}-{db.query(LegalName).count() + 1}", category=first.category, active_ingredient=first.active_ingredient)
        for (pid,) in db.query(LegalNameProduct.product_id).filter_by(legal_name_id=name_id).all():
            db.add(LegalNameProduct(product_id=pid, legal_name_id=twin.id))
        name_id = twin.id
    row = LegalRecord(legal_name_id=name_id, record_no=1, **over)
    db.add(row)
    db.commit()
    return row


def link_products(db) -> None:
    """Dựng dòng bảng nối cho mọi mã có pháp lý chính: bài kiểm tắt bộ đồng bộ (`no_sync`) thì bộ đó không tự dựng."""
    have = set(db.query(LegalNameProduct.product_id, LegalNameProduct.legal_name_id).all())
    pairs = db.query(Product.id, Product.legal_name_id).filter(Product.legal_name_id.is_not(None)).all()
    db.add_all([LegalNameProduct(product_id=p, legal_name_id=n) for p, n in pairs if (p, n) not in have])
    db.commit()


def add_doc(db, record_id: int, doc_type: int = 2, **over) -> LegalDocument:
    over.setdefault("valid_to", date(2030, 1, 1))
    row = LegalDocument(legal_record_id=record_id, doc_type=doc_type, **over)
    db.add(row)
    db.commit()
    return row


TODAY = date(2026, 12, 11)


def make_checked_product(db, docs=(), *, records=None, code="P-THU", brand_id=None, legal_status=0, scopes=None, name="Tên thử L9001",
                         record_over=None):
    """Mã gắn một tên pháp lý. `docs` = các giấy của MỘT hồ sơ: (doc_type, days_from_today|None, kw). Hoặc `records` = danh sách
    nhiều hồ sơ, mỗi hồ sơ là danh sách giấy. `scopes` = {thứ tự hồ sơ (từ 1): [(cột, id), ...]}. Trả mã."""
    from datetime import timedelta

    from app.modules.legal_name.model import LegalRecordScope

    name_row = add_name(db, name, code=f"CODE-{code}")
    groups = records if records is not None else [list(docs)]
    for no, group in enumerate(groups, start=1):
        rec = add_record(db, name_row.id, no, **(record_over or {}))
        for spec in group:
            doc_type, days, *rest = spec
            kw = rest[0] if rest else {}
            add_doc(db, rec.id, doc_type, valid_to=None if days is None else TODAY + timedelta(days=days), **kw)
        for col, ident in (scopes or {}).get(no, []):
            db.add(LegalRecordScope(legal_record_id=rec.id, **{col: ident}))
        db.commit()
    prod = add_product(db, code, legal_name_id=name_row.id, brand_id=brand_id, legal_status=legal_status)
    for (twin_id,) in db.query(LegalName.id).filter(LegalName.name == name, LegalName.code.like(f"CODE-{code}-%")).order_by(LegalName.id).all():
        db.add(LegalNameProduct(product_id=prod.id, legal_name_id=twin_id))
    db.commit()
    return prod
