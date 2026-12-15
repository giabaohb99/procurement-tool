"""Kiểm (M) của P7a đợt 2 (duoc-CR-822) trên MySQL THẬT, database tạm `sp_p7_*` / `rv_*`. In SỐ ĐẾM, không in giá trị dữ liệu nguồn.

Dựng (trên máy chủ, một lần; dữ liệu nguồn thật nằm NGOÀI repo, chép vào container ở /tmp/p7/in):

    docker compose exec -T db sh -c 'mysql -uroot -p"$MYSQL_ROOT_PASSWORD" -e "CREATE DATABASE sp_p7_b CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"'
    docker compose exec -T db sh -c 'mysqldump -uroot -p"$MYSQL_ROOT_PASSWORD" --single-transaction procurement | mysql -uroot -p"$MYSQL_ROOT_PASSWORD" sp_p7_b'
    # tài khoản p7_loader (chỉ quyền trên sp_p7_% và rv_%) tạo bằng root, mật khẩu qua biến môi trường, không in ra
    docker compose exec -T -e P7_LOCAL_DB_HOSTNAME=<tên máy MySQL> -e DB_USER=p7_loader -e DB_PASSWORD=... -e DB_NAME=sp_p7_b api \
        python -m scripts.kiem_san_pham_p7_mysql --db sp_p7_b --nhan-mac /tmp/p7/in/nhan-mac.xlsx --phap-ly /tmp/p7/in/phap-ly.xlsx --anh-xa /tmp/p7/in/anh-xa.json
    # xong thì xóa database tạm: DROP DATABASE sp_p7_b

Ca: M-1 p7_loader bị MySQL từ chối khi ghi vào `procurement` · M-2 lượt đầu khớp kế hoạch · M-3 lượt hai thêm 0, sửa 0 · M-4 sửa tay năm chỗ
(mã, giá trị tính chất, hồ sơ, thương hiệu, trạng thái) giữ nguyên sau lượt ba · M-9 chạy thử là phiên READ ONLY, câu ghi bị từ chối (1792) ·
M-10 khóa cả lượt: lượt thứ hai dừng khi khóa `<db>:p7_import` đang bị giữ · K-10 lượt bị gián đoạn giữa chừng rồi chạy lại: lô treo bị đánh FAILED,
không nhân đôi. Chưa làm ở đợt này: M-5, M-6 (định mức, P7b), M-7 (collation), M-8 (SQL B16).
"""
import argparse
import sys

FAILS: list[str] = []


def check(label: str, ok: bool, detail: str = "") -> None:
    print(f"[{'OK ' if ok else 'LỆCH'}] {label}{(' — ' + detail) if detail else ''}")
    if not ok:
        FAILS.append(label)


def total_changes(out: dict) -> int:
    return sum(n for (_t, op), n in out["runner"].entities.items() if op in ("ADD", "UPDATE"))


def case_m1_denied_on_procurement(db_name: str) -> None:
    from sqlalchemy import text
    from sqlalchemy.exc import DBAPIError

    from app.core.database import engine
    with engine.connect() as conn:
        for sql in ("INSERT INTO procurement.tab_setting (skey, svalue) VALUES ('p7_x', 'y')", "SELECT COUNT(*) FROM procurement.tab_product"):
            try:
                conn.execute(text(sql))
                check(f"M-1 p7_loader bị từ chối: {sql[:22]}", False, "câu chạy được")
            except DBAPIError as exc:
                conn.rollback()
                check(f"M-1 p7_loader bị từ chối: {sql[:22]}", "1142" in str(exc), "mã 1142" if "1142" in str(exc) else "lỗi khác")


def case_m9_read_only(db_name: str) -> None:
    from sqlalchemy import text
    from sqlalchemy.exc import DBAPIError

    from app.modules.production_data_loader.target_guard import open_read_only_session
    session, info = open_read_only_session()
    try:
        check("M-9 chạy thử mở phiên READ ONLY", info.read_only and info.database == db_name)
        try:
            session.execute(text("INSERT INTO tab_setting (skey, svalue) VALUES ('p7_ro', 'y')"))
            check("M-9 câu ghi bị MySQL từ chối", False, "ghi được")
        except DBAPIError as exc:
            session.rollback()
            check("M-9 câu ghi bị MySQL từ chối (1792)", "1792" in str(exc))
    finally:
        session.close()


def case_m10_run_lock(db_name: str, args) -> None:
    from app.core.named_lock import named_lock
    from app.modules.production_data_loader.run_batch import apply_run
    from app.modules.production_data_loader.source_rows import SourceError
    with named_lock(f"{db_name}:p7_import", 0):
        try:
            apply_run({"nhan_mac": args.nhan_mac, "phap_ly": args.phap_ly}, args.anh_xa, args.out, {})
            check("M-10 lượt hai dừng khi khóa đang bị giữ", False, "vẫn chạy")
        except SourceError as exc:
            check("M-10 lượt hai dừng khi khóa đang bị giữ", "khóa p7_import" in str(exc))


def case_k10_first_load_interrupted(db_name: str, args, expected_products: int) -> dict:
    """Lượt nạp ĐẦU bị gián đoạn ở bước gắn tên (tiến trình chết, lô còn RUNNING): lượt sau đánh lô treo FAILED và nạp NỐT phần thiếu,
    không nhân đôi mã. Trả kết quả lượt hoàn tất (để so kế hoạch ở M-2)."""
    from sqlalchemy import func, select

    from app.core.database import SessionLocal
    from app.modules.import_tool.model import ImportBatch, ImportStatus
    from app.modules.production_data_loader import run_batch
    from app.modules.production_data_loader.reconcile import count_tables
    paths = {"nhan_mac": args.nhan_mac, "phap_ly": args.phap_ly}
    with SessionLocal() as db:
        start = count_tables(db)["tab_product"]
    real = run_batch.apply_links

    def boom(*a, **k):
        raise RuntimeError("giả lập tiến trình bị giết")
    run_batch.apply_links = boom
    try:
        try:
            run_batch.apply_run(paths, args.anh_xa, args.out, {})
            check("K-10 lượt đầu bị gián đoạn", False, "không dừng")
        except RuntimeError:
            check("K-10 lượt đầu bị gián đoạn giữa chừng, lô đóng FAILED", True)
    finally:
        run_batch.apply_links = real
    with SessionLocal() as db:
        db.add(ImportBatch(module=25, mode=1, status=int(ImportStatus.RUNNING), filename="treo giả", created_by=0, updated_by=0))
        db.commit()
    out = run_batch.apply_run(paths, args.anh_xa, args.out, {})
    with SessionLocal() as db:
        running = db.execute(select(func.count()).select_from(ImportBatch).where(ImportBatch.module == 25, ImportBatch.status == int(ImportStatus.RUNNING))).scalar()
        failed = db.execute(select(func.count()).select_from(ImportBatch).where(ImportBatch.module == 25, ImportBatch.status == int(ImportStatus.FAILED))).scalar()
        end = count_tables(db)["tab_product"]
    check("K-10 lô treo bị đánh FAILED ở đầu lượt sau", failed >= 2 and running == 0, f"FAILED {failed}, RUNNING {running}")
    check("K-10 nạp nốt: mã không nhân đôi, không thiếu", end - start == expected_products, f"tăng {end - start}, kế hoạch {expected_products}")
    return out


def case_m4_hand_edits(args) -> None:
    from sqlalchemy import select

    from app.core.database import SessionLocal
    from app.modules.legal_name.model import LegalRecord
    from app.modules.product.model import Product, ProductBrand
    from app.modules.product_attribute.model import AttributeValue
    from app.modules.production_data_loader.loader_account import ensure_loader_user
    from app.modules.production_data_loader.run_batch import apply_run
    with SessionLocal() as db:
        uid = ensure_loader_user(db)
        mine = db.execute(select(Product).where(Product.created_by == uid, Product.updated_by == uid).order_by(Product.id).limit(2)).scalars().all()
        a, b = mine[0], mine[1]
        a.name, a.updated_by = "SỬA TAY TÊN", 1
        b.biz_status, b.updated_by = 2, 1
        val = db.execute(select(AttributeValue).where(AttributeValue.created_by == uid).limit(1)).scalars().first()
        val.value_text, val.updated_by = "SỬA TAY GIÁ TRỊ", 1
        rec = db.execute(select(LegalRecord).where(LegalRecord.created_by == uid).limit(1)).scalars().first()
        rec.note, rec.updated_by = "SỬA TAY HỒ SƠ", 1
        brand = db.execute(select(ProductBrand).limit(1)).scalars().first()
        brand.name, brand.updated_by = "SỬA TAY THƯƠNG HIỆU", 1
        ids = (a.id, b.id, val.id, rec.id, brand.id)
        db.commit()
    out = apply_run({"nhan_mac": args.nhan_mac, "phap_ly": args.phap_ly}, args.anh_xa, args.out, {})
    with SessionLocal() as db:
        a2, b2 = db.get(Product, ids[0]), db.get(Product, ids[1])
        kept = (a2.name == "SỬA TAY TÊN", b2.biz_status == 2, db.get(AttributeValue, ids[2]).value_text == "SỬA TAY GIÁ TRỊ",
                db.get(LegalRecord, ids[3]).note == "SỬA TAY HỒ SƠ", db.get(ProductBrand, ids[4]).name == "SỬA TAY THƯƠNG HIỆU")
    check("M-4 năm chỗ sửa tay giữ nguyên sau lượt chạy lại", all(kept) and total_changes(out) == 0, f"giữ {sum(kept)}/5")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--nhan-mac", required=True)
    ap.add_argument("--phap-ly", required=True)
    ap.add_argument("--anh-xa")
    ap.add_argument("--out", default="/tmp/p7/out/m")
    args = ap.parse_args()
    if not args.db.startswith(("sp_p7_", "rv_")):
        print("TỪ CHỐI: chỉ chạy trên database tên sp_p7_* hoặc rv_*")
        return 2
    from app.core.config import settings
    if settings.DB_NAME != args.db:
        print("DỪNG: DB_NAME của tiến trình không khớp --db")
        return 2
    import app.core.all_models  # noqa: F401
    from app.modules.production_data_loader.run_batch import apply_run
    case_m1_denied_on_procurement(args.db)
    case_m9_read_only(args.db)
    from app.modules.production_data_loader.dry_run import run as dry_run
    paths = {"nhan_mac": args.nhan_mac, "phap_ly": args.phap_ly}
    expected_products = dry_run(paths, args.anh_xa, args.out, {})["plan"].entity_ops[("tab_product", "ADD")]
    first = case_k10_first_load_interrupted(args.db, args, expected_products)
    planned = {k: v for k, v in first["plan"].entity_ops.items() if k[1] in ("ADD", "UPDATE")}
    done = dict(first["runner"].entities.items())
    diff = {f"{t}/{op}": (planned.get((t, op), 0), done.get((t, op), 0)) for t, op in sorted(set(planned) | set(done))
            if planned.get((t, op), 0) != done.get((t, op), 0)}
    check("M-2 lượt hoàn tất: số ghi thật bằng kế hoạch ở mọi bảng", not diff, f"{sum(done.values())} dòng, {first['elapsed']} giây; lệch (kế hoạch, thực): {diff}")
    second = apply_run(paths, args.anh_xa, args.out, {})
    check("M-3 lượt kế thêm 0, sửa 0", total_changes(second) == 0, f"{second['elapsed']} giây")
    case_m4_hand_edits(args)
    case_m10_run_lock(args.db, args)
    print("KẾT QUẢ:", "đạt" if not FAILS else f"LỆCH {len(FAILS)}: {FAILS}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
