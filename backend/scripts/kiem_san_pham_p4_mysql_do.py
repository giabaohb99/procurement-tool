"""Đo D4 đến D7 của P4 (duoc-CR-814, phase-03 mục 6): dữ liệu TỔNG HỢP (chế độ `write`) và đo CHỈ ĐỌC trên dữ liệu có sẵn (chế độ `measure`).

Dữ liệu tổng hợp (mã tiền tố `ZZP4D`, mã định mức `ZZP4B`): ~20.000 mã, ~5.200 bản, ~30.000 dòng; 500 thành phẩm cùng dùng MỘT chai, 300 trong số đó
có chuỗi ba tầng (thành phẩm, ruột, nguyên liệu); một thành phẩm 5 dòng và một 50 dòng; một chuỗi 10 tầng. Đo trung vị 5 lần ở tầng cơ sở dữ
liệu cộng Python của hàm (không tính HTTP). CHỈ in thời gian và số đếm, KHÔNG in mã, tên hay giá trị nào.
"""
import statistics
import time

from sqlalchemy import event, text
from sqlalchemy.orm import Session

from scripts.kiem_san_pham_p4_mysql_ca import check

LIMIT_CARD_MS, LIMIT_EXPLODE_MS, LIMIT_GRAPH_MS, LIMIT_WHERE_MS = 50, 100, 100, 100
N_PRODUCTS, N_FINISHED, N_THREE_TIER, N_RAW, N_FILLER_BOMS = 20_000, 500, 300, 2_000, 4_400
CHAIN = 11                       # 11 mã nối đuôi = 10 cạnh = 10 tầng


def _bulk(conn, sql: str, rows: list[dict], size: int = 2000) -> None:
    for k in range(0, len(rows), size):
        conn.execute(text(sql), rows[k:k + size])


def build_synthetic(engine) -> dict:
    """Dựng dữ liệu tổng hợp bằng SQL trần theo lô. Trả các mã cần đo (id) và số đếm."""
    from scripts.kiem_san_pham_p3_mysql_ca import insert_products
    codes = (["ZZP4DCHAI", "ZZP4DBIG", "ZZP4DSML"] + [f"ZZP4DF{i:04d}" for i in range(N_FINISHED)] + [f"ZZP4DS{i:04d}" for i in range(N_THREE_TIER)]
             + [f"ZZP4DR{i:05d}" for i in range(N_RAW)] + [f"ZZP4DT{i:02d}" for i in range(CHAIN)])
    codes += [f"ZZP4DX{i:05d}" for i in range(N_PRODUCTS - len(codes))]
    with engine.begin() as conn:
        insert_products(conn, [{"c": c, "l": None} for c in codes])
        pid = {code: i for i, code in conn.execute(text("SELECT id, code FROM tab_product WHERE code LIKE 'ZZP4D%'")).all()}
        unit = conn.execute(text("SELECT id FROM tab_unit ORDER BY id LIMIT 1")).scalar()
        plan: list[tuple[str, list[str]]] = []                  # (mã được làm ra, các mã thành phần)
        raws = [f"ZZP4DR{i:05d}" for i in range(N_RAW)]
        for i in range(N_FINISHED):
            comps = ["ZZP4DCHAI"] + ([f"ZZP4DS{i:04d}"] if i < N_THREE_TIER else raws[i:i + 4])
            plan.append((f"ZZP4DF{i:04d}", comps))
        plan += [(f"ZZP4DS{i:04d}", raws[i * 3:i * 3 + 3]) for i in range(N_THREE_TIER)]
        plan.append(("ZZP4DSML", ["ZZP4DCHAI"] + raws[:4]))
        plan.append(("ZZP4DBIG", ["ZZP4DCHAI"] + raws[:49]))
        plan += [(f"ZZP4DT{i:02d}", [f"ZZP4DT{i + 1:02d}"]) for i in range(CHAIN - 1)]
        plan += [(f"ZZP4DX{i:05d}", raws[i % 1900:i % 1900 + 5]) for i in range(N_FILLER_BOMS)]
        boms = [{"code": f"ZZP4B{n:05d}", "p": pid[owner], "pc": owner, "u": unit} for n, (owner, _) in enumerate(plan)]
        _bulk(conn, "INSERT INTO tab_bom (code, product_id, product_code, version_no, status, is_default, base_unit_id, base_qty, created_by, updated_by) "
                    "VALUES (:code, :p, :pc, 1, 3, 1, :u, 1, 0, 0)", boms)
        bid = {c: i for i, c in conn.execute(text("SELECT id, code FROM tab_bom WHERE code LIKE 'ZZP4B%'")).all()}
        lines = [{"b": bid[f"ZZP4B{n:05d}"], "no": k, "c": pid[comp], "cc": comp, "u": unit}
                 for n, (_, comps) in enumerate(plan) for k, comp in enumerate(comps, start=1)]
        _bulk(conn, "INSERT INTO tab_bom_line (bom_id, line_no, line_role, component_id, component_code, qty, qty_basis, unit_id, supplied_by, created_by, updated_by) "
                    "VALUES (:b, :no, 9, :c, :cc, 1, 1, :u, 1, 0, 0)", lines)
    return {"products": len(codes), "boms": len(plan), "lines": len(lines), "chai": pid["ZZP4DCHAI"], "big": pid["ZZP4DBIG"], "small": pid["ZZP4DSML"],
            "chain_top": pid["ZZP4DT00"], "three_tier_bom": bid["ZZP4B00000"], "three_tier_product": pid["ZZP4DF0000"]}


def cleanup_synthetic(engine) -> None:
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM tab_bom WHERE code LIKE 'ZZP4B%'"))
        conn.execute(text("DELETE FROM tab_product WHERE code LIKE 'ZZP4D%'"))
    left = engine.connect().execute(text("SELECT (SELECT COUNT(*) FROM tab_bom WHERE code LIKE 'ZZP4B%') + (SELECT COUNT(*) FROM tab_product WHERE code LIKE 'ZZP4D%')")).scalar()
    check(left == 0, "Dọn: dữ liệu tổng hợp D4 đến D7 đã xóa", str(left))


def timed(db: Session, fn, repeats: int = 5) -> tuple[float, int]:
    """(trung vị mili giây, số câu SELECT của lần chạy cuối)."""
    samples, seen = [], []
    listener = lambda conn, cur, stmt, *a: seen.append(stmt)   # noqa: E731
    engine = db.get_bind()
    for _ in range(repeats):
        seen.clear()
        event.listen(engine, "before_cursor_execute", listener)
        t0 = time.perf_counter()
        try:
            fn()
        finally:
            samples.append((time.perf_counter() - t0) * 1000)
            event.remove(engine, "before_cursor_execute", listener)
    return statistics.median(samples), len([s for s in seen if s.lstrip().upper().startswith("SELECT")])


def measure_d4_to_d7(db: Session, ids: dict, label: str, enforce: bool) -> None:
    """D4 đến D7 trên các id đã biết. `enforce` thì kiểm ngưỡng (dữ liệu tổng hợp), không thì chỉ in (dữ liệu có sẵn)."""
    from app.modules.bom.card_service import get_product_card
    from app.modules.bom.cycle_check import check_bom_graph
    from app.modules.bom.explode import explode_bom
    from app.modules.bom.where_used_service import where_used
    from app.modules.product.model import Product

    def report(name: str, ms: float, extra: str, limit: float | None = None) -> None:
        if enforce and limit is not None:
            check(ms < limit, f"{name} ({label}): trung vị 5 lần dưới {limit:.0f} ms", f"({ms:.1f} ms; {extra})")
        else:
            print(f"[ĐO ] {name} ({label}): trung vị 5 lần {ms:.1f} ms; {extra}")

    def block(name: str, fn) -> None:
        """Chạy một khối đo; trên lược đồ dựng cũ có thể thiếu cột / bảng: nói rõ khối nào lỗi rồi đo tiếp khối sau."""
        try:
            fn()
        except Exception as exc:  # noqa: BLE001
            db.rollback()
            print(f"[BỎ QUA] {name} lỗi trên lược đồ này: {type(exc).__name__}")                 # chỉ in kiểu lỗi, không in nội dung

    small, big = ids.get("small"), ids.get("big")

    def d4() -> None:
        res = []
        for pid in (small, big):
            prod = db.get(Product, pid)
            res.append(timed(db, lambda prod=prod: get_product_card(db, prod, can_read_bom=True, can_read_legal=True)))
        report("D4 thẻ sản phẩm bản 5 dòng và 50 dòng", max(res[0][0], res[1][0]), f"số truy vấn {res[0][1]} và {res[1][1]}", LIMIT_CARD_MS)
        if enforce:
            check(res[0][1] == res[1][1], f"D4 ({label}): số truy vấn của thẻ bằng nhau với 5 và 50 dòng", f"({res[0][1]} / {res[1][1]})")

    def d5() -> None:
        ms, n = timed(db, lambda: explode_bom(db, ids["three_tier_bom"], 1000))
        report("D5 bung lượng ba tầng một mã", ms, f"số truy vấn {n}", LIMIT_EXPLODE_MS)

    def d6_chain() -> None:
        ms, n = timed(db, lambda: check_bom_graph(db, ids["chain_top"], lock=False))
        report("D6 kiểm vòng lặp mã đứng đầu chuỗi dài nhất", ms, f"số truy vấn {n}", LIMIT_GRAPH_MS)

    def d6_wide() -> None:
        ms, n = timed(db, lambda: check_bom_graph(db, ids["chai"], lock=False))
        report("D6 kiểm vòng lặp mã dùng ở nhiều bản (chiều lên rộng)", ms, f"số truy vấn {n}", LIMIT_GRAPH_MS)

    def d7() -> None:
        ms, n = timed(db, lambda: where_used(db, ids["chai"], limit=50))
        total = where_used(db, ids["chai"], limit=50)["total"]
        report("D7 tra ngược trang đầu 50 dòng kèm tổng số", ms, f"số truy vấn {n}, tổng {total} dòng", LIMIT_WHERE_MS)

    if small and big:
        block("D4", d4)
    for key, name, fn in (("three_tier_bom", "D5", d5), ("chain_top", "D6 chuỗi", d6_chain), ("chai", "D6 chiều lên", d6_wide), ("chai", "D7", d7)):
        if ids.get(key):
            block(name, fn)


def measure_real_shapes(db: Session) -> None:
    """Chế độ chỉ đọc: tự tìm id đo trên dữ liệu có sẵn rồi gọi `measure_d4_to_d7` (chỉ in); thêm 300 bản bung liên tiếp."""
    from app.modules.bom.cycle_check import check_bom_graph
    from app.modules.bom.explode import explode_bom
    from app.modules.bom.quantity_math import BomExplodeError
    q = lambda sql: db.execute(text(sql)).first()   # noqa: E731
    counts = {t: db.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar() for t in ("tab_bom", "tab_bom_line")}
    print("số đếm:", counts)
    big = q("SELECT b.product_id FROM tab_bom_line l JOIN tab_bom b ON b.id = l.bom_id GROUP BY b.id, b.product_id ORDER BY COUNT(*) DESC LIMIT 1")
    small = q("SELECT b.product_id FROM tab_bom_line l JOIN tab_bom b ON b.id = l.bom_id GROUP BY b.id, b.product_id ORDER BY COUNT(*) ASC LIMIT 1")
    used = q("SELECT component_id FROM tab_bom_line WHERE component_id IS NOT NULL GROUP BY component_id ORDER BY COUNT(*) DESC LIMIT 1")
    top = q("SELECT b.product_id FROM tab_bom b JOIN tab_bom_line l ON l.bom_id = b.id WHERE b.status <> 4 GROUP BY b.product_id ORDER BY COUNT(*) DESC LIMIT 1")
    first = q("SELECT id FROM tab_bom WHERE status = 3 ORDER BY id LIMIT 1")
    ids = {"big": big[0] if big else None, "small": small[0] if small else None, "chai": used[0] if used else None,
           "chain_top": top[0] if top else None, "three_tier_bom": first[0] if first else None}
    from unittest import mock
    #  Bản dựng từ 01-schema.sql không có `tab_setting`: cố định ngưỡng sắp hết hạn 180 ngày (không đổi hình dạng truy vấn của thẻ).
    with mock.patch("app.modules.bom.card_service.read_legal_warn_days", lambda: 180):
        measure_d4_to_d7(db, ids, "dữ liệu có sẵn, chỉ đọc", enforce=False)
    rows = [r for (r,) in db.execute(text("SELECT id FROM tab_bom WHERE status = 3 ORDER BY id LIMIT 300"))]
    errors, t0 = 0, time.perf_counter()
    for bom_id in rows:
        try:
            explode_bom(db, bom_id, 1000)
        except BomExplodeError:
            errors += 1
    total = (time.perf_counter() - t0) * 1000
    print(f"[ĐO ] D5 bung liên tiếp {len(rows)} bản thật: tổng {total:.0f} ms, trung bình {total / max(len(rows), 1):.1f} ms một bản, {errors} bản báo lỗi bung")
    tops = [r for (r,) in db.execute(text("SELECT DISTINCT product_id FROM tab_bom WHERE status <> 4 ORDER BY product_id LIMIT 50"))]
    slow, bad = 0.0, 0
    for pid in tops:
        t0 = time.perf_counter()
        try:
            check_bom_graph(db, pid, lock=False)
        except Exception:  # noqa: BLE001 — dữ liệu nạp có thể có chuỗi quá 10 tầng: đếm, không in mã
            bad += 1
        slow = max(slow, (time.perf_counter() - t0) * 1000)
    print(f"[ĐO ] D6 kiểm vòng lặp {len(tops)} mã thật: chậm nhất {slow:.1f} ms; {bad} mã bị chặn (vòng hoặc quá 10 tầng)")
