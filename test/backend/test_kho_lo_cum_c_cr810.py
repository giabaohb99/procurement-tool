"""bao-CR-810 — Lô, hạn dùng cụm C: tồn theo hạn (`/balances?order=expiry`), KB05 hai lọc, giá dòng đếm lô lạ, nạp tồn đầu
kỳ có lô.

Thiết kế: `doc/erp/kho/tai-lieu-ky-thuat/08-lo-han-dung-so-seri.md` mục 3.3, 3.4, 3.5, 3.7; thứ tự lô dùng ví dụ mục 3.3.
"""
from datetime import date, timedelta
from decimal import Decimal as D

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import make_doc, post, receipt, today


@pytest.fixture
def env(db):
    from kho_factory import build_stock_env

    return build_stock_env(db)


def _lot(env, lot_no, exp_days=None):
    from app.modules.stock import lot_service

    item = {"lot_no": lot_no, "exp_date": today() + timedelta(days=exp_days) if exp_days is not None else None}
    return lot_service.ensure_lots(env.db, env.chai, None, [item])[0]


def _stock(env, lot, qty, cost=1000):
    receipt(env, qty, cost, line={"lot_id": lot.id if lot else None})


@pytest.fixture
def nam_dong(env):
    """Năm dòng tồn ở kho Hà Long: lô còn 20 ngày, lô còn 176 ngày, lô không ghi hạn, hàng không lô, lô hết hạn 10 ngày."""
    lots = {"B0910": _lot(env, "B0910", 20), "B1015": _lot(env, "B1015", 176), "XHAN": _lot(env, "XHAN"),
            "B0503": _lot(env, "B0503", -10)}
    #  Nhập lệch thứ tự để bài kiểm thấy máy xếp, không phải thứ tự nhập.
    for key, qty in (("B0503", 10), ("XHAN", 50), ("B1015", 300), ("B0910", 120)):
        _stock(env, lots[key], qty)
    _stock(env, None, 40)
    return lots


def _client(world, client_as, grants):  # noqa: F811
    actor = world.actor("a1")
    for entity, actions in grants.items():
        actor.grant(entity, "all", actions=actions)
    return client_as(actor)


# ── Tồn theo hạn ─────────────────────────────────────────────────────────────────────────────────────

def test_ton_theo_han_xep_dung_thu_tu_may_chon_lo_va_tra_han_dung(env, nam_dong, world, client_as):  # noqa: F811
    client = _client(world, client_as, {"stock": ("read",)})
    res = client.get("/api/stock/balances", params={"warehouse_id": env.kho.id, "order": "expiry"})
    assert res.status_code == 200, res.text
    items = res.json()["data"]["items"]
    assert [(r["lot_no"], D(str(r["qty"]))) for r in items] == [
        ("B0910", D(120)), ("B1015", D(300)), ("XHAN", D(50)), ("", D(40)), ("B0503", D(10))]
    assert [r["exp_date"] for r in items] == [str(today() + timedelta(days=20)), str(today() + timedelta(days=176)), None,
                                              None, str(today() - timedelta(days=10))]
    #  Không gửi `order` thì giữ thứ tự cũ (kho, mã, thương hiệu, tình trạng, id): dòng nhập trước đứng trước.
    plain = client.get("/api/stock/balances", params={"warehouse_id": env.kho.id}).json()["data"]["items"]
    assert [r["lot_no"] for r in plain] == ["B0503", "XHAN", "B1015", "B0910", ""]
    #  Xếp theo cột người bấm thắng `order`.
    by_qty = client.get("/api/stock/balances", params={"warehouse_id": env.kho.id, "order": "expiry", "sort_by": "qty",
                                                       "sort_dir": "asc"}).json()["data"]["items"]
    assert [D(str(r["qty"])) for r in by_qty] == [D(10), D(40), D(50), D(120), D(300)]


# ── KB05 hai lọc ─────────────────────────────────────────────────────────────────────────────────────

def _kb05(client, **params):
    res = client.get("/api/stock/reports/KB05", params={"page_size": 500, **params})
    assert res.status_code == 200, res.text
    return res.json()["data"]


def test_kb05_chua_co_han_dung_va_gom_hang_khong_lo(env, nam_dong, world, client_as):  # noqa: F811
    client = _client(world, client_as, {"stock": ("read",)})
    kb05 = next(r for r in client.get("/api/stock/reports").json()["data"]["items"] if r["code"] == "KB05")
    assert {f["key"]: f["type"] for f in kb05["filters"]}.items() >= {"no_expiry": "bool", "include_no_lot": "bool"}.items()
    data = _kb05(client)
    #  Mặc định như cũ: chỉ dòng có lô.
    assert sorted(r["lot_no"] for r in data["items"]) == ["B0503", "B0910", "B1015", "XHAN"]
    assert {r["lot_no"]: r["lot_id"] for r in data["items"]}["XHAN"] == nam_dong["XHAN"].id
    assert [r["lot_no"] for r in _kb05(client, no_expiry="1")["items"]] == ["XHAN"]
    rows = _kb05(client, include_no_lot="1")["items"]
    assert len(rows) == 5
    no_lot = [r for r in rows if r["lot_id"] is None]
    assert [(r["lot_no"], D(str(r["qty"])), r["exp_date"], r["maker"]) for r in no_lot] == [("(không lô)", D(40), None, "")]
    #  Bật cả hai: dòng không lô không phải *lô chưa ghi hạn*.
    assert [r["lot_no"] for r in _kb05(client, include_no_lot="1", no_expiry="1")["items"]] == ["XHAN"]
    #  Lọc hết hạn vẫn đúng khi nối ngoài.
    assert [r["lot_no"] for r in _kb05(client, include_no_lot="1", expired="1")["items"]] == ["B0503"]


def test_mot_lo_cho_hop_chi_tiet_lo_can_quyen_xem_ton(env, nam_dong, world, client_as):  # noqa: F811
    """Cụm D: KB05 bấm dòng mở chi tiết lô, đọc `GET /api/stock/lots/{id}` (quyền `stock.read` như KB05)."""
    client = _client(world, client_as, {"stock": ("read",)})
    res = client.get(f"/api/stock/lots/{nam_dong['B0910'].id}")
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert (data["lot_no"], data["product_name"], data["exp_date"], data["is_usable"]) == (
        "B0910", "Chai thử", str(today() + timedelta(days=20)), True)
    assert client.get("/api/stock/lots/999999").status_code == 404
    other = world.actor("a2")
    other.grant("stock_doc", "all", actions=("read",))
    assert client_as(other).get(f"/api/stock/lots/{nam_dong['B0910'].id}").status_code == 403


# ── Giá dòng đếm lô lạ ───────────────────────────────────────────────────────────────────────────────

def test_dong_dem_lo_la_dien_san_gia_binh_quan_cung_ngan(env):
    from app.modules.stock.model import StockBalance, StockDocLine

    b1, b2 = _lot(env, "B1", 100), _lot(env, "B2", 200)
    _stock(env, b1, 10, cost=1000)
    _stock(env, b2, 30, cost=2000)
    receipt(env, 99, 9000, warehouse_id=env.kho_2.id, line={"lot_id": b1.id})     # ngăn khác: không tính
    receipt(env, 5, 7000, line={"product_id": env.nhan.id})                       # mã khác: không tính
    la, la_gia_tay = _lot(env, "LA9", 300), _lot(env, "LA8", 300)

    doc = make_doc(env, 4, "DC_KIEM_KE", [{"lot_id": la.id, "counted_qty": "5"},
                                          {"lot_id": la_gia_tay.id, "counted_qty": "2", "unit_cost": "999"},
                                          {"lot_id": b1.id, "counted_qty": "12"}])
    env.db.expire_all()
    lines = {ln.lot_id: ln for ln in env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).all()}
    #  (10 x 1000 + 30 x 2000) / 40 = 1750.
    assert (D(lines[la.id].book_qty), D(lines[la.id].qty), D(lines[la.id].unit_cost)) == (D(0), D(5), D(1750))
    assert D(lines[la_gia_tay.id].unit_cost) == D(999)                 # người có quyền giá đã gõ thì giữ
    assert lines[b1.id].unit_cost is None                               # lô đang có trong sổ: luật cũ (giá dòng tồn)
    assert post(env, doc).posted
    value = env.db.query(StockBalance.value).filter(StockBalance.lot_id == la.id).scalar()
    assert D(str(value)) == D(8750)


def test_dong_dem_lo_la_khi_ngan_chua_co_hang_cua_ma_thi_de_trong_gia(env):
    from app.modules.stock.model import StockDocLine

    la = _lot(env, "LA9", 300)
    doc = make_doc(env, 4, "DC_KIEM_KE", [{"lot_id": la.id, "counted_qty": "5"}])
    env.db.expire_all()
    assert env.db.query(StockDocLine.unit_cost).filter(StockDocLine.doc_id == doc.id).scalar() is None


# ── Nạp tồn đầu kỳ có lô ─────────────────────────────────────────────────────────────────────────────

def _row(env, qty="10", **lot):
    from app.modules.stock.opening_import import OpeningRow

    return OpeningRow("TỒN KHO dòng 5", env.kho.name, "IDA", env.chai.code, D(qty), 1, date(2026, 6, 1), **lot)


def test_nap_ton_dau_ky_tao_lo_khi_ghi_khong_tao_khi_chay_thu(env):
    from app.core.stock_codes import LotSource
    from app.modules.stock.model import StockDoc, StockDocLine, StockLot
    from app.modules.stock.opening_import import apply_opening, plan_opening

    han = date(2028, 6, 1)
    rows = [_row(env, lot_no=" a2612-07 ", mfg_date=date(2026, 6, 1), exp_date=han), _row(env, qty="4"),
            _row(env, qty="3", lot_no="A2612-07"), _row(env, lot_no="x" * 51)]
    plan = plan_opening(env.db, rows, default_company_id=env.company.id, suggest_price=False)
    assert [reason for _, reason in plan.errors] == ["số lô dài quá 50 ký tự"]
    assert env.db.query(StockLot).count() == 0                          # chạy thử không ghi gì

    apply_opening(env.db, plan, as_of=date(2026, 12, 1))
    lots = env.db.query(StockLot).all()
    assert [(lot.lot_no, lot.mfg_date, lot.exp_date, lot.supplier_id) for lot in lots] == [
        ("a2612-07", date(2026, 6, 1), han, None)]
    doc = env.db.query(StockDoc).one()
    lines = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no).all()
    assert [(D(ln.qty), ln.lot_id, int(ln.lot_source)) for ln in lines] == [
        (D(10), lots[0].id, int(LotSource.USER)), (D(4), None, int(LotSource.NONE)), (D(3), lots[0].id, int(LotSource.USER))]
    assert post(env, doc).posted
