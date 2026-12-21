"""bao-CR-810 — biểu đồ và khối tóm tắt của báo cáo kho (plan `doc/erp/kho/plans/261219-bieu-do-va-bao-cao-kho/plan.md`):
đường `items/{mã}/flow` (Hàng vào ra), `group` / `keywords` của danh sách báo cáo, `tiles` / `chart` của KB03, KB07, KB15, KB16,
trang tổng quan `reports/overview`.

Số mong đợi tính tay từ `_scrap_world` (NM1 nhận 100, TM1 nhận 20 giá 1.000 cách đây 20 ngày; trong 10 ngày: chuyển 30 sang Chờ
hủy, xuất hủy 10, chuyển 20 sang kho TM, chuyển 5 TM1 sang TM2).
"""
from decimal import Decimal

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import cancel, days_ago, receipt
from nhan_hang_factory import grant, make_user
from test_bao_cao_kho_cum_d_cr810 import _bal, _n, _report, _scrap_world, env  # noqa: F401 — fixture dùng chung

D = Decimal


def _flow(client, code, **params):
    res = client.get(f"/api/stock/items/{code}/flow", params=params)
    assert res.status_code == 200, res.text
    return res.json()["data"]


def _blind(env, name):
    user = make_user(env, name)
    grant(env, user, "stock", "all", ("read",))
    return user


# ── Hàng vào ra ở chi tiết mã ─────────────────────────────────────────────────────────────────────────────────────────

def test_flow_kho_vat_ly_bo_chuyen_noi_bo_va_ton_cuoi_khop(env, client_as):
    _scrap_world(env)
    client = client_as(env.viewer)
    data = _flow(client, env.chai.code, site_id=env.nm.id, date_from=str(days_ago(10)))
    #  NM: đầu 100; chuyển sang Chờ hủy cùng kho không tính; xuất hủy 10 và chuyển 20 sang TM là xuất.
    assert (data["bucket"], _n(data["opening_qty"]), _n(data["total_in"]), _n(data["total_out"]), _n(data["closing_qty"])) == (
        "week", D("100"), D("0"), D("30"), D("70"))
    assert _n(data["points"][-1]["end_qty"]) == D("70")
    assert sum(p["doc_count"] for p in data["points"]) == 2
    #  Kho tổng: mọi phiếu chuyển là nội bộ, chỉ còn xuất hủy 10.
    total = _flow(client, env.chai.code, date_from=str(days_ago(10)))
    assert (_n(total["opening_qty"]), _n(total["total_in"]), _n(total["total_out"]), _n(total["closing_qty"])) == (
        D("120"), D("0"), D("10"), D("110"))


def test_flow_mac_dinh_90_ngay_theo_tuan_va_khoang_dai_theo_thang(env, client_as):
    _scrap_world(env)
    client = client_as(env.viewer)
    data = _flow(client, env.chai.code)
    assert (data["date_to"], data["bucket"]) == (str(days_ago(0)), "week")
    assert data["date_from"] == str(days_ago(89))
    assert data["points"][0]["start"] == data["date_from"] and data["points"][-1]["end"] == data["date_to"]
    assert 13 <= len(data["points"]) <= 14
    assert _n(data["total_in"]) == D("120")                     # hai phiếu nhập 20 ngày trước nằm trong 90 ngày
    year = _flow(client, env.chai.code, date_from=str(days_ago(200)))
    assert year["bucket"] == "month"


def test_flow_huy_phieu_nhap_tru_vao_cot_nhap(env, client_as):
    doc = receipt(env, "50", "10", warehouse_id=env.nm_subs["NM1"].id, doc_date=days_ago(5))
    result = cancel(env, doc)
    assert result.posted, [i.message for i in result.errors]
    data = _flow(client_as(env.viewer), env.chai.code, site_id=env.nm.id, date_from=str(days_ago(10)))
    assert (_n(data["total_in"]), _n(data["total_out"]), _n(data["closing_qty"])) == (D("0"), D("0"), D("0"))


def test_flow_khoang_khong_co_dong_so_va_loi_dau_vao(env, client_as):
    _scrap_world(env)
    client = client_as(env.viewer)
    empty = _flow(client, env.nhan.code, date_from=str(days_ago(30)))
    assert (_n(empty["opening_qty"]), _n(empty["closing_qty"])) == (D("0"), D("0"))
    assert all(_n(p["in_qty"]) == 0 and _n(p["out_qty"]) == 0 and p["doc_count"] == 0 for p in empty["points"])
    assert client.get("/api/stock/items/KHONG-CO/flow").status_code == 404
    code = env.chai.code
    assert client.get(f"/api/stock/items/{code}/flow", params={"bucket": "day"}).status_code == 400
    assert client.get(f"/api/stock/items/{code}/flow",
                      params={"date_from": str(days_ago(1)), "date_to": str(days_ago(5))}).status_code == 400


# ── Danh sách báo cáo: nhóm, chữ khóa ──────────────────────────────────────────────────────────────────────────────

def test_danh_sach_bao_cao_co_nhom_va_chu_khoa(env, client_as):
    data = client_as(env.viewer).get("/api/stock/reports").json()["data"]
    groups = [g["key"] for g in data["groups"]]
    assert groups == ["stock", "movement", "value", "control", "accounting"]
    by_code = {r["code"]: r for r in data["items"]}
    assert all(r["group"] in groups for r in data["items"])
    assert by_code["KB15"]["group"] == "control" and by_code["KB14"]["group"] == "accounting"
    assert "hết hạn" in by_code["KB05"]["keywords"]


# ── Khối tóm tắt ───────────────────────────────────────────────────────────────────────────────────────────────────

def _age_world(env):
    from app.modules.stock.model import StockBalance

    _bal(env, env.nm_subs["NM1"], "10", "1000")
    _bal(env, env.nm_subs["NM1"], "4", "2000", product=env.nhan)
    old = env.db.query(StockBalance).filter(StockBalance.product_id == env.nhan.id).one()
    old.last_in_date = days_ago(400)
    env.db.commit()


def test_kb07_tom_tat_thanh_chia_phan_theo_tuoi_va_bam_loc(env, client_as):
    _age_world(env)
    client = client_as(env.viewer)
    data = _report(client, "KB07")
    tiles = {t["key"]: t for t in data["tiles"]}
    assert (_n(tiles["value"]["value"]), tiles["dead"]["value"], tiles["dead"]["filter"]) == (D("3000"), 1, {"age_group": "dead"})
    chart = data["chart"]
    assert (chart["kind"], chart["unit"], chart["filter_key"]) == ("stack_100", "money", "age_group")
    assert {p["key"]: _n(p["value"]) for p in chart["parts"]} == {"moving": D("1000"), "slow": D("0"), "dead": D("2000")}
    #  Đang lọc một nhóm: bảng chỉ còn nhóm đó, hình vẫn đủ ba nhóm.
    dead = _report(client, "KB07", age_group="dead")
    assert len(dead["items"]) == 1
    assert {p["key"]: _n(p["value"]) for p in dead["chart"]["parts"]}["moving"] == D("1000")
    #  Không xem được giá: không ô tiền, hình đếm dòng.
    blind = _report(client_as(_blind(env, "khong_gia_07")), "KB07")
    assert {t["kind"] for t in blind["tiles"]} == {"int"}
    assert blind["chart"]["unit"] == "count"
    assert {p["key"]: p["value"] for p in blind["chart"]["parts"]} == {"moving": 1, "slow": 0, "dead": 1}


def test_kb03_thac_gia_tri_khop_cuoi_ky(env, client_as):
    _scrap_world(env)
    client = client_as(env.viewer)
    data = _report(client, "KB03", group_by="site", date_from=str(days_ago(10)))
    parts = {p["key"]: _n(p["value"]) for p in data["chart"]["parts"]}
    assert (parts["opening"], parts["out"], parts["closing"]) == (D("120000"), D("-10000"), D("110000"))
    assert parts["opening"] + parts["in"] + parts["out"] + parts["transfer"] + parts["adjust"] == parts["closing"]
    blind = _report(client_as(_blind(env, "khong_gia_03")), "KB03", date_from=str(days_ago(10)))
    assert blind["chart"] is None and [t["key"] for t in blind["tiles"]] == ["codes"]


def test_kb15_kb16_thanh_ngang_theo_kho(env, client_as):
    _scrap_world(env)
    _bal(env, env.nm_subs["NML"], "5", "500", condition=2)
    client = client_as(env.viewer)
    kb15 = _report(client, "KB15")
    assert kb15["chart"]["filter_key"] == "sub_kind"
    [nm] = kb15["chart"]["items"]
    assert (nm["label"], nm["site_id"]) == ("Nhà máy thử", env.nm.id)
    assert sorted(_n(v) for v in nm["values"].values()) == [D("500"), D("20000")]
    kb16 = _report(client, "KB16")
    tiles = {t["key"]: _n(t["value"]) for t in kb16["tiles"]}
    assert (tiles["book"], tiles["scrap"], tiles["defect"]) == (D("110500"), D("20000"), D("500"))
    items = {i["label"]: i for i in kb16["chart"]["items"]}
    assert "Kho tổng" not in items
    assert _n(items["Nhà máy thử"]["values"]["usable"]) == D("50000") and items["Nhà máy thử"]["site_id"] == env.nm.id


# ── Trang tổng quan ────────────────────────────────────────────────────────────────────────────────────────────────

def test_tong_quan_o_so_va_ba_bieu_do(env, client_as):
    _scrap_world(env)
    _bal(env, env.nm_subs["NML"], "5", "500", condition=2)
    res = client_as(env.viewer).get("/api/stock/reports/overview")
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    tiles = {t["key"]: t for t in data["tiles"]}
    assert tiles["items_in_stock"]["value"] == 1
    assert (_n(tiles["defect_scrap"]["value"]), tiles["defect_scrap"]["report"]) == (D("20500"), "KB15")
    assert (tiles["docs"]["value"], tiles["docs"]["hint"]) == (3, "nhập 2, xuất 1")    # chuyển kho không tính
    charts = {c["key"]: c for c in data["charts"]}
    stock = {i["label"]: _n(i["values"]["stock"]) for i in charts["stock_by_site"]["items"]}
    assert stock["Nhà máy thử"] == D("50500")                                      # không gồm 20.000 chờ hủy
    assert charts["doc_flow"]["report"] == "KB03"                                    # soát dev 21/12: không dẫn KB14
    flow = charts["doc_flow"]["points"]
    assert (sum(p["in_docs"] for p in flow), sum(p["out_docs"] for p in flow)) == (2, 1)
    assert flow[-1]["end"] == str(days_ago(0))
    blind = client_as(_blind(env, "khong_gia_tq")).get("/api/stock/reports/overview").json()["data"]
    assert all(t["kind"] != "money" for t in blind["tiles"])
    assert {c["unit"] for c in blind["charts"]} == {"count"}


def test_tong_quan_bieu_do_ton_bo_kho_dang_van_chuyen(env, client_as):
    """Soát dev 21/12: hình *Tồn theo kho vật lý* không có thanh *Đang vận chuyển*; mã đang đi vẫn tính ở ô Mã đang tồn."""
    _bal(env, env.nm_subs["NM1"], "5", "500")
    _bal(env, env.transit_sub, "3", "300")
    data = client_as(env.viewer).get("/api/stock/reports/overview").json()["data"]
    charts = {c["key"]: c for c in data["charts"]}
    labels = {i["label"] for i in charts["stock_by_site"]["items"]}
    assert "Đang vận chuyển" not in labels and "Nhà máy thử" in labels
    tiles = {t["key"]: t for t in data["tiles"]}
    assert (tiles["items_in_stock"]["value"], tiles["items_in_stock"]["hint"]) == (1, "ở 1 kho vật lý")
