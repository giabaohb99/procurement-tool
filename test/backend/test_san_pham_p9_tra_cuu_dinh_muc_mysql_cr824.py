"""duoc-CR-824 đợt 2a, ca (M): lọc, xếp, phân trang của danh sách định mức (BE-5) và tra ngược (BE-8) trên MySQL THẬT, 1.200 bản.
SQLite xanh giả với EXISTS, IN con và so ngày; ca này kiểm kết quả đúng bằng đếm tay và đo thời gian (p95 dưới 300 ms).

Chỉ chạy khi đặt `CR824_MYSQL=1` và `CR824_MYSQL_ROOT_PASSWORD` (không in ra): dựng DB tạm `sp_cr824tc_<số>`, chạy, rồi XÓA DB tạm."""
import os
import statistics
import time
from datetime import date, datetime, timedelta

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

pytestmark = pytest.mark.skipif(os.environ.get("CR824_MYSQL") != "1" or not os.environ.get("CR824_MYSQL_ROOT_PASSWORD"),
                                reason="đặt CR824_MYSQL=1 và CR824_MYSQL_ROOT_PASSWORD để thử trên MySQL")
N = 1200
P95_LIMIT_MS = 300


@pytest.fixture
def db():
    from app.core.base_model import Base
    import app.core.all_models  # noqa: F401
    from app.modules.bom.model import Bom, BomLine
    from app.modules.catalog.model import Unit
    from app.modules.product.model import Product

    name = f"sp_cr824tc_{int(time.time())}"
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
        comp = Product(code="NL-X", name="NL", stock_unit_id=kg.id, unit="Kg", item_role=1)
        session.add(comp)
        session.flush()
        last_id = None
        for i in range(N):
            prod = Product(code=f"TP{i:05d}", name=f"Thành phẩm {i}", stock_unit_id=kg.id, unit="Kg", item_role=4 if i % 3 else 3)
            session.add(prod)
            session.flush()
            bom = Bom(code=f"BDM_TP{i:05d}_01", product_id=prod.id, product_code=prod.code, version_no=1, status=3 if i % 2 else 1,
                      base_unit_id=kg.id, replaces_bom_id=(last_id if i % 7 == 3 else None), is_default=False)
            session.add(bom)
            session.flush()
            last_id = bom.id
            session.add(BomLine(bom_id=bom.id, line_no=1, line_role=1, component_id=comp.id, unit_id=kg.id, supplied_by=1))
            if i % 5 == 0:
                session.add(BomLine(bom_id=bom.id, line_no=2, line_role=7, component_id=None, component_text="chưa mã", supplied_by=1))
            session.flush()
            session.execute(text("UPDATE tab_bom SET updated_at = :d WHERE id = :i"), {"d": datetime(2026, 1, 1) + timedelta(days=i % 100), "i": bom.id})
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


def test_filters_match_hand_count_and_p95(db):
    from app.modules.bom.list_filters import apply_filters
    from app.modules.bom.list_service import list_boms
    from app.modules.bom.model import Bom
    from app.modules.bom.where_used_service import where_used

    def run(sort_by=None, sort_dir=None, offset=0, limit=50, **filters):
        return list_boms(db, apply_filters(db.query(Bom), **filters), sort_by, sort_dir, offset, limit)

    cases = {
        "item_role": (dict(item_role=3), len([i for i in range(N) if i % 3 == 0])),
        "unnamed": (dict(has_unnamed_lines=True), len([i for i in range(N) if i % 5 == 0])),
        "not_unnamed": (dict(has_unnamed_lines=False), N - len([i for i in range(N) if i % 5 == 0])),
        "revision": (dict(is_revision=True), len([i for i in range(N) if i % 7 == 3])),
        "range": (dict(updated_from=date(2026, 1, 11), updated_to=date(2026, 1, 20)), len([i for i in range(N) if 10 <= i % 100 <= 19])),
        "all_four": (dict(item_role=4, has_unnamed_lines=True, is_revision=False, updated_from=date(2026, 1, 1), updated_to=date(2026, 3, 1)),
                     len([i for i in range(N) if i % 3 and i % 5 == 0 and i % 7 != 3 and i % 100 <= 59])),
    }
    for label, (filters, expected) in cases.items():
        out, p95 = timed(lambda f=filters: run(sort_by="product_code", **f))
        assert out["total"] == expected, label
        assert len(out["items"]) == min(50, expected), label
        assert p95 < P95_LIMIT_MS, (label, p95)
    page2, _ = timed(lambda: run(sort_by="code", sort_dir="asc", offset=50))
    assert page2["items"][0]["code"] > "BDM_TP00000_01" and len(page2["items"]) == 50
    hits, p95 = timed(lambda: where_used(db, db.query(Bom).first().lines[0].component_id, statuses=[1, 3], limit=50))
    assert hits["total"] == N and len(hits["items"]) == 50 and hits["items"][0]["unit_name"] == "Kg" and p95 < P95_LIMIT_MS
    print("p95 ms:", {k: round(statistics.median([timed(lambda f=v[0]: run(**f), 5)[1]]), 1) for k, v in cases.items()})
