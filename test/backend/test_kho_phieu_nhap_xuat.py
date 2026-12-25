"""bao-CR-810 — Kho sản xuất, bước L3: xác nhận phiếu nhập, phiếu xuất; luật chặn và cảnh báo; phiếu điều chỉnh, phiếu hủy.

Tình huống ở `doc/erp/kho/tai-lieu-ky-thuat/03-nghiem-thu.md` nhóm B (NT-08, NT-09), C, D, F, I và NT-02, NT-03 của nhóm A.
"""
from decimal import Decimal as D

import pytest
from fastapi import HTTPException

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import (CHECKER, MAKER, assert_balance_matches_ledger, balance, build_stock_env, cancel, days_ago, issue,
                         ledger_rows, make_doc, post, receipt)


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _messages(result) -> str:
    return " | ".join(i.message for i in result.errors)


def _blocked(env, doc, fragment: str, **kw):
    result = post(env, doc, **kw)
    assert not result.posted and fragment in _messages(result), _messages(result)
    env.db.refresh(doc)
    assert doc.status == 1 and doc.doc_no is None
    return result


# ── Kho, loại nhập xuất, đầu phiếu ───────────────────────────────────────────────────────────────────

def test_nt02_nt03_kho_chua_bat_so_moi_va_kho_tong_bi_chan_khi_xac_nhan(env):
    _blocked(env, make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "unit_cost": "1"}], warehouse_id=env.kho_cu.id),
             "chưa bật sổ kho sản xuất")
    _blocked(env, make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "unit_cost": "1"}], warehouse_id=env.kho_tong.id), "là kho tổng")
    env.kho.is_active = False
    env.db.commit()
    _blocked(env, make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "unit_cost": "1"}]), "đang ngưng dùng")


def test_nt08_nt09_nt11_loai_nhap_xuat_sai_loai_phieu_thieu_chung_tu_goc_hoac_chua_chon(env):
    _blocked(env, make_doc(env, 1, "XUAT_KHAC", [{"qty": "1", "unit_cost": "1"}]), "không dùng cho loại phiếu này")
    _blocked(env, make_doc(env, 1, "NHAP_MUA", [{"qty": "1", "unit_cost": "1"}]), "bắt buộc có chứng từ gốc")
    _blocked(env, make_doc(env, 1, None, [{"qty": "1", "unit_cost": "1"}]), "chưa chọn loại nhập xuất")
    _blocked(env, make_doc(env, 1, "NHAP_MAU", [{"qty": "1"}]), "đang ngưng dùng")          # loại của đợt sau
    _blocked(env, make_doc(env, 1, "NHAP_KHAC", []), "chưa có dòng nào")
    _blocked(env, make_doc(env, 1, "NHAP_KHAC", [{"qty": "0"}]), "phải lớn hơn 0")
    #  Chứng từ gốc gõ bằng chữ cũng được (phần đơn sản xuất, sự cố chưa có trên ERP).
    doc = make_doc(env, 1, "NHAP_TP", [{"qty": "1", "unit_cost": "1"}], source_type=2, source_code="DH-001")
    assert post(env, doc).posted


def test_don_vi_cua_ma_doi_sau_khi_lap_phieu_thi_phai_luu_lai(env):
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "unit_cost": "1"}])
    env.chai.unit = "Cuộn"
    env.db.commit()
    _blocked(env, doc, "Đơn vị tính của mã CHT9001 đã đổi")
    env.chai.unit = ""
    env.db.commit()
    _blocked(env, doc, "chưa có đơn vị tính")


def test_thang_da_chot_so_thi_khong_xac_nhan_duoc(env):
    from app.modules.stock.model import StockPeriod

    ngay = days_ago(40)
    env.db.add(StockPeriod(warehouse_id=env.kho.id, period=f"{ngay:%Y%m}", status=2))
    env.db.commit()
    _blocked(env, make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "unit_cost": "1"}], doc_date=ngay), "đã chốt sổ")


# ── Nhóm C: phiếu nhập ───────────────────────────────────────────────────────────────────────────────

def test_nt14_nhap_khong_go_gia_co_canh_bao_van_xac_nhan_duoc(env):
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "100"}])
    chua_doc = post(env, doc, ack=False)
    assert not chua_doc.posted and [w.rule for w in chua_doc.warnings] == [13]
    assert post(env, doc, ack=True).posted
    assert ledger_rows(env, doc) == [(D("100"), D("0"))] and balance(env)[:2] == (D("100"), D("0"))


def test_nt15_nhap_cho_tang_co_go_gia_van_ghi_tien_0(env):
    doc = receipt(env, 10, 5000, reason="NHAP_TANG")
    assert ledger_rows(env, doc) == [(D("10"), D("0"))] and balance(env)[:2] == (D("10"), D("0"))


def test_nt16_nhap_cho_kiem_khong_lam_doi_ton_dung_duoc(env):
    receipt(env, 3000, 1000, line={"condition": 4})
    assert balance(env, condition=4)[0] == D("3000") and balance(env)[0] == D("0")


def test_nt17_hang_cua_khach_chi_theo_doi_so_luong_gia_tri_0(env):
    doc = receipt(env, 200, 9000, line={"owner_type": 2})
    assert ledger_rows(env, doc) == [(D("200"), D("0"))]
    assert balance(env, owner_type=2)[:2] == (D("200"), D("0")) and balance(env)[0] == D("0")
    #  Xuất hàng của khách: trừ đúng dòng tồn của khách, tiền 0.
    xuat, result = issue(env, 50, line={"owner_type": 2})
    assert result.posted and ledger_rows(env, xuat) == [(D("-50"), D("0"))]


def test_nt92_moi_kho_va_cong_ty_chi_mot_phieu_nhap_ton_ban_dau(env):
    receipt(env, 100, 1000, reason="NHAP_DAU")
    _blocked(env, make_doc(env, 1, "NHAP_DAU", [{"qty": "5", "unit_cost": "1"}]), "đã có phiếu nhập tồn ban đầu")
    #  Kho khác, hoặc công ty khác ở cùng kho, vẫn nhập tồn ban đầu được.
    assert post(env, make_doc(env, 1, "NHAP_DAU", [{"qty": "5", "unit_cost": "1"}], warehouse_id=env.kho_2.id)).posted
    assert post(env, make_doc(env, 1, "NHAP_DAU", [{"qty": "5", "unit_cost": "1", "brand_id": env.aba.id}],
                              company_id=env.company_b.id)).posted


def test_nt93_don_vi_giao_dich_20_cuon_he_so_5000(env):
    from app.modules.stock import doc_service

    doc = make_doc(env, 1, "NHAP_KHAC", [{"product_id": env.nhan.id, "entry_unit_id": env.roll.id, "entry_qty": "20",
                                          "entry_factor": "5000", "entry_unit_cost": "1500000"}])
    assert post(env, doc).posted
    assert balance(env, product=env.nhan) == (D("100000"), D("30000000"), D("300"))
    line = doc_service.serialize_doc(env.db, doc, True)["lines"][0]
    assert (D(str(line["entry_qty"])), line["entry_unit_name"], D(str(line["unit_cost"]))) == (D("20"), "Cuộn", D("300"))


def test_nt94_so_yeu_cau_va_so_thuc_nhap(env):
    doc = receipt(env, 990, 1000, line={"qty_requested": "1000"})
    assert balance(env)[0] == D("990")
    from app.modules.stock import doc_service
    line = doc_service.serialize_doc(env.db, doc, True)["lines"][0]
    assert (D(str(line["qty_requested"])), D(str(line["qty"]))) == (D("1000"), D("990"))


def _po_delivery(env, *, qty=1000, unit="Cái", warehouse="HL", price=2000):
    """ĐMH đã duyệt một dòng, một lần giao chưa nhận (bao-CR-810: phiếu theo ĐMH cộng số nhận vào lần giao khi xác nhận)."""
    from nhan_hang_factory import make_po

    po, _item, (delivery,) = make_po(env, qty=qty, unit=unit, warehouse=warehouse, price=price, deliveries=((qty, 0, None),))
    return po, delivery


def _purchase(env, po, delivery, qty, **over):
    return make_doc(env, 1, "NHAP_MUA", [{"qty": str(qty), "source_line_id": delivery.id}],
                    source_type=1, source_id=po.id, source_code=po.code, partner_id=env.supplier.id, **over)


def _received(env, delivery) -> D:
    from nhan_hang_factory import received

    return received(env, delivery)


def test_nt13_nhap_mua_theo_lan_giao_cong_vao_dmh_vuot_sl_dat_chi_canh_bao(env):
    """bao-CR-810 (tài liệu Kho 03 mục 8.3): phiếu theo ĐMH cộng số nhận; tổng vượt SL đặt chỉ cảnh báo, không chặn."""
    po, delivery = _po_delivery(env)
    assert post(env, _purchase(env, po, delivery, 600)).posted
    assert post(env, _purchase(env, po, delivery, 400)).posted
    assert _received(env, delivery) == D("1000")
    doc = _purchase(env, po, delivery, 1)
    result = post(env, doc, ack=False)
    assert not result.posted and not result.errors
    assert any("vượt số lượng đặt" in w.message for w in result.warnings)
    assert post(env, doc).posted
    assert balance(env)[0] == D("1001") and _received(env, delivery) == D("1001")


def test_nhap_mua_vuot_lan_giao_khac_don_vi_chi_canh_bao_va_kho_con_cua_kho_ghi_tren_don_khong_canh_bao(env):
    from app.modules.catalog.model import Warehouse
    from nhan_hang_factory import deltas

    po, delivery = _po_delivery(env, qty=10, unit="Thùng", warehouse="TONG")
    doc = _purchase(env, po, delivery, 500)
    result = post(env, doc, ack=False)
    rules = {w.rule for w in result.warnings}
    assert not result.posted and not result.errors and {12, 26} <= rules   # khác đơn vị, kho khác kho của đơn
    #  Kho của phiếu là kho con của kho ghi trên lần giao: không cảnh báo kho nữa.
    env.db.query(Warehouse).filter(Warehouse.id == env.kho.id).update({"parent_id": env.kho_tong.id})
    env.db.commit()
    result = post(env, doc, ack=False)
    assert 26 not in {w.rule for w in result.warnings} and 12 in {w.rule for w in result.warnings}
    assert post(env, doc, ack=True).posted
    #  Đơn vị không đổi được: phiếu vẫn xác nhận, số nhận ĐMH chờ xử lý tay (dòng chờ chiều kho -> ĐMH).
    assert _received(env, delivery) == D("0")
    (row,) = deltas(env, po)
    assert int(row.direction) == 2 and row.error.startswith("Đơn vị phiếu")
    assert "Thu mua sửa số nhận trên đơn cho đúng" in row.error                    # nhóm B mục 6: nói ai làm gì
    assert any("bấm Bỏ qua ở dòng chờ" in w.message for w in result.warnings if w.rule == 12)


def test_nt23_nt95_tra_nha_cung_cap_theo_lan_giao_roi_nhap_lai(env):
    po, delivery = _po_delivery(env)
    nhap = _purchase(env, po, delivery, 1000)
    assert post(env, nhap).posted
    env.db.refresh(nhap)
    nhap_line_id = env.db.query(__import__("app.modules.stock.model", fromlist=["StockDocLine"]).StockDocLine.id) \
        .filter_by(doc_id=nhap.id).scalar()

    def tra(qty):
        return make_doc(env, 2, "XUAT_TRA", [{"qty": str(qty), "source_line_id": delivery.id, "ref_line_id": nhap_line_id}],
                        source_type=1, source_id=po.id, source_code=po.code, partner_id=env.supplier.id)

    #  NT-95 (bao-CR-810): trả nhà cung cấp vượt số nhận của lần giao chỉ cảnh báo (luật 24); tồn không đủ thì luật 7 chặn.
    result = _blocked(env, tra(1001), "Không đủ tồn")
    assert any(w.rule == 24 for w in result.warnings)
    receipt(env, 500, 3000)                                              # bình quân lên 2.333,33
    tra_100 = tra(100)
    assert post(env, tra_100).posted
    assert ledger_rows(env, tra_100) == [(D("-100"), D("-200000"))]      # trả theo giá của dòng nhập gốc (giá ĐMH), không theo bình quân
    assert _received(env, delivery) == D("900")                          # trả nhà cung cấp trừ số nhận của ĐMH
    assert post(env, _purchase(env, po, delivery, 100)).posted           # NT-23: nhập lại phần đã trả
    assert _received(env, delivery) == D("1000")


# ── Nhóm D: phiếu xuất ───────────────────────────────────────────────────────────────────────────────

def test_nt19_nt96_xuat_cho_tang_he_thong_dien_gia_binh_quan_va_canh_bao_thieu_nguoi_nhan(env):
    from app.modules.stock.model import StockDocLine

    receipt(env, 100, 2000)
    receipt(env, 100, 3000)
    doc = make_doc(env, 2, "XUAT_TANG", [{"qty": "50"}])
    chua_doc = post(env, doc, ack=False)
    assert not chua_doc.posted and [w.rule for w in chua_doc.warnings] == [26] and "người nhận" in chua_doc.warnings[0].message
    assert post(env, doc, ack=True).posted
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).one()
    assert (D(str(line.unit_cost)), D(str(line.amount))) == (D("2500"), D("125000"))
    assert balance(env) == (D("150"), D("375000"), D("2500"))
    co_nguoi_nhan = make_doc(env, 2, "XUAT_TANG", [{"qty": "1"}], receiver_name="Đại lý A")
    assert post(env, co_nguoi_nhan, ack=False).posted


def test_nt21_xuat_huy_hang_loi_tru_dung_dong_ton_loi(env):
    receipt(env, 100, 1000)
    receipt(env, 10, 1000, line={"condition": 2})
    doc, result = issue(env, 10, reason="XUAT_HUY", line={"condition": 2})
    assert result.posted
    assert balance(env, condition=2)[0] == D("0") and balance(env)[0] == D("100")


def test_nt22_xuat_ban_noi_bo_luu_gia_ban_tien_so_kho_theo_gia_von(env):
    from app.modules.stock.model import StockDocLine

    receipt(env, 100, 2000)
    doc, result = issue(env, 40, reason="XUAT_BAN_NB", line={"sale_price": "2200", "sale_amount": "88000"},
                        counter_company_id=env.company_b.id)
    assert result.posted and ledger_rows(env, doc) == [(D("-40"), D("-80000"))]
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).one()
    assert (D(str(line.sale_price)), D(str(line.sale_amount)), D(str(line.unit_cost))) == (D("2200"), D("88000"), D("2000"))


def test_nt22b_xuat_ban_thieu_don_gia_ban_canh_bao_neu_dong_khong_chan(env):
    """Luật 44 (đối chiếu vòng 2 mục C2): dòng trống *Đơn giá bán* chỉ cảnh báo, câu nêu số dòng và mã; đọc cảnh báo rồi vẫn xác
    nhận được. Dòng có giá không bị nhắc; phiếu xuất khác không có luật này."""
    receipt(env, 100, 2000)
    doc = make_doc(env, 2, "XUAT_BAN_NB", [{"qty": "3", "sale_price": "2200"}, {"qty": "4"}],
                   counter_company_id=env.company_b.id)
    result = post(env, doc, ack=False)
    sale = [w for w in result.warnings if w.rule == 44]
    assert not result.posted and not result.errors and [(w.line_no, w.message) for w in sale] == [
        (2, f"Dòng 2, mã {env.chai.code}: chưa có đơn giá bán; phiếu in ra để trống giá của dòng này")]
    assert post(env, doc).posted
    gc = make_doc(env, 2, "XUAT_BAN_GC", [{"qty": "1"}], counter_company_id=env.company_b.id)
    assert [w.line_no for w in post(env, gc, ack=False).warnings if w.rule == 44] == [1]
    other = make_doc(env, 2, "XUAT_KHAC", [{"qty": "1"}])
    assert not [w for w in post(env, other, ack=False).warnings if w.rule == 44]


def test_nt24_xuat_thuong_hieu_het_hang_khong_tu_lay_cua_thuong_hieu_khac(env):
    receipt(env, 500, 1000, line={"brand_id": env.aba.id})
    doc, result = issue(env, 10)                                  # thương hiệu IDA đang 0
    assert not result.posted and "thương hiệu IDA" in _messages(result) and "tồn 0, cần 10" in _messages(result)
    assert balance(env, brand="aba")[0] == D("500")
    #  Hàng dùng chung (không thương hiệu) là dòng tồn riêng.
    receipt(env, 7, 1000, line={"brand_id": None})
    assert balance(env, brand=None)[0] == D("7") and balance(env)[0] == D("0")


# ── Nhóm F: phiếu điều chỉnh, phiếu hủy ──────────────────────────────────────────────────────────────

def test_nt30_dieu_chinh_giam_va_tang(env):
    receipt(env, 100, 2000)
    giam = make_doc(env, 4, "DC_KIEM_KE", [{"qty": "-5"}])
    assert post(env, giam).posted and ledger_rows(env, giam) == [(D("-5"), D("-10000"))]
    tang = make_doc(env, 4, "DC_KIEM_KE", [{"qty": "5"}])                   # không gõ giá: theo bình quân hiện có
    assert post(env, tang).posted and ledger_rows(env, tang) == [(D("5"), D("10000"))]
    tang_co_gia = make_doc(env, 4, "DC_KHAC", [{"qty": "10", "unit_cost": "3000"}])
    assert post(env, tang_co_gia).posted and ledger_rows(env, tang_co_gia) == [(D("10"), D("30000"))]
    _blocked(env, make_doc(env, 4, "DC_KIEM_KE", [{"qty": "-500"}]), "tồn 110, cần 500")


def test_nt31_nt32_nt99_dieu_chinh_gia_tri_chia_phan_con_ton_va_phan_da_xuat(env):
    from app.modules.stock.model import StockDocLine

    nhap = receipt(env, 1000, 2000)
    nhap_line_id = env.db.query(StockDocLine.id).filter(StockDocLine.doc_id == nhap.id).scalar()
    assert issue(env, 600)[1].posted

    doc = make_doc(env, 4, "DC_GIA_TRI", [{"qty": "0", "amount": "100000", "ref_line_id": nhap_line_id}])
    assert post(env, doc).posted                                              # NT-31
    assert ledger_rows(env, doc) == [(D("0"), D("40000"))]
    assert balance(env) == (D("400"), D("840000"), D("2100"))
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).one()
    assert (D(str(line.amount)), D(str(line.expense_amount))) == (D("40000"), D("60000"))

    _blocked(env, make_doc(env, 4, "DC_GIA_TRI", [{"qty": "0", "amount": "-900000"}]), "giá trị tồn âm")   # NT-32

    assert issue(env, 400)[1].posted                                          # NT-99: đã xuất hết
    het = make_doc(env, 4, "DC_GIA_TRI", [{"qty": "0", "amount": "100000", "ref_line_id": nhap_line_id}])
    assert post(env, het).posted and ledger_rows(env, het) == []
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == het.id).one()
    assert (D(str(line.amount)), D(str(line.expense_amount))) == (D("0"), D("100000"))
    assert_balance_matches_ledger(env)


def test_nt105_nguoi_lap_khong_tu_xac_nhan_phieu_dieu_chinh_va_xuat_huy(env, monkeypatch):
    from app.core.config import settings

    receipt(env, 100, 2000)
    dieu_chinh = make_doc(env, 4, "DC_KIEM_KE", [{"qty": "-1"}])
    _blocked(env, dieu_chinh, "người khác người lập", actor=MAKER)
    xuat_huy = make_doc(env, 2, "XUAT_HUY", [{"qty": "1"}])
    _blocked(env, xuat_huy, "người khác người lập", actor=MAKER)
    assert post(env, dieu_chinh, actor=CHECKER).posted
    #  Phiếu xuất thường thì người lập tự xác nhận được.
    assert post(env, make_doc(env, 2, "XUAT_KHAC", [{"qty": "1"}]), actor=MAKER).posted
    #  Tắt ô cấu hình thì người lập tự xác nhận được cả phiếu xuất hủy.
    monkeypatch.setattr(settings, "STOCK_DISTINCT_CONFIRMER", False)
    assert post(env, xuat_huy, actor=MAKER).posted


def test_nt33_nt34_nt35_huy_phieu_xuat_roi_khong_huy_lai_duoc(env):
    receipt(env, 100, 2000)
    xuat, result = issue(env, 30)
    assert result.posted

    huy = cancel(env, xuat)
    assert huy.posted
    env.db.refresh(xuat)
    phieu_huy = huy.doc
    assert xuat.status == 3 and phieu_huy.reverses_doc_id == xuat.id and phieu_huy.status == 2
    assert phieu_huy.doc_no and phieu_huy.doc_no != xuat.doc_no and "lập nhầm" in phieu_huy.note
    assert balance(env) == (D("100"), D("200000"), D("2000"))                 # tồn về số cũ

    with pytest.raises(HTTPException) as exc:                                 # NT-34
        cancel(env, xuat)
    assert "chưa bị hủy" in str(exc.value.detail)
    with pytest.raises(HTTPException) as exc:                                 # NT-35
        cancel(env, phieu_huy)
    assert "Phiếu hủy không hủy được" in str(exc.value.detail)
    with pytest.raises(HTTPException) as exc:                                 # NT-100
        cancel(env, receipt(env, 1, 1), reason="  ")
    assert "ghi lý do" in str(exc.value.detail)
    assert_balance_matches_ledger(env)


def test_nt36_huy_phieu_nhap_khi_hang_da_xuat_di_bi_chan_phieu_goc_giu_nguyen(env):
    nhap = receipt(env, 100, 2000)
    assert issue(env, 80)[1].posted
    result = cancel(env, nhap)
    assert not result.posted and "tồn 20, cần 100" in _messages(result)
    env.db.refresh(nhap)
    assert nhap.status == 2 and balance(env)[0] == D("20")


def test_nt37_huy_phieu_chuyen_hai_ben_ve_so_cu(env):
    receipt(env, 100, 2000)
    chuyen = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "40", "to_brand_id": env.ida.id, "to_condition": 1}],
                      to_warehouse_id=env.kho_2.id)
    assert post(env, chuyen).posted
    assert balance(env)[:2] == (D("60"), D("120000")) and balance(env, warehouse=env.kho_2)[:2] == (D("40"), D("80000"))

    huy = cancel(env, chuyen)
    assert huy.posted and ledger_rows(env, huy.doc) == [(D("-40"), D("-80000")), (D("40"), D("80000"))]
    assert balance(env)[:2] == (D("100"), D("200000")) and balance(env, warehouse=env.kho_2)[:2] == (D("0"), D("0"))
    _blocked(env, make_doc(env, 3, "CHUYEN_KHO", [{"qty": "1", "to_brand_id": env.ida.id, "to_condition": 1}],
                           to_warehouse_id=env.kho.id), "không đổi kho, thương hiệu, tình trạng hàng hay lô")


def test_nt39_huy_phieu_cua_thang_da_chot_lay_ngay_huy_thi_duoc(env):
    from app.modules.stock.model import StockPeriod

    ngay = days_ago(40)
    nhap = receipt(env, 100, 2000, doc_date=ngay)
    env.db.add(StockPeriod(warehouse_id=env.kho.id, period=f"{ngay:%Y%m}", status=2))
    env.db.commit()
    bi_chan = cancel(env, nhap, on_date=ngay)
    assert not bi_chan.posted and "đã chốt sổ" in _messages(bi_chan)
    assert cancel(env, nhap).posted and balance(env)[0] == D("0")


def test_nguoi_lap_khong_tu_huy_phieu_minh_lap(env):
    nhap = receipt(env, 10, 1000)
    with pytest.raises(HTTPException) as exc:
        cancel(env, nhap, actor=MAKER)
    assert "khác người lập" in str(exc.value.detail)
    env.db.refresh(nhap)
    assert nhap.status == 2


# ── Đường API: xem trước, xác nhận, hủy, sửa sau khi xác nhận ────────────────────────────────────────

def _api(db, world, client_as, key="a1", actions=("read", "create", "write", "delete", "approve", "cancel"), value=True):
    actor = world.actor(key)
    actor.grant("stock_doc", "company", actions=actions)
    if value:
        actor.grant("stock_value", "company", actions=("read",))
    return client_as(actor)


def _api_env(db, world):
    from app.modules.catalog.model import Unit, Warehouse
    from app.modules.product.model import Product
    from app.modules.purchase_order.model import POItem, PurchaseOrder
    from app.modules.stock.model import StockReason
    from app.modules.stock.reason_seed import ensure_stock_reasons

    kho = Warehouse(code="HL", name="Hà Long", warehouse_type=2, uses_stock_ledger=True)
    chai = Product(code="CHT9001", name="Chai thử", unit="Cái")
    db.add_all([kho, chai, Unit(code="DVT01", name="Cái")])
    ensure_stock_reasons(db)
    #  bao-CR-810 D19: phiếu nhập qua API không nhận giá gõ tay; máy lấy giá mua gần nhất của mã (dòng ĐMH đã duyệt) là 2000.
    po = PurchaseOrder(code="PO-GIA", status="approved", company_id=world.co["A"], order_date="2026-12-01")
    db.add(po)
    db.flush()
    db.add(POItem(po_id=po.id, product_code=chai.code, product_name=chai.name, unit="Cái", qty_order=1, price=2000))
    db.commit()
    reasons = {r.code: r.id for r in db.query(StockReason).all()}

    def body(doc_type, reason, qty, **over):
        data = {"doc_type": doc_type, "company_id": world.co["A"], "warehouse_id": kho.id, "reason_id": reasons[reason],
                "lines": [{"product_id": chai.id, "qty": str(qty), "unit_cost": "2000"}]}
        data.update(over)
        return data
    return kho, chai, body


def test_duong_api_xac_nhan_xem_truoc_huy_va_nt80_nt38_nt106(db, world, client_as):
    kho, chai, body = _api_env(db, world)
    lap = _api(db, world, client_as, "a1", actions=("read", "create", "write", "delete"), value=False)
    duyet = _api(db, world, client_as, "a2")
    #  Cụm b lượt 4 (bản rà lượt 3 C2): xác nhận che tồn trước / tồn sau ở kho ngoài phạm vi `stock.read` của người xác nhận.
    world.actor("a2").grant("stock", "company", actions=("read",))

    nhap = lap.post("/api/stock/docs", json=body(1, "NHAP_KHAC", 100, doc_date=str(days_ago(5)))).json()["data"]
    assert lap.post(f"/api/stock/docs/{nhap['id']}/confirm", json={}).status_code == 403            # NT-80
    assert lap.post(f"/api/stock/docs/{nhap['id']}/cancel", json={"reason": "x"}).status_code == 403
    res = duyet.post(f"/api/stock/docs/{nhap['id']}/confirm", json={})
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert data["posted"] is True and data["doc"]["status"] == 2 and data["doc"]["doc_no"] == f"PN{data['doc']['id']:05d}"
    assert D(str(data["lines"][0]["qty_after"])) == D("100")

    #  NT-38: phiếu đã xác nhận chỉ sửa được ô chữ.
    res = lap.patch(f"/api/stock/docs/{nhap['id']}", json={"lines": [{"product_id": chai.id, "qty": "999"}]})
    assert res.status_code == 400 and "đã xác nhận" in res.json()["error"]["message"]
    assert lap.patch(f"/api/stock/docs/{nhap['id']}", json={"warehouse_id": kho.id}).status_code == 400
    res = lap.patch(f"/api/stock/docs/{nhap['id']}", json={"note": "ghi chú sau", "invoice_no": "HD-9"})
    assert res.status_code == 200 and res.json()["data"]["invoice_no"] == "HD-9"
    assert lap.delete(f"/api/stock/docs/{nhap['id']}").status_code == 400

    #  NT-106: xem trước một phiếu xuất quá tồn và một phiếu ghi lùi hợp lệ (đã có giao dịch hôm nay).
    them = lap.post("/api/stock/docs", json=body(1, "NHAP_KHAC", 10)).json()["data"]
    assert duyet.post(f"/api/stock/docs/{them['id']}/confirm", json={}).json()["data"]["posted"] is True
    xuat_qua = lap.post("/api/stock/docs", json=body(2, "XUAT_KHAC", 500)).json()["data"]
    preview = lap.post(f"/api/stock/docs/{xuat_qua['id']}/preview").json()["data"]
    #  Cụm b lượt 4 (C2): người lập chưa có `stock.read` nhận câu thiếu tồn không kèm số; người xác nhận xem được tồn thì có số.
    assert preview["posted"] is False and preview["errors"][0]["message"].startswith("Không đủ tồn: mã ")
    assert "cần 500" not in preview["errors"][0]["message"]
    res = duyet.post(f"/api/stock/docs/{xuat_qua['id']}/confirm", json={"acknowledged": True})
    assert res.status_code == 400 and res.json()["error"]["code"] == "stock_doc_blocked"
    assert "tồn 110, cần 500" in res.json()["error"]["message"]

    xuat_lui = lap.post("/api/stock/docs", json=body(2, "XUAT_KHAC", 30, doc_date=str(days_ago(3)))).json()["data"]
    preview = lap.post(f"/api/stock/docs/{xuat_lui['id']}/preview").json()["data"]
    assert not preview["errors"] and [w["rule"] for w in preview["warnings"]] == [19]
    #  bao-CR-810 cụm b lượt 3 (bản rà C2 b): người lập chưa có `stock.read` thì xem trước không trả tồn trước / tồn sau.
    assert (preview["lines"][0]["qty_before"], preview["lines"][0]["qty_after"]) == (None, None)
    world.actor("a1").grant("stock", "company", actions=("read",))
    line = lap.post(f"/api/stock/docs/{xuat_lui['id']}/preview").json()["data"]["lines"][0]
    assert (D(str(line["qty_before"])), D(str(line["qty_after"]))) == (D("110"), D("80")) and "amount" not in line   # che giá
    res = duyet.post(f"/api/stock/docs/{xuat_lui['id']}/confirm", json={})
    assert res.status_code == 200 and res.json()["data"]["posted"] is False            # có cảnh báo, chưa gửi cờ đã đọc
    res = duyet.post(f"/api/stock/docs/{xuat_lui['id']}/confirm", json={"acknowledged": True})
    assert res.json()["data"]["posted"] is True and "amount" in res.json()["data"]["lines"][0]

    #  Hủy qua đường API: bắt buộc lý do; người hủy khác người lập.
    assert duyet.post(f"/api/stock/docs/{xuat_lui['id']}/cancel", json={}).status_code == 422
    res = duyet.post(f"/api/stock/docs/{xuat_lui['id']}/cancel", json={"reason": "xuất nhầm kho"})
    assert res.status_code == 200, res.text
    phieu_huy = res.json()["data"]["doc"]
    assert phieu_huy["reverses_doc_id"] == xuat_lui["id"] and phieu_huy["status"] == 2
    assert duyet.get(f"/api/stock/docs/{xuat_lui['id']}").json()["data"]["status"] == 3
    #  Hủy phiếu nhập ngày cũ theo ngày gốc: phiếu hủy của phiếu xuất ghi ngày hôm nay, nên giữa hai ngày tồn sẽ âm.
    res = duyet.post(f"/api/stock/docs/{nhap['id']}/cancel", json={"reason": "thử", "use_original_date": True})
    assert res.status_code == 400 and "Ghi lùi làm tồn âm" in res.json()["error"]["message"]
    res = duyet.post(f"/api/stock/docs/{them['id']}/cancel", json={"reason": "thử", "use_original_date": True})
    assert res.status_code == 200, res.text


def test_nt82_xac_nhan_va_huy_phieu_cua_cong_ty_khac_tra_khong_tim_thay(db, world, client_as):
    _, _, body = _api_env(db, world)
    client_b = _api(db, world, client_as, "b1")
    client_a = _api(db, world, client_as, "a1")
    doc_b = client_b.post("/api/stock/docs", json=body(1, "NHAP_KHAC", 10, company_id=world.co["B"])).json()["data"]

    for path, payload in (("preview", None), ("confirm", {}), ("cancel", {"reason": "x"})):
        res = client_a.post(f"/api/stock/docs/{doc_b['id']}/{path}", json=payload)
        assert res.status_code == 404, (path, res.text)


def test_danh_sach_phieu_co_lien_ket_phieu_huy_nguoi_lap_va_tong_tien(db, world, client_as):
    kho, chai, body = _api_env(db, world)
    lap = _api(db, world, client_as, "a1", actions=("read", "create", "write", "delete"), value=False)
    duyet = _api(db, world, client_as, "a2")
    nhap = lap.post("/api/stock/docs", json=body(1, "NHAP_KHAC", 10, doc_date=str(days_ago(2)))).json()["data"]
    duyet.post(f"/api/stock/docs/{nhap['id']}/confirm", json={"acknowledged": True})
    xuat = lap.post("/api/stock/docs", json=body(2, "XUAT_KHAC", 4)).json()["data"]
    duyet.post(f"/api/stock/docs/{xuat['id']}/confirm", json={"acknowledged": True})
    huy = duyet.post(f"/api/stock/docs/{xuat['id']}/cancel", json={"reason": "sai"}).json()["data"]["doc"]

    rows = {d["id"]: d for d in duyet.get("/api/stock/docs").json()["data"]["items"]}
    goc = rows[xuat["id"]]
    assert goc["reversed_by_doc_id"] == huy["id"] and goc["reversed_by_doc_no"] == huy["doc_no"]
    assert rows[huy["id"]]["reverses_doc_no"] == goc["doc_no"]
    assert goc["created_by_name"] and goc["posted_by_name"] and goc["created_by_name"] != goc["posted_by_name"]
    assert D(str(rows[nhap["id"]]["total_amount"])) == D("20000") and D(str(goc["total_amount"])) == D("8000")
    #  Người không xem được giá (bao-CR-810 D18): không thấy tổng tiền của phiếu nào, kể cả phiếu nhập thường.
    rows_lap = {d["id"]: d for d in lap.get("/api/stock/docs").json()["data"]["items"]}
    assert rows_lap[nhap["id"]]["total_amount"] is None and rows_lap[xuat["id"]]["total_amount"] is None
    #  Lọc theo người lập.
    lap_id = world.user_id("a1")
    assert {d["id"] for d in duyet.get("/api/stock/docs", params={"created_by": lap_id}).json()["data"]["items"]} == {
        nhap["id"], xuat["id"]}
