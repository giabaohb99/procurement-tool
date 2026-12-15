"""Kiểm (M) của P8 phần Sản phẩm (duoc-CR-825) trên MySQL THẬT: bộ chọn bản SQL so với `pick_boms`, bộ chọn dòng, sáu hàm đọc bảng chung.

    P=$(docker compose exec -T db printenv MYSQL_ROOT_PASSWORD)
    docker compose exec -T db sh -c "mysql -uroot -p$P -e 'CREATE DATABASE sp_p8_a CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci; GRANT ALL ON sp_p8_a.* TO \\"app\\"@\\"%\\"'"
    docker compose exec -T db sh -c "mysqldump -uroot -p$P --no-data procurement | mysql -uroot -p$P sp_p8_a"
    docker compose exec -T -e DB_NAME=sp_p8_a api python -m scripts.kiem_san_pham_p8_mysql

CHỈ nhận database có tên bắt đầu `sp_p8_` hoặc `rv_`; `sp_thu`, `procurement`, `prod_snap` bị TỪ CHỐI (kiểm tên TRƯỚC khi mở kết nối). Mọi dữ liệu
dựng trong MỘT giao dịch và được hoàn tác ở cuối. T-01: 200 mã ngẫu nhiên hạt cố định (bốn trạng thái, mặc định và không, nơi làm trống và cụ
thể, bản thuế có công ty), so từng mã `chosen_internal_boms` với `pick_boms(exact)` rơi `card`. Rồi chạy sáu hàm đọc và đếm câu SQL. Exit 1 nếu lệch.
"""
import random
import sys

from sqlalchemy import select, text
from sqlalchemy.orm import Session

import app.core.all_models  # noqa: F401 — nạp đủ model
from app.core.config import settings
from app.core.database import engine

WRITE_PREFIXES = ("sp_p8_", "rv_")
DENIED = ("sp_thu", "procurement", "prod_snap")

FAILS: list[str] = []


def write_target_error(db_name: str) -> str | None:
    """Câu từ chối nếu `db_name` KHÔNG được ghi (kể cả dù hoàn tác ở cuối); None nếu được."""
    if db_name in DENIED or not db_name.startswith(WRITE_PREFIXES):
        return f"TỪ CHỐI: chỉ nhận database có tên bắt đầu bằng {' hoặc '.join(WRITE_PREFIXES)} (nhận {db_name!r})"
    return None


def check(ok: bool, label: str, detail: str = "") -> None:
    print(("[ĐẠT] " if ok else "[LỆCH] ") + label + (f" — {detail}" if detail else ""))
    if not ok:
        FAILS.append(label)


def _seed(db: Session, n: int, rng: random.Random) -> dict[str, int]:
    from app.modules.bom.model import Bom, BomLine
    from app.modules.catalog.model import Unit
    from app.modules.company.model import Company
    from app.modules.product.model import Product
    from app.modules.supplier.model import Supplier

    unit = Unit(code="P8CAI", name="Cái P8", is_active=True, category=1)
    db.add(unit)
    suppliers = [Supplier(code=f"P8NCC{i}", name=f"P8 nơi gia công {i}", is_processor=True) for i in range(2)]
    db.add_all(suppliers)
    company = db.scalars(select(Company).limit(1)).first()
    db.flush()
    ids: dict[str, int] = {}
    used: set[tuple] = set()
    for i in range(n):
        owner = Product(code=f"P8HH{i:03d}", name=f"P8 hàng {i}", stock_unit_id=unit.id)
        comp = Product(code=f"P8CH{i:03d}", name=f"P8 chai {i}", stock_unit_id=unit.id)
        db.add_all([owner, comp])
        db.flush()
        ids[owner.code] = owner.id
        for version in range(1, rng.randint(1, 4) + 1):
            processor = rng.choice([None, None, suppliers[0].id, suppliers[1].id])
            purpose, status = rng.choice([1, 1, 1, 2]), rng.choice([1, 2, 3, 3, 3, 4])
            company_id = company.id if company is not None and rng.random() < 0.25 else None
            default = rng.random() < 0.7
            key = (owner.id, processor, purpose, company_id)
            if status == 3 and default:
                if key in used:
                    default = False
                else:
                    used.add(key)
            bom = Bom(code=f"P8B{i}-{version}", product_id=owner.id, product_code=owner.code, version_no=version, status=status,
                      is_default=default, processor_id=processor, purpose=purpose, company_id=company_id, carton_qty=version,
                      base_unit_id=unit.id, created_by=1, updated_by=1)
            db.add(bom)
            db.flush()
            for role in (1, 2):
                db.add(BomLine(bom_id=bom.id, line_no=role, line_role=role, component_id=comp.id, component_code=comp.code,
                               qty=1, supplied_by=rng.choice([0, 1, 1, 2]), created_by=1, updated_by=1))
    db.flush()
    return ids


def run() -> int:
    from app.modules.bom.pick import pick_boms
    from app.modules.bom.pick_sql import chosen_internal_boms, chosen_packaging_lines
    from app.modules.packaging_cost import shared_bom_reader as reader

    rng = random.Random(825)
    with Session(engine) as db:
        ids = _seed(db, 200, rng)
        got = {r.product_id: r.id for r in db.execute(select(chosen_internal_boms()))}
        bad = []
        for code, pid in ids.items():
            exact = pick_boms(db, [pid], None, 1, None, mode="exact")[pid]
            card = pick_boms(db, [pid], None, 1, None, mode="card")[pid]
            want = exact.bom_id or card.bom_id or (card.candidates[0] if card.candidates else None)
            if got.get(pid) != want:
                bad.append(code)
        check(not bad, "T-01 bộ chọn bản SQL trùng pick_boms từng mã (200 mã)", f"lệch {bad[:5]}")
        subset = list(ids)[:30]
        part = {r.product_id: r.id for r in db.execute(select(chosen_internal_boms(subset)))}
        check(part == {ids[c]: got[ids[c]] for c in subset if ids[c] in got}, "T-01 có lọc product_codes trùng không lọc")
        lines = chosen_packaging_lines()
        per_role = db.execute(select(lines.c.bom_id, lines.c.line_role)).all()
        check(len(per_role) == len(set(per_role)), "mỗi (bản, vai) đúng một dòng")
        rows = reader.load_bom_rows(db)
        check(set(reader.usage_by_code(db)) == {c for r in rows for c in r.code_set()}, "usage_by_code khớp load_bom_rows")
        check(db.scalar(select(reader.count_bom_products([]))) == len(rows), "count_bom_products khớp số BomRow")
        check({c for c, _ in reader.list_bom_products(db)} == {r.fg_code for r in rows}, "list_bom_products khớp load_bom_rows")
        seen: list[str] = []
        from sqlalchemy import event
        event.listen(engine, "before_cursor_execute", lambda c, cur, stmt, *a: seen.append(stmt))
        reader.load_bom_rows(db)
        check(len(seen) == 1, "load_bom_rows đúng một truy vấn", str(len(seen)))
        db.rollback()
    return 1 if FAILS else 0


def main() -> int:
    name = settings.DB_NAME
    error = write_target_error(name)
    if error:
        print(error)
        return 2
    with engine.connect() as conn:
        print(f"database: {conn.execute(text('SELECT DATABASE()')).scalar()}")
    return run()


if __name__ == "__main__":
    sys.exit(main())
