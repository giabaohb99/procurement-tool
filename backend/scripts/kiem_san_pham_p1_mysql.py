"""Kiểm (M) của P1 phần Sản phẩm (duoc-CR-809) trên MySQL — chạy trên DATABASE TẠM chép từ `prod_snap`.

    # chèn tên đơn vị trùng TRƯỚC khi chạy migration sanpham809 (A11, N7), ghi số đếm trước
    docker compose exec -T -e DB_NAME=sp_p1_kiem api python -m scripts.kiem_san_pham_p1_mysql --chen-du-lieu-trung
    # sau migration: A2, A10 (SHOW INDEX), A11, A12, A13 (phần migration), E8 (khóa ngoài)
    docker compose exec -T -e DB_NAME=sp_p1_kiem api python -m scripts.kiem_san_pham_p1_mysql

Đọc `DB_NAME` từ môi trường. TỪ CHỐI chạy khi DB là `procurement` hay `prod_snap` (script có ghi dữ liệu).
Exit 1 nếu lệch. Chỉ in SỐ ĐẾM, không in tên mã hay tên khách.
Đợt B thêm `verify_write_paths`: các ca đường ghi mà SQLite không tái hiện được (so chữ không phân biệt hoa thường của MySQL):
mã viết thường ở Excel danh mục (B2), CSV chung dòng `kg` khi có `Kg` (C20), đổi đơn vị tồn của mã có tồn (C3), thương hiệu qua sổ chặn
xóa (E8). Mọi thao tác ghi nằm trong một giao dịch và được hoàn tác ở cuối.
"""
import argparse
import sys

from sqlalchemy import inspect, text

import app.core.all_models  # noqa: F401 — nạp đủ model để các quan hệ (Employee.user...) cấu hình được

from app.core.config import settings
from app.core.database import engine
from app.modules.catalog.name_key import normalize_name_key
from app.modules.catalog.standard_units import STANDARD_UNITS

FORBIDDEN_DBS = {"procurement", "prod_snap"}
# Tên đơn vị chèn sẵn để thử gộp: (tên, mã tạm). Mã có tiền tố KIEM_ để dễ dọn (cột code so không phân biệt hoa thường nên đánh số).
SEED_DUPLICATES = [
    ("kg", "KIEM_1"), ("KG", "KIEM_2"), ("Kg ", "KIEM_3"),
    ("Lit", "KIEM_4"), ("gr", "KIEM_5"),
    ("Đôi", "KIEM_6"), ("Doi", "KIEM_7"),
]
FAILS: list[str] = []


def check(ok: bool, label: str, detail: str = "") -> None:
    print(f"[{'OK ' if ok else 'LỆCH'}] {label} {detail}".rstrip())
    if not ok:
        FAILS.append(label)


def seed_duplicates(conn) -> None:
    print("units trước:", conn.execute(text("SELECT COUNT(*) FROM tab_unit")).scalar())
    for name, code in SEED_DUPLICATES:
        conn.execute(text(
            "INSERT INTO tab_unit (code, name, is_active, created_by, updated_by) VALUES (:c, :n, 1, 0, 0)"),
            {"c": code, "n": name})
    # Gán vài mã đang mang tên sẽ bị bỏ, để kiểm sửa chữ unit trên mã.
    n = conn.execute(text("UPDATE tab_product SET unit = 'gr' WHERE unit = 'Gram' LIMIT 3")).rowcount
    n2 = conn.execute(text("UPDATE tab_product SET unit = 'KG' WHERE unit = 'Kg' LIMIT 3")).rowcount
    print(f"đã chèn {len(SEED_DUPLICATES)} đơn vị trùng; đổi chữ unit của {n} mã sang gr, {n2} mã sang KG")
    print("units sau:", conn.execute(text("SELECT COUNT(*) FROM tab_unit")).scalar())


def verify(conn) -> None:
    insp = inspect(conn)
    # A2
    pcols = {c["name"]: c for c in insp.get_columns("tab_product")}
    need = ["item_role", "item_group_id", "stock_unit_id", "brand_id", "legal_name_id", "trade_name", "tax_code",
            "biz_status", "design_status", "legal_status", "is_stock_item", "track_lot", "shelf_life_days",
            "design_note", "search_text"]
    check(all(c in pcols for c in need), "A2 15 cột mới của tab_product")
    check(pcols["unit"]["type"].length == 100 and pcols["item_group"]["type"].length == 100, "A2 unit, item_group dài 100")
    ucols = {c["name"] for c in insp.get_columns("tab_unit")}
    check({"category", "symbol", "factor_to_base", "is_base", "must_be_whole"} <= ucols, "A2 5 cột của tab_unit")
    scols = {c["name"] for c in insp.get_columns("tab_supplier")}
    check({"is_processor", "is_internal"} <= scols, "A2 2 cột của tab_supplier")
    check(insp.has_table("tab_product_brand"), "A2 có tab_product_brand")

    # A10: chỉ mục của tab_product đúng sáu chỉ mục khai + không chỉ mục tự đẻ
    rows = conn.execute(text("SHOW INDEX FROM tab_product")).mappings().all()
    names = {r["Key_name"] for r in rows}
    declared = {"PRIMARY", "code", "ix_tab_product_hh_code", "ix_tab_product_role_active_code",
                "ix_tab_product_group_active_code", "ix_tab_product_brand_role", "ix_tab_product_stock_unit",
                "ix_tab_product_legal_name", "ix_tab_product_biz_design"}
    extra = names - declared
    check(not extra, "A10 không có chỉ mục tự đẻ trên tab_product", f"(thừa {len(extra)})")
    fks = insp.get_foreign_keys("tab_product")
    check(len(fks) == 3, "A10 đúng 3 khóa ngoài trên tab_product", f"({len(fks)})")

    # A11
    units = conn.execute(text("SELECT id, name, category, factor_to_base, is_base FROM tab_unit")).fetchall()
    keys = [normalize_name_key(u[1]) for u in units]
    check(len(keys) == len(set(keys)), "A11 không trùng tên theo khóa so", f"({len(units)} đơn vị)")
    dup_db = conn.execute(text("SELECT COUNT(*) FROM (SELECT name FROM tab_unit GROUP BY name HAVING COUNT(*)>1) t")).scalar()
    check(dup_db == 0, "A11 không trùng theo GROUP BY name của MySQL")
    uniq = {u["name"] for u in insp.get_unique_constraints("tab_unit")} | {i["name"] for i in insp.get_indexes("tab_unit")}
    check("uq_tab_unit_name" in uniq, "A11 có uq_tab_unit_name")
    bases = conn.execute(text(
        "SELECT category, COUNT(*) c, MIN(factor_to_base) mn, MAX(factor_to_base) mx FROM tab_unit WHERE is_base = 1 GROUP BY category")).fetchall()
    check(all(b[1] == 1 and float(b[2]) == 1.0 for b in bases if 2 <= b[0] <= 5) and {b[0] for b in bases} == {2, 3, 4, 5},
          "A11 mỗi nhóm 2..5 đúng một gốc hệ số 1", str([(b[0], b[1]) for b in bases]))
    names = {u[1] for u in units}
    missing = [s.name for s in STANDARD_UNITS if s.name not in names]
    check(not missing, "A11 đủ đơn vị chuẩn", f"(thiếu {len(missing)})")
    kg = conn.execute(text("SELECT COUNT(*) FROM tab_product WHERE unit IN ('kg','KG','gr','Lit')")).scalar()
    # So bằng collation ci nên 'kg' khớp 'Kg': kiểm chữ thật bằng BINARY.
    raw = conn.execute(text("SELECT COUNT(*) FROM tab_product WHERE BINARY unit IN ('kg','KG','gr','Lit')")).scalar()
    check(raw == 0, "A11 mã không còn mang chữ đơn vị đã bị bỏ", f"({raw}; số khớp theo collation {kg})")

    # A12
    total = conn.execute(text("SELECT COUNT(*) FROM tab_product")).scalar()
    bad_biz = conn.execute(text(
        "SELECT COUNT(*) FROM tab_product WHERE (is_active = 1 AND biz_status = 3) OR (is_active = 0 AND biz_status <> 3)")).scalar()
    empty_st = conn.execute(text("SELECT COUNT(*) FROM tab_product WHERE search_text = ''")).scalar()
    unmatched_unit = conn.execute(text("SELECT COUNT(*) FROM tab_product WHERE unit <> '' AND stock_unit_id IS NULL")).scalar()
    unmatched_grp = conn.execute(text("SELECT COUNT(*) FROM tab_product WHERE item_group <> '' AND item_group_id IS NULL")).scalar()
    check(bad_biz == 0, "A12 0 mã lệch is_active / biz_status", f"(tổng {total} mã)")
    check(empty_st == 0, "A12 search_text khác rỗng")
    print(f"     thông tin: mã không khớp đơn vị {unmatched_unit}, không khớp phân loại {unmatched_grp}")
    # A13
    nl = conn.execute(text("SELECT COUNT(*) FROM tab_product WHERE item_group = 'NL' AND item_role <> 2")).scalar()
    check(nl == 0, "A13 0 mã phân loại NL mà item_role khác 2")

    # E8 mức khóa ngoài: mỗi bảng cha một ca, trong giao dịch rồi hoàn tác
    for label, parent_sql, col in (
        ("đơn vị", "SELECT stock_unit_id FROM tab_product WHERE stock_unit_id IS NOT NULL LIMIT 1", "tab_unit"),
        ("phân loại", "SELECT item_group_id FROM tab_product WHERE item_group_id IS NOT NULL LIMIT 1", "tab_item_group"),
    ):
        pid = conn.execute(text(parent_sql)).scalar()
        if pid is None:
            check(False, f"E8 {label}: không có mã nào trỏ để thử")
            continue
        sp = conn.begin_nested()
        try:
            conn.execute(text(f"DELETE FROM {col} WHERE id = :i"), {"i": pid})
            check(False, f"E8 xóa {label} đang có mã trỏ phải bị chặn")
        except Exception:
            check(True, f"E8 xóa {label} đang có mã trỏ bị chặn bởi khóa ngoài")
        finally:
            sp.rollback()
    sp = conn.begin_nested()
    try:
        conn.execute(text("INSERT INTO tab_product_brand (code, name, created_by, updated_by) VALUES ('KIEMTH', 'kiem', 0, 0)"))
        bid = conn.execute(text("SELECT id FROM tab_product_brand WHERE code = 'KIEMTH'")).scalar()
        conn.execute(text("UPDATE tab_product SET brand_id = :b ORDER BY id LIMIT 1"), {"b": bid})
        try:
            conn.execute(text("DELETE FROM tab_product_brand WHERE id = :b"), {"b": bid})
            check(False, "E8 xóa thương hiệu có mã trỏ phải bị chặn")
        except Exception:
            check(True, "E8 xóa thương hiệu có mã trỏ bị chặn bởi khóa ngoài")
    finally:
        sp.rollback()


def verify_write_paths(conn) -> None:
    """Đợt B (M): chạy mã ORM thật trên bản sao, trong giao dịch ngoài được hoàn tác. Không in tên mã, chỉ số đếm."""
    import openpyxl
    from fastapi import HTTPException
    from sqlalchemy.orm import Session

    from app.core import reference_guard
    from app.modules.catalog.model import Unit
    from app.modules.catalog.unit_rules import validate_unit_row
    from app.modules.import_tool import catalog_import
    import app.modules.product.brand_controller  # noqa: F401 — đăng ký sổ chặn xóa `product_brand`
    from app.modules.import_tool.model import ImportBatch, ImportMode, ImportModule, ImportStatus
    from app.modules.product.model import Product, ProductBrand

    db = Session(bind=conn, autoflush=False, join_transaction_mode="create_savepoint")
    try:
        # B2: mã viết thường của mã có sẵn -> cập nhật bình thường, `code` giữ nguyên hoa thường, lô không FAILED
        row = conn.execute(text(
            "SELECT id, code, name FROM tab_product WHERE BINARY code <> LOWER(code) ORDER BY id LIMIT 1")).first()
        if row is None:
            check(False, "B2 không có mã nào có chữ hoa để thử")
        else:
            adapter = catalog_import.ADAPTERS[ImportModule.PRODUCT]
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = adapter["sheet"]
            for i, f in enumerate(adapter["fields"], start=1):
                ws.cell(row=1, column=i, value=f["header"])
            ws.cell(row=2, column=1, value=row.code.lower())
            ws.cell(row=2, column=2, value=row.name)
            batch = ImportBatch(module=ImportModule.PRODUCT, mode=ImportMode.APPLY, filename="m.xlsx", file_id=0,
                                status=ImportStatus.QUEUED, created_by=1, updated_by=1)
            db.add(batch)
            db.flush()
            catalog_import.run(db, batch, wb, apply=True)
            after = conn.execute(text("SELECT code FROM tab_product WHERE id = :i AND BINARY code = :c"),
                                 {"i": row.id, "c": row.code}).first()
            check(batch.status == ImportStatus.DONE and batch.updated_count == 1 and batch.created_count == 0 and after is not None,
                  "B2 Excel mã viết thường: cập nhật bình thường, code giữ nguyên hoa thường, lô không FAILED",
                  f"(cập nhật {batch.updated_count}, tạo {batch.created_count}, lỗi {batch.error_count})")

        # Lượt xem trước (dry-run) với dòng TẠO MỚI: mỗi dòng bọc `begin_nested` mà cuối lượt vẫn rollback sạch trên MySQL
        if row is not None:
            ws.cell(row=2, column=1, value="KIEMNEW809")
            ws.cell(row=2, column=2, value="Mã tạo thử")
            dry = ImportBatch(module=ImportModule.PRODUCT, mode=ImportMode.DRY_RUN, filename="m2.xlsx", file_id=0,
                              status=ImportStatus.QUEUED, created_by=1, updated_by=1)
            db.add(dry)
            db.commit()     # như thật: lô đã được ghi trước khi chạy (xem trước kết thúc bằng rollback)
            catalog_import.run(db, dry, wb, apply=False)
            left = conn.execute(text("SELECT COUNT(*) FROM tab_product WHERE code = 'KIEMNEW809'")).scalar()
            check(dry.status == ImportStatus.DONE and dry.created_count == 1 and left == 0,
                  "B2 xem trước dòng tạo mới: báo tạo 1, không ghi dòng nào", f"(tạo {dry.created_count}, còn lại {left})")

        # C20 / C6: CSV chung dòng `kg` khi có `Kg` khớp dòng có sẵn (đổi hoa thường tên) và lan xuống mã
        kg = db.query(Unit).filter(Unit.name == "Kg").first()
        existing = db.query(Unit).filter(Unit.name == "kg").first()          # MySQL: khớp `Kg` (so không phân biệt hoa thường)
        check(kg is not None and existing is not None and existing.id == kg.id, "C20 MySQL: tìm tên `kg` khớp dòng `Kg` có sẵn")
        if kg is not None:
            check(validate_unit_row(db, kg, {"name": "kg"}) is None, "C20 dòng `kg` trên dòng `Kg`: được (đổi hoa thường tên)")
            clash = validate_unit_row(db, None, {"name": "KG "})
            check(bool(clash) and "trùng tên" in clash, "C20 dòng MỚI tên `KG ` bị chặn vì trùng khóa so")
            n_prod = db.query(Product).filter(Product.stock_unit_id == kg.id).count()
            kg.name = "kg"
            db.flush()
            n_after = db.query(Product).filter(Product.stock_unit_id == kg.id, Product.unit == "kg").count()
            check(n_after == n_prod, "C6 đổi tên đơn vị lan xuống chữ unit của mọi mã đang trỏ", f"({n_prod} mã)")

        # C3: đổi đơn vị tồn của mã đã có tồn / biến động kho bị chặn
        pc = conn.execute(text(
            "SELECT p.id FROM tab_product p WHERE p.stock_unit_id IS NOT NULL AND EXISTS "
            "(SELECT 1 FROM tab_inventory i WHERE i.product_code = p.code) LIMIT 1")).scalar()
        other = conn.execute(text("SELECT id FROM tab_unit ORDER BY id DESC LIMIT 1")).scalar()
        if pc is None:
            print("     bỏ qua C3: bản sao không có mã nào vừa có đơn vị tồn vừa có tồn kho")
        else:
            prod = db.get(Product, pc)
            if prod.stock_unit_id == other:
                other = conn.execute(text("SELECT id FROM tab_unit WHERE id <> :i LIMIT 1"), {"i": prod.stock_unit_id}).scalar()
            prod.stock_unit_id = other
            try:
                db.flush()
                check(False, "C3 đổi đơn vị tồn của mã có tồn phải bị chặn")
            except HTTPException as e:
                check(e.status_code == 400 and "tồn" in str(e.detail), "C3 đổi đơn vị tồn của mã có tồn bị chặn (400)")
            db.rollback()

        # E8: thương hiệu qua sổ chặn xóa `product_brand`
        db.rollback()
        brand = ProductBrand(code="KIEMTH2", name="kiem", created_by=0, updated_by=0)
        db.add(brand)
        db.flush()
        first = db.query(Product).order_by(Product.id).first()
        first.brand_id = brand.id
        db.flush()
        try:
            reference_guard.ensure_deletable(db, "product_brand", brand)
            check(False, "E8 sổ product_brand phải chặn xóa thương hiệu có mã trỏ")
        except HTTPException as e:
            check(e.status_code == 400 and "Thương hiệu hàng hóa" in str(e.detail), "E8 sổ product_brand chặn xóa thương hiệu có mã trỏ")
    finally:
        db.close()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--chen-du-lieu-trung", action="store_true", help="chèn đơn vị trùng tên trước migration")
    args = ap.parse_args()
    if settings.DB_NAME in FORBIDDEN_DBS:
        print(f"TỪ CHỐI: DB_NAME={settings.DB_NAME} (script có ghi dữ liệu; chỉ chạy trên database tạm)")
        return 2
    print("database:", settings.DB_NAME)
    with engine.connect() as conn:
        if args.chen_du_lieu_trung:
            seed_duplicates(conn)
            conn.commit()
            return 0
        verify(conn)
        verify_write_paths(conn)
        conn.rollback()
    print("KẾT QUẢ:", "đạt" if not FAILS else f"LỆCH {len(FAILS)}: {FAILS}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
