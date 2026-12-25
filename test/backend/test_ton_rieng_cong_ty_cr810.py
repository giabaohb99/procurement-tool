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


def _shortage(env, actor_id):
    from app.modules.stock import posting_service

    issue = make_doc(env, 2, "XUAT_KHAC", [{"qty": "322"}])  # phiếu xuất đứng tên công ty IDA
    result = posting_service.post_stock_doc(env.db, issue.id, actor_id, acknowledged=True)
    assert not result.posted
    (shortage,) = [i for i in result.errors if i.message.startswith("Không đủ tồn")]
    return shortage


def test_khong_du_ton_neu_cong_ty_va_goi_y_so_khi_nguoi_bam_xem_duoc_cong_ty_kia(env):
    _receive(env, env.company_b, "240")                     # hàng ở kho HL thuộc công ty ABA
    boss = make_user(env, "quan_ly_kho")
    grant(env, boss, "stock", "all", ("read",))
    shortage = _shortage(env, boss.id)
    #  L8-12 (A1 chốt 25/12): không lặp chữ *công ty*, nói tồn của công ty nào, phần của công ty khác và việc phải làm.
    assert ": tồn của Công ty IDA là 0, cần 322; kho còn 240 của công ty khác (Công ty ABA), tồn tính riêng từng công ty; " \
           "giảm số lượng dòng này hoặc nhập thêm hàng cho Công ty IDA trước" in shortage.message, shortage.message
    assert "công ty Công ty" not in shortage.message
    #  Câu không số (người không xem được tồn kho này) không có gợi ý, không lộ số.
    assert "240" not in shortage.masked_message and ", Công ty IDA" in shortage.masked_message
    assert "công ty Công ty" not in shortage.masked_message


def test_nguoi_bam_khong_xem_duoc_ton_cong_ty_kia_chi_thay_ten(env):
    _receive(env, env.company_b, "240")
    clerk = make_user(env, "nguoi_lap_khong_xem_ton")       # không có stock.read nào
    shortage = _shortage(env, clerk.id)
    assert "; kho còn hàng của công ty khác (Công ty ABA), tồn tính riêng từng công ty;" in shortage.message, shortage.message
    assert "240" not in shortage.message


def test_khong_du_ton_khong_goi_y_khi_khong_cong_ty_nao_khac_co_hang(env):
    from app.modules.stock import posting_service

    _receive(env, env.company, "5")
    issue = make_doc(env, 2, "XUAT_KHAC", [{"qty": "8"}])
    result = posting_service.post_stock_doc(env.db, issue.id, 102, acknowledged=True)
    (shortage,) = [i for i in result.errors if i.message.startswith("Không đủ tồn")]
    assert shortage.message.endswith(": tồn của Công ty IDA là 5, cần 8; giảm số lượng dòng này hoặc nhập thêm hàng cho Công ty "
                                     "IDA trước"), shortage.message


def test_chi_tiet_ma_tach_o_kho_con_theo_cong_ty(env, client_as):  # noqa: F811
    from test_kho_ba_cap_cr810 import _system

    _system(env.db)                                          # dòng Kho tổng và hai kho hệ thống của mô hình ba cấp
    own = _receive(env, env.company, "80")
    other = _receive(env, env.company_b, "240")
    viewer = make_user(env, "xem_ton")
    grant(env, viewer, "stock", "all", ("read",))
    res = client_as(viewer).get(f"/api/stock/items/{env.chai.code}")
    assert res.status_code == 200, res.text
    rows = [r for r in res.json()["data"]["subs"] if r["sub_id"] == env.kho.id]
    assert sorted((r["company_name"], D(str(r["qty"]))) for r in rows) == [("Công ty ABA", D("240")), ("Công ty IDA", D("80"))]
    assert all(r["company_id"] for r in rows)
    #  Ô *Vào gần nhất* cũng theo công ty của dòng: phiếu nhập IDA ở dòng IDA, phiếu nhập ABA ở dòng ABA.
    assert {r["company_name"]: r["last_in_doc_id"] for r in rows} == {"Công ty IDA": own.id, "Công ty ABA": other.id}


def test_nguoi_bam_chi_xem_ton_cong_ty_minh_khong_thay_so_cong_ty_kia(env):
    from app.core.auth import perm_cache_clear
    from app.modules.employee.model import Employee

    _receive(env, env.company_b, "240")
    staff = Employee(code="NV_IDA", full_name="Nhan vien IDA", company_id=env.company.id, is_active=True)
    env.db.add(staff)
    env.db.flush()
    keeper = make_user(env, "xem_ton_cong_ty_minh")
    keeper.employee_id = staff.id
    env.db.commit()
    grant(env, keeper, "stock", "company", ("read",))      # xem tồn công ty IDA, không xem được ABA
    perm_cache_clear(keeper.id)
    shortage = _shortage(env, keeper.id)
    assert "; kho còn hàng của công ty khác (Công ty ABA), tồn tính riêng từng công ty;" in shortage.message, shortage.message


def _names(warehouse: str, bins: dict) -> dict:
    return {"products": {7: "CHAI"}, "warehouses": {5: warehouse}, "brands": {3: "IDA"}, "conditions": {},
            "companies": {}, "bins": bins}


def test_cau_khong_du_ton_neu_ngan_dung_duoc():
    """Soát dev 21/12 (g): ngăn Dùng được ghi tên kho vật lý, câu báo thêm *(ngăn Dùng được)* để biết thiếu ở ngăn nào."""
    from app.modules.stock.posting_service import BalanceKey, _describe

    key = BalanceKey(1, 5, 7, 3, 1, None, 1, 0)
    assert _describe(key, _names("Kho Dego Cần Thơ", {5: "Dùng được"})) == \
        "mã CHAI, Kho Dego Cần Thơ (ngăn Dùng được), thương hiệu IDA"
    #  Tên đã kết thúc bằng tên ngăn (*Kho Lab Dego › Lỗi*): không ghi lại. Kho cũ chưa xếp ba cấp: không có ngăn.
    assert _describe(key, _names("Kho Lab Dego › Lỗi", {5: "Lỗi"})) == "mã CHAI, Kho Lab Dego › Lỗi, thương hiệu IDA"
    assert _describe(key, _names("Kho VTBB", {})) == "mã CHAI, Kho VTBB, thương hiệu IDA"
