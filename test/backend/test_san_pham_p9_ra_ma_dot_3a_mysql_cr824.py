"""duoc-CR-824 đợt 3a, ca (M): `include=bom,legal` + lọc `has_active_bom` của `GET /api/products` và xuất Excel danh mục (BE-1, BE-7) trên MySQL
THẬT, 13.449 mã. SQLite xanh giả với EXISTS và nhãn pháp lý; ca này kiểm kết quả bằng đếm tay và đo p95 (trang 50 dòng dưới 300 ms).

Chỉ chạy khi đặt `CR824_MYSQL=1` và `CR824_MYSQL_ROOT_PASSWORD` (không in ra): dựng DB tạm `sp_cr824ra_<số>`, chạy, rồi XÓA DB tạm."""
import os
import time
from datetime import date, timedelta

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

pytestmark = pytest.mark.skipif(os.environ.get("CR824_MYSQL") != "1" or not os.environ.get("CR824_MYSQL_ROOT_PASSWORD"),
                                reason="đặt CR824_MYSQL=1 và CR824_MYSQL_ROOT_PASSWORD để thử trên MySQL")
N = 13449
BOM_EVERY = 7            # mã thứ 0, 7, 14... có bản định mức; trong đó số chẵn là hiệu lực (3), số lẻ là nháp (1)
NAMES = 262
P95_LIMIT_MS = 300


@pytest.fixture
def db():
    from app.core.base_model import Base
    import app.core.all_models  # noqa: F401
    from app.modules.bom.model import Bom
    from app.modules.catalog.model import Unit
    from app.modules.legal_name.model import LegalDocument, LegalName, LegalRecord
    from app.modules.product.model import Product

    name = f"sp_cr824ra_{int(time.time())}"
    base = f"mysql+pymysql://root:{os.environ['CR824_MYSQL_ROOT_PASSWORD']}@{settings.DB_HOST}:{settings.DB_PORT}"
    admin = create_engine(f"{base}/", isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        conn.execute(text(f"CREATE DATABASE `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
    engine = create_engine(f"{base}/{name}?charset=utf8mb4")
    try:
        with engine.begin() as conn:
            conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
            Base.metadata.create_all(conn, checkfirst=True)
        session = sessionmaker(bind=engine, expire_on_commit=False)()
        kg = Unit(code="Kg", name="Kg", is_active=True, category=2)
        session.add(kg)
        session.flush()
        today = date.today()
        for i in range(NAMES):
            session.add(LegalName(id=i + 1, code=f"LN{i:04d}", name=f"Tên pháp lý {i}"))
            session.add(LegalRecord(id=i + 1, legal_name_id=i + 1, record_no=1))
            session.add(LegalDocument(legal_record_id=i + 1, doc_type=2, valid_to=today + timedelta(days=(i % 4) * 100 - 50)))
        session.flush()
        session.bulk_insert_mappings(Product, [
            dict(id=i + 1, code=f"SP{i:05d}", name=f"Sản phẩm {i}", item_role=i % 6, stock_unit_id=kg.id, unit="Kg",
                 legal_name_id=(i % NAMES) + 1 if i % 3 == 0 else None) for i in range(N)])
        session.bulk_insert_mappings(Bom, [
            dict(code=f"BDM_SP{i:05d}_01", product_id=i + 1, product_code=f"SP{i:05d}", version_no=1,
                 status=3 if (i // BOM_EVERY) % 2 == 0 else 1, base_unit_id=kg.id, is_default=False)
            for i in range(0, N, BOM_EVERY)])
        session.commit()
        yield session
        session.close()
    finally:
        engine.dispose()
        with admin.connect() as conn:
            conn.execute(text(f"DROP DATABASE IF EXISTS `{name}`"))


def timed(fn, repeat=15):
    samples = []
    for _ in range(repeat):
        start = time.perf_counter()
        out = fn()
        samples.append((time.perf_counter() - start) * 1000)
    return out, sorted(samples)[int(len(samples) * 0.95) - 1]


def test_has_active_bom_filter_include_and_p95(db):
    from app.modules.product.list_include import apply_has_active_bom_filter, attach_includes
    from app.modules.product.model import Product
    from app.modules.product.schema import ProductOut
    from types import SimpleNamespace
    import app.modules.product.list_include as li

    user = SimpleNamespace(id=1)
    li.user_has_permission = lambda *_a: True        # người gọi có legal_name.read; quyền thật đã kiểm ở ca SQLite
    active = {i for i in range(0, N, BOM_EVERY) if (i // BOM_EVERY) % 2 == 0}

    assert apply_has_active_bom_filter(db.query(Product), True).count() == len(active)
    assert apply_has_active_bom_filter(db.query(Product), False).count() == N - len(active)
    assert apply_has_active_bom_filter(db.query(Product), None).count() == N

    def page():
        query = apply_has_active_bom_filter(db.query(Product), True).order_by(Product.code).limit(50)
        rows = [ProductOut.model_validate(p).model_dump() for p in query.all()]
        attach_includes(db, user, rows, {"bom", "legal"})
        return rows

    rows, p95 = timed(page)
    assert len(rows) == 50 and all(r["has_active_bom"] for r in rows)
    assert all(r["legal_display"] is not None and r["legal_display_label"] for r in rows)
    print(f"\n[CR824-3a] trang 50 dòng có include: p95 {p95:.1f} ms")
    assert p95 < P95_LIMIT_MS, f"p95 {p95:.0f} ms"

    def filter_false_page():
        return apply_has_active_bom_filter(db.query(Product), False).order_by(Product.code).limit(50).all()
    _, p95_false = timed(filter_false_page)
    print(f"[CR824-3a] lọc has_active_bom=false trang 50: p95 {p95_false:.1f} ms")
    assert p95_false < P95_LIMIT_MS, f"p95 NOT EXISTS {p95_false:.0f} ms"


def test_legal_display_of_a_whole_export_batch_is_fast(db):
    from types import SimpleNamespace

    from app.modules.product.list_include import attach_includes
    from app.modules.product.model import Product
    import app.modules.product.list_include as li

    li.user_has_permission = lambda *_a: True
    ids = [r[0] for r in db.query(Product.id).limit(5000).all()]

    def run():
        rows = [{"id": i} for i in ids]
        attach_includes(db, SimpleNamespace(id=1), rows, {"bom", "legal"})
        return rows

    rows, p95 = timed(run, repeat=5)
    print(f"[CR824-3a] include cho 5.000 mã (một lần xuất): p95 {p95:.0f} ms")
    assert len(rows) == 5000 and sum(1 for r in rows if r["legal_display"] is not None) > 1000
    assert p95 < 3000, f"p95 {p95:.0f} ms cho 5.000 mã"
