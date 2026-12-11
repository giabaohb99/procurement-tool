"""bao-CR-810 — Kho sản xuất, bước L3: hàm xác nhận phiếu, giá bình quân, chặn tồn âm, ghi lùi (nhóm G của tệp nghiệm thu).

Các số mong đợi lấy đúng ví dụ ở mục 6.3 của `doc/erp/kho/tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md`.
"""
from decimal import Decimal as D

import pytest

from kho_factory import (assert_balance_matches_ledger, balance, build_stock_env, cancel, days_ago, issue, ledger_rows,
                         make_doc, post, receipt)


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _messages(result) -> str:
    return " | ".join(i.message for i in result.errors)


def test_nt45_den_nt52_chuoi_vi_du_gia_binh_quan_cua_thiet_ke(env):
    #  NT-45, NT-46: hai lần nhập mua khác giá.
    receipt(env, 1000, 2000)
    assert balance(env) == (D("1000"), D("2000000"), D("2000"))
    nhap_500 = receipt(env, 500, 2300)
    assert balance(env) == (D("1500"), D("3150000"), D("2100"))

    #  NT-47: xuất 802 theo bình quân hiện có.
    xuat_802, result = issue(env, 802)
    assert result.posted
    assert ledger_rows(env, xuat_802) == [(D("-802"), D("-1684200"))]
    assert balance(env) == (D("698"), D("1465800"), D("2100"))
    env.db.refresh(xuat_802)
    assert xuat_802.doc_no and xuat_802.status == 2 and xuat_802.posted_by

    #  NT-48: chuyển *Phát hiện lỗi* 10 cái: hai dòng sổ bằng nhau, một ra một vào.
    chuyen = make_doc(env, 3, "PHAT_HIEN_LOI", [{"qty": "10", "to_brand_id": env.ida.id, "to_condition": 2}],
                      to_warehouse_id=env.kho.id)
    assert post(env, chuyen).posted
    assert ledger_rows(env, chuyen) == [(D("-10"), D("-21000")), (D("10"), D("21000"))]
    assert balance(env) == (D("688"), D("1444800"), D("2100"))
    assert balance(env, condition=2) == (D("10"), D("21000"), D("2100"))

    #  NT-49: nhập 312 giá 2.500.
    receipt(env, 312, 2500)
    assert balance(env) == (D("1000"), D("2224800"), D("2224.8"))

    #  NT-50: hủy phiếu xuất 802: dòng nhập của phiếu hủy giữ số tiền gốc.
    huy_xuat = cancel(env, xuat_802)
    assert huy_xuat.posted
    assert ledger_rows(env, huy_xuat.doc) == [(D("802"), D("1684200"))]
    assert balance(env) == (D("1802"), D("3909000"), D("2169.2564"))

    #  NT-51: hủy phiếu nhập 500: dòng xuất của phiếu hủy theo bình quân hiện có.
    huy_nhap = cancel(env, nhap_500)
    assert huy_nhap.posted
    assert ledger_rows(env, huy_nhap.doc) == [(D("-500"), D("-1084628.19"))]
    assert balance(env)[:2] == (D("1302"), D("2824371.81"))

    #  NT-40: xuất quá phần đang có bị chặn, câu báo có mã, kho, thương hiệu, tồn, cần.
    xuat_qua, result = issue(env, 2000)
    assert not result.posted
    text = _messages(result)
    assert all(part in text for part in ("CHT9001", "Hà Long", "IDA", "tồn 1302", "cần 2000"))
    env.db.refresh(xuat_qua)
    assert xuat_qua.status == 1 and xuat_qua.doc_no is None and ledger_rows(env, xuat_qua) == []

    #  NT-52: lần xuất đưa tồn về 0 lấy toàn bộ giá trị; bình quân giữ số cuối.
    xuat_het, result = issue(env, 1302)
    assert result.posted
    assert ledger_rows(env, xuat_het) == [(D("-1302"), D("-2824371.81"))]
    assert balance(env) == (D("0"), D("0"), D("2169.2564"))

    #  NT-57: bảng tồn khớp tổng của sổ kho.
    assert_balance_matches_ledger(env)


def test_nt53_nt54_chi_phi_kem_lan_nhap_cong_hoac_khong_cong_vao_gia_von(env):
    co_cong = receipt(env, 1000, 2000, extra_cost="100000")
    assert ledger_rows(env, co_cong) == [(D("1000"), D("2100000"))]
    assert balance(env) == (D("1000"), D("2100000"), D("2100"))

    khong_cong = receipt(env, 1000, 2000, extra_cost="100000", extra_cost_in_stock=False, line={"product_id": env.nhan.id})
    assert ledger_rows(env, khong_cong) == [(D("1000"), D("2000000"))]
    assert balance(env, product=env.nhan) == (D("1000"), D("2000000"), D("2000"))
    env.db.refresh(khong_cong)
    assert D(str(khong_cong.extra_cost)) == D("100000")          # 100.000 chỉ nằm trên phiếu


def test_nt56_chia_chi_phi_kem_theo_gia_tri_dong_cuoi_nhan_phan_le(env):
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1000", "unit_cost": "1000"},
                                         {"qty": "1000", "unit_cost": "2000", "product_id": env.nhan.id}],
                   extra_cost="100000")
    assert post(env, doc).posted
    rows = ledger_rows(env, doc)
    assert rows == [(D("1000"), D("1033333.33")), (D("1000"), D("2066666.67"))]
    assert sum(a for _, a in rows) == D("3100000")


def test_nt55_chuyen_het_ton_lay_du_gia_tri_khong_sot_tien_le(env):
    receipt(env, 30000, None, line={"condition": 4, "unit_cost": "66.6667"})
    #  Đặt đúng tình huống của thiết kế: 30.000 cái, giá trị 2.000.000 (bình quân 66,6667).
    assert balance(env, condition=4)[:2] == (D("30000"), D("2000001"))
    dieu_chinh = make_doc(env, 4, "DC_GIA_TRI", [{"qty": "0", "amount": "-1", "condition": 4}])
    assert post(env, dieu_chinh).posted
    assert balance(env, condition=4) == (D("30000"), D("2000000"), D("66.6667"))

    kiem_dat = make_doc(env, 3, "KIEM_DAT", [{"qty": "30000", "condition": 4, "to_brand_id": env.ida.id, "to_condition": 1}],
                        to_warehouse_id=env.kho.id)
    assert post(env, kiem_dat).posted
    assert ledger_rows(env, kiem_dat) == [(D("-30000"), D("-2000000")), (D("30000"), D("2000000"))]
    assert balance(env, condition=4)[:2] == (D("0"), D("0"))
    assert balance(env)[:2] == (D("30000"), D("2000000"))
    assert_balance_matches_ledger(env)


def test_nt41_ghi_lui_lam_ton_am_o_ngay_giua_bi_chan(env):
    receipt(env, 100, 1000, doc_date=days_ago(10))
    assert issue(env, 100, doc_date=days_ago(6))[1].posted
    receipt(env, 100, 1000, doc_date=days_ago(1))

    lui, result = issue(env, 100, doc_date=days_ago(8))

    assert not result.posted and "Ghi lùi làm tồn âm" in _messages(result) and "thiếu 100" in _messages(result)
    assert f"{days_ago(6):%d/%m/%Y}" in _messages(result)
    assert balance(env)[0] == D("100") and ledger_rows(env, lui) == []


def test_nt42_ghi_lui_hop_le_duoc_kem_canh_bao(env):
    receipt(env, 100, 1000, doc_date=days_ago(10))
    assert issue(env, 50, doc_date=days_ago(6))[1].posted

    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "50"}], doc_date=days_ago(8))
    chua_doc = post(env, doc, ack=False)
    assert not chua_doc.posted and not chua_doc.errors
    assert [w.rule for w in chua_doc.warnings] == [19] and "ghi lùi" in chua_doc.warnings[0].message
    env.db.refresh(doc)
    assert doc.status == 1 and balance(env)[0] == D("50")          # chưa đọc cảnh báo thì chưa ghi gì

    assert post(env, doc, ack=True).posted
    assert balance(env)[0] == D("0")


def test_nt43_ngay_phieu_o_tuong_lai_bi_chan(env):
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "unit_cost": "1"}], doc_date=days_ago(-1))
    result = post(env, doc)
    assert not result.posted and "tương lai" in _messages(result)


def test_nt44_mot_dong_vuot_ton_thi_ca_phieu_khong_ghi(env):
    from app.modules.stock.model import StockLedger

    receipt(env, 100, 1000)
    receipt(env, 5, 1000, line={"product_id": env.nhan.id})
    so_dong_so = env.db.query(StockLedger).count()

    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "60"}, {"qty": "6", "product_id": env.nhan.id}])
    result = post(env, doc)

    assert not result.posted and "NHD9001" in _messages(result) and [i.line_no for i in result.errors] == [2]
    env.db.refresh(doc)
    assert doc.status == 1 and env.db.query(StockLedger).count() == so_dong_so
    assert balance(env)[0] == D("100") and balance(env, product=env.nhan)[0] == D("5")


def test_hai_dong_cung_ma_cung_dong_ton_xu_ly_lan_luot(env):
    receipt(env, 100, 1000)
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "60"}, {"qty": "50"}])
    result = post(env, doc)
    assert not result.posted and "tồn 40, cần 50" in _messages(result)

    doc_ok = make_doc(env, 2, "XUAT_KHAC", [{"qty": "60"}, {"qty": "40"}])
    assert post(env, doc_ok).posted
    assert balance(env)[:2] == (D("0"), D("0"))


def test_phieu_da_xac_nhan_khong_xac_nhan_lai_duoc(env):
    from fastapi import HTTPException

    doc = receipt(env, 10, 1000)
    with pytest.raises(HTTPException) as exc:
        post(env, doc)
    assert exc.value.status_code == 409 and "không còn là nháp" in str(exc.value.detail)
    assert balance(env)[0] == D("10")


def test_nt101_nt102_so_chinh_thuc_lien_tuc_theo_cong_ty_loai_phieu_va_nam(env):
    from app.modules.stock import doc_service

    nhap_1 = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "unit_cost": "1"}])
    nhap_2 = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "unit_cost": "1"}])
    nhap_3 = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "unit_cost": "1"}])
    doc_service.delete_doc(env.db, nhap_2)
    env.db.commit()
    assert post(env, nhap_1).posted and post(env, nhap_3).posted
    env.db.refresh(nhap_1)
    env.db.refresh(nhap_3)
    nam = f"{nhap_1.doc_date.year % 100:02d}"
    assert (nhap_1.doc_no, nhap_3.doc_no) == (f"PN{nam}-00001", f"PN{nam}-00002")      # xóa nháp không làm thủng số

    cong_ty_b = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "unit_cost": "1", "brand_id": env.aba.id}],
                         company_id=env.company_b.id)
    xuat_a, result = issue(env, 1)
    assert post(env, cong_ty_b).posted and result.posted
    env.db.refresh(cong_ty_b)
    env.db.refresh(xuat_a)
    assert cong_ty_b.doc_no == f"PN{nam}-00001"           # mỗi công ty một dãy số riêng
    assert xuat_a.doc_no == f"PX{nam}-00001"              # mỗi loại phiếu một dãy số riêng
