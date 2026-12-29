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
    #  L-4 (A1 chốt 29/12): biểu đồ chỉ tính các ngăn cộng vào tồn, như ô tồn và Tồn sau. NM: đầu 100; chuyển 30 sang Chờ hủy
    #  là một lần xuất khỏi tồn; xuất hủy 10 từ ngăn Chờ hủy không đổi tồn; chuyển 20 sang TM là xuất.
    assert (data["bucket"], _n(data["opening_qty"]), _n(data["total_in"]), _n(data["total_out"]), _n(data["closing_qty"])) == (
        "week", D("100"), D("0"), D("50"), D("50"))
    assert _n(data["points"][-1]["end_qty"]) == D("50")
    assert sum(p["doc_count"] for p in data["points"]) == 2
    #  Kho tổng: chuyển giữa hai kho, giữa hai ngăn tính tồn là nội bộ; chỉ còn chuyển 30 sang Chờ hủy.
    total = _flow(client, env.chai.code, date_from=str(days_ago(10)))
    assert (_n(total["opening_qty"]), _n(total["total_in"]), _n(total["total_out"]), _n(total["closing_qty"])) == (
        D("120"), D("0"), D("30"), D("90"))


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


def test_kb03_cot_nhap_xuat_theo_ngay_khop_o_so(env, client_as):
    """Soát Báo cáo kho 21/12/2026: bỏ thác nước, thay bằng cột đôi Nhập / Xuất theo thời gian; tổng cột khớp ô số."""
    _scrap_world(env)
    client = client_as(env.viewer)
    data = _report(client, "KB03", group_by="site", date_from=str(days_ago(10)))
    chart = data["chart"]
    assert (chart["kind"], chart["unit"], chart["bucket"]) == ("columns", "money", "day")
    assert [s["key"] for s in chart["series"]] == ["in", "out"]
    assert len(chart["points"]) == 11                                         # mỗi ngày một cột, kể cả ngày không có phiếu
    assert chart["points"][0]["start"] == str(days_ago(10)) and chart["points"][-1]["end"] == str(days_ago(0))
    tiles = {t["key"]: _n(t["value"]) for t in data["tiles"]}
    assert sum(_n(p["out"]) for p in chart["points"]) == tiles["out"] == D("10000")    # xuất hủy 10 x 1.000
    assert sum(_n(p["in"]) for p in chart["points"]) == tiles["in"] == D("0")         # chuyển kho không tính là nhập
    #  Kỳ 30 ngày: theo tuần (bảy ngày từ ngày đầu kỳ); nhập 20 ngày trước nằm trong kỳ.
    month = _report(client, "KB03", date_from=str(days_ago(29)))["chart"]
    assert month["bucket"] == "week" and len(month["points"]) == 5
    assert sum(_n(p["in"]) for p in month["points"]) == D("120000")
    #  Kỳ dài hơn 92 ngày: theo tháng.
    assert _report(client, "KB03", date_from=str(days_ago(200)))["chart"]["bucket"] == "month"
    blind = _report(client_as(_blind(env, "khong_gia_03")), "KB03", date_from=str(days_ago(10)))
    assert blind["chart"] is None and [t["key"] for t in blind["tiles"]] == ["codes"]


def test_kb03_ky_khong_co_nhap_xuat_khong_ve_hinh(env, client_as):
    _scrap_world(env)
    data = _report(client_as(env.viewer), "KB03", date_from=str(days_ago(3)))
    assert data["chart"] is None and {t["key"] for t in data["tiles"]} >= {"opening", "in", "out", "closing"}


def test_chia_khoang_thoi_gian_va_gom_khac():
    from datetime import date

    from app.modules.stock.report_charts import _buckets, _top_items

    bucket, spans = _buckets(date(2026, 12, 1), date(2026, 12, 7))
    assert bucket == "day" and len(spans) == 7                                   # kỳ một tuần vẫn bảy cột
    bucket, spans = _buckets(date(2026, 1, 15), date(2026, 4, 30))
    assert bucket == "month" and spans[0] == (date(2026, 1, 15), date(2026, 1, 31)) and spans[-1][1] == date(2026, 4, 30)
    assert len(spans) == 4
    bucket, spans = _buckets(date(2026, 12, 1), date(2026, 12, 20))
    assert bucket == "week" and spans[-1] == (date(2026, 12, 15), date(2026, 12, 20))
    items = [{"key": str(i), "label": f"K{i}", "site_id": i, "values": {"a": D(i), "b": D(1)}} for i in range(1, 13)]
    top = _top_items(items, ["a", "b"])
    assert len(top) == 10 and top[0]["label"] == "K12" and top[-1]["label"] == "Khác (3 kho)"
    assert top[-1]["values"] == {"a": D(6), "b": D(3)} and top[-1]["site_id"] is None
    assert [i["label"] for i in _top_items(items[:3], ["a"])] == ["K3", "K2", "K1"]
    assert _top_items([], ["a"]) == []


def test_kb15_kb16_thanh_ngang_theo_kho(env, client_as):
    _scrap_world(env)
    _bal(env, env.nm_subs["NML"], "5", "500", condition=2)
    client = client_as(env.viewer)
    kb15 = _report(client, "KB15")
    #  Một kho: hình chỉ nhắc lại hai ô số nên bỏ (soát 21/12/2026).
    assert kb15["chart"] is None
    assert sorted(_n(t["value"]) for t in kb15["tiles"] if t["key"].startswith("value_")) == [D("500"), D("20000")]
    _bal(env, env.tm_subs["TML"], "2", "300", condition=2)
    kb15 = _report(client, "KB15")
    assert kb15["chart"]["filter_key"] == "sub_kind"
    nm, tm = kb15["chart"]["items"]                                              # xếp lớn tới nhỏ
    assert (nm["label"], nm["site_id"], tm["label"]) == ("Nhà máy thử", env.nm.id, "Kho thương mại")
    assert sorted(_n(v) for v in nm["values"].values()) == [D("500"), D("20000")]
    kb16 = _report(client, "KB16")
    tiles = {t["key"]: _n(t["value"]) for t in kb16["tiles"]}
    assert (tiles["book"], tiles["scrap"], tiles["defect"]) == (D("110800"), D("20000"), D("800"))
    assert tiles["usable"] + tiles["pending"] + tiles["defect"] + tiles["scrap"] == tiles["book"]
    labels = [i["label"] for i in kb16["chart"]["items"]]
    assert "Kho tổng" not in labels and labels[0] == "Nhà máy thử"
    items = {i["label"]: i for i in kb16["chart"]["items"]}
    assert _n(items["Nhà máy thử"]["values"]["usable"]) == D("50000") and items["Nhà máy thử"]["site_id"] == env.nm.id


def test_kb07_chu_giai_ghi_moc_ngay(env, client_as):
    _age_world(env)
    parts = {p["key"]: p for p in _report(client_as(env.viewer), "KB07")["chart"]["parts"]}
    assert parts["moving"]["hint"].startswith("nhập hoặc xuất dưới 90 ngày (sau ")
    assert (days_ago(180).strftime("%d/%m/%Y")) in parts["dead"]["hint"]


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


def test_ma_co_chu_ma_thieu_id_thi_man_ton_khong_hien_don_vi(env, client_as):  # noqa: F811
    """Rà Agent 3 N2: màn tồn hiện đơn vị theo id như lúc lập phiếu; chữ không có id thì để trống, không hiện chữ cũ."""
    from sqlalchemy import text

    env.db.execute(text("UPDATE tab_product SET stock_unit_id = NULL WHERE id = :pid"), {"pid": env.chai.id})
    env.db.commit()
    env.db.expire_all()
    client = client_as(env.viewer)
    assert _flow(client, env.chai.code, site_id=env.nm.id)["unit_name"] == ""
    res = client.get(f"/api/stock/items/{env.chai.code}", params={"site_id": env.nm.id})
    assert res.status_code == 200, res.text

    def unit_names(node):
        if isinstance(node, dict):
            for key, value in node.items():
                if key == "unit_name":
                    yield value
                else:
                    yield from unit_names(value)
        elif isinstance(node, list):
            for value in node:
                yield from unit_names(value)

    names = list(unit_names(res.json()["data"]))
    assert names and set(names) == {""}


def test_tong_quan_o_lo_sap_het_han_cung_luat_kb05(env, client_as):  # noqa: F811
    """Đối chiếu vòng 2 mục B11 (A1 25/12): ô *Lô sắp hết hạn* sau ô *Cần đặt thêm*, đếm số LÔ còn hàng có hạn dùng trong 30 ngày
    tới hoặc đã quá hạn (cùng KB05 `expiring_days=30`); bấm mở KB05 lọc sẵn."""
    from datetime import timedelta

    from app.core.vn_time import vn_today
    from app.modules.stock import lot_service
    from app.modules.stock.model import StockBalance

    today = vn_today()

    def lot_bal(lot_no, days, qty, *warehouses):
        (lot,) = lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": lot_no, "exp_date": today + timedelta(days=days)}])
        for wh in warehouses:
            _bal(env, wh, qty if qty != "0" else "1", "100")
            row = env.db.query(StockBalance).order_by(StockBalance.id.desc()).first()
            row.lot_id = lot.id
            if qty == "0":
                row.qty, row.value = D("0"), D("0")          # `_bal` chia giá theo số lượng nên ghi 0 sau
        env.db.commit()
        return lot

    near = lot_bal("L-GAN", 10, "5", env.nm_subs["NM1"], env.tm_subs["TM1"])     # hai dòng tồn, một lô
    gone = lot_bal("L-QUA", -3, "2", env.nm_subs["NM1"])                          # đã quá hạn: vẫn tính
    lot_bal("L-XA", 60, "4", env.nm_subs["NM1"])                                  # còn xa
    lot_bal("L-HET", 5, "0", env.nm_subs["NM1"])                                  # hết hàng: không tính
    _bal(env, env.nm_subs["NM1"], "9", "900")                                     # không lô
    data = client_as(env.viewer).get("/api/stock/reports/overview").json()["data"]
    keys = [t["key"] for t in data["tiles"]]
    assert keys.index("expiring_lots") == keys.index("reorder") + 1
    expiring = data["tiles"][keys.index("expiring_lots")]
    assert (expiring["value"], expiring["hint"], expiring["tone"], expiring["report"], expiring["filter"]) == (
        2, "trong 30 ngày tới, 1 lô đã hết hạn; báo cáo hiện 3 dòng vì một lô có thể nằm ở nhiều kho", "warning", "KB05", {"expiring_days": 30})
    rows = _report(client_as(env.viewer), "KB05", expiring_days=30)["items"]
    assert {r["lot_id"] for r in rows} == {near.id, gone.id}                      # cùng số với báo cáo khi bấm mở
    assert len(rows) == 3                                                         # khớp số dòng trong gợi ý
