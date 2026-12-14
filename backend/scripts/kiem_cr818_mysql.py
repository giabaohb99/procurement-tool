"""Kiểm (M) của duoc-CR-818 (đo thời lượng xem công thức) trên MySQL THẬT. Database TẠM do chính script dựng rồi xóa.

    P=$(docker compose exec -T api printenv DB_ROOT_PASSWORD)
    docker compose exec -T api sh -c "DB_USER=root DB_PASSWORD=\\$DB_ROOT_PASSWORD python -m scripts.kiem_cr818_mysql --db sp_cr818_a"

CHỈ nhận database tên bắt đầu `sp_cr818_` hoặc `rv_`; `procurement`, `sp_thu`, `prod_snap` bị TỪ CHỐI tường minh, kiểm tên TRƯỚC khi mở kết nối nào.
Dựng: `CREATE DATABASE`, `create_all` đúng một bảng `tab_formula_view_session` (bản mô hình), `CREATE TABLE ... LIKE procurement.tab_audit_log`
(chỉ ĐỌC định nghĩa, có phân vùng) rồi dọn trong `finally`. Ca: M-W (migration lên / lùi / lên, chạy lại, dừng giữa chừng, bù chỉ mục, không trôi
dạt so với mô hình, đầu duy nhất), M-C (hai luồng cùng `seq`), M-T (giờ MySQL, múi giờ phiên, bất biến cận 2 giây), M-P (tìm `formula_view` vừa ghi),
M-L (200 phiên, 20 nghìn nhịp, số liệu dưới 50 ms, `EXPLAIN`), phiên rỗng bằng `TIMESTAMPDIFF`. In số đếm, KHÔNG in tên người. Dữ liệu GIẢ.
"""
import argparse
import sys
from importlib import util
from pathlib import Path

WRITE_PREFIXES = ("sp_cr818_", "rv_")
DENIED = ("sp_thu", "procurement", "prod_snap")
SOURCE_DB = "procurement"                  # chỉ để ĐỌC định nghĩa `tab_audit_log`
MIGRATION = Path(__file__).resolve().parents[1] / "migrations" / "versions" / "fvsess818_thoi_luong_xem_cong_thuc.py"
FAILS: list[str] = []


def write_target_error(db_name: str) -> str | None:
    """Câu từ chối nếu `db_name` KHÔNG được dựng / xóa; None nếu được. Hàm thuần: bài kiểm gọi được không cần MySQL."""
    if db_name in DENIED:
        return f"TỪ CHỐI: {db_name} là database dùng thật / chỉ đọc (cấm ghi tường minh)"
    if not db_name or not db_name.startswith(WRITE_PREFIXES):
        return f"TỪ CHỐI: chỉ nhận database có tên bắt đầu bằng {' hoặc '.join(WRITE_PREFIXES)} (nhận {db_name!r})"
    return None


def check(ok: bool, label: str, detail: str = "") -> None:
    print(f"[{'OK ' if ok else 'LỆCH'}] {label}" + (f" — {detail}" if detail else ""))
    if not ok:
        FAILS.append(label)


def load_migration():
    spec = util.spec_from_file_location("fvsess818_under_test", MIGRATION)
    module = util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_migration(engine, fn_name: str, stop_after: str = ""):
    """Chạy `upgrade` / `downgrade` của migration trên MỘT kết nối thật, qua `MigrationContext` (không cần bảng `alembic_version`)."""
    import os

    from alembic.migration import MigrationContext
    from alembic.operations import Operations
    module = load_migration()
    os.environ.pop("FVSESS818_DUNG_SAU_BUOC", None)
    if stop_after:
        os.environ["FVSESS818_DUNG_SAU_BUOC"] = stop_after
    try:
        with engine.begin() as conn, Operations.context(MigrationContext.configure(conn)):
            getattr(module, fn_name)()
    finally:
        os.environ.pop("FVSESS818_DUNG_SAU_BUOC", None)


def index_names(engine) -> set[str]:
    from sqlalchemy import text
    with engine.connect() as conn:
        return {r[2] for r in conn.execute(text("SHOW INDEX FROM tab_formula_view_session"))}


def table_exists(engine) -> bool:
    from sqlalchemy import inspect
    return "tab_formula_view_session" in inspect(engine).get_table_names()


def verify_migration(engine) -> None:
    from alembic.autogenerate import compare_metadata
    from alembic.config import Config
    from alembic.migration import MigrationContext
    from alembic.script import ScriptDirectory
    from app.modules.formula_view_session.model import FormulaViewSession
    want = {"PRIMARY", "ix_fvs_bom_started", "ix_fvs_user_started", "ix_fvs_view_audit", "ix_fvs_open_beat", "ix_fvs_started"}
    run_migration(engine, "upgrade")
    check(index_names(engine) == want, "M-W lên: bảng và đủ 5 chỉ mục", str(sorted(index_names(engine))))
    run_migration(engine, "upgrade")
    check(index_names(engine) == want, "M-W chạy lần hai liền: không lỗi, không đổi")
    run_migration(engine, "downgrade")
    check(not table_exists(engine), "M-W lùi: bỏ bảng")
    run_migration(engine, "downgrade")
    run_migration(engine, "upgrade")
    check(table_exists(engine), "M-W lùi hai lần rồi lên lại")
    run_migration(engine, "downgrade")
    try:
        run_migration(engine, "upgrade", stop_after="1")
        check(False, "M-W dừng sau bước 1 phải ném lỗi")
    except RuntimeError:
        check(table_exists(engine) and index_names(engine) == want, "M-W dừng sau bước 1: bảng còn đủ (không để dở)")
    run_migration(engine, "upgrade")
    from sqlalchemy import text
    with engine.begin() as conn:
        conn.execute(text("ALTER TABLE tab_formula_view_session DROP INDEX ix_fvs_open_beat"))
    run_migration(engine, "upgrade")
    check(index_names(engine) == want, "M-W bù chỉ mục thiếu khi chạy lại")
    t = "tab_formula_view_session"
    opts = {"compare_type": True, "compare_server_default": True,
            "include_object": lambda obj, name, type_, reflected, compare_to:
                (name == t) if type_ == "table" else getattr(getattr(obj, "table", None), "name", None) == t}
    with engine.connect() as conn:
        diffs = compare_metadata(MigrationContext.configure(conn, opts=opts), FormulaViewSession.metadata)
    check(diffs == [], "M-W autogenerate sau khi lên: không dòng nào chạm bảng mới", str(diffs)[:200])
    config = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
    config.set_main_option("script_location", str(Path(__file__).resolve().parents[1] / "migrations"))
    scripts = ScriptDirectory.from_config(config)
    check(scripts.get_heads() == ["fvsess818"], "M-W đầu duy nhất của alembic là fvsess818", str(scripts.get_heads()))
    check(load_migration().down_revision in {s.revision for s in scripts.walk_revisions()}, "M-W down_revision có thật")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", required=True, help=f"tên database tạm; phải bắt đầu bằng {WRITE_PREFIXES}")
    args = parser.parse_args(argv)
    error = write_target_error(args.db)
    if error:
        print(error)
        return 2
    from sqlalchemy import create_engine, text
    from sqlalchemy.engine import make_url

    import app.core.all_models  # noqa: F401 — cấu hình mapper cần đủ mọi lớp
    from app.core.config import settings
    from scripts import kiem_cr818_mysql_ca as ca
    base = make_url(settings.db_url)
    admin = create_engine(base.set(database=None), isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        conn.execute(text(f"CREATE DATABASE `{args.db}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
    engine = create_engine(base.set(database=args.db), pool_pre_ping=True, future=True)
    try:
        print("database tạm:", args.db)
        verify_migration(engine)
        ca.prepare_tables(engine, args.db, SOURCE_DB)
        ca.run_all(engine, check)
    finally:
        engine.dispose()
        with admin.connect() as conn:
            conn.execute(text(f"DROP DATABASE IF EXISTS `{args.db}`"))
        admin.dispose()
        print("đã xóa database tạm")
    print("KẾT QUẢ:", "đạt" if not FAILS else f"LỆCH {len(FAILS)}: {FAILS}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
