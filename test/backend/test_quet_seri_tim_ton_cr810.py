"""bao-CR-810 — Tìm theo số seri ở ô tìm màn Tồn kho (plan `doc/erp/kho/plans/261223-quet-seri-tim-ton/plan.md` bản 0.2), máy chủ.

- `q` ở `GET /api/stock/lookup`, `/total-matrix`, `/sites/{id}/matrix` khớp thêm đúng một số seri (như `serial_key`): giữ dòng có mã
  và thương hiệu của seri, cờ `matched_serial` trên dòng; chỉ seri trong phạm vi `stock.read`; hỏi sổ seri một lần mỗi lần gọi.
- `GET /api/stock/items/{code}?brand_id=`: trống là mọi thương hiệu, 0 là hàng chưa có thương hiệu; lọc ô số, kho con, Tiền trong
  kỳ, các lần nhập xuất. `GET /api/stock/items/{code}/flow` lọc theo cùng tham số.
"""
from decimal import Decimal as D

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import make_doc, post
from nhan_hang_factory import build_stock_env, grant, make_user


@pytest.fixture
def env(db):
    from test_kho_ba_cap_cr810 import _system

    built = build_stock_env(db)
    _system(db)                                   # dòng Kho tổng và hai kho hệ thống, màn chi tiết mã cần
    return built


def _client(env, client_as, name="quet_seri", scope="all"):  # noqa: F811
    user = make_user(env, name)
    for entity in ("stock", "stock_doc", "stock_value"):
        grant(env, user, entity, scope, ("read",))
    return client_as(user)


def _receive(env, qty, cost, brand_id, serials=None, **over):
    line = {"qty": qty, "unit_cost": cost, "brand_id": brand_id}
    if serials:
        line["serial_nos"] = serials
    line.update(over.pop("line", {}))
    doc = make_doc(env, 1, "NHAP_KHAC", [line], **over)
    assert post(env, doc).posted
    return doc


def _issue(env, qty, brand_id, serials=None):
    line = {"qty": qty, "brand_id": brand_id}
    if serials:
        line["serial_nos"] = serials
    doc = make_doc(env, 2, "XUAT_KHAC", [line])
    assert post(env, doc).posted
    return doc


def _get(client, url, **params):
    res = client.get(url, params=params)
    assert res.status_code == 200, res.text
    return res.json()["data"]


def _num(value) -> D:
    return D(str(value))


# ── Ô tìm bảng tồn khớp số seri ──────────────────────────────────────────────────────────────────────────────

def _lookup(client, q, mode="item"):
    return _get(client, "/api/stock/lookup", q=q, mode=mode)["items"]


def _keys(rows):
    return sorted((r["product_code"], r["brand_id"], r["matched_serial"]) for r in rows)


def test_q_trung_so_seri_giu_dong_ma_va_thuong_hieu_cua_seri(env, client_as):  # noqa: F811
    _receive(env, "2", "1", env.ida.id, ["QS-1", "QS-2"])
    _receive(env, "4", "1", env.aba.id)                       # cùng mã, thương hiệu khác: không thuộc seri
    client = _client(env, client_as)
    assert _keys(_lookup(client, "QS-1")) == [(env.chai.code, env.ida.id, True)]
    assert _keys(_lookup(client, "  qs-1 ")) == [(env.chai.code, env.ida.id, True)]     # bỏ khoảng trắng, không phân biệt hoa thường
    assert _lookup(client, "QS-") == []                                                  # đầu chuỗi seri không tính
    by_code = _lookup(client, env.chai.code)                                             # tìm theo mã giữ như cũ, không có cờ
    assert _keys(by_code) == sorted([(env.chai.code, env.aba.id, False), (env.chai.code, env.ida.id, False)])


def test_seri_da_ra_lay_thuong_hieu_cua_dong_phieu_gan_nhat(env, client_as):  # noqa: F811
    _receive(env, "2", "1", env.ida.id, ["RA-1", "RA-2"])
    _receive(env, "1", "1", None)                             # dòng chưa có thương hiệu: seri đã ra không được rơi vào đây
    _issue(env, "1", env.ida.id, ["RA-1"])
    assert _keys(_lookup(_client(env, client_as), "RA-1")) == [(env.chai.code, env.ida.id, True)]


def test_seri_chua_co_thuong_hieu_va_cung_so_o_hai_ma(env, client_as):  # noqa: F811
    _receive(env, "1", "1", None, ["TRUNG-1"])
    _receive(env, "1", "1", env.ida.id, ["TRUNG-1"], line={"product_id": env.nhan.id})
    assert _keys(_lookup(_client(env, client_as), "TRUNG-1")) == sorted(
        [(env.chai.code, None, True), (env.nhan.code, env.ida.id, True)])


def test_seri_chua_nhap_va_ky_tu_dai_dien_khong_khop(env, client_as):  # noqa: F811
    from kho_factory import cancel

    gone = _receive(env, "1", "1", env.ida.id, ["HUY-1"])
    assert cancel(env, gone).posted                           # seri về *Chưa nhập*
    _receive(env, "1", "1", env.ida.id, ["A_1"])
    client = _client(env, client_as)
    assert _lookup(client, "HUY-1") == []
    assert _lookup(client, "A%1") == [] and _lookup(client, "AB1") == []


def test_kho_tong_kho_vat_ly_va_tra_ngan_cung_khop_seri(env, client_as):  # noqa: F811
    from app.modules.catalog.model import Warehouse

    total_row = env.db.query(Warehouse).filter(Warehouse.code == "KHOTONG").one()
    site = Warehouse(code="KVL", name="Kho vật lý thử", address="", level=1, sub_kind=0, warehouse_type=2,
                     parent_id=total_row.id, is_group=True, is_active=True)
    env.db.add(site)
    env.db.flush()
    env.kho.parent_id, env.kho.level = site.id, 2                 # Hà Long là kho con của kho vật lý
    env.db.commit()
    _receive(env, "1", "1", env.ida.id, ["KT-1"])
    _receive(env, "3", "1", env.aba.id)
    client = _client(env, client_as)
    total = _get(client, "/api/stock/total-matrix", q="KT-1")["items"]
    assert _keys(total) == [(env.chai.code, env.ida.id, True)]
    subs = _lookup(client, "KT-1", mode="sub")
    assert subs and {(r["brand_id"], r["matched_serial"]) for r in subs} == {(env.ida.id, True)}
    rows = _get(client, f"/api/stock/sites/{site.id}/matrix", q="KT-1")["items"]
    assert _keys(rows) == [(env.chai.code, env.ida.id, True)]


def test_hoi_so_seri_mot_lan_moi_lan_goi(env, client_as, monkeypatch):  # noqa: F811
    from app.modules.stock import serial_lookup

    _receive(env, "1", "1", env.ida.id, ["MOT-1"])
    calls = []
    real = serial_lookup.matched_items
    monkeypatch.setattr(serial_lookup, "matched_items", lambda *a, **k: calls.append(a[2]) or real(*a, **k))
    client = _client(env, client_as)
    for url, params in (("/api/stock/lookup", {"mode": "item"}), ("/api/stock/lookup", {"mode": "sub"}),
                        ("/api/stock/total-matrix", {})):
        calls.clear()
        assert _get(client, url, q="MOT-1", **params)["items"]
        assert calls == ["MOT-1"], url
    calls.clear()
    _get(client, "/api/stock/lookup", mode="item")                   # không gõ gì thì không hỏi sổ seri
    _get(client, f"/api/stock/items/{env.chai.code}")                # chi tiết mã đã biết mã, không hỏi
    assert calls == []


def test_seri_ngoai_pham_vi_khong_khop(env, client_as):  # noqa: F811
    from app.core.auth import perm_cache_clear
    from app.modules.employee.model import Employee

    _receive(env, "1", "1", env.ida.id, ["ABA-1"], company_id=env.company_b.id, line={"product_id": env.nhan.id})
    _receive(env, "2", "1", env.ida.id, line={"product_id": env.nhan.id})      # công ty IDA cũng có mã này, không seri
    staff = Employee(code="NV_QS", full_name="Nhan vien IDA", company_id=env.company.id, is_active=True)
    env.db.add(staff)
    env.db.flush()
    keeper = make_user(env, "xem_cong_ty_minh")
    keeper.employee_id = staff.id
    env.db.commit()
    grant(env, keeper, "stock", "company", ("read",))
    perm_cache_clear(keeper.id)
    assert _lookup(client_as(keeper), "ABA-1") == []
    assert _keys(_lookup(_client(env, client_as), "ABA-1")) == [(env.nhan.code, env.ida.id, True)]


# ── Chi tiết mã lọc theo thương hiệu ─────────────────────────────────────────────────────────────────────────

def _detail(client, code, **params):
    return _get(client, f"/api/stock/items/{code}", **params)


@pytest.fixture
def three_brands(env):
    """IDA nhập 10 giá 2, xuất 3; ABA nhập 4 giá 3; hàng chưa có thương hiệu nhập 1 giá 5."""
    ida_in = _receive(env, "10", "2", env.ida.id)
    ida_out = _issue(env, "3", env.ida.id)
    aba_in = _receive(env, "4", "3", env.aba.id)
    none_in = _receive(env, "1", "5", None)
    return {"ida": {ida_in.id, ida_out.id}, "aba": {aba_in.id}, "none": {none_in.id}}


def test_khong_gui_brand_id_la_moi_thuong_hieu(env, client_as, three_brands):  # noqa: F811
    data = _detail(_client(env, client_as), env.chai.code)
    assert _num(data["kpi"]["qty"]) == 12
    assert {r["doc_id"] for r in data["moves"]} == three_brands["ida"] | three_brands["aba"] | three_brands["none"]
    assert {r["brand_id"] for r in data["subs"]} == {env.ida.id, env.aba.id, None}


def test_brand_id_loc_o_so_kho_con_tien_trong_ky_va_phieu(env, client_as, three_brands):  # noqa: F811
    client = _client(env, client_as)
    data = _detail(client, env.chai.code, brand_id=env.ida.id)
    assert (_num(data["kpi"]["qty"]), _num(data["kpi"]["value"])) == (7, 14)
    assert {r["brand_id"] for r in data["subs"]} == {env.ida.id}
    assert {r["doc_id"] for r in data["moves"]} == three_brands["ida"] and data["moves_total"] == 2
    period = data["period"]
    assert (_num(period["in_value"]), _num(period["out_value"]), _num(period["closing_value"])) == (20, 6, 14)
    aba = _detail(client, env.chai.code, brand_id=env.aba.id)
    assert _num(aba["kpi"]["qty"]) == 4 and {r["doc_id"] for r in aba["moves"]} == three_brands["aba"]


def test_brand_id_0_la_hang_chua_co_thuong_hieu(env, client_as, three_brands):  # noqa: F811
    data = _detail(_client(env, client_as), env.chai.code, brand_id=0)
    assert _num(data["kpi"]["qty"]) == 1
    assert [r["brand_id"] for r in data["subs"]] == [None]
    assert {r["doc_id"] for r in data["moves"]} == three_brands["none"]
    assert _num(data["period"]["in_value"]) == 5


def test_thuong_hieu_khong_co_hang_tra_rong_khong_loi(env, client_as, three_brands):  # noqa: F811
    from app.modules.product.model import ProductBrand

    empty = ProductBrand(code="TRONG", name="Trống", default_company_id=env.company.id)
    env.db.add(empty)
    env.db.commit()
    data = _detail(_client(env, client_as), env.chai.code, brand_id=empty.id)
    assert _num(data["kpi"]["qty"]) == 0 and data["subs"] == [] and data["moves"] == []


def test_brand_id_sai_kieu_bao_400(env, client_as):  # noqa: F811
    res = _client(env, client_as).get(f"/api/stock/items/{env.chai.code}", params={"brand_id": "abc"})
    assert res.status_code == 400


def test_bieu_do_hang_vao_ra_loc_theo_thuong_hieu(env, client_as, three_brands):  # noqa: F811
    client = _client(env, client_as)
    every = _get(client, f"/api/stock/items/{env.chai.code}/flow")
    ida = _get(client, f"/api/stock/items/{env.chai.code}/flow", brand_id=env.ida.id)
    none = _get(client, f"/api/stock/items/{env.chai.code}/flow", brand_id=0)
    assert (_num(every["total_in"]), _num(every["total_out"]), _num(every["closing_qty"])) == (15, 3, 12)
    assert (_num(ida["total_in"]), _num(ida["total_out"]), _num(ida["closing_qty"])) == (10, 3, 7)
    assert (_num(none["total_in"]), _num(none["total_out"])) == (1, 0)


# ── Mục 4: các chỗ seri ở trang chi tiết mã (bản 0.4, R5-R7) ─────────────────────────────────────────────────

def test_gop_dai_chi_so_lien_nhau_toi_da_ba_dai():
    from app.modules.stock.serial_service import compact_ranges

    assert compact_ranges([]) == {"ranges": [], "more": 0}
    assert compact_ranges(["IT010", "IT004", "IT005", "IT006", "IT007", "IT008", "IT009"]) == {"ranges": ["IT004 → IT010"], "more": 0}
    assert compact_ranges(["SN-9", "SN-10", "sn-11"]) == {"ranges": ["SN-9 → sn-11"], "more": 0}
    assert compact_ranges(["A1", "A2", "A4", "B5", "B6", "C1", "C2", "XYZ"]) == {"ranges": ["A1 → A2", "A4", "B5 → B6"], "more": 3}
    assert compact_ranges(["IT01", "IT2"]) == {"ranges": ["IT01", "IT2"], "more": 0}       # khác số chữ số: không liền


def _make_site(env):
    from app.modules.catalog.model import Warehouse

    total_row = env.db.query(Warehouse).filter(Warehouse.code == "KHOTONG").one()
    site = Warehouse(code="KVL", name="Kho vật lý thử", address="", level=1, sub_kind=0, warehouse_type=2,
                     parent_id=total_row.id, is_group=True, is_active=True)
    env.db.add(site)
    env.db.flush()
    env.kho.parent_id, env.kho.level = site.id, 2
    env.db.commit()
    return site


@pytest.fixture
def serial_item(env):
    """IDA nhập 5 seri IT001-IT005, ABA nhập 3 không seri, xuất IDA IT001, IT002."""
    receipt = _receive(env, "5", "1", env.ida.id, [f"IT00{i}" for i in range(1, 6)])
    aba = _receive(env, "3", "1", env.aba.id)
    issue = _issue(env, "2", env.ida.id, ["IT001", "IT002"])
    return {"receipt": receipt.id, "aba": aba.id, "issue": issue.id}


def test_ma_khong_seri_cac_khoa_seri_la_none(env, client_as, three_brands):  # noqa: F811
    data = _detail(_client(env, client_as), env.chai.code)
    assert data["has_serials"] is False
    assert (data["kpi"]["serial_in_stock_qty"], data["kpi"]["serial_left_qty"]) == (None, None)
    assert all(r["serial_qty"] is None and r["serial_ranges"] is None for r in data["subs"])
    assert all(m["serial_ranges"] is None for m in data["moves"])


def test_o_so_va_cot_co_seri_theo_dong_kho_con(env, client_as, serial_item):  # noqa: F811
    client = _client(env, client_as)
    data = _detail(client, env.chai.code)
    assert data["has_serials"] is True
    assert (data["kpi"]["serial_in_stock_qty"], data["kpi"]["serial_left_qty"]) == (3, 2)
    cells = {r["brand_id"]: (r["serial_qty"], r["serial_ranges"]) for r in data["subs"] if r["sub_id"] == env.kho.id}
    assert cells[env.ida.id] == (3, {"ranges": ["IT003 → IT005"], "more": 0})
    assert cells[env.aba.id][0] == 0
    aba = _detail(client, env.chai.code, brand_id=env.aba.id)
    assert (aba["kpi"]["serial_in_stock_qty"], aba["kpi"]["serial_left_qty"]) == (0, 0)       # seri đã ra lọc theo thương hiệu dòng phiếu
    assert _detail(client, env.chai.code, brand_id=env.ida.id)["kpi"]["serial_left_qty"] == 2
    site = _make_site(env)
    at_site = _detail(client, env.chai.code, site_id=site.id)
    assert (at_site["kpi"]["serial_in_stock_qty"], at_site["kpi"]["serial_left_qty"]) == (3, None)   # R5: *đã ra* chỉ ở Kho tổng


def test_cot_so_seri_moi_dong_phieu(env, client_as, serial_item):  # noqa: F811
    data = _detail(_client(env, client_as), env.chai.code)
    by_doc = {m["doc_id"]: m for m in data["moves"]}
    assert by_doc[serial_item["receipt"]]["serial_ranges"] == {"ranges": ["IT001 → IT005"], "more": 0}
    assert by_doc[serial_item["issue"]]["serial_ranges"] == {"ranges": ["IT001 → IT002"], "more": 0}
    assert by_doc[serial_item["aba"]]["serial_ranges"] is None
    assert all(m["doc_line_id"] for m in data["moves"])


def test_loc_serial_bo_gioi_han_ky_ton_sau_van_dung(env, client_as, serial_item):  # noqa: F811
    from kho_factory import cancel

    client = _client(env, client_as)
    data = _detail(client, env.chai.code, serial="it001", date_from="2099-01-01", date_to="2099-01-31")
    assert [(m["doc_id"], _num(m["balance_qty"])) for m in data["moves"]] == [(serial_item["receipt"], 5),
                                                                              (serial_item["issue"], 6)]
    assert data["moves_total"] == 2 and data["moves_opening_qty"] is None
    assert [m["doc_id"] for m in _detail(client, env.chai.code, serial="IT003")["moves"]] == [serial_item["receipt"]]
    assert _detail(client, env.chai.code, serial="KHONG-CO")["moves"] == []
    from app.modules.stock.model import StockDoc

    issue = env.db.get(StockDoc, serial_item["issue"])
    assert cancel(env, issue).posted                                 # phiếu hủy chép seri của phiếu gốc nên cũng hiện
    moves = _detail(client, env.chai.code, serial="IT001")["moves"]
    assert len(moves) == 3 and moves[-1]["is_reversal"] and _num(moves[-1]["balance_qty"]) == 8


# ── Sửa sau rà máy chủ (biên bản ra-ma-may-chu.md) ───────────────────────────────────────────────────────────

def test_khoa_noi_bo_tren_duong_dan_bi_bo_qua(env, client_as):  # noqa: F811
    _receive(env, "1", "1", env.ida.id, ["NB-1"])
    client = _client(env, client_as)
    for url, params in (("/api/stock/lookup", {"mode": "item"}), ("/api/stock/total-matrix", {})):
        rows = _get(client, url, q="NB-1", _serial_hits="x", **params)["items"]
        assert _keys(rows) == [(env.chai.code, env.ida.id, True)], url
    assert _detail(client, env.chai.code, q="NB-1", _serial_hits="x")["has_serials"] is True


def test_tu_so_seri_chi_dem_ngan_o_ton_cong(env, client_as, serial_item):  # noqa: F811
    from app.modules.catalog.model import Warehouse

    site = _make_site(env)
    scrap = Warehouse(code="KVL-HUY", name="Chờ hủy thử", address="", level=2, sub_kind=5, warehouse_type=2,
                      parent_id=site.id, is_group=False, uses_stock_ledger=True, is_active=True)
    env.db.add(scrap)
    env.db.commit()
    _receive(env, "2", "1", env.ida.id, ["HUY-A", "HUY-B"])
    to_scrap = make_doc(env, 3, "CHUYEN_HUY", [{"qty": "2", "brand_id": env.ida.id, "to_brand_id": env.ida.id,
                                                "serial_nos": ["HUY-A", "HUY-B"]}],
                        warehouse_id=env.kho.id, to_warehouse_id=scrap.id, note="Hỏng")
    result = post(env, to_scrap)
    assert result.posted, [i.message for i in result.errors]
    client = _client(env, client_as)
    for params in ({}, {"site_id": site.id}):
        data = _detail(client, env.chai.code, **params)
        assert data["kpi"]["serial_in_stock_qty"] == 3, params            # không gồm 2 seri ở ngăn Chờ hủy
        assert _num(data["kpi"]["qty"]) >= data["kpi"]["serial_in_stock_qty"]
        assert {r["sub_id"]: r["serial_qty"] for r in data["subs"] if r["brand_id"] == env.ida.id}[scrap.id] == 2


# ── G1 (rà giao diện quét seri): lọc thương hiệu ở sổ seri không bỏ sót seri đã ra ───────────────────────────

def _serial_nos(client, **params):
    return [r["serial_no"] for r in _get(client, "/api/stock/serials", **params)["items"]]


def test_loc_thuong_hieu_tim_seri_da_ra_ra_mot_dong(env, client_as, serial_item):  # noqa: F811
    client = _client(env, client_as)
    assert _serial_nos(client, q="IT001", brand_id=env.ida.id) == ["IT001"]
    assert _serial_nos(client, q="IT001", brand_id=env.aba.id) == []


def test_loc_thuong_hieu_khong_loc_trang_thai_ra_ca_trong_kho_va_da_ra(env, client_as, serial_item):  # noqa: F811
    client = _client(env, client_as)
    assert _serial_nos(client, brand_id=env.ida.id) == ["IT001", "IT002", "IT003", "IT004", "IT005"]
    assert _serial_nos(client, brand_id=env.ida.id, status=2) == ["IT001", "IT002"]
    assert _serial_nos(client, brand_id=env.ida.id, status=1) == ["IT003", "IT004", "IT005"]


def test_brand_id_0_khong_lan_seri_da_ra_cua_thuong_hieu_khac(env, client_as, serial_item):  # noqa: F811
    _receive(env, "2", "1", None, ["NB-1", "NB-2"])
    _issue(env, "1", None, ["NB-2"])
    client = _client(env, client_as)
    assert _serial_nos(client, brand_id=0) == ["NB-1", "NB-2"]
    assert _serial_nos(client, brand_id=0, status=2) == ["NB-2"]
    assert _serial_nos(client, brand_id=env.ida.id, status=2) == ["IT001", "IT002"]
