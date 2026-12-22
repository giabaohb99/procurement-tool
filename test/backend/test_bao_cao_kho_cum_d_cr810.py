"""bao-CR-810 — báo cáo kho cho kế toán (plan `doc/erp/kho/plans/261216-nhap-tu-xep-kho-con-va-bao-cao/plan.md` mục 3, mục 7
điểm 11 đến 14): KB06 *Cần đặt thêm* trên bảng tồn của màn kho, KB03 gộp theo kho vật lý / mã Misa, KB14 bỏ phiếu chuyển cùng mã
Misa, KB15 *Hàng lỗi và chờ tiêu hủy*, KB16 *Giá trị tồn theo kho*, nạp mức tối thiểu ở kho vật lý, script điền mã Misa.

Số mong đợi tính tay từ dữ liệu dựng trong từng bài.
"""
import importlib.util
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import days_ago, make_doc, post, receipt
from nhan_hang_factory import build_stock_env, grant, make_po, make_user

D = Decimal


def _system(db):
    """Các dòng máy tạo giống migration `stock815` (cùng cách `test_kho_ba_cap_cr810.py`)."""
    from app.modules.catalog.model import Warehouse

    def add(code, name, level, kind, wtype, parent):
        row = Warehouse(code=code, name=name, address="", level=level, sub_kind=kind, warehouse_type=wtype,
                        parent_id=parent.id if parent else None, is_group=level != 2, uses_stock_ledger=level == 2,
                        is_active=True)
        db.add(row)
        db.flush()
        return row

    total = add("KHOTONG", "Kho tổng", 0, 0, 0, None)
    transit = add("VANCHUYEN", "Đang vận chuyển", 1, 0, 4, total)
    transit_sub = add("VANCHUYEN1", "Hàng đang đi đường", 2, 0, 4, transit)
    db.commit()
    return total, transit_sub


def _site(env, client_as, **over):
    from app.modules.catalog.model import Warehouse
    from test_kho_ba_cap_cr810 import _add_legacy_subs

    body = {"code": "NM", "name": "Nhà máy thử", "warehouse_type": 1, "company_id": env.company.id}
    body.update(over)
    res = client_as(env.admin).post("/api/stock/sites", json=body)
    assert res.status_code == 200, res.text
    site_id = res.json()["data"]["id"]
    _add_legacy_subs(env, site_id)          # dữ liệu chưa gộp ngăn: còn các ngăn của mẫu cũ (NM2..NMQ)
    env.db.expire_all()
    subs = {w.code: w for w in env.db.query(Warehouse).filter(Warehouse.parent_id == site_id)}
    return env.db.get(Warehouse, site_id), subs


@pytest.fixture
def env(db, client_as):
    env = build_stock_env(db)
    env.total, env.transit_sub = _system(db)
    env.admin = make_user(env, "quan_tri_kho")
    grant(env, env.admin, "warehouse", "all", ("read", "create", "write"))
    env.nm, env.nm_subs = _site(env, client_as)
    env.tm, env.tm_subs = _site(env, client_as, code="TM", name="Kho thương mại")
    env.viewer = make_user(env, "ke_toan_kho")
    for entity, actions in (("stock", ("read", "export")), ("stock_value", ("read",)), ("purchase_order", ("read",))):
        grant(env, env.viewer, entity, "all", actions)
    return env


def _bal(env, warehouse, qty, value, *, product=None, brand=None, condition=1, owner_type=1):
    from app.modules.stock.model import StockBalance

    product = product or env.chai
    env.db.add(StockBalance(company_id=env.company.id, warehouse_id=warehouse.id, product_id=product.id,
                            product_code=product.code, brand_id=(brand or env.ida).id, condition=condition,
                            owner_type=owner_type, owner_id=0 if owner_type == 1 else env.supplier.id, qty=D(qty),
                            value=D(value), avg_cost=D(value) / D(qty)))
    env.db.commit()


def _report(client, code, **params):
    res = client.get(f"/api/stock/reports/{code}", params={"page_size": 500, **params})
    assert res.status_code == 200, res.text
    return res.json()["data"]


def _n(value):
    return None if value is None else D(str(value))


# ── KB06 Cần đặt thêm ───────────────────────────────────────────────────────────────────────────────────────────────

def _reorder_world(env, level_place):
    """Ví dụ mục 3.1: mức 1.000, dùng được 300, đang tới 200, ĐMH đang về 400 → thiếu 500, cần đặt thêm 100."""
    from app.modules.purchase_order.model import POItem
    from app.modules.stock.model import StockLevel

    receipt(env, "300", "10", warehouse_id=env.nm_subs["NM1"].id)
    receipt(env, "200", "10", warehouse_id=env.tm_subs["TM1"].id)
    send = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "200"}], warehouse_id=env.tm_subs["TM1"].id,
                    to_warehouse_id=env.transit_sub.id, dest_warehouse_id=env.nm_subs["NM1"].id)
    assert post(env, send).posted
    make_po(env, warehouse="NM", deliveries=((400, 0, None),))
    env.db.query(POItem).update({"qty_remaining": 400})
    env.db.add(StockLevel(warehouse_id=level_place.id, product_id=env.chai.id, product_code=env.chai.code,
                          min_qty=D("1000"), moq=D("30"), supplier_id=env.supplier.id))
    env.db.commit()


@pytest.mark.parametrize("place", ["site", "total"])
def test_kb06_can_dat_them_dung_vi_du_o_kho_vat_ly_va_kho_tong(env, client_as, place):
    level_place = env.nm if place == "site" else env.total
    _reorder_world(env, level_place)
    data = _report(client_as(env.viewer), "KB06")
    assert [c["label"] for c in data["columns"]] == [
        "Kho", "Mã", "Tên hàng", "Loại mã", "ĐVT", "Thương hiệu", "Mức tối thiểu", "Dùng được", "Đang tới", "Thiếu so với mức",
        "ĐMH đang về", "Cần đặt thêm", "Lượng đặt tối thiểu", "Đặt theo lượng tối thiểu", "Nhà cung cấp phụ trách"]
    [row] = data["items"]
    got = tuple(_n(row[k]) for k in ("min_qty", "usable_qty", "arriving_qty", "short_qty", "incoming_qty", "reorder_qty",
                                     "order_by_moq"))
    assert got == (D("1000"), D("300"), D("200"), D("500"), D("400"), D("100"), D("120"))
    assert (row["warehouse_name"], row["brand_name"], row["supplier_name"]) == (level_place.name, "Mọi thương hiệu", "Hà Long")
    #  Cùng số với màn: Kho tổng có sẵn `reorder_qty`; kho vật lý có `short_qty` và `incoming_qty`.
    client = client_as(env.viewer)
    if place == "total":
        matrix = client.get("/api/stock/total-matrix").json()["data"]["items"][0]
        assert (_n(matrix["short_qty"]), _n(matrix["reorder_qty"])) == (D("500"), D("100"))
    else:
        matrix = client.get(f"/api/stock/sites/{env.nm.id}/matrix").json()["data"]["items"][0]
        assert (_n(matrix["short_qty"]), _n(matrix["incoming_qty"])) == (D("500"), D("400"))


def test_kb06_muc_chung_va_muc_thuong_hieu_chi_dong_can_dat(env, client_as):
    from app.modules.stock.model import StockLevel

    nm1 = env.nm_subs["NM1"]
    _bal(env, nm1, "20", "200", product=env.nhan)
    _bal(env, nm1, "30", "300", product=env.nhan, brand=env.aba)
    env.db.add(StockLevel(warehouse_id=env.nm.id, product_id=env.nhan.id, product_code=env.nhan.code, brand_id=env.ida.id,
                          min_qty=D("50"), moq=D("0")))
    env.db.add(StockLevel(warehouse_id=env.nm.id, product_id=env.nhan.id, product_code=env.nhan.code, min_qty=D("100"),
                          moq=D("0")))
    env.db.add(StockLevel(warehouse_id=env.nm.id, product_id=env.chai.id, product_code=env.chai.code, min_qty=D("5"),
                          moq=D("0")))
    _bal(env, nm1, "9", "90")                                              # chai đủ mức: không cần đặt
    env.db.commit()
    client = client_as(env.viewer)
    rows = {r["brand_name"]: r for r in _report(client, "KB06")["items"]}
    #  IDA so với mức riêng: 50 − 20 = 30. Mức chung so với dòng chưa có mức riêng (ABA): 100 − 30 = 70.
    assert {k: (_n(r["usable_qty"]), _n(r["reorder_qty"])) for k, r in rows.items()} == {
        "IDA": (D("20"), D("30")), "Mọi thương hiệu": (D("30"), D("70"))}
    everything = _report(client, "KB06", only_need=0)["items"]
    assert len(everything) == 3 and any(r["product_code"] == "CHT9001" and _n(r["reorder_qty"]) == 0 for r in everything)
    #  Chọn kho con ở ô Kho: xem mức của kho vật lý chứa nó; chọn kho vật lý khác: không có dòng.
    assert len(_report(client, "KB06", warehouse_id=nm1.id)["items"]) == 2
    assert _report(client, "KB06", warehouse_id=env.tm.id)["items"] == []


def test_kb06_thieu_quyen_dmh_thi_can_dat_bang_thieu(env, client_as):
    _reorder_world(env, env.nm)
    blind = make_user(env, "thu_kho_khong_xem_dmh")
    grant(env, blind, "stock", "all", ("read",))
    data = _report(client_as(blind), "KB06")
    [row] = data["items"]
    assert (row["incoming_qty"], _n(row["short_qty"]), _n(row["reorder_qty"])) == (None, D("500"), D("500"))
    assert any("Chưa có quyền xem đơn mua hàng" in n for n in data["notes"])


def test_nap_muc_toi_thieu_dat_o_kho_vat_ly(env):
    from app.modules.stock.model import StockLevel
    from app.modules.stock.opening_import import LevelRow, apply_levels

    env.nm_subs["NM1"].misa_code = "KHO NL_NM"
    env.db.commit()
    rows = [LevelRow("C!2", "KHO NL_NM", "", env.chai.code, D("100"), D("10")),     # mã Misa của kho con → kho vật lý
            LevelRow("C!3", "TM", "IDA", env.nhan.code, D("40"), D("0")),            # mã kho vật lý
            LevelRow("C!4", "TONG", "", env.chai.code, D("5"), D("0"))]              # kho tổng cũ: bỏ qua
    result = apply_levels(env.db, rows)
    env.db.commit()
    assert (result["tạo"], len(result["bỏ qua"])) == (2, 1)
    got = {(lv.warehouse_id, lv.product_id, lv.brand_id) for lv in env.db.query(StockLevel).all()}
    assert got == {(env.nm.id, env.chai.id, None), (env.tm.id, env.nhan.id, env.ida.id)}


# ── KB03, KB14, KB15, KB16: hàng chuyển sang Hủy ───────────────────────────────────────────────────────────────────

def _scrap_world(env):
    """NM1 nhận 100, TM1 nhận 20 (giá 1.000) trước kỳ; trong kỳ chuyển 30 sang Hủy (NMH), xuất hủy 10 từ Hủy, gửi 20 sang kho
    TM (qua Đang vận chuyển, chưa nhận), chuyển 5 từ TM1 sang TM2. Mã Misa đọc ở kho vật lý NM (mã ghi ở NM1 không còn được
    đọc, plan 261216 rút gọn kho con mục 3.5). TM chưa có mã."""
    nm1, nmh, tm1, tm2 = env.nm_subs["NM1"], env.nm_subs["NMH"], env.tm_subs["TM1"], env.tm_subs["TM2"]
    env.nm.misa_code = "KHO_NM"
    nm1.misa_code = "kho_nm"                     # không phân biệt hoa thường
    env.db.commit()
    receipt(env, "100", "1000", warehouse_id=nm1.id, doc_date=days_ago(20))
    receipt(env, "20", "1000", warehouse_id=tm1.id, doc_date=days_ago(20))
    to_scrap = make_doc(env, 3, "CHUYEN_HUY", [{"qty": "30"}], warehouse_id=nm1.id, to_warehouse_id=nmh.id, note="Hàng hỏng",
                        doc_date=days_ago(5))
    result = post(env, to_scrap)
    assert result.posted, [i.message for i in result.errors]
    scrap_out = make_doc(env, 2, "XUAT_HUY", [{"qty": "10", "condition": 2}], warehouse_id=nmh.id, doc_date=days_ago(4))
    result = post(env, scrap_out)
    assert result.posted, [i.message for i in result.errors]
    to_tm = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "20"}], warehouse_id=nm1.id, to_warehouse_id=tm1.id, doc_date=days_ago(3))
    result = post(env, to_tm)
    assert result.posted, [i.message for i in result.errors]
    inside_tm = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "5"}], warehouse_id=tm1.id, to_warehouse_id=tm2.id,
                         doc_date=days_ago(2))
    assert post(env, inside_tm).posted
    return SimpleNamespace(to_scrap=to_scrap, scrap_out=scrap_out, to_tm=to_tm, inside_tm=inside_tm)


def _parts(row, *names):
    return tuple(_n(row[f"{n}_qty"]) for n in names)


def test_kb03_mac_dinh_moi_tinh_trang_va_gop_kho_vat_ly_triet_tieu_chuyen_sang_huy(env, client_as):
    _scrap_world(env)
    client = client_as(env.viewer)
    period = {"date_from": str(days_ago(10))}
    detail = _report(client, "KB03", **period)
    assert "condition_label" in {c["key"] for c in detail["columns"]}
    by_wh = {r["warehouse_name"]: r for r in detail["items"]}
    #  Xem chi tiết: chuyển sang Hủy hiện là chuyển đi / chuyển đến giữa hai kho con. Ngăn Dùng được mang tên kho vật lý
    #  (plan 261216 rút gọn kho con mục 3.4).
    assert _parts(by_wh["Nhà máy thử"], "transfer_out", "closing") == (D("50"), D("50"))
    assert _parts(by_wh["Nhà máy thử › Chờ hủy"], "transfer_in", "out_other", "loss", "closing") == (D("30"), D("10"), D("10"),
                                                                                                    D("20"))
    site = _report(client, "KB03", group_by="site", **period)
    assert "condition_label" not in {c["key"] for c in site["columns"]}
    assert [c["label"] for c in site["columns"]][3] == "Kho vật lý"
    rows = {r["warehouse_name"]: r for r in site["items"]}
    nm = rows["Nhà máy thử"]
    #  Chuyển sang Hủy trong cùng kho vật lý tự triệt tiêu; chỉ phiếu xuất hủy là xuất; chuyển sang kho TM vẫn là chuyển đi.
    assert _parts(nm, "opening", "transfer_in", "transfer_out", "out_other", "loss", "closing") == (
        D("100"), D("0"), D("20"), D("10"), D("10"), D("70"))
    assert _n(nm["closing_value"]) == D("70000")                       # cuối kỳ gồm 20 cái đang chờ hủy
    tm = rows["Kho thương mại"]
    assert _parts(tm, "opening", "transfer_in", "transfer_out", "closing") == (D("20"), D("0"), D("0"), D("20"))   # TM1 → TM2
    assert _parts(rows["Đang vận chuyển"], "transfer_in", "closing") == (D("20"), D("20"))
    assert any("tự trừ chuyển đến với chuyển đi" in n for n in site["notes"])
    assert any("chỉ phiếu xuất hủy mới là xuất" in n for n in site["notes"])


def test_kb03_gop_theo_ma_misa_hai_ma_trong_khong_gop(env, client_as):
    _scrap_world(env)
    data = _report(client_as(env.viewer), "KB03", group_by="misa", date_from=str(days_ago(10)))
    assert "brand_name" not in {c["key"] for c in data["columns"]}
    rows = {r["warehouse_name"]: r for r in data["items"]}
    #  Tên kho như mọi báo cáo (22/12): ngăn Dùng được ghi tên kho vật lý, ngăn khác kèm tên ngăn, kho một ngăn ghi tên kho.
    #  TM1, TM2 của dữ liệu mẫu cùng là ngăn Dùng được (nay mỗi kho chỉ được một) nên hai dòng cùng tên.
    trading = "Kho thương mại (chưa có mã Misa)"
    assert sorted(r["warehouse_name"] for r in data["items"]) == ["KHO_NM", trading, trading, "Đang vận chuyển (chưa có mã Misa)"]
    assert _parts(rows["KHO_NM"], "transfer_in", "transfer_out", "closing") == (D("0"), D("20"), D("70"))
    #  TM1, TM2 cùng trống mã: không coi là trùng, phiếu chuyển giữa hai kho vẫn hiện.
    assert (D("5"), D("15")) in [_parts(r, "transfer_out", "closing") for r in data["items"] if r["warehouse_name"] == trading]


def test_kb14_bo_phieu_chuyen_trong_cung_kho_vat_ly(env, client_as):
    #  Plan 261216 rút gọn kho con mục 3.4: luật bỏ phiếu đổi từ *cùng mã Misa* sang *cùng kho vật lý*; TM1 -> TM2 trống mã
    #  nhưng cùng kho vật lý TM nên cũng ẩn.
    docs = _scrap_world(env)
    client = client_as(env.viewer)
    data = _report(client, "KB14", date_from=str(days_ago(10)))
    keys = {c["key"] for c in data["columns"]}
    assert {"misa_code", "to_misa_code"} <= keys
    seen = {r["doc_id"]: r for r in data["items"]}
    assert docs.to_scrap.id not in seen and docs.inside_tm.id not in seen    # NM1 -> NMH, TM1 -> TM2: cùng kho vật lý
    assert {docs.scrap_out.id, docs.to_tm.id} <= set(seen)
    assert (seen[docs.to_tm.id]["misa_code"], seen[docs.to_tm.id]["to_misa_code"]) == ("KHO_NM", "")   # mã đọc ở kho vật lý; kho đến chưa có mã
    assert (seen[docs.scrap_out.id]["misa_code"], seen[docs.scrap_out.id]["to_misa_code"]) == ("KHO_NM", "")
    assert any("cùng kho vật lý" in n for n in data["notes"])
    every = _report(client, "KB14", date_from=str(days_ago(10)), show_same_misa=1)["items"]
    assert {docs.to_scrap.id, docs.inside_tm.id} <= {r["doc_id"] for r in every}


def test_kb15_hang_loi_va_cho_huy(env, client_as):
    _scrap_world(env)
    _bal(env, env.nm_subs["NML"], "5", "500", condition=2)
    _bal(env, env.nm_subs["NML"], "2", "0", condition=2, owner_type=3)   # hàng giữ hộ: không vào báo cáo
    client = client_as(env.viewer)
    rows = {r["kind_label"]: r for r in _report(client, "KB15")["items"]}
    assert set(rows) == {"Lỗi", "Chờ hủy"}
    scrap = rows["Chờ hủy"]
    assert (scrap["site_name"], scrap["sub_name"], _n(scrap["qty"]), _n(scrap["value"]), scrap["days_in"]) == (
        "Nhà máy thử", env.nm_subs["NMH"].name, D("20"), D("20000"), 5)
    assert (_n(rows["Lỗi"]["qty"]), _n(rows["Lỗi"]["value"])) == (D("5"), D("500"))
    assert [r["kind_label"] for r in _report(client, "KB15", sub_kind="5")["items"]] == ["Chờ hủy"]
    assert _report(client, "KB15", warehouse_id=env.tm.id)["items"] == []
    blind = make_user(env, "khong_xem_gia")
    grant(env, blind, "stock", "all", ("read",))
    data = _report(client_as(blind), "KB15")
    assert "value" not in {c["key"] for c in data["columns"]} and len(data["items"]) == 2


def test_kb16_gia_tri_ton_theo_kho_khop_kho_tong(env, client_as):
    _scrap_world(env)
    _bal(env, env.nm_subs["NML"], "5", "500", condition=2)
    _bal(env, env.nm_subs["NM1"], "3", "0", product=env.nhan, owner_type=3)   # giữ hộ: chỉ đếm mã
    client = client_as(env.viewer)
    data = _report(client, "KB16")
    rows = {r["site_name"]: r for r in data["items"]}
    assert [r["site_name"] for r in data["items"]][-1] == "Kho tổng"
    money = ("usable_value", "pending_value", "defect_value", "scrap_value", "book_value")
    assert tuple(_n(rows["Nhà máy thử"][k]) for k in money) == (D("50000"), D("0"), D("500"), D("20000"), D("70500"))
    assert rows["Nhà máy thử"]["held_items"] == 1
    assert tuple(_n(rows["Kho thương mại"][k]) for k in money) == (D("20000"), D("0"), D("0"), D("0"), D("20000"))
    assert _n(rows["Đang vận chuyển"]["usable_value"]) == D("20000")
    total = rows["Kho tổng"]
    assert tuple(_n(total[k]) for k in money) == (D("90000"), D("0"), D("500"), D("20000"), D("110500"))
    #  Khớp màn Kho tổng: giá trị tồn ở đó không gồm Chờ hủy.
    kpi = client.get("/api/stock/total-matrix").json()["data"]["kpi"]
    assert _n(kpi["total_value"]) == _n(total["book_value"]) - _n(total["scrap_value"])
    blind = make_user(env, "khong_xem_gia_16")
    grant(env, blind, "stock", "all", ("read",))
    res = client_as(blind).get("/api/stock/reports/KB16")
    assert res.status_code == 403
    #  Danh sách báo cáo không liệt kê KB16 cho người không xem được giá; người xem được giá thì có.
    codes = {r["code"] for r in client_as(blind).get("/api/stock/reports").json()["data"]["items"]}
    assert "KB16" not in codes and "KB15" in codes
    assert "KB16" in {r["code"] for r in client.get("/api/stock/reports").json()["data"]["items"]}


# ── Script điền mã Misa cho kho vật lý ──────────────────────────────────────────────────────────────────────────────

def test_script_dien_ma_misa_kho_vat_ly_chay_thu_khong_ghi(env, monkeypatch, capsys):
    from app.modules.stock.misa_code import apply_site_misa_fill, effective_misa_code, plan_site_misa_fill
    from app.modules.stock.warehouse_tree import load_tree

    env.nm_subs["NM1"].misa_code = "KHO NL_NM"
    env.nm_subs["NM2"].misa_code = "kho nl_nm"
    env.nm_subs["NML"].misa_code = "Kho NL_NM"                 # mọi kho con đều tính, kể cả ngăn Lỗi (plan 261216 mục 3.5)
    env.tm_subs["TM1"].misa_code = "KHO A"
    env.tm_subs["TM2"].misa_code = "KHO B"
    env.db.commit()
    plan = {p["site_code"]: p for p in plan_site_misa_fill(env.db)}
    assert (plan["NM"]["action"], plan["NM"]["misa_code"]) == ("fill", "KHO NL_NM")
    assert (plan["TM"]["action"], plan["TM"]["codes"]) == ("conflict", ["KHO A", "KHO B"])
    assert plan["VANCHUYEN"]["action"] == "none"

    path = Path(__file__).resolve().parents[2] / "scripts" / "kho_dien_ma_misa_kho_vat_ly.py"
    if not path.exists():
        path = Path("/app/scripts/kho_dien_ma_misa_kho_vat_ly.py")
    spec = importlib.util.spec_from_file_location("kho_dien_ma_misa_kho_vat_ly", path)
    script = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(script)
    monkeypatch.setattr(script, "SessionLocal", lambda: SimpleNamespace(
        **{name: getattr(env.db, name) for name in ("query", "get", "flush", "commit")}, close=lambda: None))
    monkeypatch.setattr("sys.argv", ["kho_dien_ma_misa_kho_vat_ly.py"])
    script.main()
    printed = capsys.readouterr().out
    assert "1 sẽ điền, 1 nhiều mã khác nhau" in printed and "Chỉ in." in printed
    env.db.expire_all()
    assert env.nm.misa_code == ""                                # chạy thử không ghi

    assert apply_site_misa_fill(env.db, plan_site_misa_fill(env.db), 1) == 1
    env.db.commit()
    tree = load_tree(env.db)
    assert env.nm.misa_code == "KHO NL_NM" and env.tm.misa_code == ""
    assert effective_misa_code(env.nm_subs["NMH"], tree) == "KHO NL_NM"   # kho con trống mã lấy mã kho vật lý
