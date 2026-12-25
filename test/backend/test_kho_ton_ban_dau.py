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
    assert [r for _, r in plan.errors] == ["mã KHONGCO1 chưa có trên ERP",
                                           "mã CHUADVT1 chưa có đơn vị tồn; chọn đơn vị ở màn Sản phẩm"]
    #  Việc C (A1 chốt 25/12): chỉ số âm vào danh sách kiểm kê lại, giữ số trên tệp; số 0 chỉ đếm *bỏ qua vì số 0*.
    assert [(r.source, r.qty) for r in plan.recount] == [("TỒN KHO dòng 5", D("-4"))]
    assert plan.zero_rows == 1 and plan.unit_errors == 1
    summary = plan.summary()
    assert summary["Dòng số âm cần kiểm kê lại"] == 1 and summary["Dòng bỏ qua vì số 0"] == 1
    assert summary["Dòng không nạp vì đơn vị"] == 1
    assert summary["Dòng không nạp vì lý do khác (kho, mã, công ty, lô, seri)"] == 1         # KHONGCO1
    assert summary["Dòng nạp được"] + len(plan.errors) + len(plan.recount) + plan.zero_rows == len(rows)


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


def test_bu_danh_muc_kho_khong_tao_kho_con_nha_may_va_bat_so_moi(env):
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
    #  Đối chiếu vòng 2 mục C1: không tạo kho con theo loại hàng; tên VTBB_DEGO trỏ về kho nhà máy.
    assert env.db.query(Warehouse).filter(Warehouse.code == "VTBBDEGO").count() == 0
    env.db.refresh(nha_may)
    env.db.refresh(env.kho)
    assert report["về kho nhà máy"] == ["VTBB_DEGO"] and report["không khớp"] == ["Dubai"]
    assert (nha_may.warehouse_type, nha_may.uses_stock_ledger, nha_may.is_group, nha_may.misa_code) == (
        1, True, False, "KHO VTBB_DEGO CT")
    assert (env.kho.warehouse_type, env.kho.uses_stock_ledger) == (2, True)
    assert env.db.query(Warehouse).filter(Warehouse.code.like("XL%")).count() == 0      # không tạo kho hàng lỗi riêng


# ── Việc C (A1 chốt 25/12): cột Đơn vị, giá theo đơn vị tồn ─────────────────────────────────────────────

@pytest.fixture
def units(env):
    from app.modules.catalog.model import Unit
    from app.modules.product.model import Product

    made = {name: Unit(code=code, name=name, category=category, factor_to_base=factor) for code, name, category, factor in (
        ("KG", "Kg", 2, D(1000)), ("GRAM", "Gram", 2, D(1)), ("THUNG", "Thùng", 6, None))}
    env.db.add_all(made.values())
    env.db.commit()
    bot = Product(code="BOT0001", name="Bột", unit="Gram")
    env.db.add(bot)
    env.db.commit()
    assert bot.stock_unit_id == made["Gram"].id
    made["bot"] = bot
    return made


def _with_unit(env, code, qty, unit, source="TỒN KHO dòng 7"):
    from app.modules.stock.opening_import import OpeningRow
    return OpeningRow(source, "Hà Long", "IDA", code, D(qty), 1, date(2026, 6, 1), unit=unit)


def test_viec_c_cot_don_vi_doi_theo_he_so_chung_hoac_quy_cach_da_co(env, units):
    from kho_factory import receipt

    from app.modules.stock.opening_import import plan_opening

    receipt(env, 0, line={"entry_unit_id": units["Thùng"].id, "entry_qty": "1", "entry_factor": "24"})   # quy cách đã dùng
    rows = [_with_unit(env, "BOT0001", "2", "kg"),                     # hệ số chung: 2 Kg = 2000 Gram
            _with_unit(env, "CHT9001", "3", "Thùng"),                  # quy cách đã có: 3 Thùng × 24 = 72 Cái
            _with_unit(env, "CHT9001", "5", "Cái"),                    # trùng đơn vị tồn: dùng thẳng
            _with_unit(env, "NHD9001", "1", "Thùng"),                  # chưa có quy cách: không nạp
            _with_unit(env, "CHT9001", "1", "Lít")]                    # đơn vị không có trong danh mục
    plan = plan_opening(env.db, rows, default_company_id=env.company.id, suggest_price=False)
    lines = plan.docs[(env.kho.id, env.company.id)]
    assert [(ln["qty"], ln.get("entry_qty"), ln.get("entry_factor")) for ln in lines] == [
        (D("2000.000"), D("2"), D("1000")), (D("72.000"), D("3"), D("24")), (D("5"), None, None)]
    assert plan.unit_errors == 2
    reasons = [r for _, r in plan.errors]
    assert "mã NHD9001: đơn vị trên tệp Thùng khác đơn vị tồn" in reasons[0] and "Lít" in reasons[1]


def test_viec_c_ghi_phieu_giu_so_kien_va_quy_cach(env, units):
    from app.modules.stock.model import StockDocLine
    from app.modules.stock.opening_import import apply_opening, plan_opening

    plan = plan_opening(env.db, [_with_unit(env, "BOT0001", "2", "Kg")], default_company_id=env.company.id,
                        suggest_price=False)
    apply_opening(env.db, plan, as_of=AS_OF)
    line = env.db.query(StockDocLine).one()
    assert (D(str(line.qty)), line.entry_unit_id, D(str(line.entry_qty)), D(str(line.entry_factor))) == (
        D("2000"), units["Kg"].id, D("2"), D("1000"))


def test_viec_c_gia_goi_y_chi_dong_dung_don_vi_ton_hoac_doi_he_so_chung(env, units):
    """Dòng ĐMH ghi Thùng (mới nhất) không dùng làm giá Cái; dòng Kg đổi ra giá một Gram; mã chỉ mua bằng Thùng: chưa có giá."""
    from app.modules.purchase_order.model import POItem, PurchaseOrder
    from app.modules.stock.opening_import import PRICE_CONVERTED, PRICE_DIRECT, PRICE_NONE, plan_opening

    cu = PurchaseOrder(code="DMH1", status="approved", order_date=date(2026, 1, 1), exchange_rate=1)
    moi = PurchaseOrder(code="DMH2", status="approved", order_date=date(2026, 5, 1), exchange_rate=1)
    env.db.add_all([cu, moi])
    env.db.flush()
    env.db.add_all([POItem(po_id=cu.id, product_code="CHT9001", product_name="x", unit="Cái", price=D("1500")),
                    POItem(po_id=moi.id, product_code="CHT9001", product_name="x", unit="Thùng", price=D("36000")),
                    POItem(po_id=moi.id, product_code="BOT0001", product_name="x", unit="Kg", price=D("100000")),
                    POItem(po_id=moi.id, product_code="NHD9001", product_name="x", unit="Thùng", price=D("50000"))])
    env.db.commit()
    rows = [_row(env), _row(env, code="BOT0001"), _row(env, code="NHD9001")]
    plan = plan_opening(env.db, rows, default_company_id=env.company.id)
    assert [ln["unit_cost"] for ln in plan.docs[(env.kho.id, env.company.id)]] == [D("1500.0000"), D("100.0000"), None]
    assert plan.price_sources == {PRICE_DIRECT: 1, PRICE_CONVERTED: 1, PRICE_NONE: 1}
