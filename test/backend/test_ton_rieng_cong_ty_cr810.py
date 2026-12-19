"""bao-CR-810 (A1 19/12): tồn tính riêng từng công ty, câu báo và màn chi tiết mã phải nêu công ty.

Ca thật trên dev: phiếu xuất đứng tên công ty A ở một kho mà hàng ở kho đó thuộc công ty B: máy báo *tồn 0* đúng luật nhưng
người dùng tưởng sai. Câu *Không đủ tồn* nêu công ty của phiếu và gợi ý công ty khác đang có hàng ở cùng kho; luật chặn tồn
âm giữ nguyên. Màn chi tiết mã (`GET /api/stock/items/{code}`) tách ô kho con theo công ty, kèm `company_name`.
"""
from decimal import Decimal as D

import pytest

from hdld_factory import client_as  # noqa: F401
from kho_factory import build_stock_env, make_doc, post
from nhan_hang_factory import grant, make_user


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _receive(env, company, qty):
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": qty, "unit_cost": "10"}], company_id=company.id)
    assert post(env, doc).posted
    return doc


def test_khong_du_ton_neu_cong_ty_va_goi_y_cong_ty_khac_cung_kho(env):
    from app.modules.stock import posting_service

    _receive(env, env.company_b, "240")                     # hàng ở kho HL thuộc công ty ABA
    issue = make_doc(env, 2, "XUAT_KHAC", [{"qty": "322"}])  # phiếu xuất đứng tên công ty IDA
    result = posting_service.post_stock_doc(env.db, issue.id, 102, acknowledged=True)
    assert not result.posted
    (shortage,) = [i for i in result.errors if i.message.startswith("Không đủ tồn")]
    assert "công ty Công ty IDA: tồn 0, cần 322" in shortage.message, shortage.message
    assert shortage.message.endswith("; Công ty ABA đang có 240 ở kho này (tồn tính riêng từng công ty)")
    #  Câu không số (người không xem được tồn kho này) không lộ số của công ty khác.
    assert "240" not in shortage.masked_message and "công ty Công ty IDA" in shortage.masked_message


def test_khong_du_ton_khong_goi_y_khi_khong_cong_ty_nao_khac_co_hang(env):
    from app.modules.stock import posting_service

    _receive(env, env.company, "5")
    issue = make_doc(env, 2, "XUAT_KHAC", [{"qty": "8"}])
    result = posting_service.post_stock_doc(env.db, issue.id, 102, acknowledged=True)
    (shortage,) = [i for i in result.errors if i.message.startswith("Không đủ tồn")]
    assert shortage.message.endswith("công ty Công ty IDA: tồn 5, cần 8"), shortage.message


def test_chi_tiet_ma_tach_o_kho_con_theo_cong_ty(env, client_as):  # noqa: F811
    from test_kho_ba_cap_cr810 import _system

    _system(env.db)                                          # dòng Kho tổng và hai kho hệ thống của mô hình ba cấp
    _receive(env, env.company, "80")
    _receive(env, env.company_b, "240")
    viewer = make_user(env, "xem_ton")
    grant(env, viewer, "stock", "all", ("read",))
    res = client_as(viewer).get(f"/api/stock/items/{env.chai.code}")
    assert res.status_code == 200, res.text
    rows = [r for r in res.json()["data"]["subs"] if r["sub_id"] == env.kho.id]
    assert sorted((r["company_name"], D(str(r["qty"]))) for r in rows) == [("Công ty ABA", D("240")), ("Công ty IDA", D("80"))]
    assert all(r["company_id"] for r in rows)
