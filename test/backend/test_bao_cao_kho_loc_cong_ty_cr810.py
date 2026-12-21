"""bao-CR-810 U3 (biên bản `doc/erp/kho/kiem-thu/261221-danh-gia-bo-loc-kho.md`): ô lọc Công ty cho KB02, KB03, KB05, KB15.

Kế toán khóa sổ theo từng công ty, mà một kho chứa hàng của nhiều công ty nên lọc theo kho không thay được. Lọc công ty chỉ thu
hẹp thêm: phạm vi `stock` của người xem vẫn áp, công ty ngoài phạm vi không lọt ra dù gõ id lên đường dẫn.
"""
from decimal import Decimal

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import days_ago, receipt
from test_bao_cao_kho_cum_d_cr810 import _report, _scrap_world, env  # noqa: F401 — fixture `env` dùng chung
from test_kho_bao_cao import _client, _env

D = Decimal


def _seed_two_companies(db, world):
    env = _env(db, world)
    receipt(env, 10, 1000, doc_date=days_ago(3))                                                    # công ty A
    receipt(env, 4, 2000, doc_date=days_ago(2), company_id=env.company_b.id, line={"brand_id": env.aba.id})   # công ty B
    return env


def test_danh_muc_khai_o_cong_ty_cho_bon_mau(db, world, client_as):
    _env(db, world)
    items = {r["code"]: r for r in _client(world, client_as).get("/api/stock/reports").json()["data"]["items"]}
    for code in ("KB02", "KB03", "KB05", "KB14", "KB15", "KB16"):
        company = [f for f in items[code]["filters"] if f["key"] == "company_id"]
        assert company == [{"key": "company_id", "label": "Công ty", "type": "company", "required": False}], code


def test_kb02_kb03_loc_theo_cong_ty(db, world, client_as):
    env = _seed_two_companies(db, world)
    client = _client(world, client_as)
    period = {"date_from": str(days_ago(10))}
    assert len(_report(client, "KB02", **period)["items"]) == 2
    only_b = _report(client, "KB02", company_id=env.company_b.id, **period)["items"]
    assert [(D(str(r["qty"])), r["company_id"]) for r in only_b] == [(D("4"), env.company_b.id)]

    every = _report(client, "KB03", **period)["items"]
    assert sorted(D(str(r["closing_qty"])) for r in every) == [D("4"), D("10")]
    only_a = _report(client, "KB03", company_id=env.company.id, **period)["items"]
    assert [(D(str(r["closing_qty"])), D(str(r["closing_value"]))) for r in only_a] == [(D("10"), D("10000"))]


def test_xuat_excel_kb03_cung_loc_cong_ty(db, world, client_as):
    import io

    from openpyxl import load_workbook

    env = _seed_two_companies(db, world)
    res = _client(world, client_as).get("/api/stock/reports/KB03/export",
                                        params={"date_from": str(days_ago(10)), "company_id": env.company_b.id})
    assert res.status_code == 200 and res.content[:2] == b"PK"
    sheet = load_workbook(io.BytesIO(res.content)).active
    head = int(sheet.freeze_panes[1:]) - 1                                     # dòng tiêu đề cột, dưới khối đầu tệp
    assert sheet.max_row == head + 2 and sheet.cell(head + 2, 1).value == "Tổng"   # một dòng của công ty B + dòng Tổng


def test_loc_cong_ty_ngoai_pham_vi_khong_lot(db, world, client_as):
    """Người chỉ được xem công ty A gõ id công ty B lên đường dẫn: bảng rỗng, không ra dòng của B."""
    env = _seed_two_companies(db, world)
    chi_a = _client(world, client_as, "a1", scope="company")
    period = {"date_from": str(days_ago(10))}
    assert _report(chi_a, "KB02", company_id=env.company_b.id, **period)["items"] == []
    assert _report(chi_a, "KB03", company_id=env.company_b.id, **period)["items"] == []
    assert _report(chi_a, "KB05", company_id=env.company_b.id)["items"] == []
    assert len(_report(chi_a, "KB02", company_id=env.company.id, **period)["items"]) == 1


def test_kb15_loc_theo_cong_ty(env, client_as):  # noqa: F811 — fixture `env` của báo cáo cụm d
    from app.modules.stock.model import StockBalance

    _scrap_world(env)
    lot = env.nm_subs["NML"]
    env.db.add(StockBalance(company_id=env.company_b.id, warehouse_id=lot.id, product_id=env.chai.id,
                            product_code=env.chai.code, brand_id=env.ida.id, condition=2, owner_type=1, owner_id=0,
                            qty=D("3"), value=D("300"), avg_cost=D("100")))
    env.db.commit()
    client = client_as(env.viewer)
    every = {r["kind_label"]: r for r in _report(client, "KB15")["items"]}
    assert D(str(every["Lỗi"]["qty"])) == D("3") and "Chờ hủy" in every
    only_b = _report(client, "KB15", company_id=env.company_b.id)["items"]
    assert [(r["kind_label"], D(str(r["qty"])), D(str(r["value"]))) for r in only_b] == [("Lỗi", D("3"), D("300"))]
    only_a = {r["kind_label"] for r in _report(client, "KB15", company_id=env.company.id)["items"]}
    assert only_a == {"Chờ hủy"}
