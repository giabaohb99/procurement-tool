"""Kiểm (M) của P3 phần Sản phẩm (duoc-CR-812): pháp lý trên MySQL THẬT. Hai chế độ, KHÔNG có chế độ thứ ba.

    P=$(docker compose exec -T db printenv MYSQL_ROOT_PASSWORD)
    docker compose exec -T db sh -c "mysql -uroot -p$P -e 'CREATE DATABASE sp_p3_a CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci; GRANT ALL ON sp_p3_a.* TO \\"app\\"@\\"%\\"'"
    docker compose exec -T db sh -c "mysqldump -uroot -p$P --single-transaction prod_snap | mysql -uroot -p$P sp_p3_a"
    K="docker compose exec -T -e DB_NAME=sp_p3_a api"
    $K python -m scripts.kiem_san_pham_p3_mysql write --db sp_p3_a            # ghi thật, rồi dọn
    $K python -m scripts.kiem_san_pham_p3_mysql measure --db sp_p3_a          # chỉ đọc
    docker compose exec -T -e DB_NAME=sp_thu api python -m scripts.kiem_san_pham_p3_mysql measure --db sp_thu

`write`: CHỈ nhận database tên bắt đầu `sp_p3_` hoặc `rv_`; `sp_thu`, `procurement`, `prod_snap` bị TỪ CHỐI tường minh, và kiểm tên trước
khi mở bất kỳ kết nối nào. Chạy migration lên / lùi / dừng giữa chừng / chờ khóa, `CHECK`, hai luồng qua `TestClient`, dữ liệu tổng hợp D8.
`measure`: chạy được trên database bất kỳ (kể cả `sp_thu`, bản dựng từ 01-schema.sql nên không có `alembic_version`: chỉ đo HÌNH DẠNG truy vấn,
không chứng minh migration). Mọi kết nối của nó mở bằng `SET SESSION TRANSACTION READ ONLY` và hàm đo chỉ có `SELECT`; không có đường tới
`CREATE`, `ALTER`, `INSERT`, `UPDATE`, `DELETE`, `alembic`. Chỉ in thời gian và số đếm, KHÔNG in giá trị ô nào.
"""
import argparse
import statistics
import sys
import time

WRITE_PREFIXES = ("sp_p3_", "rv_")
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
    from app.modules.legal_name import expiry_service
    from app.modules.legal_name.legal_check import check_product_legal
    engine = read_only_engine()
    fails = 0
    with Session(engine) as db:
        ro = db.execute(text("SELECT @@session.transaction_read_only")).scalar()
        print(f"database: {db_name}; phiên READ ONLY: {bool(ro)}")
        if not ro:
            print("DỪNG: phiên không ở chế độ READ ONLY, không đo")
            return 2
        try:                       # thử ghi trong phiên READ ONLY phải lỗi 1792 (chỉ chạy khi đã chắc phiên READ ONLY ở trên)
            db.execute(text("INSERT INTO tab_legal_name (code, name, created_by, updated_by) VALUES ('X', 'X', 0, 0)"))
            print("[LỆCH] chèn được trong phiên READ ONLY")
            db.rollback()
            fails += 1
        except DBAPIError as exc:
            db.rollback()
            print(f"[OK ] ghi bị từ chối trong phiên READ ONLY ({'1792' if '1792' in str(exc) else 'lỗi khác'})")
        counts = {t: db.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar() for t in
                  ("tab_legal_name", "tab_legal_record", "tab_legal_document", "tab_legal_record_scope")}
        linked = db.execute(text("SELECT COUNT(*) FROM tab_product WHERE legal_name_id IS NOT NULL")).scalar()
        print("số đếm:", counts, "mã gắn tên:", linked)
        samples, page = [], None
        for _ in range(5):
            t0 = time.perf_counter()
            page = expiry_service.list_expiring(db, lambda q: q, 180, None, None, True, 1, 50)
            samples.append((time.perf_counter() - t0) * 1000)
        print(f"D8: trang đầu 50 giấy, trung vị 5 lần {statistics.median(samples):.1f} ms ({page['total']} giấy cần chú ý, "
              f"{sum(i['affected_products'] for i in page['items'])} mã bị ảnh hưởng ở trang đầu)")
        ids = [i for (i,) in db.execute(text("SELECT id FROM tab_product WHERE legal_name_id IS NOT NULL ORDER BY id"))]
        t0 = time.perf_counter()
        result = check_product_legal(db, ids, warn_days=180)
        ms = (time.perf_counter() - t0) * 1000
        histogram: dict[int, int] = {}
        for chk in result.values():
            histogram[chk.display] = histogram.get(chk.display, 0) + 1
        print(f"hàm kiểm một lượt cho {len(ids)} mã gắn tên: {ms:.0f} ms; phân bố nhãn {dict(sorted(histogram.items()))}")
    return 1 if fails else 0


def write(db_name: str, skip_lock_wait: bool) -> int:
    from sqlalchemy.orm import Session

    import app.core.all_models  # noqa: F401
    from app.core.database import engine
    from scripts import kiem_san_pham_p3_mysql_ca as ca

    print("database:", db_name)
    ca.verify_migration(engine)
    if not skip_lock_wait:
        ca.verify_lock_wait(engine)
    ca.verify_constraints(engine)
    with Session(engine) as db:
        from app.seed import ensure_admin_role
        ensure_admin_role(db)
    ca.verify_concurrency(engine)
    ca.verify_control_without_locks(engine)
    ca.verify_d8(engine)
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
