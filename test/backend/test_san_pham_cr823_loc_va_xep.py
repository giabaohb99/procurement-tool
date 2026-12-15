"""duoc-CR-823 bước 1 + 3: lọc số của `GET /api/products` (từng tham số, tổ hợp, biên, lặp, tiêm SQL), `item_group` khớp bằng,
tìm chữ một LIKE trên `search_text`, `with_total=false`, xếp "nối hoãn" giữ nguyên thứ tự cũ. (S) SQLite."""
import pytest
from sqlalchemy import text

from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import add_brand, add_group, add_product, add_unit

KEY = "zzlc"     # chữ chung hiếm của mọi mã mẫu


@pytest.fixture
def seeded(db):
    """Sáu mã: khác thương hiệu / nhóm / trạng thái / loại mã; hai nhóm tên "Nhóm 3" và "Nhóm 30" để thử khớp nhầm."""
    b1, b2 = add_brand(db, "B1", "Brand 1"), add_brand(db, "B2", "Brand 2")
    g3, g30 = add_group(db, "Nhóm 3", "G3"), add_group(db, "Nhóm 30", "G30")
    rows = {
        "A": dict(brand_id=b1.id, item_group_id=g3.id, item_group="Nhóm 3", item_role=1, biz_status=1, design_status=0, legal_status=0),
        "B": dict(brand_id=b1.id, item_group_id=g30.id, item_group="Nhóm 30", item_role=2, biz_status=2, design_status=1, legal_status=1),
        "C": dict(brand_id=b2.id, item_group_id=g3.id, item_group="Nhóm 3", item_role=1, biz_status=1, design_status=1, legal_status=2),
        "D": dict(brand_id=None, item_group_id=None, item_group="", item_role=0, biz_status=1, design_status=0, legal_status=0),
        "E": dict(brand_id=b2.id, item_group_id=g30.id, item_group="Nhóm 30", item_role=2, biz_status=1, design_status=0, legal_status=0),
        "F": dict(brand_id=b1.id, item_group_id=g3.id, item_group="Nhóm 3", item_role=4, biz_status=1, design_status=0, legal_status=0),
    }
    for k, v in rows.items():
        add_product(db, f"LC{k}", name=f"{KEY} {k}", **v)
    return {"b1": b1.id, "b2": b2.id, "g3": g3.id, "g30": g30.id}


def _client(world, client_as):  # noqa: F811
    world.grant("a1", "product", "all", actions=("read", "export"))
    return client_as(world.actor("a1"))


def _codes(c, query):
    res = c.get(f"/api/products?search={KEY}&page_size=100&{query}")
    assert res.status_code == 200, res.text
    return {r["code"][2:] for r in res.json()["data"]["items"]}


@pytest.mark.parametrize("query,expected", [
    ("brand_id={b1}", {"A", "B"}),                       # F là loại 4 nên mặc định bị ẩn
    ("brand_id={b2}", {"C", "E"}),
    ("brand_id={b1},{b2}", {"A", "B", "C", "E"}),
    ("brand_id={b1}&brand_id={b2}", {"A", "B", "C", "E"}),   # tham số lặp
    ("brand_id=-1", {"D"}),                              # -1 = chưa gắn
    ("brand_id={b1},-1", {"A", "B", "D"}),
    ("brand_id=0", set()),                               # 0 là giá trị thật, không phải "tất cả"
    ("brand_id=99999", set()),                           # id lạ -> rỗng, không lỗi
    ("brand_id=", {"A", "B", "C", "D", "E"}),            # rỗng = không lọc
    ("item_group_id={g3}", {"A", "C"}),
    ("item_group_id={g30}", {"B", "E"}),
    ("item_group_id=-1", {"D"}),
    ("biz_status=2", {"B"}),
    ("biz_status=1", {"A", "C", "D", "E"}),
    ("biz_status=1,2", {"A", "B", "C", "D", "E"}),
    ("biz_status=-1", set()),
    ("design_status=1", {"B", "C"}),
    ("design_status=0", {"A", "D", "E"}),                # 0 là giá trị thật
    ("legal_status=1", {"B"}),
    ("legal_status=2", {"C"}),
    ("item_role=1", {"A", "C"}),
    ("item_role=1,2", {"A", "B", "C", "E"}),
    ("item_role=1&item_role=2", {"A", "B", "C", "E"}),
    ("item_roles=1,2", {"A", "B", "C", "E"}),
    ("item_role=4", {"F"}),
    ("item_role=0", {"D"}),
    ("item_role__in=1,2", {"A", "B", "C", "E"}),         # dạng toán tử vẫn chạy
    ("brand_id__eq={b1}", {"A", "B"}),
    ("item_group=Nhóm 3", {"A", "C"}),                   # KHÔNG kéo "Nhóm 30"
    ("item_group=Nhóm 30", {"B", "E"}),
    ("item_group=Nhóm", set()),                          # không còn khớp giữa chuỗi
    # tổ hợp
    ("brand_id={b1}&biz_status=1", {"A"}),
    ("brand_id={b2}&item_group_id={g3}&design_status=1", {"C"}),
    ("item_group_id={g3}&item_role=1&legal_status=0", {"A"}),
    ("brand_id={b1}&brand_id=-1&item_role=1,2&biz_status=2", {"B"}),
])
def test_numeric_filter_returns_exact_set(db, world, client_as, seeded, query, expected):  # noqa: F811
    c = _client(world, client_as)
    assert _codes(c, query.format(**seeded)) == expected


@pytest.mark.parametrize("query", [
    "brand_id=abc", "brand_id=1.5", "brand_id=1,x", "item_group_id=--1", "item_group_id=1-", "biz_status=x",
    "design_status=1e3", "legal_status=%27", "legal_name_id=abc", "item_role=abc",
    "brand_id=1;DROP TABLE tab_product", "brand_id=1 OR 1=1", "brand_id=%EF%BC%91",      # chữ số Unicode toàn chiều rộng
    "brand_id=99999999999999999999", "brand_id=" + ",".join(str(i) for i in range(51)),                  # quá trần
])
def test_bad_type_is_422_not_ignored(db, world, client_as, seeded, query):  # noqa: F811
    c = _client(world, client_as)
    assert c.get(f"/api/products?{query}").status_code == 422


def test_special_characters_in_text_filters_do_not_break(db, world, client_as, seeded):  # noqa: F811
    c = _client(world, client_as)
    for bad in ("%27%20OR%201=1--", "%25", "_", "%5C", "%22"):
        assert c.get(f"/api/products?item_group={bad}").status_code == 200
        assert c.get(f"/api/products?search={bad}").status_code == 200
    assert db.execute(text("SELECT COUNT(*) FROM tab_product")).scalar() == 6          # bảng còn nguyên


def test_every_declared_numeric_filter_changes_total(db, world, client_as, seeded):  # noqa: F811
    """Bài canh: mọi tham số lọc số khai ở `list_filters` đều làm ĐỔI `total` (không bị bỏ qua im lặng)."""
    from app.modules.product.list_filters import NUMERIC_FILTER_KEYS

    c = _client(world, client_as)
    base = c.get("/api/products?page_size=100&item_role=0,1,2,4").json()["data"]["total"]
    sample = {"brand_id": seeded["b1"], "item_group_id": seeded["g3"], "legal_name_id": -1, "biz_status": 2,
              "design_status": 1, "legal_status": 2, "item_role": 4}
    assert set(sample) == set(NUMERIC_FILTER_KEYS)
    for key, value in sample.items():
        extra = "" if key == "item_role" else "&item_role=0,1,2,4"
        total = c.get(f"/api/products?page_size=100{extra}&{key}={value}").json()["data"]["total"]
        assert total != base or key == "legal_name_id", key


def test_legal_name_id_minus_one_means_unassigned(db, world, client_as, seeded):  # noqa: F811
    c = _client(world, client_as)
    assert _codes(c, "legal_name_id=-1") == {"A", "B", "C", "D", "E"}
    assert _codes(c, "legal_name_id=99999") == set()


def test_export_csv_uses_same_filters(db, world, client_as, seeded):  # noqa: F811
    c = _client(world, client_as)
    res = c.get(f"/api/products/export/csv?brand_id={seeded['b2']}")
    assert res.status_code == 200
    body = res.content.decode("utf-8-sig")
    assert "LCC" in body and "LCE" in body and "LCA" not in body


# ── Tìm chữ: một LIKE trên search_text ───────────────────────────────────────────
def test_search_matches_code_name_hh_and_folds_accents(db, world, client_as):  # noqa: F811
    add_product(db, "TIMX01", name="Chai nhựa Việt", hh_code="HHQ9", hh_name="Sản phẩm Đặc biệt", invoice_name="Hóa đơn Lạ")
    c = _client(world, client_as)
    for kw in ("timx01", "TIMX", "chai nhua viet", "Chai nhựa", "hhq9", "san pham dac biet", "đặc biệt", "hoa don la"):
        res = c.get(f"/api/products?search={kw}&page_size=50")
        assert [r["code"] for r in res.json()["data"]["items"]] == ["TIMX01"], kw
    assert c.get("/api/products?search=khongco123").json()["data"]["total"] == 0


def test_search_percent_is_literal(db, world, client_as):  # noqa: F811
    add_product(db, "PCT1", name="giam 50% hom nay")
    add_product(db, "PCT2", name="khac han")
    c = _client(world, client_as)
    items = c.get("/api/products?search=50%25").json()["data"]["items"]
    assert [r["code"] for r in items] == ["PCT1"]
    assert c.get("/api/products?search=%25").json()["data"]["total"] == 1              # `%` đơn lẻ không khớp mọi dòng


def test_search_text_is_built_on_every_orm_write(db):
    """Điều kiện của bước 3: mọi đường ghi bằng ORM dựng `search_text`, nên một LIKE là đủ."""
    p = add_product(db, "ST1", name="Tên Một", hh_code="HH1")
    assert p.search_text == "st1 ten mot hh1"
    p.name = "Tên Hai"
    db.commit()
    assert p.search_text == "st1 ten hai hh1"


def test_backfill_migration_fixes_drifted_rows_and_is_rerunnable(db):
    import importlib.util
    from pathlib import Path

    from san_pham_p1_factory_cr809 import MIGRATIONS
    path = next(Path(MIGRATIONS).glob("cr823stxt_*.py"))
    spec = importlib.util.spec_from_file_location("cr823stxt_under_test", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    add_product(db, "BF1", name="Nắp Đỏ", hh_code="HH9")
    add_product(db, "BF2", name="Đúng rồi")
    db.execute(text("UPDATE tab_product SET search_text = '' WHERE code = 'BF1'"))      # lệch do ghi tay
    db.execute(text("UPDATE tab_product SET search_text = 'sai' WHERE code = 'BF2'"))
    db.commit()
    conn = db.connection()
    assert mod.backfill_search_text(conn) == 2
    db.commit()
    got = dict(db.execute(text("SELECT code, search_text FROM tab_product WHERE code IN ('BF1','BF2')")).fetchall())
    assert got == {"BF1": "bf1 nap do hh9", "BF2": "bf2 dung roi"}
    assert mod.backfill_search_text(db.connection()) == 0                                # chạy lại: không đổi gì
    from app.modules.product.search_text import build_product_search_text
    assert mod.build_search_text("a", "Đ Ă", "", "x", "", "") == build_product_search_text("a", "Đ Ă", "", "x", "", "")


# ── with_total ───────────────────────────────────────────────────────────────────
def test_with_total_false_skips_count(db, world, client_as, seeded):  # noqa: F811
    c = _client(world, client_as)
    data = c.get(f"/api/products?search={KEY}&with_total=false&page_size=3").json()["data"]
    assert data["total"] is None and len(data["items"]) == 3
    data = c.get(f"/api/products?search={KEY}&page_size=3").json()["data"]
    assert data["total"] == 5 and len(data["items"]) == 3                                 # mặc định vẫn đếm
    assert c.get("/api/products?with_total=abc").status_code == 422


# ── Nối hoãn: thứ tự y hệt truy vấn cũ ───────────────────────────────────────────
def _old_order_ids(db, sort_by, sort_dir, offset, limit):
    """Thứ tự bản CŨ: một truy vấn ORDER BY + LIMIT thẳng trên cả dòng."""
    from fastapi import Request

    from app.core.base_controller import apply_sort_from_request
    from app.modules.product.model import Product
    scope = {"type": "http", "query_string": f"sort_by={sort_by}&sort_dir={sort_dir}".encode(), "headers": []}
    q = apply_sort_from_request(db.query(Product), Product, Request(scope))
    return [p.id for p in q.offset(offset).limit(limit).all()]


@pytest.mark.parametrize("sort_by", ["name", "unit", "hh_code", "hh_name", "item_group", "code", "item_role", "id"])
@pytest.mark.parametrize("sort_dir", ["asc", "desc"])
def test_deferred_join_keeps_exact_old_order(db, world, client_as, sort_by, sort_dir):  # noqa: F811
    """Dữ liệu có ô trống, chuỗi toàn khoảng trắng, giá trị trùng nhau: thứ tự phải GIỐNG HỆT truy vấn cũ ở mọi trang."""
    names = ["b", "a", "", "   ", "a", "c", "b", None, "A", "d", "", "c", "e", "a", "b"]
    for i, n in enumerate(names):
        add_product(db, f"NH{i:02d}", name=n or "x", hh_code=n or "", hh_name=(n or "")[:1], unit=n or "", item_group=n or "")
    c = _client(world, client_as)
    page_size = 4
    got: list[int] = []
    for page in range(1, 6):
        res = c.get(f"/api/products?item_role=0&sort_by={sort_by}&sort_dir={sort_dir}&page={page}&page_size={page_size}")
        got += [r["id"] for r in res.json()["data"]["items"]]
    assert got == _old_order_ids(db, sort_by, sort_dir, 0, 100)[:len(got)]
    assert len(got) == len(set(got)) == len(names)           # không lặp, không mất dòng giữa các trang


def test_default_order_is_id_desc(db, world, client_as):  # noqa: F811
    for i in range(5):
        add_product(db, f"DF{i}", name="x")
    c = _client(world, client_as)
    ids = [r["id"] for r in c.get("/api/products?page_size=3&page=2").json()["data"]["items"]]
    assert ids == sorted(ids, reverse=True) and len(ids) == 2


def test_list_sql_count_is_constant_with_page_size(db, world, client_as):  # noqa: F811
    from sqlalchemy import event
    for i in range(30):
        add_product(db, f"SQ{i:02d}", name="x")
    c = _client(world, client_as)
    c.get("/api/products?page_size=5")                      # ấm hồ sơ quyền
    counts = []
    for size in (5, 20, 30):
        seen: list[str] = []
        listener = lambda conn, cur, stmt, *a: seen.append(stmt)    # noqa: E731
        event.listen(db.get_bind(), "before_cursor_execute", listener)
        try:
            c.get(f"/api/products?page_size={size}&sort_by=name")
        finally:
            event.remove(db.get_bind(), "before_cursor_execute", listener)
        counts.append(len([s for s in seen if s.lstrip().upper().startswith("SELECT")]))
    assert len(set(counts)) == 1, counts
