"""Kiểm (M) của P2 phần Sản phẩm (duoc-CR-811), ĐỢT A — chạy trên DATABASE TẠM chép từ `prod_snap`.

    P=$(docker compose exec -T db printenv MYSQL_ROOT_PASSWORD); U=$(docker compose exec -T api printenv DB_USER)
    docker compose exec -T db sh -c "mysql -uroot -p$P -e 'DROP DATABASE IF EXISTS sp_p2_kiem; CREATE DATABASE sp_p2_kiem CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci; GRANT ALL ON sp_p2_kiem.* TO \"$U\"@\"%\"'"
    docker compose exec -T db sh -c "mysqldump -uroot -p$P --single-transaction prod_snap | mysql -uroot -p$P sp_p2_kiem"
    K="docker compose exec -T -e DB_NAME=sp_p2_kiem api"
    $K alembic upgrade head                                   # từ d5f7a9c1b3e2 qua P1 tới sanpham811
    $K python -m scripts.kiem_san_pham_p2_mysql               # cấu trúc, so chữ, cascade, sổ chặn, seed
    $K python -m scripts.kiem_san_pham_p2_mysql --seed-prod   # chạy `app.seed_prod` hai lần, kể cả khi dữ liệu xung đột (set -e)

Đọc `DB_NAME` từ môi trường. TỪ CHỐI chạy khi DB là `procurement` hay `prod_snap` (script có ghi). Exit 1 nếu lệch. Chỉ in SỐ ĐẾM.
Phần ghi dữ liệu của `verify` nằm trong savepoint rồi hoàn tác; `--seed-prod` ghi THẬT vào database tạm (cố ý).
Các ca của đợt B (giá trị của mã: 1 Lít lưu 1000, hai luồng, tràn số, D3...) thêm vào tệp này khi làm đợt B.
"""
import argparse
import os
import subprocess
import sys

from fastapi import HTTPException
from sqlalchemy import inspect, text
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

import app.core.all_models  # noqa: F401 — nạp đủ model để các quan hệ cấu hình được

from app.core.config import settings
from app.core.database import engine

TEMP_DB_PREFIXES = ("sp_", "rv_")      # chỉ database tạm mới được chạy (rà mã G5): danh sách cấm bỏ sót tên dev / prod khác


def is_temp_database(name: str) -> bool:
    return bool(name) and name.startswith(TEMP_DB_PREFIXES)
TABLES = ("tab_attribute", "tab_attribute_option", "tab_attribute_value", "tab_item_group_attribute")
DECLARED_INDEXES = {
    "tab_attribute": {"PRIMARY", "uq_tab_attribute_code", "uq_tab_attribute_name_key", "ix_tab_attribute_unit"},
    "tab_attribute_option": {"PRIMARY", "uq_tab_attribute_option_code", "uq_tab_attribute_option_label"},
    "tab_attribute_value": {"PRIMARY", "uq_tab_attribute_value_key", "ix_tab_attribute_value_opt",
                            "ix_tab_attribute_value_num", "ix_tab_attribute_value_unit"},
    "tab_item_group_attribute": {"PRIMARY", "uq_tab_item_group_attribute", "ix_tab_item_group_attribute_attr"},
}
FAILS: list[str] = []


def check(ok: bool, label: str, detail: str = "") -> None:
    print(f"[{'OK ' if ok else 'LỆCH'}] {label} {detail}".rstrip())
    if not ok:
        FAILS.append(label)


def raises_integrity(conn, sql: str, params: dict | None = None) -> bool:
    """Chạy một câu ghi trong savepoint; True nếu MySQL từ chối (khóa duy nhất / khóa ngoài)."""
    sp = conn.begin_nested()
    try:
        conn.execute(text(sql), params or {})
        return False
    except (IntegrityError, SQLAlchemyError):
        return True
    finally:
        sp.rollback()


def verify_structure(conn) -> None:
    insp = inspect(conn)
    check(all(insp.has_table(t) for t in TABLES), "Cấu trúc: đủ bốn bảng", str([t for t in TABLES if not insp.has_table(t)]))
    for table, declared in DECLARED_INDEXES.items():
        names = {r["Key_name"] for r in conn.execute(text(f"SHOW INDEX FROM {table}")).mappings().all()}
        check(names == declared, f"Cấu trúc: chỉ mục {table} đúng khai báo, không chỉ mục tự đẻ",
              f"(thừa {sorted(names - declared)}, thiếu {sorted(declared - names)})")
    fks = {t: sorted((f["referred_table"], f["options"].get("ondelete")) for f in insp.get_foreign_keys(t)) for t in TABLES}
    check(fks["tab_attribute"] == [("tab_unit", "RESTRICT")], "Cấu trúc: tab_attribute khóa ngoài đơn vị RESTRICT")
    check(fks["tab_attribute_option"] == [("tab_attribute", "CASCADE")], "Cấu trúc: lựa chọn xóa theo tính chất (CASCADE)")
    check(fks["tab_attribute_value"] == [("tab_attribute", "RESTRICT"), ("tab_unit", "RESTRICT")],
          "Cấu trúc: giá trị khóa ngoài RESTRICT, source_id không có khóa ngoài")
    check(fks["tab_item_group_attribute"] == [("tab_attribute", "CASCADE"), ("tab_item_group", "RESTRICT")],
          "Cấu trúc: bộ ô CASCADE theo tính chất, RESTRICT theo phân loại")
    vcols = {c["name"]: c for c in insp.get_columns("tab_attribute_value")}
    check(str(vcols["value_num"]["type"]).upper().startswith("DECIMAL(18, 4)"), "Cấu trúc: value_num DECIMAL(18,4)",
          str(vcols["value_num"]["type"]))
    # autogenerate không thấy lệch ở bốn bảng (mẫu A10 của P1: model và DB khớp nhau)
    from alembic.autogenerate import compare_metadata
    from alembic.migration import MigrationContext

    from app.core.base_model import Base

    diffs = compare_metadata(MigrationContext.configure(conn, opts={"compare_type": True}), Base.metadata)
    mine = [d for d in diffs if any(t in str(d) for t in TABLES)]
    check(not mine, "Cấu trúc: autogenerate không sinh dòng nào chạm bốn bảng", f"({len(mine)} dòng; tổng trôi dạt cũ {len(diffs)})")


def verify_collation_and_cascade(conn) -> None:
    """So chữ của MySQL (`utf8mb4_unicode_ci`), khóa duy nhất có `value_option_id = 0`, cascade và restrict thật. Mọi ghi nằm trong savepoint."""
    sp = conn.begin_nested()
    try:
        ins = ("INSERT INTO tab_attribute (code, name, name_key, data_type, created_by, updated_by) "
               "VALUES (:c, :n, :k, 4, 0, 0)")
        conn.execute(text(ins), {"c": "co_chai", "n": "Cổ chai", "k": "co chai"})
        aid = conn.execute(text("SELECT id FROM tab_attribute WHERE code = 'co_chai'")).scalar()
        check(raises_integrity(conn, ins, {"c": "x1", "n": "co chai", "k": "CO CHAI"}), "C18 (M) name_key `CO CHAI` trùng `co chai` theo so chữ MySQL")
        check(raises_integrity(conn, ins, {"c": "CO_CHAI", "n": "khác", "k": "khac"}), "C18 (M) code `CO_CHAI` trùng `co_chai` theo so chữ MySQL")
        check(not raises_integrity(conn, ins, {"c": "dai", "n": "Dài", "k": "dai"}), "C18 (M) tên khác thì chèn được")
        conn.execute(text("INSERT INTO tab_attribute_option (attribute_id, code, label, label_key, created_by, updated_by) "
                          "VALUES (:a, '35', '35', '35', 0, 0)"), {"a": aid})
        check(raises_integrity(conn, "INSERT INTO tab_attribute_option (attribute_id, code, label, label_key, created_by, updated_by) "
                                     "VALUES (:a, 'x', 'Ba lăm', '35', 0, 0)", {"a": aid}), "C18 (M) nhãn lựa chọn trùng label_key trong cùng tính chất")
        val = ("INSERT INTO tab_attribute_value (source_type, source_id, attribute_id, value_option_id, created_by, updated_by) "
               "VALUES (1, 7, :a, :o, 0, 0)")
        conn.execute(text(val), {"a": aid, "o": 0})
        check(raises_integrity(conn, val, {"a": aid, "o": 0}), "Khóa duy nhất (mã, tính chất, value_option_id = 0) chặn dòng trùng")
        check(not raises_integrity(conn, val, {"a": aid, "o": 5}), "Khóa duy nhất cho phép lựa chọn khác (một dòng mỗi lựa chọn)")
        check(raises_integrity(conn, "DELETE FROM tab_attribute WHERE id = :a", {"a": aid}), "Cascade (M) xóa tính chất đang có giá trị bị RESTRICT")
        unit = conn.execute(text("SELECT id FROM tab_unit WHERE name = 'ML'")).scalar()
        check(unit is not None, "Đơn vị chuẩn ML có trong bản sao")
        conn.execute(text("UPDATE tab_attribute SET unit_id = :u WHERE id = :a"), {"u": unit, "a": aid})
        check(raises_integrity(conn, "DELETE FROM tab_unit WHERE id = :u", {"u": unit}), "Cascade (M) xóa đơn vị đang là đơn vị của tính chất bị RESTRICT")
        conn.execute(text("DELETE FROM tab_attribute_value WHERE attribute_id = :a"), {"a": aid})
        group = conn.execute(text("SELECT id FROM tab_item_group ORDER BY id LIMIT 1")).scalar()
        conn.execute(text("INSERT INTO tab_item_group_attribute (item_group_id, attribute_id, created_by, updated_by) VALUES (:g, :a, 0, 0)"),
                     {"g": group, "a": aid})
        check(raises_integrity(conn, "DELETE FROM tab_item_group WHERE id = :g", {"g": group}), "Cascade (M) xóa phân loại đang có bộ ô bị RESTRICT")
        conn.execute(text("DELETE FROM tab_attribute WHERE id = :a"), {"a": aid})
        left = [conn.execute(text(f"SELECT COUNT(*) FROM {t} WHERE attribute_id = :a"), {"a": aid}).scalar()
                for t in ("tab_attribute_option", "tab_item_group_attribute")]
        check(left == [0, 0], "Cascade (M) xóa tính chất thì lựa chọn và dòng bộ ô mất theo (ON DELETE CASCADE thật)", str(left))
    finally:
        sp.rollback()


def verify_orm_paths(conn) -> None:
    """Chạy service thật trên MySQL (so chữ ci, `commit_or_conflict`, sổ chặn, seed). Mỗi kịch bản một savepoint hoàn tác."""
    from app.core import reference_guard
    from app.modules.catalog.model import ItemGroup, Unit
    from app.modules.catalog.unit_rules import check_unit_change, merge_unit_values
    from app.modules.product_attribute import group_set_service, option_service, service
    from app.modules.product_attribute.model import Attribute, AttributeOption, AttributeValue, ItemGroupAttribute
    from app.modules.product_attribute.schema import AttributeCreate, AttributeOptionCreate
    from app.modules.product_attribute.standard_seed import ensure_standard_attributes
    import app.modules.catalog.references  # noqa: F401 — đăng ký sổ chặn xóa

    def scenario(fn) -> None:
        sp = conn.begin_nested()
        db = Session(bind=conn, join_transaction_mode="create_savepoint", expire_on_commit=False)
        try:
            fn(db)
        finally:
            db.close()
            sp.rollback()

    def dictionary(db) -> None:
        a = service.create_attribute(db, AttributeCreate(name="Cổ chai", data_type=4), 1)
        for name in ("co chai", "CỔ CHAI"):
            try:
                service.create_attribute(db, AttributeCreate(name=name, data_type=4), 1)
                check(False, f"C18 (M) tạo trùng tên `{name}` phải 400")
            except HTTPException as e:
                check(e.status_code == 400, f"C18 (M) tạo trùng tên sau bỏ dấu `{name}`: 400")
        codes = [service.create_attribute(db, AttributeCreate(name=n, data_type=1), 1).code for n in ("Màu", "Mau!", "mau?", "Ø%")]
        check(codes == ["mau", "mau_2", "mau_3", "attr"], "Mã sinh: mau, mau_2, mau_3, attr", str(codes))
        o1 = option_service.add_option(db, a.id, AttributeOptionCreate(label="A-B"), 1)
        o2 = option_service.add_option(db, a.id, AttributeOptionCreate(label="A B"), 1)
        check((o1.code, o2.code) == ("a_b", "a_b_2"), "Mã lựa chọn: hai nhãn khác nhau cùng dạng mã có hậu tố")
        try:
            option_service.add_option(db, a.id, AttributeOptionCreate(label="a-b"), 1)
            check(False, "C18 (M) nhãn lựa chọn trùng phải 400")
        except HTTPException as e:
            check(e.status_code == 400, "C18 (M) nhãn lựa chọn trùng sau bỏ dấu: 400")
        ml = db.query(Unit).filter(Unit.name == "ML").first()
        b = service.create_attribute(db, AttributeCreate(name="Dung tích", data_type=2, unit_id=ml.id), 1)
        refs = dict(reference_guard.count_references(db, "unit", ml))
        check(refs.get("tính chất") == 1, "B2 (M) đơn vị ML nằm trong sổ chặn xóa với tính chất", str(refs))
        try:
            reference_guard.ensure_deletable(db, "unit", ml)
            check(False, "B2 (M) xóa ML đang là đơn vị gốc của tính chất phải 400")
        except HTTPException as e:
            check(e.status_code == 400 and "đang được dùng" in str(e.detail), "B2 (M) xóa ML đang là đơn vị gốc của Dung tích: 400 câu đang được dùng")
        lit = db.query(Unit).filter(Unit.name == "Lít").first()
        db.add(AttributeValue(source_type=1, source_id=1, attribute_id=b.id, value_num=1000, value_unit_id=lit.id))
        db.flush()
        err = check_unit_change(db, lit, merge_unit_values(lit, {"factor_to_base": 999}))
        check(bool(err) and "đã được dùng" in err, "B2 (M) sửa hệ số Lít khi đã có giá trị nhập bằng Lít: bị chặn")
        # bộ ô và sổ chặn phân loại
        group = db.query(ItemGroup).order_by(ItemGroup.id).first()
        rows = group_set_service.replace_group_attributes(db, group.id, [a.id, b.id], 1)
        check([r["attribute_id"] for r in rows] == [a.id, b.id], "Bộ ô (M): gán theo thứ tự")
        check(dict(reference_guard.count_references(db, "item_group", group)).get("bộ ô tính chất") == 2, "Q2 (M) phân loại có bộ ô nằm trong sổ chặn xóa")
        try:
            service.delete_attribute(db, a.id, 1)
            check(True, "Xóa tính chất chưa có giá trị (kèm lựa chọn, dòng bộ ô)")
        except HTTPException as e:
            check(False, "Xóa tính chất chưa có giá trị", str(e.detail))
        left = (db.query(AttributeOption).filter(AttributeOption.attribute_id == a.id).count(),
                db.query(ItemGroupAttribute).filter(ItemGroupAttribute.attribute_id == a.id).count())
        check(left == (0, 0), "Cascade (M) qua ORM: lựa chọn và dòng bộ ô mất theo", str(left))
        try:
            service.delete_attribute(db, b.id, 1)
            check(False, "Xóa tính chất đang có giá trị phải 400")
        except HTTPException as e:
            check(e.status_code == 400, "Xóa tính chất đang có giá trị: 400")

    def seeding(db) -> None:
        groups = db.query(ItemGroup).count()
        first = ensure_standard_attributes(db)
        check((first["attributes"], first["options"], first["skipped"]) == (15, 31, 0), "Seed (M) lần 1: 15 tính chất, 31 lựa chọn", str(first))
        families = db.query(ItemGroup).filter(ItemGroup.name.op("REGEXP")("^(Chai|Nắp|Nhãn|Thùng)( |$)")).count()
        check(first["group_links"] > 0 and families > 0, "Seed (M) bộ ô gán cho các phân loại thật theo họ tên",
              f"({first['group_links']} dòng cho {families}/{groups} phân loại)")
        second = ensure_standard_attributes(db)
        check(second == {"attributes": 0, "options": 0, "group_links": 0, "skipped": 0}, "Seed (M) lần 2: không thêm gì", str(second))

    def seeding_conflict(db) -> None:
        ml = db.query(Unit).filter(Unit.name == "ML").first()
        db.add(Attribute(code="mau", name="Màu sắc", name_key="mau sac", data_type=4, created_by=0, updated_by=0))
        cc = Attribute(code="co_chai", name="Cổ chai sửa", name_key="co chai sua", data_type=4, created_by=0, updated_by=0)
        db.add(cc)
        db.add(Attribute(code="DUNG_TICH", name="Dung tích riêng", name_key="dung tich rieng", data_type=2, unit_id=ml.id, created_by=0, updated_by=0))
        db.flush()
        db.add(AttributeOption(attribute_id=cc.id, code="c35", label="35", label_key="35", created_by=0, updated_by=0))
        db.commit()
        res = ensure_standard_attributes(db)
        names = [n for (n,) in db.execute(text("SELECT name FROM tab_attribute WHERE name = 'Màu sắc'"))]
        check(res["skipped"] >= 1 and len(names) == 1, "Seed (M) tên trùng khác mã: bỏ qua, không IntegrityError", str(res))
        n35 = db.query(AttributeOption).filter(AttributeOption.attribute_id == cc.id, AttributeOption.label == "35").count()
        check(n35 == 1, "Seed (M) nhãn lựa chọn trùng khác mã: không chèn thêm")
        codes = db.execute(text("SELECT COUNT(*) FROM tab_attribute WHERE code = 'dung_tich'")).scalar()
        check(codes == 1, "Seed (M) mã `DUNG_TICH` có sẵn: coi là cùng mã theo so chữ MySQL, không chèn trùng", f"({codes})")

    for fn in (dictionary, seeding, seeding_conflict):
        scenario(fn)


def run_seed_prod() -> None:
    """Chạy `python -m app.seed_prod` thật hai lần, rồi lần ba sau khi cố ý gây xung đột; mỗi lần phải thoát 0 (start.prod.sh có set -e)."""
    def run_once(label: str) -> None:
        proc = subprocess.run([sys.executable, "-m", "app.seed_prod"], capture_output=True, text=True, env=os.environ.copy(), timeout=900)
        tail = (proc.stdout.strip().splitlines() or [""])[-1][:80]
        check(proc.returncode == 0, f"seed_prod {label}: thoát 0", f"(mã {proc.returncode}; {len(proc.stdout.splitlines())} dòng, cuối: {tail})")
        if proc.returncode:
            print(proc.stderr[-600:])

    run_once("lần 1")
    run_once("lần 2")
    with engine.begin() as conn:
        n = conn.execute(text("SELECT COUNT(*) FROM tab_attribute")).scalar()
        check(n == 15, "seed_prod: đúng 15 tính chất hệ thống sau hai lần chạy", f"({n})")
        # gây xung đột: người dùng đổi tên `mau_sac`; thêm một tên trùng tên hệ thống ở mã khác; xóa dấu phiên bản cho nạp lại
        conn.execute(text("DELETE FROM tab_setting WHERE skey = 'product_attribute_seed_version'"))
        conn.execute(text("DELETE FROM tab_item_group_attribute"))
        conn.execute(text("UPDATE tab_attribute SET code = 'mau', name_key = 'mau khac', name = 'Mau khac' WHERE code = 'mau_sac'"))
        conn.execute(text("INSERT INTO tab_attribute (code, name, name_key, data_type, created_by, updated_by) "
                          "VALUES ('rieng', 'Màu sắc', 'mau sac', 4, 0, 0)"))
    run_once("lần 3 (dữ liệu xung đột)")
    with engine.begin() as conn:
        n = conn.execute(text("SELECT COUNT(*) FROM tab_attribute WHERE name_key = 'mau sac'")).scalar()
        marker = conn.execute(text("SELECT COUNT(*) FROM tab_setting WHERE skey = 'product_attribute_seed_version'")).scalar()
        check(n == 1 and marker == 1, "seed_prod lần 3: không chèn trùng tên, đã đánh dấu phiên bản", f"({n}, {marker})")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed-prod", action="store_true", help="chạy app.seed_prod thật (ghi vào database tạm)")
    args = ap.parse_args()
    if not is_temp_database(settings.DB_NAME):
        print(f"TỪ CHỐI: DB_NAME={settings.DB_NAME} (script có ghi dữ liệu; chỉ chạy trên database tạm, tên bắt đầu bằng sp_ hoặc rv_)")
        return 2
    print("database:", settings.DB_NAME)
    if args.seed_prod:
        run_seed_prod()
    else:
        with engine.connect() as conn:
            verify_structure(conn)
            verify_collation_and_cascade(conn)
            verify_orm_paths(conn)
            conn.rollback()
    print("KẾT QUẢ:", "đạt" if not FAILS else f"LỆCH {len(FAILS)}: {FAILS}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
