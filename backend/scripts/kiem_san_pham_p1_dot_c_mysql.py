"""Kiểm (M) đợt C của P1 phần Sản phẩm (duoc-CR-809) trên MySQL: lọc loại mã, tìm chữ `search_text` có escape, năm đường xóa,
khóa ngoài thật của đơn vị / phân loại.

    docker compose exec -T -e DB_NAME=sp_p1_kiem api python -m scripts.kiem_san_pham_p1_dot_c_mysql

Chạy SAU migration `sanpham809` trên DATABASE TẠM chép từ `prod_snap` (từ chối `procurement`, `prod_snap`). Mọi thao tác ghi nằm trong
một giao dịch ngoài và được hoàn tác ở cuối. Chỉ in số đếm. Exit 1 nếu lệch.
"""
import sys

import openpyxl
from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import app.core.all_models  # noqa: F401 — nạp đủ model
from app.core import reference_guard
from app.core.config import settings
from app.core.database import engine
from app.modules.attachment.model import FileLink
from app.modules.catalog import references  # noqa: F401 — đăng ký sổ chặn xóa đơn vị / phân loại
from app.modules.catalog.model import ItemGroup, Unit
from app.modules.import_tool import catalog_import
from app.modules.import_tool.model import ImportBatch, ImportMode, ImportModule, ImportStatus
from app.modules.inventory.model import Inventory
from app.modules.product import service as product_service
from app.modules.product.item_role_filter import apply_default_item_role_filter, build_search_condition
from app.modules.product.model import Product

from scripts.kiem_san_pham_p1_mysql import FAILS, FORBIDDEN_DBS, check

TAG = "KIEMC"


def _excel_delete(db, codes: list[str]):
    adapter = catalog_import.ADAPTERS[ImportModule.PRODUCT]
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = adapter["sheet"]
    for i, f in enumerate(adapter["fields"], start=1):
        ws.cell(row=1, column=i, value=f["header"])
    action_col = len(adapter["fields"]) + 1
    ws.cell(row=1, column=action_col, value="Hành động")
    for r, code in enumerate(codes, start=2):
        ws.cell(row=r, column=1, value=code)
        ws.cell(row=r, column=action_col, value=catalog_import.DELETE_SENTINEL)
    batch = ImportBatch(module=ImportModule.PRODUCT, mode=ImportMode.APPLY, filename="c.xlsx", file_id=0,
                        status=ImportStatus.QUEUED, created_by=1, updated_by=1)
    db.add(batch)
    db.flush()
    catalog_import.run(db, batch, wb, apply=True)
    return batch


def verify(conn) -> None:
    db = Session(bind=conn, autoflush=False, join_transaction_mode="create_savepoint")
    try:
        # E1: lọc loại mã mặc định + tìm chữ
        for role in range(6):
            db.add(Product(code=f"{TAG}{role}", name=f"zzmauc loai {role}", item_role=role, created_by=0, updated_by=0))
        db.add(Product(code=f"{TAG}S", name="Quả", trade_name="Nhãn Hiệu Đặc Biệt", created_by=0, updated_by=0))
        db.flush()
        got = {c for (c,) in apply_default_item_role_filter(db.query(Product.code), None).filter(Product.code.like(f"{TAG}%"))}
        check(got == {f"{TAG}0", f"{TAG}1", f"{TAG}2", f"{TAG}S"}, "E1 lọc mặc định chỉ loại mã 0, 1, 2", f"({len(got)} mã)")
        hit = db.query(Product.code).filter(build_search_condition("nhan hieu dac")).all()
        check([c for (c,) in hit] == [f"{TAG}S"], "E1 tìm không dấu theo tên nhãn hiệu trên MySQL")
        check(db.query(Product.id).filter(build_search_condition("nhan%dac")).count() == 0,
              "E1 `%` gõ vào nhánh search_text không là ký tự đại diện (autoescape/ESCAPE chạy trên MySQL)")

        # Khóa ngoài thật: đơn vị, phân loại có mã trỏ id
        unit = Unit(code=f"{TAG}U", name=f"{TAG}Don vi", is_active=True)
        group = ItemGroup(code=f"{TAG}G", name=f"{TAG}Phan loai")
        db.add_all([unit, group])
        db.flush()
        prod = db.query(Product).filter_by(code=f"{TAG}1").one()
        prod.stock_unit_id, prod.item_group_id = unit.id, group.id
        db.flush()
        # Chữ lệch tên: bộ đồng bộ không cho tạo ra qua ORM (chữ đổi thì tra lại id), nên ghi thẳng bằng SQL để bộ đếm phải bắt bằng id.
        db.execute(text("UPDATE tab_product SET unit = 'lech chu', item_group = 'lech chu' WHERE id = :i"), {"i": prod.id})
        db.expire(prod)
        for entity, obj in (("unit", unit), ("item_group", group)):
            try:
                reference_guard.ensure_deletable(db, entity, obj)
                check(False, f"E8 bộ đếm chặn xóa {entity} có mã trỏ bằng id")
            except HTTPException as e:
                check(e.status_code == 400 and "1 chỗ" in str(e.detail), f"E8 bộ đếm chặn xóa {entity} (mã trỏ bằng id, chữ lệch)")
            sp = db.begin_nested()
            try:
                db.delete(obj)
                db.flush()
                check(False, f"E8 MySQL phải từ chối xóa {entity} khi bộ đếm bị bỏ qua")
            except IntegrityError:
                check(True, f"E8 khóa ngoài thật chặn xóa {entity} khi lọt bộ đếm (IntegrityError)")
            sp.rollback()

        # C1: dây ảnh đi theo mã ở đường xóa Excel; mã có chứng từ bị chặn
        free = db.query(Product).filter_by(code=f"{TAG}3").one()
        used = db.query(Product).filter_by(code=f"{TAG}4").one()
        free_id, used_id = free.id, used.id
        for pid in (free_id, used_id):
            db.add(FileLink(file_id=1, entity="product", entity_id=pid, created_by=0, updated_by=0))
        db.add(Inventory(product_code=f"{TAG}4", warehouse_code="KIEMC", qty=1))
        db.flush()
        batch = _excel_delete(db, [f"{TAG}3", f"{TAG}4"])
        links = lambda pid: db.query(FileLink).filter_by(entity="product", entity_id=pid).count()  # noqa: E731
        check(batch.status == ImportStatus.DONE and batch.deleted_count == 1, "C1 Excel xóa: 1 mã xóa, 1 mã bị chặn, lô không FAILED",
              f"(xóa {batch.deleted_count}, lỗi {batch.error_count})")
        check(db.query(Product).filter_by(code=f"{TAG}3").count() == 0 and links(free_id) == 0, "C1 Excel xóa: mã tự do mất cùng dây ảnh")
        check(db.query(Product).filter_by(code=f"{TAG}4").count() == 1 and links(used_id) == 1, "C1 Excel xóa: mã có chứng từ còn nguyên cùng dây ảnh")
        left = db.query(Product).filter_by(code=f"{TAG}5").one()
        left_id = left.id
        db.add(FileLink(file_id=1, entity="product", entity_id=left_id, created_by=0, updated_by=0))
        db.flush()
        product_service.delete_product_with_links(db, left)
        db.flush()
        check(links(left_id) == 0 and db.query(Product).filter_by(code=f"{TAG}5").count() == 0, "C1 nút xóa: dây ảnh đi theo mã")
    finally:
        db.close()


def main() -> int:
    if settings.DB_NAME in FORBIDDEN_DBS:
        print(f"TỪ CHỐI: DB_NAME={settings.DB_NAME} (script có ghi dữ liệu; chỉ chạy trên database tạm)")
        return 2
    print("database:", settings.DB_NAME)
    with engine.connect() as conn:
        n = conn.execute(text("SELECT COUNT(*) FROM tab_product")).scalar()
        print("số mã trước:", n)
        verify(conn)
        conn.rollback()
        after = conn.execute(text("SELECT COUNT(*) FROM tab_product")).scalar()
        check(after == n, "giao dịch hoàn tác sạch", f"({n} -> {after})")
    print("KẾT QUẢ:", "đạt" if not FAILS else f"LỆCH {len(FAILS)}: {FAILS}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
