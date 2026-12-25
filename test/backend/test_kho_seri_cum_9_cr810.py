"""bao-CR-810 — Số seri máy chủ cụm 9: `GET /api/stock/serials`, lịch sử một số kèm `in_scope`, cột *Số seri* ở nạp tồn đầu kỳ.

Hợp đồng `doc/erp/kho/plans/261221-lo-han-dung-so-seri/hop-dong-api-seri.md` mục 4, 5, 8.7.
"""
from datetime import date
from decimal import Decimal as D

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import cancel, make_doc, post
from nhan_hang_factory import build_stock_env, grant, make_user

URL = "/api/stock/serials"


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _viewer(env, client_as, *entities, scope="all"):  # noqa: F811
    user = make_user(env, "nguoi_xem")
    for entity in entities or ("stock", "stock_doc"):
        grant(env, user, entity, scope, ("read",))
    return client_as(user)


def _in(env, serials, qty=None, lot_id=None, **over):
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": str(qty or max(len(serials), 1)), "unit_cost": "1", "lot_id": lot_id,
                                          "serial_nos": serials}], **over)
    assert post(env, doc).posted
    return doc


def _out(env, serials, **over):
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": str(len(serials)), "serial_nos": serials}], **over)
    assert post(env, doc).posted
    return doc


def _get(client, **params):
    res = client.get(URL, params=params)
    assert res.status_code == 200, res.text
    return res.json()["data"]


def _nos(client, **params):
    return [r["serial_no"] for r in _get(client, **params)["items"]]


# ── Danh sách ────────────────────────────────────────────────────────────────────────────────────────

def test_danh_sach_du_truong_va_xep_theo_so(env, client_as):  # noqa: F811
    from app.modules.stock import lot_service

    lot = lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": "L1"}])[0]
    doc = _in(env, ["SN-2", "SN-1"], lot_id=lot.id)
    data = _get(_viewer(env, client_as))
    assert data["total"] == 2 and [r["serial_no"] for r in data["items"]] == ["SN-1", "SN-2"]
    row = data["items"][0]
    env.db.expire_all()
    assert (row["product_code"], row["product_name"], row["lot_no"], row["status"], row["status_label"], row["company_id"],
            row["warehouse_name"], row["last_doc_id"], row["last_doc_code"]) == (
        "CHT9001", "Chai thử", "L1", 1, "Trong kho", env.company.id, "Hà Long", doc.id, env.db.merge(doc).doc_no)


def test_loc_dau_chuoi_ky_tu_dac_biet_trang_thai_khoa_dong_ton(env, client_as):  # noqa: F811
    from app.modules.stock import lot_service

    lot = lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": "L1"}])[0]
    _in(env, ["A_1", "AB1"], lot_id=lot.id)
    _in(env, ["B1"], warehouse_id=env.kho_2.id)
    _out(env, ["AB1"])
    gone = _in(env, ["C1"])
    assert cancel(env, gone).posted
    client = _viewer(env, client_as)
    #  *Chưa nhập* không hiện khi không lọc. So theo tập: `_` đứng trước hay sau `B` tùy bảng mã của cơ sở dữ liệu (SQLite xếp
    #  AB1 trước, MySQL xếp A_1 trước); thứ tự theo số đã có `test_danh_sach_du_truong_va_xep_theo_so`.
    assert sorted(_nos(client)) == ["AB1", "A_1", "B1"]
    assert _nos(client, status=3) == ["C1"]
    assert _nos(client, q="A_") == ["A_1"] and _nos(client, q="%") == [] and _nos(client, q="1") == []
    assert _nos(client, status=1) == ["A_1", "B1"] and _nos(client, status=2) == ["AB1"]
    assert _nos(client, lot_id=lot.id, status=1) == ["A_1"] and _nos(client, lot_id=0, status=1) == ["B1"]
    assert _nos(client, warehouse_id=env.kho_2.id) == ["B1"]
    key = {"product_id": env.chai.id, "warehouse_id": env.kho.id, "brand_id": env.ida.id, "condition": 1, "lot_id": lot.id,
           "owner_type": 1, "owner_id": 0, "status": 1}
    assert _nos(client, **key) == ["A_1"]
    assert _nos(client, **{**key, "brand_id": 0}) == []


def test_phan_trang_va_gioi_han_tham_so(env, client_as):  # noqa: F811
    _in(env, [f"S{i}" for i in range(5)])
    client = _viewer(env, client_as)
    assert _nos(client, page=2, page_size=2) == ["S2", "S3"]
    assert _get(client, page=2, page_size=2)["total"] == 5
    for bad in ({"page_size": 201}, {"page": 0}, {"status": 9}, {"q": "x" * 81}, {"product_id": 0}, {"lot_id": 2**63}):
        assert client.get(URL, params=bad).status_code == 422, bad


def test_kho_vat_ly_gom_moi_ngan(db, client_as):  # noqa: F811
    from test_kho_ba_cap_cr810 import _site, _subs, _system

    env = build_stock_env(db)
    _system(db)
    env.admin = make_user(env, "quan_tri_kho")
    grant(env, env.admin, "warehouse", "all", ("read", "create", "write", "delete"))
    grant(env, env.admin, "stock", "all", ("read",))
    site = _site(env, client_as)
    sub = _subs(env, site["id"])["NM1"]
    _in(env, ["N1"], warehouse_id=sub.id)
    _in(env, ["H1"])
    row = _get(_viewer(env, client_as), warehouse_id=site["id"])["items"]
    assert [(r["serial_no"], r["warehouse_id"], r["site_name"]) for r in row] == [("N1", sub.id, site["name"])]


def test_quyen_va_pham_vi(db, world, client_as):  # noqa: F811
    from test_kho_lo_chon_theo_han_cr810 import _api_world, _client

    from app.modules.stock.model import StockSerial

    kho, chai, _ = _api_world(db, world)
    db.add_all([StockSerial(product_id=chai.id, product_code=chai.code, serial_no=no, status=1, company_id=world.co[co],
                            warehouse_id=kho.id) for no, co in (("TA", "A"), ("TB", "B"))])
    db.commit()
    other = db.query(StockSerial.id).filter(StockSerial.serial_no == "TB").scalar()
    client = _client(world, client_as, "a1", {"stock": ("read",)})
    assert _nos(client) == ["TA"]
    #  Ngoài phạm vi và không tồn tại trả cùng một 404.
    assert [client.get(f"{URL}/{i}/history").status_code for i in (other, 999999)] == [404, 404]
    assert client.get(f"{URL}/{other}/history").json() == client.get(f"{URL}/999999/history").json()


def test_thieu_quyen_ton_kho_bi_chan(env, client_as):  # noqa: F811
    client = _viewer(env, client_as, "stock_doc")
    assert client.get(URL).status_code == 403 and client.get(f"{URL}/1/history").status_code == 403


# ── Lịch sử ──────────────────────────────────────────────────────────────────────────────────────────

def _history(client, serial_no):
    row = _get(client, q=serial_no)["items"][0]
    res = client.get(f"{URL}/{row['id']}/history")
    assert res.status_code == 200, res.text
    return res.json()["data"]


def test_lich_su_moi_nhat_truoc_co_phieu_huy(env, client_as):  # noqa: F811
    receipt = _in(env, ["S1"], partner_id=env.supplier.id)
    issue = _out(env, ["S1"])
    assert cancel(env, issue).posted
    make_doc(env, 2, "XUAT_KHAC", [{"qty": "1", "serial_nos": ["S1"]}])       # phiếu nháp không vào lịch sử
    data = _history(_viewer(env, client_as), "S1")
    assert data["serial"]["serial_no"] == "S1" and data["serial"]["status"] == 1
    assert [(i["doc_type"], i["from_warehouse_name"], i["to_warehouse_name"], i["is_reversal"], i["cancelled"], i["in_scope"])
            for i in data["items"]] == [(2, None, "Hà Long", True, False, True), (2, "Hà Long", None, False, True, True),
                                        (1, None, "Hà Long", False, False, True)]
    first = data["items"][-1]
    assert (first["doc_id"], first["partner_name"]) == (receipt.id, "Hà Long") and first["created_by_name"]


def test_lich_su_xuat_ban_noi_bo_doi_tac_la_cong_ty_ben_kia(env, client_as):  # noqa: F811
    """Rà N25: phiếu xuất bán nội bộ không có nhà cung cấp, cột Đối tác lấy công ty bên kia (cả ở lịch sử lẫn dòng seri)."""
    _in(env, ["S9"], partner_id=env.supplier.id)
    _out(env, ["S9"], counter_company_id=env.company_b.id)
    data = _history(_viewer(env, client_as), "S9")
    assert [i["partner_name"] for i in data["items"]] == ["Công ty ABA", "Hà Long"]
    assert data["serial"]["last_partner_name"] == "Công ty ABA"


def test_lich_su_phieu_ngoai_pham_vi_chi_con_so_phieu_va_ngay(env, client_as):  # noqa: F811
    """N6: người xem có `stock.read` mà không có `stock_doc.read`: mục vẫn hiện, bỏ kho, đối tác, người lập."""
    _in(env, ["S1"], partner_id=env.supplier.id)
    client = _viewer(env, client_as, "stock")
    data = _history(client, "S1")
    (item,) = data["items"]
    assert item["in_scope"] is False and item["doc_code"] and item["doc_date"]
    assert [item[k] for k in ("from_warehouse_name", "to_warehouse_name", "partner_name", "created_by_name")] == [None] * 4
    assert data["serial"]["last_partner_name"] is None and data["serial"]["last_doc_code"]


# ── Nạp tồn đầu kỳ ───────────────────────────────────────────────────────────────────────────────────

def _row(env, qty, source="TỒN KHO dòng 5", **over):
    from app.modules.stock.opening_import import OpeningRow

    return OpeningRow(source, env.kho.name, "IDA", env.chai.code, D(qty), 1, date(2026, 6, 1), **over)


def _plan(env, rows):
    from app.modules.stock.opening_import import plan_opening

    return plan_opening(env.db, rows, default_company_id=env.company.id, suggest_price=False)


def test_nap_ton_dau_ky_cot_seri_vao_so_khi_xac_nhan(env):
    from app.modules.stock.model import StockDoc, StockSerial, StockSerialLine
    from app.modules.stock.opening_import import apply_opening

    plan = _plan(env, [_row(env, 4, serial_text="SN-01..SN-03, X9"), _row(env, 1, "TỒN KHO dòng 6")])
    assert not plan.errors
    env.db.rollback()
    assert env.db.query(StockSerialLine).count() == 0            # chạy thử không ghi gì
    apply_opening(env.db, plan, as_of=date(2026, 12, 1))
    assert [r.serial_no for r in env.db.query(StockSerialLine).order_by(StockSerialLine.id)] == ["SN-01", "SN-02", "SN-03", "X9"]
    assert env.db.query(StockSerial).count() == 0                # phiếu nháp chưa vào sổ seri
    assert post(env, env.db.query(StockDoc).one()).posted
    assert {(r.serial_no, int(r.status)) for r in env.db.query(StockSerial)} == {(s, 1) for s in ("SN-01", "SN-02", "SN-03", "X9")}


@pytest.mark.parametrize("text,hint", [("SN-5..SN-1", "nhỏ hơn"), ("x" * 81, "dài quá 80"), ("A0001..A5000 B1", "quá 5.000"),
                                       ("A0001..A5000 B0001..B5000 C0001..C5000", "quá 5.000")])
def test_nap_ton_dau_ky_o_seri_sai_bao_loi_dong(env, text, hint):
    plan = _plan(env, [_row(env, 1, serial_text=text)])
    assert not plan.docs and len(plan.errors) == 1 and hint in plan.errors[0][1]


def test_nap_ton_dau_ky_chia_phieu_theo_tran_seri(monkeypatch):
    from app.modules.stock import opening_import, serial_service

    monkeypatch.setattr(serial_service, "MAX_SERIALS_PER_DOC", 5)
    monkeypatch.setattr(opening_import, "MAX_LINES_PER_DOC", 3)
    lines = [{"serial_nos": ["x"] * n} for n in (3, 2, 1, 0, 0, 0)]
    assert [[len(ln["serial_nos"]) for ln in c] for c in opening_import._chunks(lines)] == [[3, 2], [1, 0, 0], [0]]


def test_script_doc_cot_so_seri_mot_lan_khi_dong_co_ca_ton_tot_va_loi():
    import importlib.util
    from pathlib import Path

    import app
    import openpyxl

    path = Path(app.__file__).parents[1] / "scripts" / "import_stock_opening.py"
    spec = importlib.util.spec_from_file_location("import_stock_opening", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = module.STOCK_SHEET
    ws.append(["Tên kho", "Thương hiệu", "Mã VTBB Nội Bộ", "Tồn", "", "Số seri"])
    ws.append(["", "", "", "Tồn (có thể SX)", "Tồn (Lỗi)", ""])
    ws.append(["Hà Long", "IDA", "CHT9001", 2, 1, "S1, S2"])
    ws.append(["Hà Long", "IDA", "CHT9002", 0, 1, 24001])
    ws.append(["Hà Long", "IDA", "CHT9003", 0, None, ""])      # Việc C: cả hai cột 0 vẫn đọc một dòng số 0 để đếm
    assert [(r.product_code, r.qty, r.serial_text) for r in module.read_stock(wb)] == [
        ("CHT9001", D(2), "S1, S2"), ("CHT9001", D(1), ""), ("CHT9002", D(1), "24001"), ("CHT9003", D(0), "")]
