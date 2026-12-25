"""bao-CR-810 — rút gọn kho con theo Loại mã (plan `doc/erp/kho/plans/261216-rut-gon-kho-con-theo-loai-ma/plan.md` mục 6).

Mỗi kho vật lý thường một ngăn Dùng được: máy xếp mọi mã (bao bì, nguyên liệu, chưa phân loại) vào ngăn đó; ngăn Dùng được, Chờ
kiểm đã gộp (đã tắt) đọc ra ngăn giữ; màn kho cộng theo Loại mã; sửa giá ĐMH sau khi gộp; script gộp ngăn
`kho_gop_ngan_dung_duoc.py` và script điền Loại mã `kho_dien_loai_ma_theo_phan_loai.py`.

Nhà máy NM dựng theo mẫu CŨ (NM1 đến NM4 Dùng được, NMQ Chờ kiểm, NML Lỗi, NMH Hủy) như DB chưa chạy script gộp; kho TM theo mẫu
mới. Số mong đợi tính tay từ dữ liệu dựng trong từng bài.
"""
import json
from decimal import Decimal

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import assert_balance_matches_ledger, balance, cancel, days_ago, make_doc, post, receipt, today
from nhan_hang_factory import build_stock_env, grant, make_po, make_user
from test_kho_ba_cap_cr810 import _site, _subs, _system

D = Decimal


@pytest.fixture
def env(db, client_as):  # noqa: F811
    env = build_stock_env(db)
    (env.total, env.transit, env.transit_sub, env.port, env.port_sub, env.port_qc) = _system(db)
    env.admin = make_user(env, "quan_tri_kho")
    grant(env, env.admin, "warehouse", "all", ("read", "create", "write", "delete"))
    grant(env, env.admin, "stock", "all", ("read",))
    env.viewer = make_user(env, "xem_kho")
    for entity, actions in (("stock", ("read", "export")), ("stock_value", ("read",)), ("purchase_order", ("read",))):
        grant(env, env.viewer, entity, "all", actions)
    env.nm = _site(env, client_as)                                                     # mẫu cũ: chưa gộp
    env.tm = _site(env, client_as, code="TM", name="Kho thương mại", warehouse_type=3)  # mẫu mới
    return env


def _w(env, code):
    from app.modules.catalog.model import Warehouse

    return env.db.query(Warehouse).filter(Warehouse.code == code).one()


def _rcv(env, code, qty, cost="10", *, product=None, doc_date=None):
    over = {"warehouse_id": _w(env, code).id}
    if doc_date is not None:
        over["doc_date"] = doc_date
    return receipt(env, qty, cost, line={"product_id": (product or env.chai).id}, **over)


def _retag(env, doc, **fields):
    """Đổi tình trạng / chủ hàng của dòng tồn và dòng sổ của một phiếu nhập (dựng dòng Lỗi, hàng giữ hộ nằm sai ngăn như dữ
    liệu cũ; sổ vẫn khớp tồn)."""
    from app.modules.stock.model import StockBalance, StockLedger

    for row in env.db.query(StockLedger).filter(StockLedger.doc_id == doc.id).all():
        key = (row.company_id, row.warehouse_id, row.product_id, row.brand_id, row.condition, row.owner_type)
        for name, value in fields.items():
            setattr(row, name, value)
        bal = (env.db.query(StockBalance).filter(StockBalance.company_id == key[0], StockBalance.warehouse_id == key[1],
                                                 StockBalance.product_id == key[2], StockBalance.brand_id == key[3],
                                                 StockBalance.condition == key[4], StockBalance.owner_type == key[5]).one())
        for name, value in fields.items():
            setattr(bal, name, value)
    env.db.commit()


def _run(env, capsys, *, apply=True, site=None):
    from scripts import kho_gop_ngan_dung_duoc as script

    code = script.run(env.db, apply, site)
    out = capsys.readouterr().out
    #  Mỗi kho một khối ghi vết, in ngay sau khi kho đó commit; chạy thử không in khối nào.
    blocks = out.split(script.TRACE_MARK)[1::2]
    trace = [json.loads(b) for b in blocks] if apply else None
    env.db.expire_all()
    return code, out, trace


def _active(env, *codes):
    env.db.expire_all()
    return {c: bool(_w(env, c).is_active) for c in codes}


# ── Kho con: tạo, khóa ngăn Dùng được ──────────────────────────────────────────────────────────────────────────────

def test_goi_kho_con_thieu_dung_duoc_thi_may_them_dung_dau(env, client_as):
    res = client_as(env.admin).post("/api/stock/sites", json={
        "code": "NX", "name": "Nhà máy mới", "warehouse_type": 1, "company_id": env.company.id,
        "subs": [{"name": "Lỗi", "sub_kind": 3}, {"name": "Hủy", "sub_kind": 5}]})
    assert res.status_code == 200, res.text
    subs = list(_subs(env, res.json()["data"]["id"]).values())
    assert [(w.name, int(w.sub_kind)) for w in subs] == [("Dùng được", 1), ("Lỗi", 3), ("Hủy", 5)]
    two = client_as(env.admin).post("/api/stock/sites", json={
        "code": "NY", "name": "Nhà máy hai ngăn", "warehouse_type": 1, "company_id": env.company.id,
        "subs": [{"name": "A", "sub_kind": 1}, {"name": "B", "sub_kind": 1}]})
    assert two.status_code == 400


def test_khoa_ngan_dung_duoc_thu_hai_va_ngan_dang_dung(env, client_as):
    client = client_as(env.admin)
    tm_id = env.tm["id"]
    tm1, tml = _w(env, "TM1"), _w(env, "TML")
    res = client.post(f"/api/stock/sites/{tm_id}/subs", json={"name": "Phụ liệu", "sub_kind": 1})
    assert res.status_code == 400
    assert "đã có chỗ hàng dùng được" in res.json()["error"]["message"]
    #  Đổi loại ngăn Lỗi sang Dùng được: 400. Tắt, xóa ngăn Dùng được đang dùng: 400.
    assert client.patch(f"/api/stock/subs/{tml.id}", json={"sub_kind": 1}).status_code == 400
    off = client.patch(f"/api/stock/subs/{tm1.id}", json={"is_active": False})
    assert off.status_code == 400 and "Không tắt, xóa hay đổi loại" in off.json()["error"]["message"]
    assert client.delete(f"/api/stock/subs/{tm1.id}").status_code == 400
    #  Bật lại một ngăn Dùng được đã tắt (sau khi gộp) khi kho đã có ngăn đang dùng: 400.
    nm2 = _w(env, "NM2")
    nm2.is_active = False
    for code in ("NM3", "NM4"):
        _w(env, code).is_active = False
    env.db.commit()
    assert client.patch(f"/api/stock/subs/{nm2.id}", json={"is_active": True}).status_code == 400


# ── Máy xếp, đọc ngăn đã gộp, tên kho ─────────────────────────────────────────────────────────────────────────────

def test_may_xep_moi_loai_ma_vao_mot_ngan(env):
    from app.modules.product.model import Product
    from app.modules.stock.warehouse_tree import route_receipt_line

    duong = Product(code="DUONG01", name="Đường", unit="Cái", item_group="NL", item_role=2)
    env.db.add(duong)
    env.chai.item_role = 1
    env.db.commit()
    tm = env.tm["id"]
    tm1, tml = _w(env, "TM1"), _w(env, "TML")
    #  Mã bao bì, nguyên liệu, chưa phân loại đều vào TM1; Lỗi vào TML; Chờ kiểm khi kho không có ngăn Chờ kiểm vào TM1.
    assert {route_receipt_line(env.db, tm, p, None).id for p in (env.chai, duong, env.nhan)} == {tm1.id}
    assert route_receipt_line(env.db, tm, env.chai, 2).id == tml.id
    assert route_receipt_line(env.db, tm, env.chai, 3).id == tm1.id


def test_doc_ngan_da_gop_ra_ngan_giu(env):
    from app.modules.catalog.warehouse_rules import warehouse_labels
    from app.modules.goods_receipt.receiving_service import resolve_receipt_warehouse
    from app.modules.stock.opening_import import route_opening_warehouse
    from app.modules.stock.warehouse_tree import merged_sub_ids, resolve_active_sub

    nm1, nm2, nmq, nml = (_w(env, c) for c in ("NM1", "NM2", "NMQ", "NML"))
    assert resolve_active_sub(env.db, nm2).id == nm2.id                    # chưa gộp: giữ riêng
    for code in ("NM2", "NM3", "NM4", "NMQ"):
        _w(env, code).is_active = False
    env.db.commit()
    assert resolve_active_sub(env.db, nm2).id == nm1.id
    assert resolve_active_sub(env.db, nmq).id == nm1.id
    assert resolve_active_sub(env.db, nml).id == nml.id
    assert merged_sub_ids(env.db, nm2.id) == {nm1.id, nm2.id, _w(env, "NM3").id, _w(env, "NM4").id, nmq.id}
    assert merged_sub_ids(env.db, nml.id) == {nml.id}
    #  Nhận theo ĐMH: lần giao mang mã ngăn đã tắt thì lần nhận mới vào ngăn giữ.
    _, item, _ = make_po(env, warehouse="NM2")
    assert resolve_receipt_warehouse(env.db, None, nm2, item, None)[0].id == nm1.id
    #  Nạp tồn: tên kho cũ (ngăn đã tắt) vào ngăn giữ; dòng `XL_...` vào ngăn Lỗi.
    assert route_opening_warehouse(env.db, nm2, False)[0].id == nm1.id
    assert route_opening_warehouse(env.db, nm2, True)[0].id == nml.id
    labels = warehouse_labels(env.db, [nm1.id, nml.id])
    assert labels == {nm1.id: "Nhà máy thử", nml.id: "Nhà máy thử › Lỗi"}


def test_prepare_warehouses_ghi_ma_misa_vao_kho_vat_ly(env):
    from app.modules.stock.opening_import import prepare_warehouses

    prepare_warehouses(env.db, [("NM2", "KHO NM", "")], set())
    env.db.commit()
    env.db.expire_all()
    assert (_w(env, "NM").misa_code, _w(env, "NM2").misa_code) == ("KHO NM", "")


def test_nap_ton_khong_tao_kho_con_theo_loai_hang_ten_cu_ve_dung_kho_vat_ly(env):
    """Đối chiếu vòng 2 mục C1 (việc nhỏ d của A1, 25/12): `--prepare` không tạo lại kho con theo loại hàng (`VTBB_DEGO`...); tên
    kho nhà máy chia theo loại hàng trên tệp trỏ về kho vật lý nhà máy, tồn dùng được vào ngăn Dùng được, `XL_...` vào ngăn Lỗi.
    Tên người chạy đã khai ở `--alias` giữ nguyên."""
    from decimal import Decimal as Dec

    from app.modules.catalog.model import Warehouse
    from app.modules.stock.opening_import import OpeningRow, factory_aliases, plan_opening, prepare_warehouses

    catalog = [("VTBB_DEGO", "KHO TM CT", "Kho VTBB của nhà máy Dego Cần Thơ"), ("NL_DEGO", "KHO NL CT", "Kho NL"),
               ("XL_VTBB_DEGO", "", "Kho lỗi"), ("TP_DEGO", "", "Kho TP")]
    before = env.db.query(Warehouse).count()
    report = prepare_warehouses(env.db, catalog, {"VTBB_DEGO"}, aliases={"TP_DEGO": "NM"}, factory_group="Kho thương mại")
    env.db.commit()
    assert env.db.query(Warehouse).count() == before                          # không tạo kho nào
    assert report["về kho nhà máy"] == ["NL_DEGO", "VTBB_DEGO"] and report["không khớp"] == []
    env.db.expire_all()
    assert _w(env, "TM").misa_code == "KHO TM CT"
    #  NL_DEGO về cùng kho vật lý nhưng mang mã khác: không ghi đè, báo ra để phòng chọn (Agent 4 mục 14 điểm d).
    assert len(report["mã kế toán không điền"]) == 1
    assert report["mã kế toán không điền"][0].startswith("NL_DEGO (mã KHO NL CT): kho ")
    assert report["mã kế toán không điền"][0].endswith("đã mang mã KHO TM CT")
    aliases = factory_aliases(env.db, catalog, {"TP_DEGO": "NM"}, "Kho thương mại")
    assert aliases == {"TP_DEGO": "NM", "VTBB_DEGO": "Kho thương mại", "NL_DEGO": "Kho thương mại"}
    for w in env.db.query(Warehouse).filter(Warehouse.parent_id == env.tm["id"]):
        w.uses_stock_ledger = True
    env.db.commit()
    rows = [OpeningRow("TỒN KHO dòng 5", name, "IDA", env.chai.code, Dec("4"), cond, None)
            for name, cond in (("VTBB_DEGO", 1), ("XL_VTBB_DEGO", 2), ("NL_DEGO", 1))]
    plan = plan_opening(env.db, rows, default_company_id=env.company.id, aliases=aliases, suggest_price=False)
    assert plan.errors == []
    usable = next(w for w in env.db.query(Warehouse).filter(Warehouse.parent_id == env.tm["id"]) if w.sub_kind == 1 and w.is_active)
    defect = next(w for w in env.db.query(Warehouse).filter(Warehouse.parent_id == env.tm["id"]) if w.sub_kind == 3)
    assert {wid: len(lines) for (wid, _), lines in plan.docs.items()} == {usable.id: 2, defect.id: 1}


def test_nhap_o_kho_vat_ly_tach_hai_phieu_dung_duoc_va_loi(env, client_as):
    from app.modules.product.model import Product
    from app.modules.stock.model import StockDoc

    duong = Product(code="DUONG02", name="Đường", unit="Cái", item_group="NL", item_role=2)
    env.db.add(duong)
    env.chai.item_role = 1
    env.db.commit()
    doc = make_doc(env, 1, "NHAP_KHAC", [{"product_id": duong.id, "qty": "5", "unit_cost": "10"},
                                         {"qty": "3", "unit_cost": "10"}, {"qty": "2", "unit_cost": "10", "condition": 2}],
                   warehouse_id=env.tm["id"])
    checker = make_user(env, "xac_nhan_phieu")
    grant(env, checker, "stock_doc", "all", ("read", "create", "write", "approve"))
    grant(env, checker, "stock", "all", ("read",))
    res = client_as(checker).post(f"/api/stock/docs/{doc.id}/confirm", json={"acknowledged": True})
    assert res.status_code == 200, res.text
    env.db.expire_all()
    posted = env.db.query(StockDoc).filter(StockDoc.doc_type == 1, StockDoc.status == 2).all()
    assert sorted(_w(env, "TM1").id == d.warehouse_id for d in posted) == [False, True]
    assert balance(env, warehouse=_w(env, "TM1"))[0] == 3 and balance(env, product=duong, warehouse=_w(env, "TM1"))[0] == 5
    assert balance(env, warehouse=_w(env, "TML"), condition=2)[0] == 2


# ── Màn kho vật lý và báo cáo ─────────────────────────────────────────────────────────────────────────────────────

def test_man_kho_vat_ly_cong_theo_loai_ma_va_loc(env, client_as):
    from app.modules.product.model import Product

    nhan2 = Product(code="NHAN02", name="Nhãn hai", unit="Cuộn", item_group="Nhãn", item_role=1)
    env.db.add(nhan2)
    env.chai.item_group, env.chai.item_role = "Chai", 1
    env.db.commit()
    _rcv(env, "TM1", 10)
    _rcv(env, "TM1", 4, product=nhan2)
    _rcv(env, "TM1", 7, product=env.nhan)                     # chưa phân loại
    client = client_as(env.viewer)
    url = f"/api/stock/sites/{env.tm['id']}/matrix"
    data = client.get(url).json()["data"]
    summary = {s["item_role"]: s for s in data["role_summary"]}
    assert set(summary) == {0, 1}
    pack = summary[1]
    assert (pack["item_role_label"], pack["item_count"]) == ("Vật tư bao bì", 2)
    assert {(t["unit_name"], D(str(t["qty"]))) for t in pack["totals"]} == {("Cái", D(10)), ("Cuộn", D(4))}
    assert [g["item_group"] for g in pack["groups"]] == ["Chai", "Nhãn"]
    assert [r["product_code"] for r in client.get(url, params={"item_role": 0}).json()["data"]["items"]] == [env.nhan.code]
    assert len(client.get(url, params={"item_role": 1}).json()["data"]["items"]) == 2
    assert [r["product_code"] for r in client.get(url, params={"item_group": "nhãn"}).json()["data"]["items"]] == ["NHAN02"]


def test_kb14_bo_phieu_trong_kho_vat_ly_giu_phieu_giua_hai_kho_cung_ma(env, client_as):
    from app.modules.stock.model import StockDoc

    _rcv(env, "TM1", 20, doc_date=days_ago(5))
    to_defect = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "2"}], warehouse_id=_w(env, "TM1").id,
                         to_warehouse_id=_w(env, "TML").id, note="Hàng móp")
    assert post(env, to_defect).posted                         # TM chưa có mã Misa
    _w(env, "NM").misa_code = "KHO_A"
    _w(env, "TM").misa_code = "KHO_A"
    env.db.commit()
    send = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "3"}], warehouse_id=_w(env, "TM1").id, dest_warehouse_id=_w(env, "NM1").id)
    result = post(env, send)
    assert result.posted, [i.message for i in result.errors]
    seen = {r["doc_id"] for r in client_as(env.viewer).get(
        "/api/stock/reports/KB14", params={"date_from": str(days_ago(10)), "page_size": 500}).json()["data"]["items"]}
    assert to_defect.id not in seen
    assert send.id in seen and env.db.get(StockDoc, send.id).transfer_kind == 3      # hai kho vật lý cùng mã Misa: vẫn hiện


# ── Sửa giá ĐMH sau khi gộp ───────────────────────────────────────────────────────────────────────────────────────

def test_sua_gia_dmh_sau_khi_gop_vao_ngan_giu_khong_vao_chi_phi(env, capsys):
    from app.modules.stock.model import StockDocLine
    from app.modules.stock.po_price_sync import sync_po_prices
    from app.modules.stock.posting_service import PO_EXPENSE_NOTE

    po, item, (d1,) = make_po(env, warehouse="NM2", deliveries=((60, 0, None),))
    doc = make_doc(env, 1, "NHAP_MUA", [{"qty": "60", "source_line_id": d1.id}], source_type=1, source_id=po.id,
                   source_code=po.code, partner_id=env.supplier.id, warehouse_id=_w(env, "NM2").id)
    assert post(env, doc).posted
    _rcv(env, "NM1", 1)
    _rcv(env, "NM1", 1, product=env.nhan)
    assert _run(env, capsys)[0] == 0
    nm1 = _w(env, "NM1")
    assert balance(env, warehouse=nm1)[:2] == (61, 60010) and not _w(env, "NM2").is_active
    for price, value in ((1200, 72010), (900, 54010)):
        item.price = price
        env.db.commit()
        assert sync_po_prices(env.db, po.id, 1) == 1
        env.db.expire_all()
        assert balance(env, warehouse=nm1)[:2] == (61, value)
    assert not env.db.query(StockDocLine).filter(StockDocLine.note == PO_EXPENSE_NOTE).all()
    assert_balance_matches_ledger(env)


# ── Script gộp ngăn ───────────────────────────────────────────────────────────────────────────────────────────────

def _world(env):
    """NM1 nhận 10 chai (10 ngày trước) và 4 nhãn; NM2 nhận 5 chai giá 20 (30 ngày trước); NMQ nhận 3 chai giá 30 (40 ngày
    trước, tình trạng Chờ kiểm). Ngăn giữ là NM1 (nhiều chỗ trỏ nhất)."""
    _rcv(env, "NM1", 10, doc_date=days_ago(10))
    _rcv(env, "NM1", 4, product=env.nhan, doc_date=days_ago(10))
    _rcv(env, "NM2", 5, "20", doc_date=days_ago(30))
    _rcv(env, "NMQ", 3, "30", doc_date=days_ago(40))


def test_script_gop_chay_thu_khong_ghi(env, capsys):
    from app.modules.stock.model import StockDoc

    _world(env)
    before = env.db.query(StockDoc).count()
    code, out, trace = _run(env, capsys, apply=False)
    assert code == 0 and trace is None and "Chỉ in." in out
    assert "giữ NM1; thừa NM2, NM3, NM4, NMQ" in out
    assert env.db.query(StockDoc).count() == before and all(_active(env, "NM2", "NMQ").values())


def test_script_gop_doi_ton_bang_phieu_tu_dong_va_chay_lai_khong_lam_gi(env, capsys):
    from app.core.stock_codes import TransferKind
    from app.modules.stock.model import StockBalance, StockDoc

    _world(env)
    code, out, trace = _run(env, capsys)
    assert code == 0, out
    [site] = trace
    assert site["keep"]["code"] == "NM1" and [e["code"] for e in site["extras"]] == ["NM2", "NM3", "NM4", "NMQ"]
    docs = [env.db.get(StockDoc, d["doc_id"]) for d in site["docs"]]
    assert len(docs) == 2 and all(d.is_auto and int(d.status) == 2 for d in docs)
    assert all(int(d.transfer_kind) == int(TransferKind.INTERNAL) and "Gộp ngăn" in d.note for d in docs)
    nm1 = _w(env, "NM1")
    assert balance(env, warehouse=nm1)[:2] == (18, 290)                   # 100 + 100 + 90, Chờ kiểm về Bình thường
    assert balance(env, warehouse=_w(env, "NMQ"), condition=3)[:2] == (0, 0)
    row = (env.db.query(StockBalance).filter(StockBalance.warehouse_id == nm1.id, StockBalance.product_id == env.chai.id).one())
    assert row.last_in_date == days_ago(10)                               # giữ ngày nhập, không thành ngày gộp
    assert _active(env, "NM1", "NM2", "NM3", "NM4", "NMQ") == {"NM1": True, "NM2": False, "NM3": False, "NM4": False,
                                                              "NMQ": False}
    assert "kiểm sau khi chạy: đạt" in out
    assert_balance_matches_ledger(env)
    count = env.db.query(StockDoc).count()
    again = _run(env, capsys)
    assert again[0] == 0 and again[2] == [] and env.db.query(StockDoc).count() == count


def test_script_gop_hang_loi_sang_ngan_loi_hang_nguoi_khac_sang_giu_ho(env, capsys):
    from app.modules.catalog.model import Warehouse
    from app.modules.stock.warehouse_admin import _new_sub

    _rcv(env, "NM1", 10)
    _rcv(env, "NM1", 1, product=env.nhan)
    defect = _rcv(env, "NM2", 4)
    held = _rcv(env, "NM3", 2, "0", product=env.nhan)
    _retag(env, defect, condition=2)
    _retag(env, held, owner_type=3, owner_id=env.supplier.id)
    code, out, _ = _run(env, capsys)
    assert code == 1 and "Ca 2" in out and _active(env, "NM2")["NM2"]   # chưa có ngăn Giữ hộ: bỏ kho, không ghi
    _new_sub(env.db, env.db.get(Warehouse, env.nm["id"]), code="NMG", name="Giữ hộ", kind=4, sort_order=20, actor_id=0)
    env.db.commit()
    code, out, trace = _run(env, capsys)
    assert code == 0, out
    assert sorted(d["to"] for d in trace[0]["docs"]) == ["NMG", "NML"]
    assert balance(env, warehouse=_w(env, "NML"), condition=2)[0] == 4
    assert balance(env, product=env.nhan, warehouse=_w(env, "NMG"), owner_type=3)[0] == 2
    assert_balance_matches_ledger(env)


def test_script_gop_bo_kho_co_ma_phi_va_in_ly_do(env, capsys):
    _rcv(env, "NM1", 1)
    _rcv(env, "NM2", 3, product=env.nhan)
    #  Dữ liệu cũ: mã còn tồn mà đã là phí (bộ đồng bộ Sản phẩm nay chặn đổi kiểu này, nên ghi thẳng câu lệnh).
    from sqlalchemy import update

    from app.modules.product.model import Product

    env.db.execute(update(Product).where(Product.id == env.nhan.id).values(item_role=5))
    env.db.commit()
    code, out, trace = _run(env, capsys)
    assert code == 1 and "Ca 3" in out and env.nhan.code in out and trace == []
    assert _active(env, "NM2")["NM2"] and balance(env, product=env.nhan, warehouse=_w(env, "NM2"))[0] == 3


def test_script_gop_doi_cho_tro_chua_vao_so(env, capsys):
    from app.core.stock_codes import ReceiptDeltaCause, ReceiptDeltaState
    from app.modules.purchase_order.model import PODelivery, POItem
    from app.modules.purchase_request.model import PurchaseRequest, PurchaseRequestItem
    from app.modules.stock.model import PoReceiptDelta, StockDoc

    _rcv(env, "NM1", 1)
    _rcv(env, "NM1", 1, product=env.nhan)
    po, item, (open_d, done_d) = make_po(env, warehouse="NM2", deliveries=((10, 0, "NM2"), (5, 5, "NM2")))
    _, item_b, _ = make_po(env, warehouse="NM3", deliveries=((5, 5, None),))          # lần giao đã nhận dựa vào mã dòng
    pr = PurchaseRequest(code="YC-GOP", company_id=env.company.id, status="draft", created_by=1, updated_by=1)
    env.db.add(pr)
    env.db.flush()
    pr_item = PurchaseRequestItem(pr_id=pr.id, product_code=env.chai.code, product_name="Chai", qty=1, unit="Cái",
                                  warehouse_code="NM4", warehouse="Thành phẩm", created_by=1)
    delta = PoReceiptDelta(direction=1, po_id=po.id, po_item_id=item.id, delivery_id=open_d.id, delivery_no=1,
                           product_code=env.chai.code, warehouse_code="NMQ", receipt_date=today(), qty_delta=2,
                           cause=int(ReceiptDeltaCause.PO_SAVE), state=int(ReceiptDeltaState.PENDING))
    env.db.add_all([pr_item, delta])
    env.db.commit()
    draft_in = make_doc(env, 1, "NHAP_KHAC", [{"qty": "2", "unit_cost": "10"}], warehouse_id=_w(env, "NM2").id)
    draft_out = make_doc(env, 2, "XUAT_KHAC", [{"qty": "1"}], warehouse_id=_w(env, "NM4").id)
    #  Phiếu nhập nháp máy sinh từ phần chênh của ĐMH (mã 3): `po_receipt_sync` xác nhận thẳng, nên phải về ngăn giữ.
    draft_auto = make_doc(env, 1, "NHAP_KHAC", [{"qty": "2", "unit_cost": "10"}], warehouse_id=_w(env, "NM3").id)
    draft_auto.is_auto, draft_auto.po_sync_mode = True, 3
    env.db.commit()
    code, out, trace = _run(env, capsys)
    assert code == 0, out
    db = env.db
    assert (db.get(PODelivery, open_d.id).warehouse_code, db.get(PODelivery, done_d.id).warehouse_code) == ("NM1", "NM2")
    assert db.get(POItem, item.id).warehouse_code == "NM1" and db.get(POItem, item_b.id).warehouse_code == "NM3"
    assert (db.get(PurchaseRequestItem, pr_item.id).warehouse_code, db.get(PurchaseRequestItem, pr_item.id).warehouse) == (
        "NM1", "Nhà máy thử")                                                 # ngăn giữ đã đổi tên thành tên kho vật lý
    assert db.get(PoReceiptDelta, delta.id).warehouse_code == "NM1"
    assert db.get(StockDoc, draft_in.id).warehouse_id == env.nm["id"]            # phiếu nhập nháp về kho vật lý
    assert db.get(StockDoc, draft_out.id).warehouse_id == _w(env, "NM1").id
    auto = db.get(StockDoc, draft_auto.id)
    assert auto.warehouse_id == _w(env, "NM1").id and auto.is_auto
    from app.modules.stock import posting_service

    result = posting_service.post_stock_doc(db, auto.id, 1, acknowledged=True, enforce_maker_checker=False)
    assert result.posted, [i.message for i in result.errors]                 # luật 3 không chặn: đúng đường của máy
    old = {(c["table"], c["column"]): c["old"] for c in trace[0]["changes"]}
    assert old[("tab_purchase_request_item", "warehouse")] == "Thành phẩm" and old[("tab_po_delivery", "warehouse_code")] == "NM2"


def test_script_gop_huy_phieu_cu_tra_hang_ve_ngan_tat_roi_chay_lai_va_lui_bang_huy_phieu_gop(env, capsys):
    from app.modules.stock import posting_service
    from app.modules.stock.model import StockDoc

    _rcv(env, "NM1", 10)
    _rcv(env, "NM1", 1, product=env.nhan)
    _rcv(env, "NM2", 5)
    out_doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "2"}], warehouse_id=_w(env, "NM2").id)
    assert post(env, out_doc).posted
    assert _run(env, capsys)[0] == 0
    nm1, nm2 = _w(env, "NM1"), _w(env, "NM2")
    assert (balance(env, warehouse=nm1)[0], balance(env, warehouse=nm2)[0]) == (13, 0)
    assert cancel(env, out_doc).posted                                    # phiếu hủy trả 2 vào NM2 đã tắt (miễn luật 3)
    assert balance(env, warehouse=nm2)[0] == 2
    code, out, trace = _run(env, capsys)
    assert code == 0 and [e["code"] for e in trace[0]["extras"]] == ["NM2"]
    assert (balance(env, warehouse=nm1)[0], balance(env, warehouse=nm2)[0]) == (15, 0)
    #  Đường lùi: hủy phiếu gộp (máy sinh) với `allow_auto`, tồn về ngăn cũ.
    merge_doc = env.db.get(StockDoc, trace[0]["docs"][0]["doc_id"])
    result = posting_service.cancel_stock_doc(env.db, merge_doc.id, 1, "lùi gộp ngăn", allow_auto=True)
    assert result.posted, [i.message for i in result.errors]
    env.db.commit()
    env.db.expire_all()
    assert (balance(env, warehouse=nm1)[0], balance(env, warehouse=nm2)[0]) == (13, 2)
    assert_balance_matches_ledger(env)


# ── Script điền Loại mã ────────────────────────────────────────────────────────────────────────────────────────────

def test_script_dien_loai_ma_theo_phan_loai(env, capsys):
    from sqlalchemy import update

    from scripts import kho_dien_loai_ma_theo_phan_loai as script
    from app.modules.catalog.model import ItemGroup
    from app.modules.product.model import Product

    chai_group = ItemGroup(code="CHAI", name="Chai")
    env.db.add(chai_group)
    env.db.flush()
    env.chai.item_group = " nhãn "
    #  Lon là vật tư bao bì (chủ dự án chốt 17/12); phân loại ngoài bảng thì để trống.
    lon = Product(code="LON01", name="Lon", unit="Cái", item_group="Lon")
    odd = Product(code="LA01", name="Mã lạ", unit="Cái", item_group="Phân loại lạ")
    by_id = Product(code="CHAI02", name="Chai hai", unit="Cái", item_group_id=chai_group.id)
    done = Product(code="TP01", name="Thành phẩm", unit="Cái", item_group="Nhãn", item_role=4)
    env.db.add_all([lon, odd, by_id, done])
    env.db.commit()
    env.db.execute(update(Product).where(Product.id == by_id.id).values(item_group=""))   # chữ trống, chỉ còn id
    env.db.commit()
    assert script.run(env.db, False) == 0
    out = capsys.readouterr().out
    assert "Phân loại lạ" in out and "Tổng: 3 mã sẽ điền" in out
    env.db.expire_all()
    assert env.db.get(Product, env.chai.id).item_role == 0
    assert script.run(env.db, True) == 0
    env.db.expire_all()
    roles = {p.code: int(p.item_role) for p in env.db.query(Product).filter(Product.id.in_(
        [env.chai.id, lon.id, odd.id, by_id.id, done.id, env.nhan.id]))}
    assert roles == {env.chai.code: 1, "LON01": 1, "LA01": 0, "CHAI02": 1, "TP01": 4, env.nhan.code: 0}


def test_script_dien_loai_ma_ghi_nhat_ky_tung_ma(env, capsys, monkeypatch):
    """Mỗi mã được điền có một dòng nhật ký `item_role` 0 → 1, người ghi id 1, nguồn Script."""
    from sqlalchemy.orm import sessionmaker

    from scripts import kho_dien_loai_ma_theo_phan_loai as script
    from app.modules.change_log.model import ChangeLog
    from app.modules.product.model import Product

    #  `flush_changes` mở phiên riêng: trỏ vào chính DB của bài kiểm, không thì nó mở tới MySQL thật.
    monkeypatch.setattr("app.core.database.SessionLocal", sessionmaker(bind=env.db.get_bind(), autoflush=False, future=True))
    env.chai.item_group = "Chai"
    nhan2 = Product(code="NHAN03", name="Nhãn ba", unit="Cuộn", item_group="Nhãn")
    env.db.add(nhan2)
    env.db.commit()
    assert script.run(env.db, True) == 0
    capsys.readouterr()
    rows = (env.db.query(ChangeLog).filter(ChangeLog.table_name == "tab_product", ChangeLog.field == "item_role")
            .order_by(ChangeLog.row_id).all())
    assert {(r.row_id, r.before_value, r.after_value) for r in rows} == {(env.chai.id, "0", "1"), (nhan2.id, "0", "1")}
    assert all(int(r.created_by) == 1 for r in rows)


# ── Sau rà phần máy chủ (16/12/2026) ─────────────────────────────────────────────────────────────────────────────────

def test_script_gop_doi_ten_ngan_giu_va_tra_ten_cu_ra_dung_kho_vat_ly(env, capsys):
    """Ngăn giữ đổi tên thành tên kho vật lý, tên cũ của nó và của các ngăn thừa chép vào `alias`. Tên cũ trùng với một ngăn đang
    dùng ở kho vật lý khác (TM1 đặt tên *Thành phẩm*, như *Nguyên liệu* của Kho Lab Dego) vẫn ra ngăn giữ của NM như trước lần
    gộp (NM4 có id nhỏ hơn TM1)."""
    from app.modules.purchase_request.warehouse_ref import WarehouseCatalog, sync_line_warehouse
    from app.modules.stock.opening_import import WarehouseIndex, route_opening_warehouse

    tm1 = _w(env, "TM1")
    tm1.name = "Thành phẩm"
    env.db.commit()
    assert WarehouseCatalog(env.db).code_of("Thành phẩm") == "NM4"            # trước lần gộp
    _rcv(env, "NM1", 1)
    code, out, trace = _run(env, capsys)
    assert code == 0, out
    nm1 = _w(env, "NM1")
    assert nm1.name == "Nhà máy thử"
    assert nm1.alias == "Dùng được, Bao bì, Bán thành phẩm, Thành phẩm, Chờ kiểm"
    changes = {(c["table"], c["column"]): (c["old"], c["new"]) for c in trace[0]["changes"]}
    assert changes[("tab_warehouse", "name")] == ("Dùng được", "Nhà máy thử")
    catalog = WarehouseCatalog(env.db)
    #  Tên kho vật lý ra mã kho vật lý (kho NM tạo trước ngăn NM1, id nhỏ hơn); nhập ở kho vật lý máy tự xếp vào ngăn giữ.
    assert {name: catalog.code_of(name) for name in ("Thành phẩm", "Bao bì", "Chờ kiểm", "Dùng được", "Nhà máy thử")} == {
        "Thành phẩm": "NM1", "Bao bì": "NM1", "Chờ kiểm": "NM1", "Dùng được": "NM1", "Nhà máy thử": "NM"}
    line = {"warehouse_code": "", "warehouse": "Bao bì"}
    sync_line_warehouse(line, catalog)
    assert line == {"warehouse_code": "NM1", "warehouse": "Bao bì"}
    index = WarehouseIndex(env.db)
    found, defect = index.find("Thành phẩm")
    assert route_opening_warehouse(env.db, found, defect)[0].code == "NM1"
    assert index.find("Dùng được")[0].code == "NM1"


def test_po_import_tra_ten_cu_ra_ngan_giu_cua_dung_kho_vat_ly(env, capsys):
    from app.modules.import_tool.po_import import build_warehouse_map
    from app.modules.import_tool.survey_import import _ncode

    tm1 = _w(env, "TM1")
    tm1.name = "Thành phẩm"
    env.db.commit()
    _rcv(env, "NM1", 1)
    assert _run(env, capsys)[0] == 0
    wh_map = build_warehouse_map(env.db)
    assert {text: wh_map[_ncode(text)] for text in ("Thành phẩm", "Bao bì", "Dùng được", "NM2", "TM1")} == {
        "Thành phẩm": "NM1", "Bao bì": "NM1", "Dùng được": "NM1", "NM2": "NM1", "TM1": "TM1"}


def test_giam_so_nhan_sau_gop_lay_thuong_hieu_luc_nhan_o_ngan_thua(env, capsys):
    """Hàng nhập theo lần giao vào NM2 khi chưa có DEGO (dòng trống thương hiệu), gộp sang NM1. Thu mua giảm số nhận: phiếu mã 3
    giảm trừ đúng dòng trống thương hiệu ở NM1 (không tìm dòng DEGO, không báo thiếu tồn)."""
    from app.modules.product.model import ProductBrand
    from app.modules.purchase_order.model import PODelivery
    from test_thuong_hieu_dong_nhap_luot4_cr810 import _set_received

    for _ in range(4):
        _rcv(env, "NM1", 1)                                                 # NM1 nhiều chỗ trỏ nhất: là ngăn giữ
    po, _, (d1,) = make_po(env, warehouse="NM2")
    doc = make_doc(env, 1, "NHAP_MUA", [{"qty": "6", "source_line_id": d1.id, "brand_id": None}], source_type=1,
                   source_id=po.id, source_code=po.code, partner_id=env.supplier.id, warehouse_id=_w(env, "NM2").id)
    assert post(env, doc).posted
    assert _run(env, capsys)[0] == 0
    env.db.add(ProductBrand(code="DEGO", name="DEGO", default_company_id=env.company.id, is_active=True))
    env.db.commit()
    have = D(str(env.db.query(PODelivery.received_qty).filter(PODelivery.id == d1.id).scalar() or 0))
    assert _set_received(env, po, d1, have - 4) == []
    env.db.expire_all()
    assert balance(env, warehouse=_w(env, "NM1"), brand=None)[0] == 2
    assert balance(env, warehouse=_w(env, "NM2"), brand=None)[0] == 0
    assert_balance_matches_ledger(env)


def test_giam_so_nhan_sau_gop_khi_phieu_tu_sinh_o_ngan_thua(env, capsys):
    """Phiếu nhập mã 3 (tự sinh từ ĐMH) vào NM2 trước lần gộp; sau gộp thu mua giảm số nhận: ra đúng số ở NM1, sổ khớp tồn."""
    from test_thuong_hieu_dong_nhap_luot4_cr810 import _set_received

    for _ in range(5):
        _rcv(env, "NM1", 1, product=env.nhan)                               # NM1 nhiều chỗ trỏ nhất: là ngăn giữ
    po, _, (d1,) = make_po(env, warehouse="NM2", deliveries=((10, 0, "NM2"),))
    assert _set_received(env, po, d1, 5) == []
    env.db.expire_all()
    assert balance(env, warehouse=_w(env, "NM2"), brand=None)[0] == 5      # chưa có DEGO: dòng trống thương hiệu
    assert _run(env, capsys)[0] == 0
    assert _set_received(env, po, d1, 3) == []
    env.db.expire_all()
    assert balance(env, warehouse=_w(env, "NM1"), brand=None)[0] == 3 and balance(env, warehouse=_w(env, "NM2"), brand=None)[0] == 0
    assert_balance_matches_ledger(env)


def test_script_gop_mot_kho_ket_khoa_thi_lui_kho_do_va_van_in_ghi_vet_kho_khac(env, capsys, monkeypatch):
    from fastapi import HTTPException

    from scripts import kho_gop_ngan_dung_duoc as script
    from app.modules.catalog.model import Warehouse
    from app.modules.stock.warehouse_admin import _new_sub

    _new_sub(env.db, env.db.get(Warehouse, env.tm["id"]), code="TM9", name="Phụ liệu", kind=1, sort_order=9, actor_id=0)
    env.db.commit()
    _rcv(env, "NM1", 1)
    _rcv(env, "TM1", 1)
    real = script.apply_site

    def flaky(db, plan, today):
        trace = real(db, plan, today)
        if plan.site.code == "NM":
            raise HTTPException(409, "Kho đang bận, thử lại sau")       # như `check_lock_error` khi kẹt khóa 1205
        return trace

    monkeypatch.setattr(script, "apply_site", flaky)
    code, out, trace = _run(env, capsys)
    assert code == 1 and "BỎ KHO NM: Kho đang bận" in out
    assert [t["site"] for t in trace] == ["TM"]
    assert _active(env, "NM2", "TM9") == {"NM2": True, "TM9": False}
    assert _w(env, "NM1").name == "Dùng được"                              # kho bị lùi: tên ngăn giữ cũng lùi


def test_script_gop_canh_bao_phieu_chuyen_nhap_trung_kho_va_luong_duyet(env, capsys):
    import json as _json

    from app.modules.approval.flow_model import ApprovalFlow, ApprovalNode

    _rcv(env, "NM1", 5)
    make_doc(env, 3, "CHUYEN_KHO", [{"qty": "1"}], warehouse_id=_w(env, "NM1").id, to_warehouse_id=_w(env, "NM2").id)
    flow = ApprovalFlow(entity="stock_doc", code="DUYET_KHO", name="Duyệt kho", version_no=1)
    env.db.add(flow)
    env.db.flush()
    env.db.add(ApprovalNode(flow_id=flow.id, seq=1, condition=_json.dumps(
        [{"field": "sub_warehouse_id", "op": "in", "value": [_w(env, "NM3").id]}])))
    env.db.commit()
    code, out, _ = _run(env, capsys, apply=False)
    assert "chuyển giữa hai ngăn sẽ gộp" in out
    assert "Điều kiện duyệt ở bước 1 của luồng DUYET_KHO nhắc id ngăn thừa" in out


def test_tao_kho_vat_ly_goi_thu_tu_0_thi_giu_thu_tu_danh_sach(env, client_as):
    res = client_as(env.admin).post("/api/stock/sites", json={
        "code": "NZ", "name": "Nhà máy z", "warehouse_type": 1, "company_id": env.company.id,
        "subs": [{"name": "Zeta", "sub_kind": 3, "sort_order": 0}, {"name": "Alpha", "sub_kind": 5, "sort_order": 0}]})
    assert res.status_code == 200, res.text
    subs = sorted(_subs(env, res.json()["data"]["id"]).values(), key=lambda w: (w.sort_order, w.code))
    assert [(w.name, w.sort_order) for w in subs] == [("Dùng được", 0), ("Zeta", 1), ("Alpha", 2)]


def test_kho_ba_cap_ghi_them_ngan_dung_duoc_khi_chi_con_ngan_da_tat(env):
    from scripts import kho_ba_cap_ghi

    for code in ("NM1", "NM2", "NM3", "NM4"):
        _w(env, code).is_active = False
    for code in ("NM1", "NM2", "NM3", "NM4", "NMQ", "NML", "NMH"):
        _w(env, code).sort_order = 0
    env.db.commit()
    kho_ba_cap_ghi.run(env.db, True)
    env.db.expire_all()
    subs = _subs(env, env.nm["id"]).values()
    usable = [w for w in subs if w.is_active and int(w.sub_kind) == 1]
    assert len(usable) == 1 and usable[0].sort_order == 0
    assert all(w.sort_order >= 1 for w in subs if w.id != usable[0].id)


def test_script_gop_doi_ten_kho_con_huy_mac_dinh_thanh_cho_huy(env, capsys):
    from app.modules.catalog.model import Warehouse
    from app.modules.stock.warehouse_admin import _new_sub

    site = env.db.get(Warehouse, env.tm["id"])
    _new_sub(env.db, site, code="TMX", name="Hủy", kind=5, sort_order=20, actor_id=0)
    _new_sub(env.db, site, code="TMY", name="Hủy hàng móp", kind=5, sort_order=21, actor_id=0)   # tên người dùng đặt
    env.db.commit()
    code, out, _ = _run(env, capsys, apply=False)
    assert "Đổi tên kho con TMX" in out and "TMY" not in out and _w(env, "TMX").name == "Hủy"
    code, out, trace = _run(env, capsys)
    assert code == 0, out
    tmx, tmy = _w(env, "TMX"), _w(env, "TMY")
    assert (tmx.name, tmx.alias, tmy.name) == ("Chờ hủy", "Hủy", "Hủy hàng móp")
    step = next(t for t in trace if t.get("step") == "doi_ten_kho_con_cho_huy")
    assert {(c["column"], c["old"], c["new"]) for c in step["changes"]} == {("name", "Hủy", "Chờ hủy"), ("alias", "", "Hủy")}
    assert _run(env, capsys)[2] == []                                       # chạy lại: không còn việc


def test_script_gop_sua_loai_ngan_huy_giu_ho_bi_ghi_nham_dung_duoc_truoc_khi_gop(env, capsys):
    """DB dev 17/12: ngăn *Hủy*, *Giữ hộ* mang loại Dùng được. Không sửa trước thì bước gộp đổ hàng hủy vào ngăn giữ."""
    from app.modules.catalog.model import Warehouse
    from app.modules.stock.warehouse_admin import _new_sub

    site = env.db.get(Warehouse, env.tm["id"])
    _new_sub(env.db, site, code="TMHX", name="Hủy", kind=1, sort_order=20, actor_id=0)
    _new_sub(env.db, site, code="TMGX", name="Giữ hộ", kind=1, sort_order=21, actor_id=0)
    env.db.commit()
    _rcv(env, "TMHX", 2)
    code, out, _ = _run(env, capsys, apply=False)
    assert "Sửa loại kho con TMHX" in out and "Sửa loại kho con TMGX" in out
    assert int(_w(env, "TMHX").sub_kind) == 1                               # chạy thử không ghi
    code, out, trace = _run(env, capsys)
    assert code == 0, out
    hx, gx = _w(env, "TMHX"), _w(env, "TMGX")
    assert (int(hx.sub_kind), int(gx.sub_kind), hx.is_active, gx.is_active) == (5, 4, True, True)
    assert hx.name == "Chờ hủy"                                             # loại đúng rồi thì đổi tên như ngăn Hủy khác
    step = next(t for t in trace if t.get("step") == "sua_loai_ngan_rieng")
    assert {(c["id"], c["old"], c["new"]) for c in step["changes"]} == {(hx.id, 1, 5), (gx.id, 1, 4)}
    assert all(t.get("site") != "TM" for t in trace)                        # kho TM không có ngăn thừa nào để gộp


def test_danh_sach_va_chi_tiet_phieu_tra_loai_kho_con_di_va_den(env, client_as):
    _rcv(env, "TM1", 5)
    doc = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "1"}], warehouse_id=_w(env, "TM1").id, to_warehouse_id=_w(env, "TML").id,
                   note="Hàng móp")
    at_site = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "unit_cost": "10"}], warehouse_id=env.tm["id"])
    grant(env, env.viewer, "stock_doc", "all", ("read",))
    client = client_as(env.viewer)
    rows = {r["id"]: r for r in client.get("/api/stock/docs", params={"page_size": 100}).json()["data"]["items"]}
    assert (rows[doc.id]["warehouse_kind"], rows[doc.id]["to_warehouse_kind"]) == (1, 3)
    assert (rows[at_site.id]["warehouse_kind"], rows[at_site.id]["to_warehouse_kind"]) == (None, None)
    detail = client.get(f"/api/stock/docs/{doc.id}").json()["data"]
    assert (detail["warehouse_kind"], detail["to_warehouse_kind"]) == (1, 3)


def test_script_dien_loai_ma_ho_nguyen_lieu_chi_doi_ma_dang_trong(env, capsys):
    """22/12 (A1, chủ dự án duyệt): mã CŨ thuộc *NL NK*, *NL Icare*, *NL Nhập khẩu* đang Chưa phân loại thì lên Nguyên liệu; mã đã
    có loại khác giữ nguyên; `--material-only` không đụng phân loại bao bì; `NLT` liền chữ không thuộc họ NL."""
    from sqlalchemy import update

    from scripts import kho_dien_loai_ma_theo_phan_loai as script
    from app.modules.product.model import Product

    rows = {code: Product(code=code, name=code, unit="Cái", item_group=group, item_role=role) for code, group, role in (
        ("NK01", "NL NK", 0), ("IC01", "nl icare", 0), ("NHAPK01", "NL Nhập khẩu", 0), ("NK02", "NL NK", 3),
        ("NLT01", "NLT", 0), ("CHAI01", "Chai", 0))}
    env.db.add_all(rows.values())
    env.db.commit()
    #  Mã cũ: bộ đồng bộ chỉ ép Nguyên liệu cho mã tạo mới, nên đặt lại 0 bằng câu UPDATE như dữ liệu có sẵn.
    env.db.execute(update(Product).where(Product.code.in_(["NK01", "IC01", "NHAPK01"])).values(item_role=0))
    env.db.execute(update(Product).where(Product.code == "NK02").values(item_role=3))      # mã cũ đã có loại khác
    env.db.commit()
    assert script.run(env.db, False, material_only=True) == 0
    out = capsys.readouterr().out
    assert "Tổng: 3 mã sẽ điền" in out and "NL NK" in out and "Chai" not in out
    assert script.run(env.db, True, material_only=True) == 0
    out = capsys.readouterr().out
    assert "Họ nguyên liệu SAU" in out
    env.db.expire_all()
    roles = {p.code: int(p.item_role) for p in env.db.query(Product).filter(Product.code.in_(list(rows)))}
    assert roles == {"NK01": 2, "IC01": 2, "NHAPK01": 2, "NK02": 3, "NLT01": 0, "CHAI01": 0}
