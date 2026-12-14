"""Nhập Excel bảng mã NCC gia công (QLSX 261128 P1 mục 1.8) qua khung nhập dùng chung.

Chạy thẳng `catalog_import.run` + `service.revert_batch` trên SQLite in-memory: chạy thử không ghi, dòng mới vào Chưa chốt
với người nhập là người tải tệp, bộ nhiều mã DEGO, dòng lỗi (NCC / mã DEGO không có, trùng trong tệp, số lượng sai), cập nhật
dòng đã có (đổi số lượng của dòng đã chốt thì về Chưa chốt), hoàn tác trả lại đúng trạng thái chốt.
"""
from datetime import datetime
from decimal import Decimal

from app.core.item_master_codes import SupplierItemMapStatus as S
from app.modules.import_tool import catalog_import, service
from app.modules.import_tool.model import ImportBatch, ImportLog, ImportMode, ImportModule, ImportStatus, LogLevel
from app.modules.item_master.model import SupplierItemMap
from app.modules.product.model import Product
from app.modules.supplier.model import Supplier

M = ImportModule.SUPPLIER_ITEM_MAP
IMPORTER = 41


def _wb(rows):
    import openpyxl
    adapter = catalog_import.ADAPTERS[M]
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = adapter["sheet"]
    for i, f in enumerate(adapter["fields"], start=1):
        ws.cell(row=1, column=i, value=f["header"])
    for ri, row in enumerate(rows, start=2):
        for i, f in enumerate(adapter["fields"], start=1):
            if f["attr"] in row:
                ws.cell(row=ri, column=i, value=row[f["attr"]])
    return wb


def _run(db, rows, apply=True):
    b = ImportBatch(module=M, mode=ImportMode.APPLY if apply else ImportMode.DRY_RUN, filename="t.xlsx", file_id=0,
                    status=ImportStatus.QUEUED, created_by=IMPORTER, updated_by=IMPORTER)
    db.add(b)
    db.commit()
    db.refresh(b)
    catalog_import.run(db, b, _wb(rows), apply=apply)
    db.refresh(b)
    return b


def _errors(db, b):
    return [lg.message for lg in db.query(ImportLog).filter_by(batch_id=b.id, level=int(LogLevel.ERROR)).all()]


def _catalog(db):
    db.add_all([Supplier(code="Hà Long", name="CÔNG TY CỔ PHẦN HÓA CHẤT NÔNG NGHIỆP HÀ LONG"),
                Product(code="CPT0114", name="Chai PET tròn"), Product(code="NAP0048", name="Nắp")])
    db.commit()


def _row(**over):
    base = {"supplier_code": "HÀ LONG", "supplier_item_code": "CHIDA00119", "supplier_item_name": "Chai 450ml",
            "product_code": "cpt0114"}
    base.update(over)
    return base


def test_chay_thu_khong_ghi_nhung_van_co_nhat_ky(db):
    _catalog(db)
    b = _run(db, [_row()], apply=False)
    assert b.status == ImportStatus.DONE and b.created_count == 1
    assert db.query(SupplierItemMap).count() == 0


def test_dong_moi_chua_chot_nguoi_nhap_la_nguoi_tai_tep_va_bo_nhieu_ma(db):
    _catalog(db)
    b = _run(db, [_row(), _row(product_code="NAP0048", qty_per_unit=2)])
    assert b.created_count == 2 and b.error_count == 0
    rows = db.query(SupplierItemMap).order_by(SupplierItemMap.product_code).all()
    assert [r.product_code for r in rows] == ["CPT0114", "NAP0048"]   # mã DEGO lấy đúng chữ hoa của danh mục
    assert all(r.supplier_code == "Hà Long" and r.status == S.DRAFT and r.created_by == IMPORTER for r in rows)
    assert rows[0].qty_per_unit == Decimal(1) and rows[1].qty_per_unit == Decimal(2)


def test_dong_loi_bi_bo_qua_va_neu_ro_ly_do(db):
    _catalog(db)
    b = _run(db, [
        _row(supplier_code="Không có"),
        _row(product_code="BTPR9030"),
        _row(qty_per_unit=0),
        _row(qty_per_unit="abc"),
        _row(supplier_item_code=""),
        _row(),
        _row(),   # trùng y dòng trên trong cùng tệp
    ])
    assert b.created_count == 1
    msgs = " | ".join(_errors(db, b))
    for part in ("NCC 'Không có'", "BTPR9030", "lớn hơn 0", "không phải số", "Thiếu trường bắt buộc", "Trùng cặp"):
        assert part in msgs


def test_cap_nhat_dong_da_co_va_doi_so_luong_dong_da_chot_thi_ve_chua_chot(db):
    _catalog(db)
    _run(db, [_row()])
    row = db.query(SupplierItemMap).one()
    confirmed_at = datetime(2026, 11, 30, 8, 51)
    row.status, row.confirmed_by, row.confirmed_at = int(S.CONFIRMED), 99, confirmed_at
    db.commit()

    same = _run(db, [_row()])
    assert same.updated_count == 0 and same.created_count == 0

    b = _run(db, [_row(qty_per_unit=2, supplier_item_name="")])   # tên trống = giữ tên cũ
    db.refresh(row)
    assert b.updated_count == 1 and row.qty_per_unit == Decimal(2) and row.supplier_item_name == "Chai 450ml"
    assert row.status == S.DRAFT and row.confirmed_by == 0 and row.confirmed_at is None

    res = service.revert_batch(db, b, user_id=1)
    assert res["ok"]
    db.refresh(row)
    assert row.qty_per_unit == Decimal(1) and row.status == S.CONFIRMED and row.confirmed_by == 99
    assert row.confirmed_at == confirmed_at


def test_hoan_tac_xoa_dong_moi(db):
    _catalog(db)
    b = _run(db, [_row(), _row(product_code="NAP0048")])
    assert service.revert_batch(db, b, user_id=1)["ok"]
    assert db.query(SupplierItemMap).count() == 0


def test_tep_mau_co_du_cot_va_huong_dan(db):
    import io

    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(catalog_import.build_template(M)))
    headers = [c.value for c in wb.worksheets[0][1]]
    assert headers[:4] == ["NCC gia công (mã/tên) *", "Mã hàng của NCC *", "Tên hàng của NCC", "Mã DEGO *"]
    assert "Hành động" not in headers and "Huong dan" in wb.sheetnames


def test_nhap_can_quyen_them_ma_ncc(db):
    from app.modules.import_tool.controller import _MODULE_GUARDS
    assert _MODULE_GUARDS[M]["create"][0] == [("supplier_item_map", "create")]
    assert M in service._SUBSYSTEM_MODULES["production"]
