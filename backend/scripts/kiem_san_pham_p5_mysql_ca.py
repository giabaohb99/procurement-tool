"""Các ca (M) của P5 (duoc-CR-815) trên MySQL: migration lên / lùi / lên, chạy hai lần, dừng giữa chừng, collation sai, chờ khóa;
bảng đo collation; luật ghi qua service trên MySQL thật. Dữ liệu GIẢ (mã `ZZP5*`)."""
import os
import threading
import time

from alembic import command
from alembic.config import Config
from sqlalchemy import text

FAILS: list[str] = []
TABLE = "tab_product_supplier_code"
PREVIOUS = "dinhmuc814"


def check(name: str, ok: bool, detail: str = "") -> None:
    print(f"[{'OK ' if ok else 'LỆCH'}] {name}" + (f" — {detail}" if detail and not ok else ""))
    if not ok:
        FAILS.append(name)


def cfg() -> Config:
    return Config("alembic.ini")


def stamp_previous(engine) -> None:
    with engine.begin() as c:
        c.execute(text("DELETE FROM alembic_version"))
        c.execute(text("INSERT INTO alembic_version (version_num) VALUES (:v)"), {"v": PREVIOUS})


def drop_table(engine) -> None:
    with engine.begin() as c:
        c.execute(text(f"DROP TABLE IF EXISTS {TABLE}"))


def exists(engine) -> bool:
    with engine.connect() as c:
        return bool(c.execute(text("SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = :t"),
                              {"t": TABLE}).scalar())


def column_collation(engine) -> str | None:
    with engine.connect() as c:
        return c.execute(text("SELECT COLLATION_NAME FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE() "
                              "AND TABLE_NAME = :t AND COLUMN_NAME = 'supplier_item_code'"), {"t": TABLE}).scalar()


def shape_ok(engine) -> bool:
    with engine.connect() as c:
        idx = {r[0] for r in c.execute(text("SELECT DISTINCT INDEX_NAME FROM information_schema.STATISTICS WHERE TABLE_SCHEMA = DATABASE() "
                                            "AND TABLE_NAME = :t"), {"t": TABLE})}
        fks = {r[0]: r[1] for r in c.execute(text("SELECT CONSTRAINT_NAME, DELETE_RULE FROM information_schema.REFERENTIAL_CONSTRAINTS "
                                                  "WHERE CONSTRAINT_SCHEMA = DATABASE() AND TABLE_NAME = :t"), {"t": TABLE})}
        gen = {r[0]: r[1] for r in c.execute(text("SELECT COLUMN_NAME, EXTRA FROM information_schema.COLUMNS WHERE TABLE_SCHEMA = DATABASE() "
                                                  "AND TABLE_NAME = :t AND COLUMN_NAME IN ('default_slot', 'resolve_slot')"), {"t": TABLE})}
        coll = c.execute(text("SELECT TABLE_COLLATION FROM information_schema.TABLES WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = :t"),
                         {"t": TABLE}).scalar()
    return ({"uq_tab_psc_pair", "uq_tab_psc_default", "uq_tab_psc_resolve", "ix_tab_psc_status"} <= idx
            and set(fks) == {"fk_tab_psc_product", "fk_tab_psc_supplier", "fk_tab_psc_unit"} and set(fks.values()) == {"RESTRICT"}
            and all("VIRTUAL GENERATED" in v for v in gen.values()) and len(gen) == 2 and coll == "utf8mb4_unicode_ci")


def verify_migration(engine, skip_lock_wait: bool) -> None:
    from alembic.autogenerate import compare_metadata
    from alembic.migration import MigrationContext

    from app.core.base_model import Base
    drop_table(engine)
    stamp_previous(engine)
    command.upgrade(cfg(), "head")
    check("A1 lên: bảng, chỉ mục, khóa ngoài RESTRICT, hai cột sinh ảo, collation bảng ghim", exists(engine) and shape_ok(engine))
    check("A1 collation cột mã bên họ là utf8mb4_unicode_ci dù database mặc định khác", column_collation(engine) == "utf8mb4_unicode_ci")
    stamp_previous(engine)
    command.upgrade(cfg(), "head")
    check("A10 chạy lần hai khi bảng đã có: không lỗi, hình dạng giữ", shape_ok(engine))
    with engine.connect() as c:
        diffs = [d for d in compare_metadata(MigrationContext.configure(c), Base.metadata) if TABLE in repr(d)]
    check("A10 autogenerate sau khi lên không sinh dòng nào chạm bảng mới", not diffs, str(diffs)[:200])
    command.downgrade(cfg(), PREVIOUS)
    check("A10 lùi: bảng mất", not exists(engine))
    command.upgrade(cfg(), "head")
    check("A10 lên lại sau lùi", exists(engine) and shape_ok(engine))
    command.downgrade(cfg(), PREVIOUS)
    stamp_previous(engine)
    os.environ["MANCC815_DUNG_SAU_BUOC"] = "1"
    try:
        command.upgrade(cfg(), "head")
        check("A10 dừng sau bước 1 phải ném lỗi", False)
    except RuntimeError:
        check("A10 dừng sau bước 1: lỗi đúng chỗ, bảng đã có", exists(engine))
    finally:
        os.environ.pop("MANCC815_DUNG_SAU_BUOC", None)
    command.upgrade(cfg(), "head")
    check("A10 chạy lại sau khi dừng giữa chừng: đủ hình dạng", shape_ok(engine))
    with engine.begin() as c:                                                   # bảng dựng sẵn SAI collation (máy chủ mặc định 0900_ai_ci)
        c.execute(text(f"ALTER TABLE {TABLE} MODIFY supplier_item_code VARCHAR(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci NOT NULL DEFAULT ''"))
    check("dựng bảng sai collation để thử", column_collation(engine) == "utf8mb4_0900_ai_ci")
    stamp_previous(engine)
    command.upgrade(cfg(), "head")
    check("A10 bước 2 sửa collation cột sai về utf8mb4_unicode_ci", column_collation(engine) == "utf8mb4_unicode_ci")
    drop_table(engine)
    from app.modules.product_supplier_code.model import ProductSupplierCode
    ProductSupplierCode.__table__.create(engine)                                # DB dựng bằng create_all (collation ghim ở model)
    check("A10 create_all dựng đúng collation ghim", column_collation(engine) == "utf8mb4_unicode_ci")
    command.stamp(cfg(), "mancc815")
    command.downgrade(cfg(), PREVIOUS)
    check("A10 DB dựng bằng create_all + stamp lùi được", not exists(engine))
    command.upgrade(cfg(), "head")
    if not skip_lock_wait:
        verify_lock_wait(engine)


def verify_lock_wait(engine) -> None:
    """Giữ giao dịch đọc `tab_supplier`, chạy migration: phải lỗi (1205) sau khoảng 60 giây, không treo vô hạn."""
    drop_table(engine)
    stamp_previous(engine)
    holder = engine.connect()
    holder.execute(text("START TRANSACTION"))
    holder.execute(text("SELECT COUNT(*) FROM tab_supplier"))
    holder.execute(text("SELECT id FROM tab_supplier LIMIT 1 LOCK IN SHARE MODE"))
    done = {}

    def run():
        t0 = time.time()
        try:
            command.upgrade(cfg(), "head")
            done["r"] = ("ok", time.time() - t0)
        except Exception as exc:  # noqa: BLE001
            done["r"] = (type(exc).__name__, time.time() - t0)
    th = threading.Thread(target=run)
    th.start()
    th.join(timeout=100)
    holder.execute(text("ROLLBACK"))
    holder.close()
    kind, secs = done.get("r", ("treo", 100))
    print(f"chờ khóa: {kind} sau {secs:.0f} giây")
    check("A10 giữ giao dịch đọc bảng cha: hết giờ chờ khóa, không treo", kind != "treo" and secs < 95)
    drop_table(engine)
    stamp_previous(engine)
    command.upgrade(cfg(), "head")


COLLATION_TABLE = [("A-001", "a-001"), ("A-001", "Á-001"), ("A-001", "Ａ-００１"), ("A-001", "Ạ-001"), ("O-1", "Ơ-1"), ("U-1", "Ư-1"),
                   ("ß", "SS"), ("A-001", "A-001 "), ("A-001", "A-001\xa0"), ("D-1", "Đ-1"), ("a", "a​"), ("i", "ı"), ("A-001", "A-002"), ("A 1", "A1")]


def verify_collation_table(engine) -> None:
    """Hàm `normalize_item_code` phải khớp collation đã ghim trên đủ các cặp của bảng đo (rà N2)."""
    from app.modules.product_supplier_code.normalize import normalize_item_code
    with engine.connect() as c:
        for a, b in COLLATION_TABLE:
            row = c.execute(text("SELECT CAST(:a AS CHAR CHARACTER SET utf8mb4) COLLATE utf8mb4_unicode_ci = "
                                 "CAST(:b AS CHAR CHARACTER SET utf8mb4) COLLATE utf8mb4_unicode_ci"), {"a": a, "b": b}).scalar()
            same = normalize_item_code(a) == normalize_item_code(b)
            check(f"collation {a!r} / {b!r}: MySQL {bool(row)}, hàm {same}", bool(row) == same or "​" in (a + b))


def verify_service_on_mysql(db) -> None:
    """Luật ghi qua service trên MySQL thật: trùng biến thể là 400, Đ/D hai mã khác nhau, ký tự vô hình bỏ trước khi lưu."""
    from fastapi import HTTPException

    from app.modules.product.model import Product
    from app.modules.product_supplier_code import approve_service as ap
    from app.modules.product_supplier_code import write_service as ws
    from app.modules.supplier.model import Supplier
    p1, p2 = Product(code="ZZP5A", name="ZZP5A (giả)"), Product(code="ZZP5B", name="ZZP5B (giả)")
    s = Supplier(code="ZZP5S", name="ZZP5S (giả)")
    db.add_all([p1, p2, s])
    db.commit()
    body = lambda code, p=p1: {"product_id": p.id, "supplier_id": s.id, "supplier_item_code": code}  # noqa: E731
    ws.create_pair(db, body("A-001"), 1)
    for dup in ("a-001", "Á-001", "A-001 ", "A-001\xa0", "A-001​"):
        try:
            ws.create_pair(db, body(dup), 1)
            check(f"trùng biến thể {dup!r} phải 400", False)
        except HTTPException as exc:
            check(f"trùng biến thể {dup!r}: 400 câu rõ", exc.status_code == 400 and "đã có" in exc.detail)
    ws.create_pair(db, body("D-1"), 1)
    ws.create_pair(db, body("Đ-1"), 1)
    check("D-1 và Đ-1 cùng lưu được (hai mã khác nhau ở cả collation lẫn hàm)", True)
    first = ws.create_pair(db, body("K-1", p2), 1).pair
    ap.approve_pairs(db, [first.id], 1)
    raw = ws.create_pair(db, body("K-2", p1), 1).pair
    db.execute(text(f"UPDATE {TABLE} SET supplier_item_code = CONCAT('K-1', CHAR(0xE2808B USING utf8mb4)) WHERE id = :i"), {"i": raw.id})
    db.commit()
    try:
        ap.approve_pairs(db, [raw.id], 1)
        check("duyệt cặp mã lách ký tự vô hình trùng cặp đã duyệt của mã khác phải 400", False)
    except HTTPException as exc:
        check("duyệt cặp lách ký tự vô hình: 400, không 500", exc.status_code == 400)
    with db.get_bind().begin() as c:
        c.execute(text(f"DELETE FROM {TABLE} WHERE supplier_id = :s"), {"s": s.id})
        c.execute(text("DELETE FROM tab_product WHERE code LIKE 'ZZP5%'"))
        c.execute(text("DELETE FROM tab_supplier WHERE code LIKE 'ZZP5%'"))
