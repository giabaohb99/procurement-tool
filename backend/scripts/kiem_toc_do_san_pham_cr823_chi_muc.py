"""Thử CHỈ MỤC / VIẾT LẠI truy vấn cho đề xuất của duoc-CR-823: đo câu SQL gốc, rồi câu viết lại hoặc câu có chỉ mục tạm (`CREATE INDEX` trên DB tạm, gỡ ngay sau đó).
Chỉ chạy trên `rv_perf_*`. In trung vị 9 lần (ms) và dòng EXPLAIN đầu. KHÔNG phải migration."""
import statistics
import time

from sqlalchemy import text

from scripts.kiem_toc_do_san_pham_cr823_du_lieu import guard_db_name

BLANK = "CASE WHEN {c} IS NULL OR TRIM({c}) = '' THEN 1 ELSE 0 END"
KEEP = "CASE WHEN {c} IS NULL OR TRIM({c}) = '' THEN NULL ELSE {c} END"
PSC = ("FROM tab_product_supplier_code psc JOIN tab_product p ON p.id = psc.product_id JOIN tab_supplier s ON s.id = psc.supplier_id")


def timeit(conn, sql: str, n: int = 9, **p) -> tuple[float, str]:
    xs = []
    for _ in range(n):
        t0 = time.perf_counter()
        conn.execute(text(sql), p).all()
        xs.append((time.perf_counter() - t0) * 1000)
    plan = conn.execute(text("EXPLAIN " + sql), p).all()
    return statistics.median(xs), " ; ".join(f"{r[2]}:{r[5] or '-'}:{(r[-1] or '')[:40]}" for r in plan[:3])


def show(conn, label: str, sql: str, **p) -> None:
    ms, plan = timeit(conn, sql, **p)
    print(f"{label:68s} {ms:8.1f} ms | {plan}")


def ddl(conn, sql: str) -> float:
    t0 = time.perf_counter()
    conn.execute(text(sql))
    return (time.perf_counter() - t0) * 1000


def main() -> None:
    from app.core.config import settings
    guard_db_name(settings.DB_NAME)
    import app.core.all_models  # noqa: F401
    from app.core.database import engine
    with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as c:
        c.execute(text("ANALYZE TABLE tab_product, tab_product_supplier_code, tab_bom")).all()
        print("== 1. Xếp theo cột bất kỳ (60.000 mã), trang đầu 50 dòng")
        for col in ("name", "unit", "hh_code"):
            order = f"{BLANK.format(c=col)} ASC, {KEEP.format(c=col)} ASC, id DESC"
            show(c, f"{col}: gốc SELECT * + CASE blank-last", f"SELECT * FROM tab_product ORDER BY {order} LIMIT 50")
            show(c, f"{col}: nối hoãn (chọn id trước, lấy dòng sau)",
                 f"SELECT p.* FROM tab_product p JOIN (SELECT id FROM tab_product ORDER BY {order} LIMIT 50) t ON t.id = p.id")
        show(c, "item_role (số NOT NULL): gốc CASE IS NULL + id DESC", "SELECT * FROM tab_product ORDER BY CASE WHEN item_role IS NULL THEN 1 ELSE 0 END, item_role, id DESC LIMIT 50")
        show(c, "item_role: bỏ CASE vì cột NOT NULL (ORDER BY item_role, id DESC)", "SELECT * FROM tab_product ORDER BY item_role, id DESC LIMIT 50")
        show(c, "bom.updated_at: gốc CASE (18.000 bản)", "SELECT * FROM tab_bom ORDER BY CASE WHEN updated_at IS NULL THEN 1 ELSE 0 END, updated_at DESC, id DESC LIMIT 50")
        show(c, "bom.updated_at: bỏ CASE (cột NOT NULL có chỉ mục)", "SELECT * FROM tab_bom ORDER BY updated_at DESC, id DESC LIMIT 50")
        print("== 2. Tìm chữ trên mã (60.000 mã)")
        like = "(code LIKE :l OR name LIKE :l OR hh_code LIKE :l OR hh_name LIKE :l OR search_text LIKE :f)"
        for kw in ("zzperf059999", "chai 500ml", "nap"):
            show(c, f"gốc LIKE %{kw}% x5 cột, ORDER BY id DESC LIMIT 20", f"SELECT * FROM tab_product WHERE {like} ORDER BY id DESC LIMIT 20", l=f"%{kw}%", f=f"%{kw}%")
            show(c, f"  đếm tổng COUNT(*) cùng điều kiện", f"SELECT COUNT(*) FROM tab_product WHERE {like}", l=f"%{kw}%", f=f"%{kw}%")
        show(c, "tìm đầu mã (code LIKE 'ZZPERF0599%')", "SELECT * FROM tab_product WHERE code LIKE 'ZZPERF0599%' ORDER BY id DESC LIMIT 20")
        ms = ddl(c, "SET SESSION innodb_ft_enable_stopword = 0")
        ms = ddl(c, "ALTER TABLE tab_product ADD FULLTEXT INDEX ix_tmp_ft_search (search_text) WITH PARSER ngram")
        print(f"   [tạo FULLTEXT ngram trên search_text: {ms:.0f} ms]")
        for kw in ("zzperf059999", "chai 500ml", "nap"):
            show(c, f"FULLTEXT ngram BOOLEAN \"{kw}\" LIMIT 20", "SELECT * FROM tab_product WHERE MATCH(search_text) AGAINST(:q IN BOOLEAN MODE) ORDER BY id DESC LIMIT 20", q=f'"{kw}"')
            show(c, f"  đếm FULLTEXT", "SELECT COUNT(*) FROM tab_product WHERE MATCH(search_text) AGAINST(:q IN BOOLEAN MODE)", q=f'"{kw}"')
        print("   [stopword] 'nap' dài 3 nên ngram n=2 cắt thành 'na','ap'; 'xo' (2 ký tự) và 'ô' đều tìm được; kiểm bẫy từ dừng bằng cách tìm 'an','to','is','be':")
        for kw in ("an", "to", "is", "be"):
            n = c.execute(text("SELECT COUNT(*) FROM tab_product WHERE MATCH(search_text) AGAINST(:q IN BOOLEAN MODE)"), {"q": f'"{kw}"'}).scalar()
            m = c.execute(text("SELECT COUNT(*) FROM tab_product WHERE search_text LIKE :q"), {"q": f"%{kw}%"}).scalar()
            print(f"     '{kw}': FULLTEXT {n} dòng, LIKE {m} dòng")
        ddl(c, "ALTER TABLE tab_product DROP INDEX ix_tmp_ft_search")
        print("== 3. Lọc theo cột có sẵn chỉ mục nhưng API chưa mở (60.000 mã) — LIMIT 50 + COUNT")
        for label, cond in (("brand_id=3 AND item_role=4", "brand_id = 3 AND item_role = 4"), ("item_group_id=5 AND is_active=1", "item_group_id = 5 AND is_active = 1"),
                            ("biz_status=2", "biz_status = 2"), ("legal_name_id IS NOT NULL", "legal_name_id IS NOT NULL"),
                            ("legal_status=1 (KHÔNG có chỉ mục)", "legal_status = 1"), ("design_status=3 AND biz_status=1", "design_status = 3 AND biz_status = 1")):
            show(c, f"{label}: trang", f"SELECT * FROM tab_product WHERE {cond} ORDER BY id DESC LIMIT 50")
            show(c, f"{label}: COUNT", f"SELECT COUNT(*) FROM tab_product WHERE {cond}")
        ms = ddl(c, "CREATE INDEX ix_tmp_legal_status ON tab_product (legal_status, id)")
        show(c, "legal_status=1 SAU khi thêm (legal_status, id): trang", "SELECT * FROM tab_product WHERE legal_status = 1 ORDER BY id DESC LIMIT 50")
        show(c, "legal_status=1 SAU khi thêm: COUNT", "SELECT COUNT(*) FROM tab_product WHERE legal_status = 1")
        ddl(c, "DROP INDEX ix_tmp_legal_status ON tab_product")
        print("== 4. Danh sách cặp mã nhà cung cấp (20.000 cặp): thứ tự mặc định")
        base_order = f"{BLANK.format(c='s.code')} ASC, {KEEP.format(c='s.code')} ASC, {BLANK.format(c='psc.supplier_item_code')} ASC, {KEEP.format(c='psc.supplier_item_code')} ASC, psc.id DESC"
        show(c, "gốc (CASE blank-last, nối 3 bảng)", f"SELECT psc.id, p.code {PSC} ORDER BY {base_order} LIMIT 50")
        show(c, "bỏ CASE: ORDER BY s.code, psc.supplier_item_code, psc.id DESC", f"SELECT psc.id, p.code {PSC} ORDER BY s.code, psc.supplier_item_code, psc.id DESC LIMIT 50")
        show(c, "STRAIGHT_JOIN supplier đi trước + bỏ CASE", "SELECT STRAIGHT_JOIN psc.id, p.code FROM tab_supplier s JOIN tab_product_supplier_code psc ON psc.supplier_id = s.id JOIN tab_product p ON p.id = psc.product_id ORDER BY s.code, psc.supplier_item_code, psc.id DESC LIMIT 50")
        show(c, "COUNT(*) của danh sách (3 bảng nối)", f"SELECT COUNT(*) {PSC}")
        show(c, "COUNT(*) chỉ bảng cặp (không nối)", "SELECT COUNT(*) FROM tab_product_supplier_code")
        show(c, "status=1 (chờ duyệt) gốc CASE theo mặc định", f"SELECT psc.id, p.code {PSC} WHERE psc.status = 1 ORDER BY {base_order} LIMIT 50")
        print("== 5. Đếm tổng của danh sách (không lọc / lọc loại)")
        show(c, "COUNT(*) mặc định Thu mua (item_role IN 0,1,2)", "SELECT COUNT(*) FROM tab_product WHERE item_role IN (0,1,2)")
        show(c, "COUNT(*) toàn bảng", "SELECT COUNT(*) FROM tab_product")
        print("== 6. Bộ nhớ: kích thước dữ liệu / chỉ mục (MB) và buffer pool")
        for r in c.execute(text("SELECT table_name, ROUND(data_length/1048576,1), ROUND(index_length/1048576,1), table_rows FROM information_schema.tables WHERE table_schema=DATABASE() AND table_name IN "
                                "('tab_product','tab_bom','tab_bom_line','tab_product_supplier_code','tab_attribute_value','tab_audit_log','tab_change_log','tab_formula_view_session')")):
            print("   ", tuple(r))


if __name__ == "__main__":
    main()
