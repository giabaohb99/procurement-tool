"""bao-CR-810 — phần Kho cho Sản xuất gia công, bước L1: danh mục kho, loại nhập xuất, bộ mã, khóa của bảng tồn.

Tình huống nghiệm thu ở `doc/erp/kho/tai-lieu-ky-thuat/03-nghiem-thu.md` nhóm A, B. Tên bài kiểm ghi kèm mã tình huống.
NT-02, NT-03 (nửa xác nhận phiếu), NT-04 (nửa báo cáo), NT-08, NT-09 thuộc hàm xác nhận phiếu và báo cáo: kiểm ở bước L3, L7.
"""
from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError, OperationalError

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả

ACTOR = "a1"


def _client(world, client_as):
    actor = world.actor(ACTOR)
    actor.grant("warehouse", "all", actions=("read", "create", "write", "delete"))
    return client_as(actor)


def _company(db, code="CT01"):
    from app.modules.company.model import Company

    row = Company(name=f"Công ty {code}", code=code, is_active=True)
    db.add(row)
    db.flush()
    return row


def _supplier(db, code="NCC01"):
    from app.modules.supplier.model import Supplier

    row = Supplier(code=code, name=f"Nơi gia công {code}")
    db.add(row)
    db.flush()
    return row


def _warehouse(db, code, **over):
    from app.modules.catalog.model import Warehouse

    row = Warehouse(code=code, name=over.pop("name", f"Kho {code}"), **over)
    db.add(row)
    db.flush()
    return row


def _stock_doc(db, warehouse_id, status=1, code="PN2612-00001"):
    from app.modules.stock.model import StockDoc

    row = StockDoc(code=code, doc_type=1, status=status, doc_date=date(2026, 12, 11), warehouse_id=warehouse_id)
    db.add(row)
    db.flush()
    return row


def _error(res, fragment: str):
    assert res.status_code == 400, res.text
    assert fragment in res.json()["error"]["message"], res.text


# ── Nhóm A: danh mục kho ─────────────────────────────────────────────────────────────────────────────

def test_nt01_duong_cu_khong_tao_kho_moi_sua_kho_cu_van_duoc(db, world, client_as):
    """bao-CR-810 phần A, N-d (A1 chốt 14/12): tạo kho chỉ ở màn mới (`/api/stock/sites`); danh mục cũ trả 400, sửa vẫn được."""
    client = _client(world, client_as)
    supplier = _supplier(db)
    db.commit()

    res = client.post("/api/warehouses", json={
        "code": "HL", "name": "Kho Hà Long", "warehouse_type": 2, "supplier_id": supplier.id,
        "uses_stock_ledger": True, "misa_code": "KHO NCC_HL", "contact_name": "Người nhận", "contact_phone": "0900000000"})
    _error(res, "Tạo kho ở màn Danh sách kho mới")
    kho = _warehouse(db, "HL", warehouse_type=2, supplier_id=supplier.id)
    db.commit()
    res = client.patch(f"/api/warehouses/{kho.id}", json={"contact_name": "Người nhận"})
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert data["warehouse_type"] == 2 and data["warehouse_type_label"] == "Nơi gia công"
    assert data["company_id"] is None and data["supplier_name"] == supplier.name
    listed = client.get("/api/warehouses", params={"warehouse_type": 2}).json()["data"]
    rows = listed["items"] if isinstance(listed, dict) else listed
    assert [r["code"] for r in rows] == ["HL"]


def test_kho_co_truoc_cr810_mac_dinh_chua_phan_loai(db, world, client_as):
    client = _client(world, client_as)
    kho = _warehouse(db, "CU")
    db.commit()

    data = client.get(f"/api/warehouses/{kho.id}").json()["data"]
    assert (data["warehouse_type"], data["parent_id"]) == (0, None)
    assert data["warehouse_type_label"] == "Chưa phân loại"


def test_loai_kho_cong_ty_noi_gia_cong_kho_cha_khong_ton_tai_bi_chan(db, world, client_as):
    client = _client(world, client_as)
    kho = _warehouse(db, "A")
    db.commit()
    url = f"/api/warehouses/{kho.id}"

    _error(client.patch(url, json={"warehouse_type": 9}), "Loại kho không hợp lệ")
    _error(client.patch(url, json={"company_id": 999}), "Công ty không tồn tại")
    _error(client.patch(url, json={"supplier_id": 999}), "không tồn tại")
    res = client.patch(url, json={"parent_id": 999})   # kho cha không còn chọn tay
    assert res.status_code == 200 and res.json()["data"]["parent_id"] is None, res.text


def test_nt03_co_ky_thuat_va_kho_cha_gui_len_bi_bo_qua(db, world, client_as):
    """bao-CR-810 phần A: kho tổng, kho vật lý, kho con dựng ở `/api/stock/sites`; API danh mục bỏ qua bốn cờ cũ."""
    client = _client(world, client_as)
    tong = _warehouse(db, "DEGOCT", is_group=True, level=1)
    _warehouse(db, "NLDEGO", parent_id=tong.id, uses_stock_ledger=True)
    kho = _warehouse(db, "X")
    db.commit()

    res = client.patch(f"/api/warehouses/{kho.id}", json={"is_group": True, "uses_stock_ledger": True, "is_defect": True,
                                                          "parent_id": tong.id})
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert (data["is_group"], data["is_defect"], data["parent_id"]) == (False, False, None)
    #  Kho còn kho con thì không xóa được.
    res = client.delete(f"/api/warehouses/{tong.id}")
    assert res.status_code == 400 and "ngăn" in res.json()["error"]["message"], res.text


def test_nt04_lay_moi_kho_con_cua_kho_tong_hai_tang(db):
    from app.modules.catalog.warehouse_rules import get_descendant_ids

    tren = _warehouse(db, "TREN", is_group=True)
    duoi = _warehouse(db, "DUOI", is_group=True, parent_id=tren.id)
    con_1 = _warehouse(db, "C1", parent_id=duoi.id)
    con_2 = _warehouse(db, "C2", parent_id=tren.id)
    di_duong = _warehouse(db, "DD", parent_id=tren.id, warehouse_type=4)
    ngoai = _warehouse(db, "NGOAI")
    db.commit()

    assert set(get_descendant_ids(db, tren.id)) == {tren.id, duoi.id, con_1.id, con_2.id, di_duong.id}
    assert set(get_descendant_ids(db, duoi.id)) == {duoi.id, con_1.id}
    assert get_descendant_ids(db, ngoai.id) == [ngoai.id]


def test_nt05_ngung_dung_kho_con_hang_hoac_con_phieu_nhap_bi_chan(db, world, client_as):
    from app.modules.product.model import Product
    from app.modules.stock.model import StockBalance

    client = _client(world, client_as)
    company = _company(db)
    con_hang = _warehouse(db, "CONHANG", uses_stock_ledger=True)
    con_nhap = _warehouse(db, "CONNHAP", uses_stock_ledger=True)
    het_hang = _warehouse(db, "HETHANG", uses_stock_ledger=True)
    product = Product(code="CPT0001", name="Chai", unit="Cái")
    db.add(product)
    db.flush()
    db.add(StockBalance(company_id=company.id, warehouse_id=con_hang.id, product_id=product.id, product_code=product.code,
                        qty=Decimal("5"), value=Decimal("10000")))
    db.add(StockBalance(company_id=company.id, warehouse_id=het_hang.id, product_id=product.id, product_code=product.code,
                        qty=Decimal("0"), value=Decimal("0")))
    _stock_doc(db, con_nhap.id, status=1)
    _stock_doc(db, het_hang.id, status=2, code="PN2612-00002")   # phiếu đã xác nhận không giữ chân
    db.commit()

    _error(client.patch(f"/api/warehouses/{con_hang.id}", json={"is_active": False}), "còn hàng")
    _error(client.patch(f"/api/warehouses/{con_nhap.id}", json={"is_active": False}), "phiếu kho nháp")
    res = client.patch(f"/api/warehouses/{het_hang.id}", json={"is_active": False})
    assert res.status_code == 200, res.text
    assert res.json()["data"]["is_active"] is False


def test_nt05b_dong_csv_ngung_cung_luat_con_hang_con_phieu_nhap(db, world, client_as):
    """A1 chốt 25/12: dòng CSV *Hành động = ngừng* trước đây tắt kho thẳng. Nay qua đúng hai luật của nút sửa: kho còn hàng, còn
    phiếu nháp thì báo lỗi dòng, kho vẫn đang dùng; kho hết hàng thì tắt như cũ. Dòng khác trong tệp vẫn chạy."""
    from app.modules.catalog.model import Warehouse
    from app.modules.product.model import Product
    from app.modules.stock.model import StockBalance

    actor = world.actor(ACTOR)
    actor.grant("warehouse", "all", actions=("read", "create", "write", "delete", "import"))
    client = client_as(actor)
    company = _company(db)
    con_hang = _warehouse(db, "CSVHANG", uses_stock_ledger=True)
    con_nhap = _warehouse(db, "CSVNHAP", uses_stock_ledger=True)
    _warehouse(db, "CSVHET", uses_stock_ledger=True)
    product = Product(code="CPT0002", name="Chai", unit="Cái")
    db.add(product)
    db.flush()
    db.add(StockBalance(company_id=company.id, warehouse_id=con_hang.id, product_id=product.id, product_code=product.code,
                        qty=Decimal("5"), value=Decimal("10000")))
    _stock_doc(db, con_nhap.id, status=1, code="PN2612-00009")
    db.commit()
    csv_bytes = "Mã,Tên kho,Hành động\nCSVHANG,,ngừng\nCSVNHAP,,ngừng\nCSVHET,Hết hàng đổi tên,ngừng\n".encode("utf-8")
    res = client.post("/api/warehouses/import/csv", files={"file": ("kho.csv", csv_bytes, "text/csv")})
    assert res.status_code in (200, 400), res.text
    text = res.text
    assert "CSVHANG" in text and "còn hàng" in text and "CSVNHAP" in text and "phiếu kho nháp" in text, text
    db.expire_all()
    rows = {w.code: w.is_active for w in db.query(Warehouse).filter(Warehouse.code.in_(("CSVHANG", "CSVNHAP", "CSVHET")))}
    assert rows == {"CSVHANG": True, "CSVNHAP": True, "CSVHET": False}


def test_nt05c_ngung_kho_vat_ly_qua_csv_hay_patch_cu_thi_ngan_ngung_theo(db, world, client_as):  # noqa: F811
    """A1 chốt 25/12: ngưng kho vật lý ở đường cũ (dòng CSV *ngừng*, PATCH /api/warehouses) thì các ngăn ngưng theo, như màn
    Danh mục kho (/api/stock/sites). Kho vật lý khác trong tệp không đụng tới."""
    from app.core.stock_codes import WarehouseLevel
    from app.modules.catalog.model import Warehouse

    actor = world.actor(ACTOR)
    actor.grant("warehouse", "all", actions=("read", "create", "write", "delete", "import"))
    client = client_as(actor)
    site_csv = _warehouse(db, "VLCSV", level=int(WarehouseLevel.SITE), warehouse_type=1)
    site_api = _warehouse(db, "VLAPI", level=int(WarehouseLevel.SITE), warehouse_type=1)
    keep = _warehouse(db, "VLGIU", level=int(WarehouseLevel.SITE), warehouse_type=1)
    for site in (site_csv, site_api, keep):
        for n in (1, 2):
            _warehouse(db, f"{site.code}{n}", level=int(WarehouseLevel.SUB), parent_id=site.id, uses_stock_ledger=True)
    db.commit()
    res = client.post("/api/warehouses/import/csv",
                      files={"file": ("kho.csv", "Mã,Tên kho,Hành động\nVLCSV,,ngừng\n".encode("utf-8"), "text/csv")})
    assert res.status_code == 200, res.text
    res = client.patch(f"/api/warehouses/{site_api.id}", json={"is_active": False})
    assert res.status_code == 200, res.text
    db.expire_all()
    active = {w.code: w.is_active for w in db.query(Warehouse).filter(Warehouse.code.like("VL%"))}
    assert active == {"VLCSV": False, "VLCSV1": False, "VLCSV2": False, "VLAPI": False, "VLAPI1": False, "VLAPI2": False,
                      "VLGIU": True, "VLGIU1": True, "VLGIU2": True}


def test_nt06_kho_trung_chuyen_va_kho_tong_khong_chon_duoc_khi_mua_hang(db):
    from app.modules.catalog.warehouse_rules import is_purchasing_warehouse

    #  Kho cũ chưa xếp (cấp 2 mặc định, không cha): luật chuyển tiếp giữ như trước bao-CR-810 phần A.
    assert is_purchasing_warehouse(_warehouse(db, "CTY", warehouse_type=1))
    assert is_purchasing_warehouse(_warehouse(db, "GC", warehouse_type=2))
    assert is_purchasing_warehouse(_warehouse(db, "CU"))                      # kho chưa phân loại vẫn chọn được như cũ
    assert not is_purchasing_warehouse(_warehouse(db, "DD", warehouse_type=4))
    assert not is_purchasing_warehouse(_warehouse(db, "TONG", warehouse_type=1, is_group=True))
    #  Mô hình ba cấp (N2 của bản rà bước 1): chỉ kho vật lý thường; không Kho cảng, không kho tổng, không kho con.
    assert is_purchasing_warehouse(_warehouse(db, "NM", warehouse_type=1, level=1, is_group=True))
    assert not is_purchasing_warehouse(_warehouse(db, "CANG", warehouse_type=5, level=1, is_group=True))
    assert not is_purchasing_warehouse(_warehouse(db, "KT", level=0, is_group=True))
    assert not is_purchasing_warehouse(_warehouse(db, "NM1", warehouse_type=1, sub_kind=1), parent_level=1)
    assert not is_purchasing_warehouse(_warehouse(db, "VC1", warehouse_type=4), parent_level=1)   # VANCHUYEN1: loại 0
    assert is_purchasing_warehouse(_warehouse(db, "NL", warehouse_type=1), parent_level=2)        # con của kho tổng cũ chưa xếp


def test_nt91_kho_da_co_phieu_khong_thanh_kho_tong_va_khong_tat_so_moi_khi_co_dong_so(db, world, client_as):
    from app.modules.product.model import Product
    from app.modules.catalog.model import Unit
    from app.modules.stock.model import StockDocLine, StockLedger

    client = _client(world, client_as)
    company = _company(db)
    kho = _warehouse(db, "K1", uses_stock_ledger=True)
    kho_nhan = _warehouse(db, "K2", uses_stock_ledger=True)
    doc = _stock_doc(db, kho.id, status=2)
    doc.to_warehouse_id = kho_nhan.id          # kho nhận của phiếu chuyển cũng tính là đã có phiếu
    product = Product(code="CPT0001", name="Chai", unit="Cái")
    unit = Unit(code="DVT01", name="Cái")
    db.add_all([product, unit])
    db.flush()
    line = StockDocLine(doc_id=doc.id, product_id=product.id, product_code=product.code, unit_id=unit.id, qty=Decimal("1"))
    db.add(line)
    db.flush()
    db.add(StockLedger(doc_id=doc.id, doc_line_id=line.id, doc_type=1, doc_date=doc.doc_date, posted_at=doc.created_at,
                       company_id=company.id, warehouse_id=kho.id, product_id=product.id, qty=Decimal("1")))
    db.commit()

    #  bao-CR-810 phần A: cờ gửi lên bị bỏ qua nên kho đã có phiếu không thể thành kho gom hay tắt sổ qua API.
    for target in (kho, kho_nhan):
        res = client.patch(f"/api/warehouses/{target.id}", json={"is_group": True, "uses_stock_ledger": False})
        assert res.status_code == 200, res.text
        assert (res.json()["data"]["is_group"], res.json()["data"]["uses_stock_ledger"]) == (False, True)
    res = client.delete(f"/api/warehouses/{kho.id}")
    assert res.status_code == 400 and "phiếu kho" in res.json()["error"]["message"], res.text


def test_cot_chu_moi_cua_kho_co_tran_do_dai_o_schema():
    from app.modules.catalog.schema import WarehouseCreate, WarehouseUpdate

    for field, limit in (("misa_code", 50), ("contact_name", 100), ("contact_phone", 30), ("note", 500)):
        with pytest.raises(ValidationError):
            WarehouseCreate(code="KHO1", name="Kho", **{field: "x" * (limit + 1)})
        with pytest.raises(ValidationError):
            WarehouseUpdate(**{field: "x" * (limit + 1)})
        assert getattr(WarehouseCreate(code="KHO1", name="Kho", **{field: "x" * limit}), field) == "x" * limit


# ── Nhóm B: loại nhập xuất, bộ mã ────────────────────────────────────────────────────────────────────

def test_nt07_nap_du_37_loai_nhap_xuat_chu_tieng_viet_dung_va_chay_lai_khong_chen_trung(db):
    from app.core.stock_codes import StockDocType
    from app.modules.stock.model import StockReason
    from app.modules.stock.reason_seed import SYSTEM_REASONS, ensure_stock_reasons

    assert ensure_stock_reasons(db) == 38      # 37 loại gốc + CHUYEN_HUY (phase-02 mục 11.3, 15/12/2026)
    db.commit()
    assert ensure_stock_reasons(db) == 0

    rows = {r.code: r for r in db.query(StockReason).all()}
    assert len(rows) == 38 == len(SYSTEM_REASONS)
    assert all(r.is_system for r in rows.values())
    by_type = {t: sum(1 for r in rows.values() if r.doc_type == int(t)) for t in StockDocType}
    assert by_type == {StockDocType.RECEIPT: 13, StockDocType.ISSUE: 12, StockDocType.TRANSFER: 8, StockDocType.ADJUSTMENT: 5}
    assert rows["NHAP_DAU"].name == "Nhập tồn ban đầu" and rows["NHAP_DAU"].report_group == 1
    assert rows["XUAT_HAO"].name == "Xuất hao hụt, đổ bỏ" and rows["XUAT_HAO"].is_loss
    assert {c for c, r in rows.items() if r.is_zero_cost} == {"NHAP_TANG", "NHAP_TP_CK", "NHAP_MAU"}
    assert {c for c, r in rows.items() if r.is_loss} == {"XUAT_HAO", "XUAT_HUY", "DC_THIEU"}
    assert rows["NHAP_MUA"].needs_source and not rows["NHAP_KHAC"].needs_source
    #  Loại của đợt sau nạp sẵn nhưng để ngưng dùng.
    assert {c for c, r in rows.items() if not r.is_active} == {
        "NHAP_TP_CT", "NHAP_TP_CK", "NHAP_MAU", "NHAP_THU_HOI", "NHAP_PHOI", "XUAT_PHOI", "CHUYEN_THU_HOI", "DC_DOI_CHIEU",
        "DC_THIEU"}


def test_loai_nhap_xuat_da_sua_tren_man_khong_bi_ghi_de_khi_khoi_dong_lai(db):
    from app.modules.stock.model import StockReason
    from app.modules.stock.reason_seed import ensure_stock_reasons

    ensure_stock_reasons(db)
    row = db.query(StockReason).filter(StockReason.code == "XUAT_KHAC").one()
    row.name, row.is_active = "Xuất khác (phòng đổi tên)", False
    db.commit()

    assert ensure_stock_reasons(db) == 0
    db.expire_all()
    assert (row.name, row.is_active) == ("Xuất khác (phòng đổi tên)", False)


def test_bo_ma_kho_da_dang_ky_va_tinh_trang_hang_du_bon_so():
    import app.core.code_sets  # noqa: F401
    from app.core import status_catalog
    from app.core.product_codes import StockCondition

    sets = status_catalog.all_sets()
    for name in ("warehouse_type", "stock_doc_type", "stock_doc_status", "stock_owner", "stock_source_type",
                 "stock_report_group", "stock_period_status", "stock_condition"):
        assert name in sets, name
    assert [int(c) for c in StockCondition] == [1, 2, 3, 4]
    assert sets["stock_condition"].labels == {"1": "Dùng được", "2": "Lỗi", "3": "Thu hồi", "4": "Chờ kiểm"}
    assert sets["warehouse_type"].labels["4"] == "Đang vận chuyển"
    #  bao-CR-810 phần A (N6): hai bộ mã mới và loại Kho cảng.
    assert sets["warehouse_type"].labels["5"] == "Kho cảng"
    assert sets["warehouse_level"].labels == {"0": "Kho tổng", "1": "Kho vật lý", "2": "Ngăn"}
    assert set(sets["sub_warehouse_kind"].labels) == {"0", "1", "2", "3", "4", "5"}
    assert sets["sub_warehouse_kind"].labels["4"] == "Giữ hộ"


def test_mau_kho_con_va_luat_so_theo_loai_khop_plan():
    """Plan bản 0.4 mục 2.3 (bảng năm loại) và mục 2.4 (mẫu kho con)."""
    from app.core.stock_codes import (SUB_CODE_SUFFIX, SUB_KIND_COUNTED, SUB_KIND_USABLE, SUB_KIND_VALUED, SUB_TEMPLATES,
                                      SubWarehouseKind as K, WarehouseType as T)

    def names(wtype):
        return [(n, int(k)) for n, k in SUB_TEMPLATES[int(wtype)]]

    #  Plan 261216 rút gọn kho con mục 2.2: mỗi mẫu đúng một ngăn Dùng được, không còn Chờ kiểm; loại 5 hiện là *Chờ hủy* (bản phác
    #  duyệt 16/12/2026).
    assert names(T.COMPANY) == [("Dùng được", 1), ("Lỗi", 3), ("Chờ hủy", 5)]
    assert names(T.PROCESSOR) == [("Dùng được", 1), ("Lỗi", 3), ("Chờ hủy", 5), ("Giữ hộ", 4)]
    assert names(T.TRADING) == [("Dùng được", 1), ("Hàng khách trả lỗi", 3), ("Chờ hủy", 5)]
    assert set(SUB_TEMPLATES) == {1, 2, 3}
    assert SUB_KIND_COUNTED == {int(K.USABLE), int(K.PENDING_QC), int(K.DEFECT)}
    assert SUB_KIND_VALUED == {int(K.USABLE), int(K.PENDING_QC), int(K.DEFECT), int(K.SCRAP)}
    assert SUB_KIND_USABLE == {int(K.USABLE)}
    assert {k: v for k, v in SUB_CODE_SUFFIX.items() if v} == {K.PENDING_QC: "Q", K.DEFECT: "L", K.SCRAP: "H", K.HELD: "G"}


def test_schema_kho_vat_ly_tu_choi_email_sai_va_loai_he_thong():
    from app.modules.stock.warehouse_schema import SiteCreate

    with pytest.raises(ValidationError):
        SiteCreate(code="NM", name="Nhà máy", warehouse_type=1, contact_email="khong-phai-email")
    for wtype in (0, 4, 5):
        with pytest.raises(ValidationError):
            SiteCreate(code="NM", name="Nhà máy", warehouse_type=wtype)
    assert SiteCreate(code="NM", name="Nhà máy", warehouse_type=1, contact_email="").contact_email == ""


# ── Khóa của bảng tồn ────────────────────────────────────────────────────────────────────────────────

def _balance(db, company_id, warehouse_id, product_id, **over):
    from app.modules.stock.model import StockBalance

    row = StockBalance(company_id=company_id, warehouse_id=warehouse_id, product_id=product_id, **over)
    db.add(row)
    return row


def test_dong_ton_khong_trung_khi_thuong_hieu_va_lo_de_trong(db):
    from app.modules.product.model import Product, ProductBrand

    company = _company(db)
    kho = _warehouse(db, "K1")
    product = Product(code="CPT0001", name="Chai", unit="Cái")
    brand = ProductBrand(code="DEGO", name="DEGO")
    db.add_all([product, brand])
    db.flush()
    _balance(db, company.id, kho.id, product.id)
    _balance(db, company.id, kho.id, product.id, brand_id=brand.id)      # khác thương hiệu: dòng tồn khác
    _balance(db, company.id, kho.id, product.id, condition=2)             # khác tình trạng: dòng tồn khác
    db.commit()

    _balance(db, company.id, kho.id, product.id)                          # trùng cả tám thông tin, thương hiệu và lô đều trống
    with pytest.raises(IntegrityError):
        db.commit()
    db.rollback()


def test_ton_va_gia_tri_ton_khong_duoc_am(db):
    from app.modules.product.model import Product

    company = _company(db)
    kho = _warehouse(db, "K1")
    product = Product(code="CPT0001", name="Chai", unit="Cái")
    db.add(product)
    db.flush()

    _balance(db, company.id, kho.id, product.id, qty=Decimal("-1"))
    blocked = (IntegrityError, OperationalError)      # SQLite báo IntegrityError, MySQL báo OperationalError 3819
    with pytest.raises(blocked, match="ck_tab_stock_balance_qty_nonneg"):
        db.commit()
    db.rollback()
    _balance(db, company.id, kho.id, product.id, qty=Decimal("1"), value=Decimal("-0.01"))
    with pytest.raises(blocked, match="ck_tab_stock_balance_value_nonneg"):
        db.commit()
    db.rollback()


# ── Bù danh mục sản phẩm trước khi nạp tồn (07 mục 7) ────────────────────────────────────────────────

def test_bu_don_vi_chi_dien_ma_dang_trong_va_khai_ma_thieu_theo_nhom_cua_dau_ma(db):
    from app.modules.catalog.model import Unit
    from app.modules.product.model import Product
    from app.modules.stock.product_fill import SheetItem, apply_fill, plan_fill

    db.add_all([
        Unit(code="DVT01", name="Cái"),
        Product(code="CPT0001", name="Chai 1", unit="", item_group="Chai"),
        Product(code="CPT0002", name="Chai 2", unit="Kg", item_group="Chai"),     # đã có đơn vị: không đụng
        Product(code="NHD0001", name="Nhãn 1", unit="", item_group="Nhãn"),
    ])
    db.commit()
    items = [
        SheetItem("CPT0001", "Chai 1", "cái"),          # so đơn vị không phân biệt hoa thường
        SheetItem("CPT0002", "Chai 2", "Cái"),
        SheetItem("NHD0001", "Nhãn 1", "Cuộn"),         # đơn vị chưa có trong danh mục: không điền, chỉ báo
        SheetItem("CPT0003", "Chai 3 mới", "Cái"),      # mã thiếu, đang có tồn: khai, nhóm theo đầu mã CPT
        SheetItem("NHD0009", "Nhãn chưa có tồn", "Cái"),
        SheetItem("Mã VTBB", "Dòng tiêu đề lọt vào", "ĐVT"),
        SheetItem("XYZ0001", "", "Cái"),                # thiếu tên: bỏ qua
    ]

    plan = plan_fill(db, items, create_codes={"CPT0003", "Mã VTBB", "XYZ0001"})

    assert [(p.code, u) for p, u in plan.unit_updates] == [("CPT0001", "Cái")]
    assert plan.new_products == [{"code": "CPT0003", "name": "Chai 3 mới", "unit": "Cái", "item_group": "Chai"}]
    assert dict(plan.unknown_units) == {"Cuộn": 1, "ĐVT": 1}
    assert sorted(plan.skipped_codes) == ["Mã VTBB", "XYZ0001"]

    apply_fill(db, plan)
    db.commit()
    rows = {p.code: p for p in db.query(Product).all()}
    assert rows["CPT0001"].unit == "Cái" and rows["CPT0002"].unit == "Kg" and rows["NHD0001"].unit == ""
    assert rows["CPT0003"].item_group == "Chai" and rows["CPT0003"].is_active
    assert "NHD0009" not in rows
    #  Chạy lại: không còn gì để bù.
    again = plan_fill(db, items, create_codes={"CPT0003"})
    assert not again.unit_updates and not again.new_products
