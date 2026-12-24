"""bao-CR-810 — nạp tồn ban đầu (`app/modules/stock/opening_import.py`): tìm kho, kho hàng lỗi, thương hiệu trống về DEGO, công ty,
giá gợi ý, dòng không nạp, chạy lại không trùng, bù danh mục kho. Luật ở tệp 07 mục 2 và mục 7 của thiết kế Kho."""
from datetime import date
from decimal import Decimal as D

import pytest

from kho_factory import build_stock_env, post

AS_OF = date(2026, 12, 1)


@pytest.fixture
def env(db):
    env = build_stock_env(db)
    env.kho.misa_code = "KHO NCC_HÀ LONG"
    db.commit()
    return env


def _row(env, wh="Hà Long", brand="IDA", code="CHT9001", qty="10", condition=1, source="TỒN KHO dòng 5"):
    from app.modules.stock.opening_import import OpeningRow
    return OpeningRow(source, wh, brand, code, D(qty), condition, date(2026, 6, 1))


def test_tim_kho_theo_ma_ten_ma_ke_toan_ten_khac_va_kho_hang_loi(env):
    from app.modules.stock.opening_import import plan_opening

    rows = [_row(env, wh="KHO NCC_HÀ LONG"), _row(env, wh="kho hà long", code="NHD9001"), _row(env, wh="XL_Hà Long", qty="3"),
            _row(env, wh="Kho cũ có tên khác", qty="2"), _row(env, wh="Không có kho này"), _row(env, wh="Kho cũ chưa bật sổ"),
            _row(env, wh="Kho tổng")]
    plan = plan_opening(env.db, rows, default_company_id=env.company.id, aliases={"Kho cũ có tên khác": "HL"},
                        suggest_price=False)
    lines = plan.docs[(env.kho.id, env.company.id)]
    assert [(ln["qty"], ln["condition"]) for ln in lines] == [(D("10"), 1), (D("10"), 1), (D("3"), 2), (D("2"), 1)]
    assert [reason.split("\"")[0] for _, reason in plan.errors] == [
        "không tìm ra kho ", "kho ", "kho "]
    assert "chưa bật sổ kho sản xuất" in plan.errors[1][1] and "là kho tổng" in plan.errors[2][1]


def test_thuong_hieu_trong_ve_dego_cong_ty_theo_thuong_hieu_roi_mac_dinh(env):
    from app.modules.stock.opening_import import plan_opening

    rows = [_row(env, brand=""), _row(env, brand="aba"), _row(env, brand="Bamboo")]
    plan = plan_opening(env.db, rows, default_company_id=None, brand_companies={"DEGO": env.company.id}, suggest_price=False)
    assert plan.new_brands == {"DEGO": "DEGO", "BAMBOO": "Bamboo"}          # ABA đã có (so không phân biệt hoa thường)
    by_company = {company: [ln["brand_key"] for ln in lines] for (_, company), lines in plan.docs.items()}
    assert by_company == {env.company.id: ["DEGO"], env.company_b.id: ["ABA"]}   # ABA về công ty mặc định của thương hiệu
    assert plan.errors and "không xác định được công ty" in plan.errors[0][1]    # Bamboo: chưa có công ty nào


def test_dong_khong_nap_so_luong_am_ma_chua_co_ma_chua_co_don_vi(env):
    from app.modules.product.model import Product
    from app.modules.stock.opening_import import plan_opening

    env.db.add(Product(code="CHUADVT1", name="Mã chưa đơn vị", unit=""))
    env.db.commit()
    rows = [_row(env, qty="-4"), _row(env, qty="0"), _row(env, code="KHONGCO1"), _row(env, code="CHUADVT1")]
    plan = plan_opening(env.db, rows, default_company_id=env.company.id, suggest_price=False)
    assert not plan.docs
    assert [r for _, r in plan.errors] == ["số lượng âm hoặc bằng 0", "số lượng bằng 0", "mã KHONGCO1 chưa có trên ERP",
                                           "mã CHUADVT1 chưa có đơn vị tồn; chọn đơn vị ở màn Sản phẩm"]


def test_gia_goi_y_lay_gia_mua_gan_nhat_da_quy_doi_ty_gia_cua_dong(env):
    """Dòng đơn mua hàng có tiền tệ, tỷ giá riêng (thành tiền quy đổi = thành tiền × tỷ giá dòng): lấy tỷ giá của dòng."""
    from app.modules.purchase_order.model import POItem, PurchaseOrder
    from app.modules.stock.opening_import import plan_opening

    cu = PurchaseOrder(code="DMH1", status="approved", order_date=date(2026, 1, 1), exchange_rate=1)
    moi = PurchaseOrder(code="DMH2", status="approved", order_date=date(2026, 5, 1))
    huy = PurchaseOrder(code="DMH3", status="cancelled", order_date=date(2026, 9, 1), exchange_rate=1)
    env.db.add_all([cu, moi, huy])
    env.db.flush()
    env.db.add_all([POItem(po_id=cu.id, product_code="CHT9001", product_name="x", price=D("1500")),
                    POItem(po_id=moi.id, product_code="CHT9001", product_name="x", price=D("0.08"), exchange_rate=25000),
                    POItem(po_id=huy.id, product_code="CHT9001", product_name="x", price=D("9999"))])
    env.db.commit()
    plan = plan_opening(env.db, [_row(env), _row(env, code="NHD9001")], default_company_id=env.company.id)
    prices = [ln["unit_cost"] for ln in plan.docs[(env.kho.id, env.company.id)]]
    assert prices == [D("2000.0000"), None] and plan.price_sources == {"giá mua gần nhất": 1, "chưa có giá": 1}


def test_ghi_phieu_nhap_chay_lai_thay_nhap_bo_qua_khi_da_xac_nhan(env):
    from app.modules.stock.model import StockDoc, StockDocLine
    from app.modules.stock.opening_import import apply_opening, plan_opening

    def run(rows):
        plan = plan_opening(env.db, rows, default_company_id=env.company.id, brand_companies={"DEGO": env.company.id},
                            suggest_price=False)
        return apply_opening(env.db, plan, as_of=AS_OF, brand_companies={"DEGO": env.company.id})

    first = run([_row(env, brand=""), _row(env, code="NHD9001", qty="5", condition=2)])
    assert first["tạo"] == 1
    doc = env.db.query(StockDoc).one()
    assert (doc.status, doc.doc_date, doc.doc_no) == (1, AS_OF, None)
    lines = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no).all()
    assert [(D(str(ln.qty)), ln.condition, ln.aged_from) for ln in lines] == [(D("10"), 1, date(2026, 6, 1)),
                                                                             (D("5"), 2, date(2026, 6, 1))]

    second = run([_row(env, qty="12")])
    assert second == {"tạo": 1, "thay phiếu nháp": 1, "bỏ qua vì đã xác nhận": 0, "số phiếu": second["số phiếu"]}
    doc = env.db.query(StockDoc).one()
    assert post(env, doc).posted
    third = run([_row(env, qty="99")])
    assert third["bỏ qua vì đã xác nhận"] == 1 and env.db.query(StockDoc).count() == 1


def test_bu_danh_muc_kho_tao_kho_con_nha_may_va_bat_so_moi(env):
    from app.modules.catalog.model import Warehouse
    from app.modules.stock.opening_import import prepare_warehouses

    nha_may = Warehouse(code="DCT", name="Dego Cần Thơ")
    env.db.add(nha_may)
    env.kho.uses_stock_ledger = False
    env.kho.warehouse_type = 0
    env.db.commit()
    catalog = [("VTBB_DEGO", "KHO VTBB_DEGO CT", "Kho VTBB của nhà máy Dego Cần Thơ"),
               ("Hà Long", "KHO NCC_HÀ LONG", "Kho của NCC Hà Long"), ("XL_Hà Long", "KHO NCCXL_HL", "Kho lỗi"),
               ("Dubai", "KHO NCC_DUBAI", "Kho của NCC Dubai")]
    report = prepare_warehouses(env.db, catalog, {"Hà Long", "VTBB_DEGO", "XL_Hà Long"}, factory_group="Dego Cần Thơ")
    env.db.commit()
    vtbb = env.db.query(Warehouse).filter(Warehouse.code == "VTBBDEGO").one()   # bao-CR-810: mã viết liền
    env.db.refresh(nha_may)
    env.db.refresh(env.kho)
    assert report["tạo kho"] == ["VTBB_DEGO"] and report["không khớp"] == ["Dubai"]
    assert (vtbb.parent_id, vtbb.warehouse_type, vtbb.uses_stock_ledger, nha_may.is_group) == (nha_may.id, 1, True, True)
    assert (env.kho.warehouse_type, env.kho.uses_stock_ledger) == (2, True)
    assert env.db.query(Warehouse).filter(Warehouse.code.like("XL%")).count() == 0      # không tạo kho hàng lỗi riêng
