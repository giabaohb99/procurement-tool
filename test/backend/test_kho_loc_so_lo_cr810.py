"""bao-CR-810 — quản theo lô đợt 1 (`doc/erp/kho/plans/261225-quan-theo-lo/hop-dong-dot-1.md`): ô lọc *Số lô* ở KB02, KB05 và bản
xuất (M1), `first_doc_date` của một lô theo phạm vi người xem (M2). Dữ liệu theo đúng mục *Bài kiểm máy chủ* của hợp đồng."""
from datetime import date
from decimal import Decimal as D
from io import BytesIO

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import build_stock_env, issue, receipt


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _lot(env, lot_no, product=None):
    from app.modules.stock import lot_service

    return lot_service.ensure_lots(env.db, product or env.chai, None, [{"lot_no": lot_no}])[0]


@pytest.fixture
def lots(env):
    """L-0512 nhận 500 ngày 20/11, xuất 80 ngày 05/12; L-1101 cùng mã nhận 300 ngày 01/12."""
    l0512, l1101 = _lot(env, "L-0512"), _lot(env, "L-1101")
    receipt(env, 500, 1000, line={"lot_id": l0512.id}, doc_date=date(2026, 11, 20))
    receipt(env, 300, 1000, line={"lot_id": l1101.id}, doc_date=date(2026, 12, 1))
    issue(env, 80, line={"lot_id": l0512.id}, doc_date=date(2026, 12, 5))
    receipt(env, 40, 1000, doc_date=date(2026, 12, 2))                       # hàng không lô
    return {"L-0512": l0512, "L-1101": l1101}


def _client(world, client_as, scope="all"):  # noqa: F811
    actor = world.actor("a1")
    actor.grant("stock", scope, actions=("read", "export"))
    return client_as(actor)


def _report(client, code, **params):
    res = client.get(f"/api/stock/reports/{code}", params={"page_size": 500, **params})
    assert res.status_code == 200, res.text
    return res.json()["data"]


def test_kb02_loc_so_lo_ton_sau_giao_dich_da_cong_dau_ky(env, lots, world, client_as):  # noqa: F811
    client = _client(world, client_as)
    kb02 = next(r for r in client.get("/api/stock/reports").json()["data"]["items"] if r["code"] == "KB02")
    keys = [f["key"] for f in kb02["filters"]]
    assert keys.index("lot_no") == keys.index("item_group") + 1                # sau Phân loại hàng
    rows = _report(client, "KB02", date_from="2026-12-01", date_to="2026-12-31", lot_no=" l-0512 ")["items"]
    assert [(r["lot_no"], D(str(r["qty"])), D(str(r["balance_after"]))) for r in rows] == [("L-0512", D(-80), D(420))]


def test_kb05_loc_so_lo_an_dong_khong_lo(env, lots, world, client_as):  # noqa: F811
    client = _client(world, client_as)
    kb05 = next(r for r in client.get("/api/stock/reports").json()["data"]["items"] if r["code"] == "KB05")
    keys = [f["key"] for f in kb05["filters"]]
    assert keys.index("lot_no") == keys.index("product_id") + 1                # sau Mã hàng
    for extra in ({}, {"include_no_lot": "1"}):
        rows = _report(client, "KB05", lot_no="0512", **extra)["items"]
        assert [(r["lot_no"], D(str(r["qty"]))) for r in rows] == [("L-0512", D(420))]


def test_ky_tu_phan_tram_la_chu_thuong_va_khong_khop_ra_rong(env, lots, world, client_as):  # noqa: F811
    client = _client(world, client_as)
    assert _report(client, "KB05", lot_no="%")["items"] == []
    assert _report(client, "KB05", lot_no="_")["items"] == []
    assert _report(client, "KB05", lot_no="khong-co")["items"] == []
    assert _report(client, "KB02", date_from="2026-11-01", date_to="2026-12-31", lot_no="khong-co")["items"] == []


def test_hai_ma_cung_so_lo_ra_ca_hai_them_ma_con_mot(env, lots, world, client_as):  # noqa: F811
    nhan_lot = _lot(env, "L-0512", env.nhan)
    receipt(env, 7, 1000, line={"product_id": env.nhan.id, "lot_id": nhan_lot.id}, doc_date=date(2026, 12, 3))
    client = _client(world, client_as)
    rows = _report(client, "KB05", lot_no="L-0512")["items"]
    assert sorted((r["product_code"], D(str(r["qty"]))) for r in rows) == [("CHT9001", D(420)), ("NHD9001", D(7))]
    rows = _report(client, "KB05", lot_no="L-0512", product_id=env.nhan.id)["items"]
    assert [(r["product_code"], D(str(r["qty"]))) for r in rows] == [("NHD9001", D(7))]


def test_pham_vi_mot_cong_ty_khong_lo_dong_va_ngay_cua_cong_ty_kia(env, world, client_as):  # noqa: F811
    from app.modules.company.model import Company

    env.company = env.db.query(Company).filter(Company.id == world.co["A"]).one()
    env.company_b = env.db.query(Company).filter(Company.id == world.co["B"]).one()
    lot = _lot(env, "L-0777")
    receipt(env, 9, 1000, line={"lot_id": lot.id}, doc_date=date(2026, 11, 2), company_id=env.company_b.id)
    receipt(env, 5, 1000, line={"lot_id": lot.id}, doc_date=date(2026, 12, 4))
    client = _client(world, client_as, scope="company")
    rows = _report(client, "KB05", lot_no="0777")["items"]
    assert [D(str(r["qty"])) for r in rows] == [D(5)]
    rows = _report(client, "KB02", date_from="2026-11-01", date_to="2026-12-31", lot_no="0777")["items"]
    assert [D(str(r["qty"])) for r in rows] == [D(5)]
    data = client.get(f"/api/stock/lots/{lot.id}").json()["data"]
    assert data["first_doc_date"] == "2026-12-04"                            # không lộ 02/11 của công ty kia
    everyone = world.actor("a2")
    everyone.grant("stock", "all", actions=("read",))
    assert client_as(everyone).get(f"/api/stock/lots/{lot.id}").json()["data"]["first_doc_date"] == "2026-11-02"
    fresh = _lot(env, "L-MOI")
    assert client_as(everyone).get(f"/api/stock/lots/{fresh.id}").json()["data"]["first_doc_date"] is None


def test_ban_xuat_excel_cung_so_dong_va_ghi_o_loc_so_lo(env, lots, world, client_as):  # noqa: F811
    import openpyxl

    client = _client(world, client_as)
    for code, params in (("KB02", {"date_from": "2026-11-01", "date_to": "2026-12-31"}), ("KB05", {"include_no_lot": "1"})):
        shown = _report(client, code, lot_no="0512", **params)["items"]
        res = client.get(f"/api/stock/reports/{code}/export", params={"lot_no": "0512", **params})
        assert res.status_code == 200, res.text
        sheet = openpyxl.load_workbook(BytesIO(res.content)).active
        cells = [[c for c in row if c is not None] for row in sheet.iter_rows(values_only=True)]
        assert sum(1 for row in cells if "L-0512" in row) == len(shown) > 0
        assert any(any(isinstance(c, str) and "Số lô" in c and "0512" in c for c in row) for row in cells) or any(
            "Số lô" in row and "0512" in row for row in cells), cells[:8]


def test_kb02_lot_id_khop_dung_mot_lo_o_so_lo_van_khop_mot_phan(env, lots, world, client_as):  # noqa: F811
    """Siết KB02 (A1 25/12): tham số ẩn `lot_id` khớp đúng một lô cho nút G2; ô *Số lô* gõ tay vẫn khớp một phần."""
    l05 = _lot(env, "L-05")
    receipt(env, 6, 1000, line={"lot_id": l05.id}, doc_date=date(2026, 12, 6))
    client = _client(world, client_as)
    kb02 = next(r for r in client.get("/api/stock/reports").json()["data"]["items"] if r["code"] == "KB02")
    assert "lot_id" not in [f["key"] for f in kb02["filters"]]               # không lên khung lọc
    period = {"date_from": "2026-12-01", "date_to": "2026-12-31"}
    typed = _report(client, "KB02", lot_no="L-05", **period)["items"]
    assert sorted(r["lot_no"] for r in typed) == ["L-05", "L-0512"]           # gõ tay: khớp một phần
    rows = _report(client, "KB02", lot_id=l05.id, **period)["items"]
    assert [(r["lot_no"], D(str(r["qty"])), D(str(r["balance_after"]))) for r in rows] == [("L-05", D(6), D(6))]
    rows = _report(client, "KB02", lot_id=lots["L-0512"].id, lot_no="L-05", **period)["items"]
    assert [(r["lot_no"], D(str(r["qty"]))) for r in rows] == [("L-0512", D(-80))]   # hai ô cùng có: thỏa cả hai
    assert client.get("/api/stock/reports/KB02", params={"lot_id": "abc", **period}).status_code == 400
    res = client.get("/api/stock/reports/KB02/export", params={"lot_id": l05.id, **period})
    assert res.status_code == 200, res.text
    import openpyxl

    cells = [c for row in openpyxl.load_workbook(BytesIO(res.content)).active.iter_rows(values_only=True) for c in row if c]
    assert any(isinstance(c, str) and "Lô: L-05" in c for c in cells), cells[:8]
