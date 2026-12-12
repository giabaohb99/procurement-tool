"""Kiểm (M) của P4 phần Sản phẩm (duoc-CR-814): định mức trên MySQL THẬT. Hai chế độ, KHÔNG có chế độ thứ ba.

    P=$(docker compose exec -T db printenv MYSQL_ROOT_PASSWORD)
    docker compose exec -T db sh -c "mysql -uroot -p$P -e 'CREATE DATABASE sp_p4_a CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci; GRANT ALL ON sp_p4_a.* TO \\"app\\"@\\"%\\"'"
    docker compose exec -T db sh -c "mysqldump -uroot -p$P --single-transaction procurement | mysql -uroot -p$P sp_p4_a"
    K="docker compose exec -T -e DB_NAME=sp_p4_a api"
    $K python -m scripts.kiem_san_pham_p4_mysql write --db sp_p4_a            # ghi thật (database tạm), rồi dọn
    $K python -m scripts.kiem_san_pham_p4_mysql measure --db sp_p4_a          # chỉ đọc
    docker compose exec -T -e DB_NAME=sp_thu api python -m scripts.kiem_san_pham_p4_mysql measure --db sp_thu

`write`: CHỈ nhận database tên bắt đầu `sp_p4_` hoặc `rv_`; `sp_thu`, `procurement`, `prod_snap` bị TỪ CHỐI tường minh, và kiểm tên TRƯỚC khi mở bất kỳ
kết nối nào. Chạy migration lên / lùi / dừng giữa chừng / chờ khóa, cột sinh, khóa duy nhất, tám ca đồng thời qua `TestClient` kèm đối chứng, đo D4 đến D7
trên dữ liệu tổng hợp. `measure`: chạy được trên database bất kỳ (kể cả `sp_thu`, bản dựng từ 01-schema.sql nên không có `alembic_version`: chỉ đo HÌNH
DẠNG truy vấn, không chứng minh migration). Mọi kết nối của nó mở bằng `SET SESSION TRANSACTION READ ONLY`; không có đường tới `CREATE`, `ALTER`, `INSERT`,
`UPDATE`, `DELETE`, `alembic`. Chỉ in thời gian và số đếm, KHÔNG in giá trị ô nào. Tài khoản `app` không vào được `sp_thu` thì chạy `DB_USER=root`
(vẫn trong phiên chỉ đọc).
"""
import argparse
import sys

WRITE_PREFIXES = ("sp_p4_", "rv_")
DENIED = ("sp_thu", "procurement", "prod_snap")


def write_target_error(db_name: str) -> str | None:
    """Câu từ chối nếu `db_name` KHÔNG được ghi; None nếu được. Hàm thuần: bài kiểm gọi được không cần MySQL."""
    if db_name in DENIED:
        return f"TỪ CHỐI: {db_name} là database dùng thật / chỉ đọc (cấm ghi tường minh)"
    if not db_name or not db_name.startswith(WRITE_PREFIXES):
        return f"TỪ CHỐI: chế độ write chỉ nhận database có tên bắt đầu bằng {' hoặc '.join(WRITE_PREFIXES)} (nhận {db_name!r})"
    return None


def read_only_engine():
    """Engine mà MỌI kết nối đều đặt `READ ONLY` ngay khi mở (MySQL từ chối ghi bằng lỗi 1792)."""
    from sqlalchemy import create_engine

    from app.core.config import settings
    return create_engine(settings.db_url, pool_pre_ping=True, future=True,
                         connect_args={"init_command": "SET SESSION TRANSACTION READ ONLY"})


def measure(db_name: str) -> int:
    from sqlalchemy import text
    from sqlalchemy.exc import DBAPIError
    from sqlalchemy.orm import Session

    import app.core.all_models  # noqa: F401
    from scripts import kiem_san_pham_p4_mysql_do as do
    engine = read_only_engine()
    fails = 0
    with Session(engine) as db:
        ro = db.execute(text("SELECT @@session.transaction_read_only")).scalar()
        print(f"database: {db_name}; phiên READ ONLY: {bool(ro)}")
        if not ro:
            print("DỪNG: phiên không ở chế độ READ ONLY, không đo")
            return 2
        try:                       # thử ghi trong phiên READ ONLY phải lỗi 1792 (chỉ chạy khi đã chắc phiên READ ONLY ở trên)
            db.execute(text("INSERT INTO tab_bom_line (bom_id, line_no, created_by, updated_by) VALUES (0, 0, 0, 0)"))
            print("[LỆCH] chèn được trong phiên READ ONLY")
            db.rollback()
            fails += 1
        except DBAPIError as exc:
            db.rollback()
            print(f"[OK ] ghi bị từ chối trong phiên READ ONLY ({'1792' if '1792' in str(exc) else 'lỗi khác'})")
        do.measure_real_shapes(db)
    return 1 if fails else 0


def write(db_name: str, skip_lock_wait: bool) -> int:
    from sqlalchemy.orm import Session

    import app.core.all_models  # noqa: F401
    from app.core.database import engine
    from scripts import kiem_san_pham_p4_mysql_ca as ca
    from scripts import kiem_san_pham_p4_mysql_do as do
    from scripts import kiem_san_pham_p4_mysql_dong_thoi as dong_thoi

    print("database:", db_name)
    ca.verify_migration(engine)
    if not skip_lock_wait:
        ca.verify_lock_wait(engine)
    ca.verify_constraints(engine)
    with Session(engine) as db:
        from app.seed import ensure_admin_role
        ensure_admin_role(db)
    dong_thoi.run_all(engine)
    ids = do.build_synthetic(engine)
    try:
        print("dữ liệu tổng hợp:", {k: v for k, v in ids.items() if k in ("products", "boms", "lines")})
        with Session(engine) as db:
            do.measure_d4_to_d7(db, ids, "dữ liệu tổng hợp", enforce=True)
    finally:
        do.cleanup_synthetic(engine)
    print("KẾT QUẢ:", "đạt" if not ca.FAILS else f"LỆCH {len(ca.FAILS)}: {ca.FAILS}")
    return 1 if ca.FAILS else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("mode", choices=("write", "measure"))
    parser.add_argument("--db", required=True, help="tên database; phải trùng DB_NAME của tiến trình")
    parser.add_argument("--skip-lock-wait", action="store_true", help="bỏ ca chờ khóa (mất ~70 giây)")
    args = parser.parse_args(argv)
    if args.mode == "write":
        error = write_target_error(args.db)
        if error:
            print(error)
            return 2
    from app.core.config import settings
    if args.db != settings.DB_NAME:
        print(f"TỪ CHỐI: --db {args.db} khác DB_NAME={settings.DB_NAME} của tiến trình (khai -e DB_NAME={args.db})")
        return 2
    return write(args.db, args.skip_lock_wait) if args.mode == "write" else measure(args.db)


if __name__ == "__main__":
    sys.exit(main())
