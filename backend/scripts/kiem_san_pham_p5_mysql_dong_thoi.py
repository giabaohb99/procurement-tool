# ruff: noqa: B023  (các lambda chạy xong, hai luồng đã `join`, ngay trong vòng lặp tạo ra chúng)
"""Ca đồng thời và đo của P5 (duoc-CR-815) trên MySQL: hai luồng, MỖI LUỒNG MỘT PHIÊN, gọi thẳng service (không qua HTTP nên không có 500, `500`
dưới đây nghĩa là ngoại lệ chưa được bắt). Kèm ĐỐI CHỨNG: bỏ khóa duy nhất, khóa dòng và bước kiểm thì ca phải ĐỎ. Dữ liệu GIẢ mã `ZZP5*`."""
import threading
import time
from itertools import count

from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from scripts import kiem_san_pham_p5_mysql_ca as ca

SEQ = count(1)


def world(engine, n_products=2):
    """Một nhà cung cấp và `n_products` mã mới (mã duy nhất mỗi vòng)."""
    from app.modules.product.model import Product
    from app.modules.supplier.model import Supplier
    n = next(SEQ)
    with Session(engine) as db:
        sup = Supplier(code=f"ZZP5S{n}", name=f"ZZP5S{n} (giả)")
        prods = [Product(code=f"ZZP5P{n}_{i}", name=f"ZZP5P{n}_{i} (giả)") for i in range(n_products)]
        db.add_all([sup, *prods])
        db.commit()
        return sup.id, [p.id for p in prods]


def run_pair(fn_a, fn_b):
    barrier, out = threading.Barrier(2), {}

    def wrap(key, fn):
        def run():
            barrier.wait(timeout=20)
            try:
                out[key] = fn()
            except HTTPException as exc:
                out[key] = exc.status_code
            except Exception as exc:  # noqa: BLE001
                out[key] = f"500:{type(exc).__name__}"
        return run
    threads = [threading.Thread(target=wrap("a", fn_a)), threading.Thread(target=wrap("b", fn_b))]
    [t.start() for t in threads]
    [t.join(timeout=120) for t in threads]
    return out.get("a"), out.get("b")


def in_session(engine, fn):
    def run():
        with Session(engine) as db:
            fn(db)
            return 200
    return run


def make_pair(engine, product_id, supplier_id, code, **kw) -> int:
    from app.modules.product_supplier_code import write_service as ws
    with Session(engine) as db:
        return ws.create_pair(db, {"product_id": product_id, "supplier_id": supplier_id, "supplier_item_code": code, **kw}, 1).pair.id


def approved_count(engine, supplier_id, code) -> int:
    with engine.connect() as c:
        return c.execute(text("SELECT COUNT(*) FROM tab_product_supplier_code WHERE supplier_id = :s AND supplier_item_code = :c AND status = 2"),
                         {"s": supplier_id, "c": code}).scalar()


def bad(res) -> bool:
    return isinstance(res, str) or res not in (200, 400, 409)


def case1(engine, control=False, rounds=6) -> tuple[int, int]:
    """Duyệt song song hai cặp chờ cùng (nhà cung cấp, mã bên họ, tình trạng) khác mã của mình. Trả (số vòng có hai cặp duyệt, số vòng 500)."""
    from app.modules.product_supplier_code import approve_service as ap
    doubles = errors = 0
    for _ in range(rounds):
        sid, (p1, p2) = world(engine)
        a, b = make_pair(engine, p1, sid, "X-1"), make_pair(engine, p2, sid, "X-1")
        ra, rb = run_pair(in_session(engine, lambda db: ap.approve_pairs(db, [a], 1)), in_session(engine, lambda db: ap.approve_pairs(db, [b], 1)))
        n = approved_count(engine, sid, "X-1")
        doubles += n > 1
        errors += bad(ra) or bad(rb)
        if not control:
            ca.check(f"ca 1: một 200, một 400/409, đúng một cặp đã duyệt ({ra}, {rb}, {n})",
                     sorted(map(str, (ra, rb)))[0] == "200" and n == 1 and not bad(ra) and not bad(rb))
    return doubles, errors


def case1b(engine, rounds=10) -> None:
    """Hai mã bên họ KHÁC nhau của cùng nhà cung cấp, cả hai 200; thêm biến thể mỗi luồng một lô 40 cặp không giao nhau."""
    from app.modules.product_supplier_code import approve_service as ap
    for batch in (1, 40):
        conflicts = 0
        for r in range(rounds):
            sid, (p1, p2) = world(engine)
            a = [make_pair(engine, p1, sid, f"Y-{r}-{i}") for i in range(batch)]
            b = [make_pair(engine, p2, sid, f"Z-{r}-{i}") for i in range(batch)]
            ra, rb = run_pair(in_session(engine, lambda db: ap.approve_pairs(db, a, 1)), in_session(engine, lambda db: ap.approve_pairs(db, b, 1)))
            conflicts += (ra, rb) != (200, 200)
        ca.check(f"ca 1b (lô {batch}): hai mã khác nhau cùng nhà cung cấp, {rounds} vòng đều cả hai 200", conflicts == 0, f"{conflicts} vòng lệch")


def case2_and_3(engine) -> None:
    from app.modules.product_supplier_code import write_service as ws
    for _ in range(6):
        sid, (p1, _p) = world(engine)
        ra, rb = run_pair(in_session(engine, lambda db: ws.create_pair(db, {"product_id": p1, "supplier_id": sid, "supplier_item_code": "C-1"}, 1)),
                          in_session(engine, lambda db: ws.create_pair(db, {"product_id": p1, "supplier_id": sid, "supplier_item_code": "C-2"}, 1)))
        with engine.connect() as c:
            d = c.execute(text("SELECT COUNT(*) FROM tab_product_supplier_code WHERE product_id = :p AND is_default = 1"), {"p": p1}).scalar()
        ca.check(f"ca 2: thêm hai cặp đầu cùng bộ, không 500, tối đa một mặc định ({ra}, {rb}, mặc định {d})", not bad(ra) and not bad(rb) and d <= 1)
    for _ in range(6):
        sid, (p1, _p) = world(engine)
        x, y = make_pair(engine, p1, sid, "D-1"), make_pair(engine, p1, sid, "D-2")
        ra, rb = run_pair(in_session(engine, lambda db: ws.set_default(db, x, 1)), in_session(engine, lambda db: ws.set_default(db, y, 1)))
        with engine.connect() as c:
            d = c.execute(text("SELECT COUNT(*) FROM tab_product_supplier_code WHERE product_id = :p AND is_default = 1"), {"p": p1}).scalar()
        ca.check(f"ca 3: đặt mặc định hai cặp song song, đúng một mặc định, không 500 ({ra}, {rb})", not bad(ra) and not bad(rb) and d == 1)


def control_case1(engine) -> None:
    """Đối chứng: bỏ khóa duy nhất `uq_tab_psc_resolve`, đọc khóa và bước kiểm xung đột thì ca 1 PHẢI ra hai cặp đã duyệt."""
    from sqlalchemy import select

    from app.modules.product_supplier_code import approve_service as ap
    with engine.begin() as c:
        c.execute(text("ALTER TABLE tab_product_supplier_code DROP INDEX uq_tab_psc_resolve"))
    real_lock, real_norm = ap.lock_rows, ap.normalize_item_code

    def plain_read(db, model, *conds):
        rows = list(db.execute(select(model).where(*conds).order_by(model.id)).scalars())
        time.sleep(0.4)                                                  # nới cửa sổ giữa kiểm và ghi
        return rows
    ap.lock_rows, ap.normalize_item_code = plain_read, lambda code: f"u{next(SEQ)}-{code}"
    try:
        doubles, errors = case1(engine, control=True)
    finally:
        ap.lock_rows, ap.normalize_item_code = real_lock, real_norm
        cleanup(engine)                                                   # xóa mọi dòng giả (có thể đang trùng) trước khi dựng lại khóa duy nhất
        with engine.begin() as c:
            c.execute(text("ALTER TABLE tab_product_supplier_code ADD UNIQUE INDEX uq_tab_psc_resolve (supplier_id, supplier_item_code, stock_condition, resolve_slot)"))
    ca.check(f"đối chứng ca 1 (bỏ khóa, bỏ kiểm, bỏ khóa duy nhất) phải ĐỎ: có vòng ra hai cặp đã duyệt ({doubles}/6)", doubles >= 1)


def cleanup(engine) -> None:
    with engine.begin() as c:
        c.execute(text("DELETE FROM tab_product_supplier_code WHERE supplier_id IN (SELECT id FROM tab_supplier WHERE code LIKE 'ZZP5%')"))
        c.execute(text("DELETE FROM tab_product WHERE code LIKE 'ZZP5%'"))
        c.execute(text("DELETE FROM tab_supplier WHERE code LIKE 'ZZP5%'"))


def run_all(engine) -> None:
    try:
        case1(engine)
        case1b(engine)
        case2_and_3(engine)
        control_case1(engine)
    finally:
        cleanup(engine)


def measure_resolve(db) -> int:
    """Đo (chỉ đọc) hàm đổi mã: hỏi 2.000 mã trên một nhà cung cấp có nhiều cặp. Chỉ in thời gian và số đếm."""
    from app.modules.product_supplier_code.resolve import resolve_supplier_items
    sid = db.execute(text("SELECT supplier_id FROM tab_product_supplier_code GROUP BY supplier_id ORDER BY COUNT(*) DESC LIMIT 1")).scalar()
    if sid is None:
        print("measure: chưa có cặp nào để đo (chạy với dữ liệu tổng hợp)")
        return 0
    codes = [r[0] for r in db.execute(text("SELECT supplier_item_code FROM tab_product_supplier_code WHERE supplier_id = :s AND "
                                           "supplier_item_code <> '' ORDER BY id LIMIT 2000"), {"s": sid})]
    resolve_supplier_items(db, sid, [(c, 1) for c in codes[:50]])              # làm nóng kết nối, bộ nhớ đệm của máy chủ
    times = []
    for _ in range(3):
        t0 = time.perf_counter()
        out = resolve_supplier_items(db, sid, [(c, 1) for c in codes])
        times.append((time.perf_counter() - t0) * 1000)
    print(f"hàm đổi mã: {len(codes)} mã hỏi, {len(out)} kết quả, {min(times):.0f} ms (tốt nhất trong 3 lần; {', '.join(f'{t:.0f}' for t in times)})")
    return 0 if min(times) < 200 and measure_list(db) == 0 else 1


def measure_list(db) -> int:
    """Đo (chỉ đọc) danh sách trang 50 dòng qua `list_pairs`: dưới 100 ms."""
    from app.modules.product_supplier_code.list_service import apply_filters, list_pairs
    from app.modules.product_supplier_code.model import ProductSupplierCode
    list_pairs(db, apply_filters(db.query(ProductSupplierCode)), None, None, 0, 50)
    times = []
    for _ in range(3):
        t0 = time.perf_counter()
        out = list_pairs(db, apply_filters(db.query(ProductSupplierCode)), None, None, 0, 50)
        times.append((time.perf_counter() - t0) * 1000)
    print(f"danh sách trang 50: tổng {out['total']}, {len(out['items'])} dòng, {min(times):.0f} ms")
    return 0 if min(times) < 100 else 1
