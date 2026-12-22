"""bao-CR-810 — Rà độc lập máy chủ seri cụm 9 (biên bản doc/erp/kho/kiem-thu/261221-ra-ma-lo-cum-a-b.md mục 17).

Phạm vi người xem ở danh sách và lịch sử (thủ kho một kho, người theo công ty), phân trang khớp `total`, ô *Số seri* khi nạp tồn đầu kỳ.
Bài `xfail(strict)` là lỗi chưa sửa: sửa xong gỡ dấu.
"""
from decimal import Decimal as D

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import cancel, make_doc, post
from nhan_hang_factory import assign_keeper, build_stock_env, grant, make_user
from test_kho_seri_cum_9_cr810 import URL, _get, _history, _in, _nos, _out, _plan, _row, _viewer


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _keeper(env, client_as, warehouse, company_id=None):  # noqa: F811
    user = make_user(env, f"thu_kho_{warehouse.code}_{company_id}")
    for entity in ("stock", "stock_doc"):
        grant(env, user, entity, "own", ("read",))
    assign_keeper(env, warehouse, user.id, company_id)
    return client_as(user)


# ── Phạm vi ──────────────────────────────────────────────────────────────────────────────────────────

def test_thu_kho_mot_kho_chi_thay_seri_kho_minh(env, client_as):  # noqa: F811
    _in(env, ["HL-1", "HL-2"])
    _in(env, ["BS-1"], warehouse_id=env.kho_2.id)
    _in(env, ["CTB-1"], company_id=env.company_b.id)
    _out(env, ["HL-2"])
    whole = _viewer(env, client_as)
    ids = {r["serial_no"]: r["id"] for r in _get(whole)["items"]}
    client = _keeper(env, client_as, env.kho, env.company.id)
    data = _get(client)
    assert ([r["serial_no"] for r in data["items"]], data["total"]) == (["HL-1"], 1)
    #  Lọc đúng tên, kho, công ty ngoài phạm vi: rỗng, `total` cũng không lộ.
    for params in ({"q": "BS-1"}, {"warehouse_id": env.kho_2.id}, {"company_id": env.company_b.id}, {"q": "CTB"}, {"status": 2}):
        data = _get(client, **params)
        assert (data["items"], data["total"]) == ([], 0), params
    assert [client.get(f"{URL}/{ids[s]}/history").status_code for s in ("BS-1", "CTB-1", "HL-2")] == [404] * 3


def test_lich_su_thu_kho_khong_thay_ten_kho_doi_tac_cua_phieu_kho_khac(env, client_as):  # noqa: F811
    """Seri nhập ở Basel từ nhà cung cấp, xuất, rồi nhập vào Hà Long: thủ kho Hà Long thấy mục Basel nhưng chỉ số phiếu, ngày."""
    first = _in(env, ["S1"], warehouse_id=env.kho_2.id, partner_id=env.supplier.id)
    _out(env, ["S1"], warehouse_id=env.kho_2.id)
    _in(env, ["S1"])
    data = _history(_keeper(env, client_as, env.kho), "S1")
    assert [i["in_scope"] for i in data["items"]] == [True, False, False]
    hidden = data["items"][1:]
    assert all(i[k] is None for i in hidden for k in ("from_warehouse_name", "to_warehouse_name", "partner_name", "created_by_name"))
    assert "Basel" not in str(data) and hidden[-1]["doc_id"] == first.id


def test_nguoi_theo_cong_ty_tra_duoc_seri_da_ra_khoi_kho(db, world, client_as):  # noqa: F811
    from test_kho_lo_chon_theo_han_cr810 import _api_world, _client

    from app.modules.stock.model import StockSerial

    _, chai, _ = _api_world(db, world)
    db.add_all([StockSerial(product_id=chai.id, product_code=chai.code, serial_no=f"{co}-RA", status=2, company_id=world.co[co])
                for co in ("A", "B")])
    db.commit()
    client = _client(world, client_as, "a1", {"stock": ("read",)})
    assert _nos(client) == ["A-RA"] and _nos(client, status=2) == ["A-RA"]
    assert _get(client, company_id=world.co["B"])["total"] == 0


# ── Lọc, phân trang ──────────────────────────────────────────────────────────────────────────────────

def test_ghep_moi_trang_dung_bang_total_khong_trung_khong_sot(env, client_as):  # noqa: F811
    from app.modules.stock.model import StockSerial

    _in(env, [f"S{i:02d}" for i in range(9)])
    doc = make_doc(env, 1, "NHAP_KHAC", [{"product_id": env.nhan.id, "qty": "9", "unit_cost": "1",
                                          "serial_nos": [f"S{i:02d}" for i in range(9)]}])
    assert post(env, doc).posted
    _out(env, ["S00", "S01"])
    client = _viewer(env, client_as)
    for params in ({}, {"q": "S0"}, {"status": 1}, {"status": 2}, {"product_id": env.nhan.id}, {"warehouse_id": env.kho.id}):
        total, got = _get(client, **params)["total"], []
        for page in range(1, 9):
            got += [r["id"] for r in _get(client, page=page, page_size=4, **params)["items"]]
        assert len(got) == len(set(got)) == total, params
    assert _get(client)["total"] == env.db.query(StockSerial).count() == 18


# ── Lịch sử: chiều đi, đến ───────────────────────────────────────────────────────────────────────────

def test_lich_su_chuyen_va_dieu_chinh_giam_ke_ca_phieu_huy(env, client_as):  # noqa: F811
    _in(env, ["S1"])
    move = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "1", "to_brand_id": env.ida.id, "serial_nos": ["S1"]}], to_warehouse_id=env.kho_2.id)
    assert post(env, move).posted and cancel(env, move).posted
    reason = next(c for c in env.reasons if c.startswith("DC_"))
    down = make_doc(env, 4, reason, [{"qty": "-1", "serial_nos": ["S1"]}])
    assert post(env, down).posted and cancel(env, down).posted
    items = _history(_viewer(env, client_as), "S1")["items"]
    assert [(i["doc_type"], i["from_warehouse_name"], i["to_warehouse_name"], i["is_reversal"]) for i in items] == [
        (4, None, "Hà Long", True), (4, "Hà Long", None, False), (3, "Basel", "Hà Long", True), (3, "Hà Long", "Basel", False),
        (1, None, "Hà Long", False)]


# ── Nạp tồn đầu kỳ ───────────────────────────────────────────────────────────────────────────────────

def _serials(env, text):
    plan = _plan(env, [_row(env, 3, serial_text=text)])
    return [ln["serial_nos"] for lines in plan.docs.values() for ln in lines], plan.errors


def test_nhieu_seri_mot_o_cac_dau_tach(env):
    assert _serials(env, "S1,S2;S3\nS4\tS5 , s1") == ([["S1", "S2", "S3", "S4", "S5"]], [])
    rows, errors = _serials(env, "SN-01 .. SN-03")
    assert rows == [] and len(errors) == 1


def test_seri_co_khoang_trang_ben_trong_khong_bi_xe_nho(env):
    """Ô ghi *SN 001, SN 002* (đã có dấu phẩy): tách theo khoảng trắng ra SN, 001, 002, ba số không có thật, không báo gì."""
    rows, errors = _serials(env, "SN 001, SN 002")
    assert rows == [["SN 001", "SN 002"]] or errors


def test_seri_dang_so_dai_bi_excel_doi_sang_so_mu_phai_bao_loi(env):
    import importlib.util
    import io
    from pathlib import Path

    import app
    import openpyxl

    path = Path(app.__file__).parents[1] / "scripts" / "import_stock_opening.py"
    spec = importlib.util.spec_from_file_location("import_stock_opening_ra", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = module.STOCK_SHEET
    ws.append(["Tên kho", "Thương hiệu", "Mã VTBB Nội Bộ", "Tồn", "", "Số seri"])
    ws.append(["", "", "", "Tồn (có thể SX)", "Tồn (Lỗi)", ""])
    ws.append(["Hà Long", "IDA", "CHT9001", 1, 0, 1.23456789012345e19])
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    (row,) = module.read_stock(openpyxl.load_workbook(buffer, data_only=True))
    assert row.qty == D(1)
    plan = _plan(env, [_row(env, 1, serial_text=row.serial_text, serial_error=row.serial_error)])
    assert plan.errors, row.serial_text


@pytest.mark.parametrize("value,text,broken", [(123456789012345, "123456789012345", False), (1234567890123456, "", True),
                                               ("12345678901234567890", "12345678901234567890", False), (None, "", False)])
def test_o_seri_dang_so_qua_15_chu_so_thi_ca_dong_khong_nap(value, text, broken):
    from scripts.import_stock_opening import _serial_cell

    got, error = _serial_cell(value)
    assert got == text and bool(error) is broken
    assert not broken or "sang dạng chữ rồi nạp lại" in error
