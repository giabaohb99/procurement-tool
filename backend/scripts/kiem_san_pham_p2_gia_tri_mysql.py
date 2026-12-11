"""Kiểm (M) của P2 phần Sản phẩm (duoc-CR-811), ĐỢT B: giá trị tính chất của mã, xóa cùng mã, lọc theo tính chất (D3) — trên MySQL THẬT.

    P=$(docker compose exec -T db printenv MYSQL_ROOT_PASSWORD)
    docker compose exec -T db sh -c "mysql -uroot -p$P -e 'DROP DATABASE IF EXISTS sp_p2_b; CREATE DATABASE sp_p2_b CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci; GRANT ALL ON sp_p2_b.* TO \"app\"@\"%\"'"
    docker compose exec -T db sh -c "mysqldump -uroot -p$P --single-transaction prod_snap | mysql -uroot -p$P sp_p2_b"
    K="docker compose exec -T -e DB_NAME=sp_p2_b api"
    $K alembic upgrade head
    $K python -m scripts.kiem_san_pham_p2_gia_tri_mysql

TỪ CHỐI chạy khi `DB_NAME` là `procurement` / `prod_snap`: script GHI THẬT (commit) rồi dọn dữ liệu của chính nó. Chỉ in SỐ ĐẾM và mili giây.
Ca: 1 Lít lưu 1000 và khóa duy nhất; `0.00005` thành `0.0001` (nửa lên); Tấn lớn là 400 chứ không 1264; hai luồng cùng đổi lựa chọn của
một mã (20 vòng, mã chưa có dòng nào, cái khó nhất) còn đúng MỘT dòng; xóa mã xóa giá trị; D3: ba điều kiện lọc trên toàn bảng mã với
~100.000 giá trị tổng hợp dưới 200 ms (trung vị 5 lần).
"""
import statistics
import sys
import threading
import time
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

import app.core.all_models  # noqa: F401 — nạp đủ model
import app.modules.catalog.references  # noqa: F401
from app.core.config import settings
from app.core.database import engine
from app.modules.catalog.model import Unit
from app.modules.product import service as product_service
from app.modules.product.model import Product
from app.modules.product_attribute.attribute_filter_service import apply_attribute_filters
from app.modules.product_attribute.model import Attribute, AttributeOption, AttributeValue
from app.modules.product_attribute.schema import AttributeValueInput
from app.modules.product_attribute.value_service import save_product_values

TEMP_DB_PREFIXES = ("sp_", "rv_")      # chỉ database tạm mới được chạy (rà mã G5): danh sách cấm bỏ sót tên dev / prod khác


def is_temp_database(name: str) -> bool:
    return bool(name) and name.startswith(TEMP_DB_PREFIXES)
FAILS: list[str] = []
D3_LIMIT_MS = 200


def check(ok: bool, label: str, detail: str = "") -> None:
    print(f"[{'OK ' if ok else 'LỆCH'}] {label} {detail}".rstrip())
    if not ok:
        FAILS.append(label)


def item(attribute_id: int, **kw) -> AttributeValueInput:
    return AttributeValueInput(attribute_id=attribute_id, **kw)


def setup(db: Session) -> dict:
    """Tính chất và mã thử, COMMIT thật (hai luồng cần thấy nhau)."""
    ml, lit, ton, gram = (db.query(Unit).filter(Unit.name == n).one() for n in ("ML", "Lít", "Tấn", "Gram"))
    vol = Attribute(code="zz_vol", name="ZZ dung tích", name_key="zz dung tich", data_type=2, unit_id=ml.id)
    mass = Attribute(code="zz_mass", name="ZZ khối lượng", name_key="zz khoi luong", data_type=2, unit_id=gram.id)
    neck = Attribute(code="zz_neck", name="ZZ cổ chai", name_key="zz co chai", data_type=4)
    db.add_all([vol, mass, neck])
    db.flush()
    opts = [AttributeOption(attribute_id=neck.id, code=f"o{i}", label=f"O{i}", label_key=f"o{i}") for i in range(2)]
    db.add_all(opts)
    prods = [Product(code=f"ZZP{i:02d}", name=f"Mã thử {i}") for i in range(21)]
    db.add_all(prods)
    db.commit()
    return {"vol": vol.id, "mass": mass.id, "neck": neck.id, "opts": [o.id for o in opts], "prods": [p.id for p in prods],
            "lit": lit.id, "ton": ton.id, "ml": ml.id}


def rows_of(db: Session, pid: int, attr_id: int) -> list[AttributeValue]:
    return db.query(AttributeValue).filter_by(source_type=1, source_id=pid, attribute_id=attr_id).all()


def verify_values(ctx: dict) -> None:
    with Session(engine) as db:
        p = db.get(Product, ctx["prods"][0])
        save_product_values(db, p, [item(ctx["vol"], value=1, unit_id=ctx["lit"])], 1)
        got = db.execute(text("SELECT value_num, value_unit_id FROM tab_attribute_value WHERE source_id = :s AND attribute_id = :a"),
                         {"s": p.id, "a": ctx["vol"]}).one()
        check(Decimal(got[0]) == 1000 and got[1] == ctx["lit"], "C17 (M) gõ 1 Lít lưu value_num = 1000, nhớ đơn vị Lít", str(got))
        save_product_values(db, p, [item(ctx["vol"], value=1, unit_id=ctx["lit"])], 1)
        check(len(rows_of(db, p.id, ctx["vol"])) == 1, "C17 (M) lưu lại cùng giá trị vẫn một dòng (khóa duy nhất)")
        save_product_values(db, p, [item(ctx["mass"], value=0.00005)], 1)
        got = db.execute(text("SELECT value_num FROM tab_attribute_value WHERE source_id = :s AND attribute_id = :a"),
                         {"s": p.id, "a": ctx["mass"]}).scalar()
        check(Decimal(got) == Decimal("0.0001"), "N3 (M) 0.00005 Gram lưu 0.0001 (nửa lên) trong DB thật", str(got))
        try:
            save_product_values(db, p, [item(ctx["mass"], value=10 ** 9, unit_id=ctx["ton"])], 1)
            check(False, "N2 (M) Tấn lớn sang Gram vượt 10^14 phải 400")
        except HTTPException as e:
            check(e.status_code == 400, "N2 (M) Tấn lớn sang Gram vượt 10^14: 400, không 1264 / 500")
        db.rollback()
        got = db.execute(text("SELECT value_num FROM tab_attribute_value WHERE source_id = :s AND attribute_id = :a"),
                         {"s": p.id, "a": ctx["mass"]}).scalar()
        check(Decimal(got) == Decimal("0.0001"), "N2 (M) lần lưu bị từ chối không làm đổi dòng cũ")
        n = db.query(AttributeValue).filter_by(source_type=1, source_id=p.id).count()
        check(n == 2, "C17 (M) mã có đúng 2 dòng giá trị", str(n))


def verify_race(ctx: dict) -> None:
    """Hai luồng, hai kết nối, cùng một mã CHƯA CÓ dòng nào, cùng bắt đầu cùng lúc, mỗi bên chọn lựa chọn khác nhau."""
    bad, errors, rounds = 0, [], 20
    for pid in ctx["prods"][1:1 + rounds]:
        barrier = threading.Barrier(2)

        def worker(pid: int, barrier: threading.Barrier, option_id: int) -> None:
            try:
                with Session(engine) as db:
                    product = db.get(Product, pid)
                    barrier.wait(timeout=10)
                    save_product_values(db, product, [item(ctx["neck"], option_id=option_id)], 1)
            except Exception as exc:  # noqa: BLE001 — ghi lại để in số đếm, không làm vỡ cả script
                errors.append(type(exc).__name__)

        threads = [threading.Thread(target=worker, args=(pid, barrier, o)) for o in ctx["opts"]]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=60)
        with Session(engine) as db:
            if len(rows_of(db, pid, ctx["neck"])) != 1:
                bad += 1
    check(bad == 0, f"N1 (M) hai luồng đổi lựa chọn cùng lúc ({rounds} vòng): luôn còn đúng một dòng", f"(lệch {bad} vòng, lỗi {sorted(set(errors))})")
    check(not errors, "N1 (M) không luồng nào ăn lỗi (khóa dòng mã làm luồng sau chờ, không IntegrityError / deadlock)", str(sorted(set(errors))))


def verify_delete(ctx: dict) -> None:
    with Session(engine) as db:
        pid = ctx["prods"][0]
        product = db.get(Product, pid)
        product_service.delete_product_with_links(db, product)
        db.commit()
        left = db.query(AttributeValue).filter_by(source_type=1, source_id=pid).count()
        check(left == 0 and db.get(Product, pid) is None, "C1 (M) xóa mã xóa luôn giá trị tính chất", str(left))


def cleanup(ctx: dict) -> None:
    with Session(engine) as db:
        ids = ctx["prods"]
        db.execute(text("DELETE FROM tab_attribute_value WHERE attribute_id IN (:a, :b, :c)"), {"a": ctx["vol"], "b": ctx["mass"], "c": ctx["neck"]})
        db.execute(text("DELETE FROM tab_product WHERE code LIKE 'ZZP%'"))
        db.execute(text("DELETE FROM tab_attribute WHERE code LIKE 'zz\\_%'"))   # CASCADE kéo lựa chọn
        db.commit()
        left = db.execute(text("SELECT COUNT(*) FROM tab_attribute_value WHERE attribute_id IN (:a, :b, :c)"),
                          {"a": ctx["vol"], "b": ctx["mass"], "c": ctx["neck"]}).scalar()
        check(left == 0 and ids, "Dọn: giá trị thử đã xóa", str(left))


def verify_d3() -> None:
    """Ba điều kiện (chọn một, khoảng số, có / không) trên toàn bảng mã với ~100.000 giá trị tổng hợp."""
    with Session(engine) as db:
        ml = db.query(Unit).filter(Unit.name == "ML").one()
        a_opt = Attribute(code="zzd_opt", name="ZZD chọn", name_key="zzd chon", data_type=4)
        a_num = Attribute(code="zzd_num", name="ZZD số", name_key="zzd so", data_type=2, unit_id=ml.id)
        a_bool = Attribute(code="zzd_bool", name="ZZD có không", name_key="zzd co khong", data_type=6)
        fillers = [Attribute(code=f"zzd_f{i}", name=f"ZZD chữ {i}", name_key=f"zzd chu {i}", data_type=1) for i in range(12)]
        db.add_all([a_opt, a_num, a_bool, *fillers])
        db.flush()
        opts = [AttributeOption(attribute_id=a_opt.id, code=f"d{i}", label=f"D{i}", label_key=f"d{i}") for i in range(10)]
        db.add_all(opts)
        db.commit()
        product_ids = [pid for (pid,) in db.execute(text("SELECT id FROM tab_product ORDER BY id"))]
        opt_ids = [o.id for o in opts]
        ins = text("INSERT INTO tab_attribute_value (source_type, source_id, attribute_id, value_text, value_num, value_unit_id, value_option_id, "
                   "created_by, updated_by) VALUES (1, :s, :a, :t, :n, :u, :o, 1, 1)")
        rows: list[dict] = []
        for i, pid in enumerate(product_ids):
            rows.append({"s": pid, "a": a_opt.id, "t": "", "n": None, "u": None, "o": opt_ids[i % 10]})
            rows.append({"s": pid, "a": a_num.id, "t": "", "n": 100 + (i * 7) % 2000, "u": ml.id, "o": 0})
            if i % 3 != 2:                                  # 1/3 mã chưa ghi tính chất có / không
                rows.append({"s": pid, "a": a_bool.id, "t": "", "n": i % 2, "u": None, "o": 0})
            rows += [{"s": pid, "a": f.id, "t": "x", "n": None, "u": None, "o": 0} for f in fillers]
        for k in range(0, len(rows), 5000):
            db.execute(ins, rows[k:k + 5000])
        db.commit()
        total = db.execute(text("SELECT COUNT(*) FROM tab_attribute_value WHERE source_type = 1")).scalar()
        print(f"       dữ liệu D3: {len(product_ids)} mã, {total} giá trị")
        conds = [{"attribute_id": a_opt.id, "kind": "option_in", "option_ids": opt_ids[:3]},
                 {"attribute_id": a_num.id, "kind": "num_between", "min": 200, "max": 1500},
                 {"attribute_id": a_bool.id, "kind": "bool", "state": "yes"}]

        def timed(with_group: bool) -> tuple[float, int]:
            samples, found = [], 0
            for _ in range(5):
                q = apply_attribute_filters(db, db.query(Product.id), conds)
                if with_group:
                    q = q.filter(Product.item_group_id.isnot(None))
                t0 = time.perf_counter()
                found = len(q.all())
                samples.append((time.perf_counter() - t0) * 1000)
            return statistics.median(samples), found

        for label, grp in (("toàn bảng mã", False), ("có lọc phân loại", True)):
            ms, found = timed(grp)
            check(ms < D3_LIMIT_MS and found > 0, f"D3 (M) ba điều kiện {label}: trung vị 5 lần dưới {D3_LIMIT_MS} ms", f"({ms:.1f} ms, {found} mã)")
        q = apply_attribute_filters(db, db.query(Product.id), conds)
        sql = str(q.statement.compile(engine, compile_kwargs={"literal_binds": True}))
        plan = db.execute(text("EXPLAIN " + sql)).mappings().all()
        print("       EXPLAIN:", [(r["table"], r["type"], r["key"]) for r in plan])
        db.execute(text("DELETE FROM tab_attribute_value WHERE attribute_id IN (SELECT id FROM tab_attribute WHERE code LIKE 'zzd\\_%')"))
        db.execute(text("DELETE FROM tab_attribute WHERE code LIKE 'zzd\\_%'"))
        db.commit()
        left = db.execute(text("SELECT COUNT(*) FROM tab_attribute_value v JOIN tab_attribute a ON a.id = v.attribute_id WHERE a.code LIKE 'zzd\\_%'")).scalar()
        check(left == 0, "Dọn: dữ liệu D3 đã xóa", str(left))


def main() -> int:
    if not is_temp_database(settings.DB_NAME):
        print(f"TỪ CHỐI: DB_NAME={settings.DB_NAME} (script ghi thật; chỉ chạy trên database tạm, tên bắt đầu bằng sp_ hoặc rv_)")
        return 2
    print("database:", settings.DB_NAME)
    with Session(engine) as db:
        ctx = setup(db)
    try:
        verify_values(ctx)
        verify_race(ctx)
        verify_delete(ctx)
    finally:
        cleanup(ctx)
    verify_d3()
    print("KẾT QUẢ:", "đạt" if not FAILS else f"LỆCH {len(FAILS)}: {FAILS}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
