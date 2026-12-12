"""Các ca (M-W) ghi thật của `kiem_san_pham_p4_mysql.py` (duoc-CR-814): migration lên / lùi / dừng giữa chừng / chờ khóa, cột sinh,
khóa duy nhất, khóa ngoài. CHỈ được gọi sau khi cổng tên database của `main()` đã cho qua (`sp_p4_*` hoặc `rv_*`).
Không in giá trị dữ liệu, chỉ số đếm và mili giây. Dữ liệu thử là GIẢ (mã tiền tố `ZZP4`).
"""
import os
import subprocess
import sys
import time
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

BACKEND = Path(__file__).resolve().parents[1]
FAILS: list[str] = []
PREVIOUS = "phaply812"
LOCK_WAIT_SECONDS = 60
EXPECTED_INDEXES = {
    "tab_bom": {"uq_tab_bom_code": ["code"], "uq_tab_bom_product_version": ["product_id", "version_no"],
                "uq_tab_bom_replaces": ["replaces_bom_id"],
                "uq_tab_bom_default": ["default_slot", "processor_key", "purpose", "company_key"],
                "ix_tab_bom_processor_status": ["processor_id", "status"], "ix_tab_bom_updated_at": ["updated_at"]},
    "tab_bom_line": {"ix_tab_bom_line_bom_no": ["bom_id", "line_no"], "ix_tab_bom_line_component": ["component_id", "line_role", "bom_id"],
                     "ix_tab_bom_line_pinned": ["component_bom_id"], "ix_tab_bom_line_same_as": ["same_as_product_id"]},
}
EXPECTED_FK = {"tab_bom": {"product_id": "RESTRICT", "replaces_bom_id": "RESTRICT", "processor_id": "RESTRICT",
                           "base_unit_id": "RESTRICT", "company_id": "RESTRICT"},
               "tab_bom_line": {"bom_id": "CASCADE", "component_id": "RESTRICT", "same_as_product_id": "RESTRICT",
                                "component_bom_id": "RESTRICT", "unit_id": "RESTRICT"}}


def check(ok: bool, label: str, detail: str = "") -> None:
    print(f"[{'OK ' if ok else 'LỆCH'}] {label} {detail}".rstrip())
    if not ok:
        FAILS.append(label)


def alembic(*args: str, stop_after: int | None = None, timeout: int = 400) -> subprocess.CompletedProcess:
    """Chạy `alembic` như người vận hành (tiến trình riêng, cùng `DB_NAME`)."""
    env = dict(os.environ)
    env.pop("DINHMUC814_DUNG_SAU_BUOC", None)
    if stop_after is not None:
        env["DINHMUC814_DUNG_SAU_BUOC"] = str(stop_after)
    return subprocess.run([sys.executable, "-m", "alembic", *args], cwd=BACKEND, env=env, capture_output=True, text=True, timeout=timeout)


def scalar(engine, sql: str, **params):
    with engine.connect() as conn:
        return conn.execute(text(sql), params).scalar()


def has_table(engine, name: str) -> bool:
    return bool(scalar(engine, "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = DATABASE() AND table_name = :t", t=name))


def table_state(engine) -> tuple[bool, bool]:
    return has_table(engine, "tab_bom"), has_table(engine, "tab_bom_line")


def structure_ok(engine) -> bool:
    """Chỉ mục (tên + thứ tự cột), khóa ngoài (cột + ON DELETE), ba cột sinh kiểu ảo đúng mục 10.2."""
    ok = True
    with engine.connect() as conn:
        for table, wanted in EXPECTED_INDEXES.items():
            rows = conn.execute(text("SELECT index_name, column_name FROM information_schema.statistics WHERE table_schema = DATABASE() "
                                     "AND table_name = :t ORDER BY index_name, seq_in_index"), {"t": table}).all()
            have: dict[str, list[str]] = {}
            for name, col in rows:
                have.setdefault(name, []).append(col)
            ok &= all(have.get(n) == cols for n, cols in wanted.items())
        for table, wanted in EXPECTED_FK.items():
            rows = conn.execute(text("SELECT k.column_name, r.delete_rule FROM information_schema.key_column_usage k JOIN "
                                     "information_schema.referential_constraints r ON r.constraint_name = k.constraint_name AND "
                                     "r.constraint_schema = k.constraint_schema WHERE k.table_schema = DATABASE() AND k.table_name = :t"),
                                {"t": table}).all()
            ok &= dict(rows) == wanted
        gen = conn.execute(text("SELECT column_name FROM information_schema.columns WHERE table_schema = DATABASE() AND table_name = 'tab_bom' "
                                "AND extra LIKE '%VIRTUAL GENERATED%'")).scalars().all()
        ok &= set(gen) == {"default_slot", "processor_key", "company_key"}
    return bool(ok)


def autogenerate_diffs(engine) -> list[str]:
    """Các dòng `--autogenerate` sẽ sinh ra chạm hai bảng định mức (phải rỗng: cột sinh không trôi). Phần trôi của bảng khác bỏ qua."""
    from alembic.autogenerate import compare_metadata
    from alembic.migration import MigrationContext

    import app.core.all_models  # noqa: F401
    from app.core.base_model import Base
    with engine.connect() as conn:
        diffs = compare_metadata(MigrationContext.configure(conn, opts={"compare_type": True}), Base.metadata)
    return [str(d)[:160] for d in diffs if "tab_bom" in str(d)]


# ── Migration (A1, A4, A5, A9, A10) ─────────────────────────────────────────────
def verify_migration(engine) -> None:
    """Lên, chạy hai lần, lùi, lên; dừng sau bước 1 rồi chạy lại; dựng bằng `create_all` + stamp rồi lùi; autogenerate không trôi."""
    up = alembic("upgrade", "head")
    check(up.returncode == 0 and table_state(engine) == (True, True) and structure_ok(engine), "A1 (M) lên: hai bảng, chỉ mục, khóa ngoài, ba cột sinh ảo",
          up.stderr[-160:])
    check(alembic("upgrade", "head").returncode == 0 and structure_ok(engine), "A1 (M) chạy lại lần hai không lỗi")
    down = alembic("downgrade", PREVIOUS)
    check(down.returncode == 0 and table_state(engine) == (False, False), "A1 (M) lùi: bỏ cả hai bảng (dòng trước, bảng đầu sau)", down.stderr[-160:])
    cut = alembic("upgrade", "head", stop_after=1)
    check(cut.returncode != 0 and table_state(engine) == (True, False), "A4 (M) dừng sau bước 1: có tab_bom, chưa có tab_bom_line")
    done = alembic("upgrade", "head")
    check(done.returncode == 0 and table_state(engine) == (True, True) and structure_ok(engine), "A4 (M) chạy lại sau khi dừng: xong", done.stderr[-160:])
    check(alembic("downgrade", PREVIOUS).returncode == 0 and table_state(engine) == (False, False), "A5 (M) lùi lần nữa")
    import app.core.all_models  # noqa: F401
    from app.modules.bom.model import Bom, BomLine
    Bom.__table__.create(engine, checkfirst=True)
    BomLine.__table__.create(engine, checkfirst=True)
    stamp = alembic("stamp", "dinhmuc814")
    back = alembic("downgrade", PREVIOUS)
    check(stamp.returncode == 0 and back.returncode == 0 and table_state(engine) == (False, False),
          "A5 (M) DB dựng bằng create_all + stamp vẫn lùi được", back.stderr[-160:])
    check(alembic("upgrade", "head").returncode == 0 and structure_ok(engine), "A5 (M) lên lại sau khi lùi")
    diffs = autogenerate_diffs(engine)
    check(not diffs, "A9 (M) --autogenerate sau khi lên không sinh dòng nào chạm hai bảng (cột sinh không trôi)", "; ".join(diffs[:3]))


def verify_lock_wait(engine) -> None:
    """Giao dịch dài giữ `tab_product`: migration phải LỖI sau ~60 giây (không treo); đóng giao dịch rồi chạy lại thì xong (A10)."""
    check(alembic("downgrade", PREVIOUS).returncode == 0, "A10 (M) chuẩn bị: lùi về phaply812")
    holder = engine.raw_connection()
    try:
        cur = holder.cursor()
        cur.execute("START TRANSACTION")
        cur.execute("SELECT COUNT(*) FROM tab_product")
        cur.fetchall()
        t0 = time.time()
        blocked = alembic("upgrade", "head", timeout=400)
        waited = time.time() - t0
        check(blocked.returncode != 0 and "1205" in blocked.stderr and LOCK_WAIT_SECONDS - 5 <= waited <= LOCK_WAIT_SECONDS + 40,
              "A10 (M) giao dịch giữ tab_product: migration lỗi 1205 sau ~60 giây, không treo", f"({waited:.0f} giây)")
    finally:
        holder.rollback()
        holder.close()
    after = alembic("upgrade", "head")
    check(after.returncode == 0 and table_state(engine) == (True, True), "A10 (M) đóng giao dịch rồi chạy lại: xong", after.stderr[-160:])


# ── Khóa duy nhất, cột sinh, khóa ngoài (A7, C9, C10b) ──────────────────────────
def _expect_error(engine, sql: str, params: dict, code: str, label: str) -> None:
    with Session(engine) as db:
        try:
            db.execute(text(sql), params)
            db.commit()
            check(False, label)
        except IntegrityError as exc:
            db.rollback()
            check(code in str(exc), label, f"(mong {code})")


def verify_constraints(engine) -> None:
    from scripts.kiem_san_pham_p3_mysql_ca import insert_products
    with engine.begin() as conn:
        insert_products(conn, [{"c": f"ZZP4C{i}", "l": None} for i in range(3)])
    unit = scalar(engine, "SELECT id FROM tab_unit ORDER BY id LIMIT 1")
    ids = [i for (i,) in Session(engine).execute(text("SELECT id FROM tab_product WHERE code LIKE 'ZZP4C%' ORDER BY id"))]
    ins = ("INSERT INTO tab_bom (code, product_id, product_code, version_no, status, is_default, base_unit_id, replaces_bom_id, created_by, updated_by) "
           "VALUES (:c, :p, 'ZZ', :v, :s, :d, :u, :r, 0, 0)")
    base = {"p": ids[0], "u": unit, "r": None}
    try:
        with engine.begin() as conn:
            conn.execute(text(ins), {**base, "c": "BDM_ZZP4_01", "v": 1, "s": 3, "d": 1})
            conn.execute(text(ins), {**base, "c": "BDM_ZZP4_02", "v": 2, "s": 3, "d": 0})
            conn.execute(text(ins), {**base, "c": "BDM_ZZP4_03", "v": 3, "s": 1, "d": 1})        # nháp có cờ: cột sinh ra NULL nên không vướng
        check(True, "C9 (M) hai bản không mặc định và một bản nháp có cờ cùng bộ: chèn được (cột sinh chỉ tính bản 3 mặc định)")
        _expect_error(engine, ins, {**base, "c": "BDM_ZZP4_04", "v": 4, "s": 3, "d": 1}, "1062", "C9 (M) bản mặc định thứ hai cùng bộ: cơ sở dữ liệu từ chối")
        _expect_error(engine, ins, {**base, "c": "bdm_zzp4_01", "v": 9, "s": 1, "d": 0}, "1062", "C10b (M) mã khác hoa thường (unicode_ci) bị coi là trùng")
        _expect_error(engine, ins, {**base, "c": "BDM_ZZP4_05", "v": 2, "s": 1, "d": 0}, "1062", "A7 (M) trùng (mã, số bản): từ chối")
        first = scalar(engine, "SELECT id FROM tab_bom WHERE code = 'BDM_ZZP4_01'")
        with engine.begin() as conn:
            conn.execute(text(ins), {**base, "c": "BDM_ZZP4_06", "v": 5, "s": 1, "d": 0, "r": first})
        _expect_error(engine, ins, {**base, "c": "BDM_ZZP4_07", "v": 6, "s": 1, "d": 0, "r": first}, "1062", "C10b (M) bản thứ hai cùng replaces_bom_id: từ chối")
        _expect_error(engine, "DELETE FROM tab_product WHERE id = :p", {"p": ids[0]}, "1451", "C1 (M) khóa ngoài RESTRICT chặn xóa mã đang có bản định mức")
        with engine.begin() as conn:
            conn.execute(text("INSERT INTO tab_bom_line (bom_id, line_no, line_role, component_id, qty, created_by, updated_by) VALUES (:b, 1, 9, :c, 1, 0, 0)"),
                         {"b": first, "c": ids[1]})
        _expect_error(engine, "DELETE FROM tab_product WHERE id = :p", {"p": ids[1]}, "1451", "C1 (M) khóa ngoài RESTRICT chặn xóa mã là thành phần của một dòng")
        with engine.begin() as conn:
            conn.execute(text("DELETE FROM tab_bom WHERE code = 'BDM_ZZP4_06'"))
            conn.execute(text("DELETE FROM tab_bom WHERE id = :b"), {"b": first})
        left = scalar(engine, "SELECT COUNT(*) FROM tab_bom_line WHERE bom_id = :b", b=first)
        check(left == 0, "C10 (M) ON DELETE CASCADE: xóa bản kéo theo dòng của nó", f"(còn {left})")
    finally:
        with engine.begin() as conn:
            conn.execute(text("DELETE FROM tab_bom WHERE code LIKE 'BDM_ZZP4_%'"))
            conn.execute(text("DELETE FROM tab_product WHERE code LIKE 'ZZP4C%'"))
