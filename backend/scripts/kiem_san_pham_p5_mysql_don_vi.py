"""Ca (M) của P5 (duoc-CR-815, rà mã N2): chặn đổi đơn vị tồn của mã còn cặp chưa ngưng KHÔNG được lọt dưới ảnh chụp REPEATABLE-READ của MySQL.
Hai phiên thật: A đã có ảnh chụp, B thêm cặp và commit, A đổi đơn vị. Kèm ĐỐI CHỨNG: đọc thường, không khóa thì phải LỌT. Dữ liệu giả mã `ZZP5U*`."""
from sqlalchemy import text
from sqlalchemy.orm import Session

from scripts import kiem_san_pham_p5_mysql_ca as ca
from scripts import kiem_san_pham_p5_mysql_dong_thoi as dt


def unit_change_race(engine, *, control=False) -> str:
    """Phiên A đã có ảnh chụp (đọc mã), phiên B thêm cặp rồi commit, phiên A đổi đơn vị tồn. Trả `blocked` (400) hay `changed` (lọt)."""
    import app.modules.product.sync_rules  # noqa: F401  (bộ nghe `before_flush`)
    from fastapi import HTTPException

    from app.modules.catalog.model import Unit
    from app.modules.product.model import Product
    from app.modules.product_supplier_code import unit_guard
    n = next(dt.SEQ)
    with Session(engine) as db:
        u1, u2 = Unit(code=f"ZZP5U{n}a", name=f"ZZP5U{n}a", is_active=True, category=1), Unit(code=f"ZZP5U{n}b", name=f"ZZP5U{n}b", is_active=True, category=1)
        db.add_all([u1, u2])
        db.flush()
        prod = Product(code=f"ZZP5U{n}", name=f"ZZP5U{n} (giả)", stock_unit_id=u1.id, unit=u1.name)
        db.add(prod)
        db.commit()
        pid, new_unit, new_name = prod.id, u2.id, u2.name
    sid = dt.world(engine, 0)[0]
    real = unit_guard.count_open_pairs
    if control:                                                     # bản cũ: đọc thường, không khóa
        unit_guard.count_open_pairs = lambda session, product_id: session.execute(text(
            "SELECT COUNT(*) FROM tab_product_supplier_code WHERE product_id = :p AND status IN (1, 2)"), {"p": product_id}).scalar()
    try:
        with Session(engine) as a:
            prod_a = a.get(Product, pid)                            # ảnh chụp REPEATABLE-READ của phiên A bắt đầu từ đây
            dt.make_pair(engine, pid, sid, "U-1")                   # phiên B: thêm cặp, commit
            prod_a.stock_unit_id, prod_a.unit = new_unit, new_name
            try:
                a.commit()
                return "changed"
            except HTTPException as exc:
                a.rollback()
                return "blocked" if exc.status_code == 400 else f"http{exc.status_code}"
    finally:
        unit_guard.count_open_pairs = real


def case_unit_change(engine) -> None:
    got = [unit_change_race(engine) for _ in range(3)]
    ca.check(f"đổi đơn vị tồn sau khi phiên khác thêm cặp: 400, không lọt dưới ảnh chụp cũ ({got})", got == ["blocked"] * 3)
    ctl = unit_change_race(engine, control=True)
    ca.check(f"đối chứng (đọc thường, không khóa) phải ĐỎ: đổi đơn vị lọt dù còn cặp chưa ngưng ({ctl})", ctl == "changed")

