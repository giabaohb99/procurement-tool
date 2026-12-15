"""Danh sách ca đo của `kiem_toc_do_san_pham_cr823.py` (duoc-CR-823). Mỗi ca = (tên, 30 lời gọi với tham số khác nhau)."""
import random

from sqlalchemy import text
from sqlalchemy.orm import Session

N = 30
SEARCH_WORDS = ["chai", "nắp", "thùng", "nhãn", "hộp", "túi", "xô", "băng keo", "đầu bơm", "màng co", "nhựa PET", "giấy kraft", "thuốc", "hoạt chất",
                "chai 500ml", "nắp 1L", "thùng 20L", "nhãn DEGO", "hộp ABA", "túi 100ml", "chai IDA", "mẫu 12", "mẫu 500", "ZZPERF0123", "ZZPERF01", "zzperf2",
                "DEGO", "KAI mẫu", "xô 5L", "chai 250ml PET"]
PRODUCT_SORT_KEYS = ["code", "name", "item_group", "unit", "hh_code", "hh_name", "is_active", "item_role", "id", "created_at", "updated_at", "brand_id",
                     "biz_status", "legal_status", "design_status"]


def prepare(engine) -> dict:
    """Dựng chuỗi 3 tầng, dồn cặp mã vào một nhà cung cấp lớn, ANALYZE; trả các id cần đo."""
    with engine.begin() as c:
        r3 = [r[0] for r in c.execute(text("SELECT b.id FROM tab_bom b JOIN tab_product p ON p.id=b.product_id WHERE b.code LIKE 'BDM_A_%' AND b.version_no=1 AND p.item_role=3 ORDER BY b.id"))]
        r4 = [r[0] for r in c.execute(text("SELECT b.id FROM tab_bom b JOIN tab_product p ON p.id=b.product_id WHERE b.code LIKE 'BDM_A_%' AND b.version_no=1 AND p.item_role=4 ORDER BY b.id LIMIT 300"))]
        pid_of = dict(c.execute(text("SELECT id, product_id FROM tab_bom WHERE id IN :ids").bindparams(__import__("sqlalchemy").bindparam("ids", expanding=True)), {"ids": r3 + r4}).fetchall())
        for k, a in enumerate(r4[:300]):
            b, cc = r3[k], r3[300 + k]
            for owner, target in ((a, b), (b, cc)):
                c.execute(text("UPDATE tab_bom_line SET component_id=:p, component_code=(SELECT code FROM tab_product WHERE id=:p), line_role=7 WHERE bom_id=:o AND line_no=2"),
                          {"p": pid_of[target], "o": owner})
        c.execute(text("UPDATE tab_product_supplier_code SET supplier_id=(SELECT MIN(id) FROM tab_supplier WHERE code LIKE 'ZZPS%') WHERE is_default=0 AND id MOD 3=0 AND status<>1"))
        out = {"hot_bom": c.execute(text("SELECT MIN(id) FROM tab_bom WHERE code LIKE 'BDM_A_%'")).scalar(),
               "chai": c.execute(text("SELECT MIN(id) FROM tab_product WHERE code LIKE 'ZZPERF%' AND item_role IN (1,2)")).scalar(),
               "tier3": r4[0], "big_supplier": c.execute(text("SELECT MIN(id) FROM tab_supplier WHERE code LIKE 'ZZPS%'")).scalar(),
               "fin_with_bom": [r[0] for r in c.execute(text("SELECT product_id FROM tab_bom WHERE code LIKE 'BDM_A_%' AND status=3 ORDER BY id LIMIT 60"))],
               "boms": [r[0] for r in c.execute(text("SELECT id FROM tab_bom WHERE code LIKE 'BDM_A_%' ORDER BY id LIMIT 4000"))],
               "attr": dict(c.execute(text("SELECT code, id FROM tab_attribute WHERE code IN ('zzpa0','zzpa20','zzpa35')")).fetchall())}
        out["opts"] = [r[0] for r in c.execute(text("SELECT id FROM tab_attribute_option WHERE attribute_id=:a ORDER BY id LIMIT 4"), {"a": out["attr"]["zzpa0"]})]
        out["names"] = [r[0] for r in c.execute(text("SELECT id FROM tab_legal_name WHERE code LIKE 'ZZPL%' ORDER BY id LIMIT 60"))]
        out["codes"] = [r[0] for r in c.execute(text("SELECT supplier_item_code FROM tab_product_supplier_code WHERE supplier_id=:s AND status=2 LIMIT 500"), {"s": out["big_supplier"]})]
    with engine.connect() as c:
        for t in ("tab_product", "tab_bom", "tab_bom_line", "tab_product_supplier_code", "tab_attribute_value", "tab_legal_record", "tab_legal_document",
                  "tab_legal_record_scope", "tab_audit_log", "tab_change_log", "tab_formula_view_session"):
            c.execute(text(f"ANALYZE TABLE {t}")).all()
    return out


def build_cases(engine, actors, client_for):
    ids = prepare(engine)
    full, pur = client_for(actors["full"]), client_for(actors["pur"])
    import app.main  # noqa: F401
    rng = random.Random(7)

    def get(c, url, **params):
        return lambda: c.get(url, params=params)

    def variants(c, url, make):
        return [get(c, url, **make(i)) for i in range(N)]

    # --- 1. Danh sách sản phẩm
    yield "P01 list mặc định (Thu mua: loại 0,1,2) trang 1..30 x20", variants(pur, "/api/products", lambda i: {"page": i + 1, "page_size": 20})
    yield "P02 list trang 50 dòng, trang sâu 400..430", variants(full, "/api/products", lambda i: {"page": 400 + i, "page_size": 50, "item_role": "1,2,4"})
    yield "P03 list item_role=4 (5,5k thành phẩm x2) trang 1..", variants(full, "/api/products", lambda i: {"page": i + 1, "page_size": 50, "item_role": 4})
    yield "P04 list sort mọi cột (15 khóa x2 chiều)", [get(full, "/api/products", page=1, page_size=50, item_role="1,2,4", sort_by=k, sort_dir=d) for k in PRODUCT_SORT_KEYS for d in ("asc", "desc")]
    yield "P05 tìm search= từ khóa (có dấu/không dấu/mã)", variants(full, "/api/products", lambda i: {"search": SEARCH_WORDS[i % len(SEARCH_WORDS)], "page_size": 20, "item_role": "0,1,2,3,4,5"})
    yield "P06 tìm search= + loại mã mặc định", variants(pur, "/api/products", lambda i: {"search": SEARCH_WORDS[i % len(SEARCH_WORDS)], "page_size": 20})
    yield "P07 lọc is_active + item_role + item_group(LIKE)", variants(full, "/api/products", lambda i: {"item_role": 1, "is_active": "true", "item_group": f"Nhóm hàng thử {i % 84}", "page_size": 50})
    yield "P08 lọc unit(LIKE) + name(LIKE) khoảng", variants(full, "/api/products", lambda i: {"unit": f"ĐV thử {i % 30}", "name": SEARCH_WORDS[i % 10], "item_role": "1,2,4", "page_size": 50})
    yield "P09 lọc hh_code(LIKE) / code(LIKE)", variants(full, "/api/products", lambda i: {"hh_code": f"HH{(i * 37) % 4000:05d}", "item_role": "0,1,2,3,4,5", "page_size": 50})
    yield "P10 lọc bộ lọc điều kiện name__contains + item_role__in", variants(full, "/api/products", lambda i: {"name__contains": SEARCH_WORDS[i % 10], "item_role": "1,2,4", "page_size": 50})
    yield "P11 lọc theo thương hiệu (brand_id) + biz_status (đã mở ở bước 1)", variants(full, "/api/products", lambda i: {"brand_id": 1 + i % 9, "biz_status": 1, "item_role": "1,2,4", "page_size": 50})
    with engine.connect() as conn:
        group_base = conn.execute(text("SELECT MIN(id) FROM tab_item_group")).scalar() or 1
    yield "P11b lọc item_group_id + design_status + legal_status", variants(full, "/api/products", lambda i: {"item_group_id": group_base + i % 84, "design_status": i % 3, "legal_status": i % 3, "item_role": "1,2,4", "page_size": 50})
    yield "P15a ô chọn mã: page_size=30 + search (CÓ câu đếm)", variants(full, "/api/products", lambda i: {"search": SEARCH_WORDS[i % len(SEARCH_WORDS)], "page_size": 30, "is_active": "true"})
    yield "P15b ô chọn mã: page_size=30 + search + with_total=false", variants(full, "/api/products", lambda i: {"search": SEARCH_WORDS[i % len(SEARCH_WORDS)], "page_size": 30, "is_active": "true", "with_total": "false"})
    yield "P12 tải đủ list page_size=5000 (đổ ô chọn)", [get(full, "/api/products", page=1, page_size=5000, item_role="1,2,4") for _ in range(10)]
    yield "P13 chi tiết GET /api/products/{id}", variants(full, "/api/products/%d" % (ids["chai"] + 1), lambda i: {})
    yield "P14 xuất CSV toàn bộ (export/csv)", [get(full, "/api/products/export/csv", item_role="1,2,4") for _ in range(5)]
    # --- 2. Thẻ sản phẩm, tính chất
    yield "C01 thẻ sản phẩm (đủ quyền bom/legal)", [get(full, f"/api/products/{p}/card") for p in ids["fin_with_bom"][:N]]
    yield "C02 thẻ sản phẩm (thiếu bom.read)", [get(pur, f"/api/products/{p}/card") for p in ids["fin_with_bom"][:N]]
    yield "C03 tính chất của mã /products/{id}/attributes", [get(full, f"/api/products/{p}/attributes") for p in ids["fin_with_bom"][:N]]
    yield "C04 danh mục tính chất /api/attributes", variants(full, "/api/attributes", lambda i: {})
    # --- 3. Định mức
    yield "B01 list bom mặc định trang 1..30 x20", variants(full, "/api/boms", lambda i: {"page": i + 1, "page_size": 20})
    yield "B02 list bom trang sâu + status=3", variants(full, "/api/boms", lambda i: {"page": 100 + i, "page_size": 50, "status": 3})
    yield "B03 list bom sort mọi khóa", [get(full, "/api/boms", page=1, page_size=50, sort_by=k, sort_dir=d) for k in ("updated_at", "code", "product_code", "status", "valid_from", "version_no") for d in ("asc", "desc") for _ in range(3)]
    yield "B04 list bom q= đầu chuỗi mã", variants(full, "/api/boms", lambda i: {"q": f"BDM_A_00{i:02d}" if i % 2 else f"ZZPERF0{i:03d}", "page_size": 20})
    yield "B05 list bom lọc processor/purpose/default", variants(full, "/api/boms", lambda i: {"is_default": "true", "purpose": 1, "page_size": 50, "page": 1 + i})
    yield "B06 list bom của một mã product_id=", [get(full, "/api/boms", product_id=p, page_size=200, sort_by="version_no", sort_dir="desc") for p in ids["fin_with_bom"][:N]]
    yield "B07 where-used mã chai (nóng, ~25% bản)", variants(full, "/api/boms/where-used", lambda i: {"component_id": ids["chai"], "page": 1 + i, "page_size": 50})
    yield "B08 where-used mã thường", [get(full, "/api/boms/where-used", component_id=ids["chai"] + 7 + i * 13, page_size=50) for i in range(N)]
    yield "B09 chi tiết bản 100 dòng GET /api/boms/{id}", [get(full, f"/api/boms/{ids['hot_bom']}") for _ in range(N)]
    yield "B10 chi tiết bản thường", [get(full, f"/api/boms/{b}") for b in ids["boms"][1:N + 1]]
    yield "B11 bung 3 tầng POST explode (bản 3 tầng)", [lambda q=100 + i: full.post(f"/api/boms/{ids['tier3']}/explode", json={"qty": q}) for i in range(N)]
    yield "B12 bung bản 100 dòng", [lambda: full.post(f"/api/boms/{ids['hot_bom']}/explode", json={"qty": 1000}) for _ in range(N)]
    yield "B13 formula-view-stats bản nóng 6.000 phiên", [get(full, "/api/formula-view-stats", bom_id=ids["hot_bom"], days=d) for d in range(10, 10 + N)]
    # --- 4. Mã nhà cung cấp
    yield "S01 list cặp mã mặc định", variants(full, "/api/product-supplier-codes", lambda i: {"page": 1 + i, "page_size": 50})
    yield "S02 list cặp CHỜ DUYỆT toàn hệ status=1", variants(full, "/api/product-supplier-codes", lambda i: {"status": 1, "page": 1 + i, "page_size": 50})
    yield "S03 list cặp sort mọi khóa", [get(full, "/api/product-supplier-codes", page=1, page_size=50, sort_by=k, sort_dir=d) for k in ("supplier_code", "supplier_item_code", "supplier_item_name", "product_code", "stock_condition", "status", "conversion_factor", "updated_at") for d in ("asc", "desc")]
    yield "S04 list cặp q= / supplier_item_code=", variants(full, "/api/product-supplier-codes", lambda i: {"q": f"ZZPERF0{i:03d}", "supplier_item_code": f"NCCA-0000{i:03d}"[:12] if i % 2 else "", "page_size": 50})
    yield "S05 list cặp theo supplier_id", variants(full, "/api/product-supplier-codes", lambda i: {"supplier_id": ids["big_supplier"] + i, "page_size": 50})
    yield "S06 list cặp q= giữa chuỗi (người dùng gõ tên)", variants(full, "/api/product-supplier-codes", lambda i: {"q": f"Nhãn {i}", "page_size": 50})
    # --- 5. Pháp lý, nơi gia công, lịch sử
    yield "L01 list tên pháp lý", variants(full, "/api/legal-names", lambda i: {"page": 1 + i % 40, "page_size": 20})
    yield "L02 list tên pháp lý q=", variants(full, "/api/legal-names", lambda i: {"q": f"thu {i}", "page_size": 20})
    yield "L03 giấy sắp hết hạn /legal-documents/expiring", variants(full, "/api/legal-documents/expiring", lambda i: {"page": 1 + i % 5, "within_days": 90 + i})
    yield "L04 ma trận nơi được phép /allowed-processors", variants(full, "/api/allowed-processors", lambda i: {"page": 1 + i % 5, "page_size": 50})
    yield "L05 ô chọn nơi gia công /processors/options", variants(full, "/api/processors/options", lambda i: {"q": f"NCC thử {i}"})
    yield "H01 product-history bản nóng views=all", [get(full, "/api/product-history", object="bom", id=ids["hot_bom"], limit=50, views="all") for _ in range(N)]
    yield "H02 product-history bản nóng views=none", [get(full, "/api/product-history", object="bom", id=ids["hot_bom"], limit=50, views="none") for _ in range(N)]
    yield "H03 product-history mã thường", [get(full, "/api/product-history", object="product", id=p, limit=50) for p in ids["fin_with_bom"][:N]]
    # --- 6. Danh mục ô chọn (giao diện)
    yield "D01 /api/item-groups page_size=1000", variants(full, "/api/item-groups", lambda i: {"page_size": 1000})
    yield "D02 /api/units page_size=1000", variants(full, "/api/units", lambda i: {"page_size": 1000})
    yield "D03 /api/suppliers page_size=1000", variants(full, "/api/suppliers", lambda i: {"page_size": 1000, "is_active": "true"})
    yield "D04 /api/brands page_size=1000", variants(full, "/api/brands", lambda i: {"page_size": 1000})
    yield "D05 /api/product-brands (thương hiệu hàng hóa)", variants(full, "/api/product-brands", lambda i: {"page_size": 1000})
    # --- 7. Gọi thẳng service (không có đường API)
    yield from direct_cases(engine, ids, rng)


class _Direct:
    """Bọc hàm service thành 'Response' giả để dùng chung khung đo."""

    status_code, text = 200, ""


def direct_cases(engine, ids, rng):
    from app.modules.product.model import Product
    from app.modules.product_attribute.attribute_filter_service import apply_attribute_filters
    from app.modules.product_supplier_code.resolve import resolve_supplier_items

    def wrap(fn):
        def run():
            with Session(engine) as db:
                fn(db)
            return _Direct()
        return run

    def attr_filter(conds):
        def fn(db):
            q = apply_attribute_filters(db, db.query(Product).filter(Product.item_role.in_((1, 2, 4))), conds)
            q.count()
            q.order_by(Product.id.desc()).limit(50).all()
        return wrap(fn)
    a = ids["attr"]
    opt = [{"attribute_id": a["zzpa0"], "kind": "option_in", "option_ids": ids["opts"][:2]}]
    num = [{"attribute_id": a["zzpa20"], "kind": "num_between", "min": 100 + i * 10, "max": 900} for i in range(N)]
    boo = [{"attribute_id": a["zzpa35"], "kind": "bool", "state": "yes"}]
    yield "A01 lọc tính chất: một lựa chọn (service)", [attr_filter(opt) for _ in range(N)]
    yield "A02 lọc tính chất: khoảng số (service)", [attr_filter([c]) for c in num]
    yield "A03 lọc tính chất: có/không (service)", [attr_filter(boo) for _ in range(N)]
    yield "A04 lọc tính chất: ba điều kiện AND (service)", [attr_filter(opt + [num[i]] + boo) for i in range(N)]
    codes = ids["codes"]

    def resolve(db):
        resolve_supplier_items(db, ids["big_supplier"], [(c, 1) for c in (codes + [f"KHONGCO{n}" for n in range(500)])[:500]])
    yield "R01 resolve_supplier_items 500 mã (service)", [wrap(resolve) for _ in range(N)]
