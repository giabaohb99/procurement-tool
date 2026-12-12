"""Kiểm (M) của P5 phần Sản phẩm (duoc-CR-815): cặp mã nhà cung cấp trên MySQL THẬT. Hai chế độ, KHÔNG có chế độ thứ ba.

    P=$(docker compose exec -T api printenv DB_ROOT_PASSWORD)
    docker compose exec -T db sh -c "mysql -uroot -p$P -e 'CREATE DATABASE sp_p5_a; GRANT ALL ON sp_p5_a.* TO \\"app\\"@\\"%\\"'"   # mặc định 0900_ai_ci CHỦ Ý
    docker compose exec -T db sh -c "mysqldump -uroot -p$P --no-data procurement | mysql -uroot -p$P sp_p5_a"                     # CHỈ cấu trúc
    docker compose exec -T api sh -c "DB_USER=root DB_PASSWORD=\\$DB_ROOT_PASSWORD DB_NAME=sp_p5_a python -m scripts.kiem_san_pham_p5_mysql write --db sp_p5_a"
    ... measure --db sp_p5_a

`write`: CHỈ nhận database tên bắt đầu `sp_p5_` hoặc `rv_`; `sp_thu`, `procurement`, `prod_snap` bị TỪ CHỐI tường minh, kiểm tên TRƯỚC khi mở kết nối nào. Dựng
dấu phiên bản `dinhmuc814`, chạy migration lên / lùi / lên / hai lần / dừng giữa chừng / collation sai / chờ khóa, đối chiếu bảng đo collation, ca đồng thời hai
luồng kèm đối chứng, rồi dọn. `measure`: mọi kết nối mở bằng `SET SESSION TRANSACTION READ ONLY`; chỉ in thời gian và số đếm, không in giá trị ô nào.
"""
import argparse
import sys

WRITE_PREFIXES = ("sp_p5_", "rv_")
DENIED = ("sp_thu", "procurement", "prod_snap")


def write_target_error(db_name: str) -> str | None:
    """Câu từ chối nếu `db_name` KHÔNG được ghi; None nếu được. Hàm thuần: bài kiểm gọi được không cần MySQL."""
    if db_name in DENIED:
        return f"TỪ CHỐI: {db_name} là database dùng thật / chỉ đọc (cấm ghi tường minh)"
    if not db_name or not db_name.startswith(WRITE_PREFIXES):
        return f"TỪ CHỐI: chế độ write chỉ nhận database có tên bắt đầu bằng {' hoặc '.join(WRITE_PREFIXES)} (nhận {db_name!r})"
    return None


def read_only_engine():
    from sqlalchemy import create_engine

    from app.core.config import settings
    return create_engine(settings.db_url, pool_pre_ping=True, future=True,
                         connect_args={"init_command": "SET SESSION TRANSACTION READ ONLY"})


def measure(db_name: str) -> int:
    from sqlalchemy import text
    from sqlalchemy.exc import DBAPIError
    from sqlalchemy.orm import Session

    import app.core.all_models  # noqa: F401
    from scripts import kiem_san_pham_p5_mysql_dong_thoi as dt
    engine = read_only_engine()
    with Session(engine) as db:
        ro = db.execute(text("SELECT @@session.transaction_read_only")).scalar()
        print(f"database: {db_name}; phiên READ ONLY: {bool(ro)}")
        if not ro:
            print("DỪNG: phiên không ở chế độ READ ONLY, không đo")
            return 2
        try:
            db.execute(text("INSERT INTO tab_product_supplier_code (product_id, supplier_id) VALUES (0, 0)"))
            print("[LỆCH] chèn được trong phiên READ ONLY")
            return 1
        except DBAPIError as exc:
            db.rollback()
            print(f"[OK ] ghi bị từ chối trong phiên READ ONLY ({'1792' if '1792' in str(exc) else 'lỗi khác'})")
        return dt.measure_resolve(db)


def write(db_name: str, skip_lock_wait: bool) -> int:
    from sqlalchemy.orm import Session

    import app.core.all_models  # noqa: F401
    from app.core.database import engine
    from scripts import kiem_san_pham_p5_mysql_ca as ca
    from scripts import kiem_san_pham_p5_mysql_api as api
    from scripts import kiem_san_pham_p5_mysql_dong_thoi as dt

    print("database:", db_name)
    ca.verify_migration(engine, skip_lock_wait)
    ca.verify_collation_table(engine)
    with Session(engine) as db:
        ca.verify_service_on_mysql(db)
    dt.run_all(engine)
    api.run_all(engine)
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
        print(f"TỪ CHỐI: --db {args.db} khác DB_NAME={settings.DB_NAME} của tiến trình (khai DB_NAME={args.db})")
        return 2
    return write(args.db, args.skip_lock_wait) if args.mode == "write" else measure(args.db)


if __name__ == "__main__":
    sys.exit(main())
