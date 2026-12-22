"""bao-CR-810 — Số seri máy chủ cụm 8: ghi sổ seri lúc xác nhận và hủy, luật 41, 42 chỉ cảnh báo, lô theo seri và tách dòng (P1),
phiếu gửi hai bước bỏ seri kèm cảnh báo (T1), dòng máy chọn lô rồi gõ seri thì lấy lại lô (T3).

Hợp đồng `doc/erp/kho/plans/261221-lo-han-dung-so-seri/hop-dong-api-seri.md` mục 8.3, 8.6; thiết kế 08 mục 6.2, 6.3, 7.1.
"""
from decimal import Decimal as D

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import MAKER, assert_balance_matches_ledger, cancel, make_doc, post

IN_STOCK, OUT, NOT_IN = 1, 2, 3


@pytest.fixture
def env(db):
    from kho_factory import build_stock_env

    return build_stock_env(db)


def _lot(env, lot_no):
    from app.modules.stock import lot_service

    return lot_service.ensure_lots(env.db, env.chai, None, [{"lot_no": lot_no}])[0]


def _in(env, qty, serials, *, lot=None, **over):
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": str(qty), "unit_cost": "1000", "lot_id": lot.id if lot else None,
                                          "serial_nos": serials}], **over)
    result = post(env, doc)
    assert result.posted, [i.message for i in result.errors]
    return doc


def _out(env, qty, serials, **line):
    return make_doc(env, 2, "XUAT_KHAC", [{"qty": str(qty), "serial_nos": serials, **line}])


def _book(env, serial):
    from app.modules.stock.model import StockSerial

    env.db.expire_all()
    return env.db.query(StockSerial).filter(StockSerial.product_id == env.chai.id, StockSerial.serial_no == serial).first()


def _lines(env, doc):
    from app.modules.stock import serial_service
    from app.modules.stock.model import StockDocLine

    env.db.expire_all()
    rows = (env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id)
            .order_by(StockDocLine.line_no, StockDocLine.id).all())
    serials = serial_service.serials_by_line(env.db, [ln.id for ln in rows])
    return [(ln.lot_id, D(ln.qty), serials.get(ln.id, [])) for ln in rows]


def _serial_warnings(result):
    return [(i.rule, i.message) for i in result.warnings if i.rule in (41, 42)]


# ── Xác nhận: đổi chỗ đứng ───────────────────────────────────────────────────────────────────────────

def test_nhap_xuat_doi_trang_thai_va_cho_dung(env):
    lot = _lot(env, "L1")
    receipt = _in(env, 3, ["S1", "S2", "S3"], lot=lot)
    row = _book(env, "S1")
    assert (int(row.status), row.company_id, row.warehouse_id, row.brand_id, int(row.condition), row.lot_id, row.last_doc_id) == (
        IN_STOCK, env.company.id, env.kho.id, env.ida.id, 1, lot.id, receipt.id)

    doc = _out(env, 2, ["S1", "S2"])
    result = post(env, doc, ack=False)
    assert result.posted and _serial_warnings(result) == []
    row = _book(env, "S1")
    assert (int(row.status), row.company_id, row.warehouse_id, row.brand_id, row.condition, row.owner_type, row.lot_id) == (
        OUT, env.company.id, None, None, None, None, lot.id)
    assert int(_book(env, "S3").status) == IN_STOCK
    assert_balance_matches_ledger(env)


def test_chuyen_mot_buoc_doi_cho_dung_khong_canh_bao(env):
    """P3: bên nhận của phiếu chuyển không xét luật 41."""
    _in(env, 2, ["S1", "S2"])
    doc = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "1", "to_brand_id": env.ida.id, "serial_nos": ["S1"]}],
                   to_warehouse_id=env.kho_2.id)
    result = post(env, doc, ack=False)
    assert result.posted and _serial_warnings(result) == []
    assert (_book(env, "S1").warehouse_id, _book(env, "S2").warehouse_id) == (env.kho_2.id, env.kho.id)
    assert cancel(env, doc).posted
    assert _book(env, "S1").warehouse_id == env.kho.id


def test_dieu_chinh_tang_giam(env):
    up = make_doc(env, 4, "DC_KHAC" if "DC_KHAC" in env.reasons else next(c for c in env.reasons if c.startswith("DC_")),
                  [{"qty": "2", "unit_cost": "10", "serial_nos": ["A1", "A2"]}])
    result = post(env, up)
    assert result.posted, [i.message for i in result.errors]
    assert int(_book(env, "A1").status) == IN_STOCK
    down = make_doc(env, 4, None, [{"qty": "-1", "serial_nos": ["A1"]}], reason_id=up.reason_id)
    result = post(env, down)
    assert result.posted, [i.message for i in result.errors]
    assert (int(_book(env, "A1").status), int(_book(env, "A2").status)) == (OUT, IN_STOCK)


# ── Luật 41, 42 ──────────────────────────────────────────────────────────────────────────────────────

def test_luat_41_trung_giua_hai_dong_va_dang_trong_kho_chi_canh_bao(env):
    _in(env, 1, ["S1"])
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "unit_cost": "1", "serial_nos": ["S1", "S9"]},
                                         {"qty": "1", "unit_cost": "1", "serial_nos": ["S9"]}])
    result = post(env, doc, ack=False)
    assert not result.posted and not result.errors
    assert _serial_warnings(result) == [(41, "S9 có ở dòng 1 và dòng 2"), (41, "S1 theo sổ seri đang ở Hà Long")]
    assert _book(env, "S9") is None                       # chưa đọc cảnh báo: lùi cả, không để lại dòng sổ seri
    assert post(env, doc, ack=True).posted
    assert int(_book(env, "S9").status) == IN_STOCK
    #  Hủy phiếu có một seri ở hai dòng: về đúng trạng thái trước phiếu.
    assert cancel(env, doc).posted
    assert int(_book(env, "S9").status) == NOT_IN
    assert int(_book(env, "S1").status) == IN_STOCK


def test_luat_42_chua_co_da_ra_sai_kho_sai_lo(env):
    lot, other = _lot(env, "L1"), _lot(env, "L2")
    _in(env, 5, ["S1", "S2"], lot=lot)
    _in(env, 5, ["S3"], lot=other)
    _in(env, 1, ["K2"], warehouse_id=env.kho_2.id)
    assert post(env, _out(env, 1, ["S2"])).posted
    doc = _out(env, 4, ["S2", "S3", "K2", "MOI", "S1"], lot_id=lot.id)
    result = post(env, doc, ack=False)
    assert not result.posted and not result.errors
    assert _serial_warnings(result) == [
        (42, "S2 theo sổ seri đã ra khỏi kho"),
        (42, "S3 theo sổ seri thuộc lô L2, dòng ghi lô L1"),
        (42, "K2 theo sổ seri đang ở Basel"),
        (42, "MOI chưa có trong sổ seri"),
    ]
    issue = next(i for i in result.warnings if "K2" in i.message)
    assert issue.warehouse_id == env.kho_2.id and issue.masked_message == "K2 theo sổ seri đang ở một kho khác"
    assert post(env, doc, ack=True).posted
    assert {int(_book(env, s).status) for s in ("S1", "S2", "S3", "K2", "MOI")} == {OUT}


def test_canh_bao_gom_nhieu_so_mot_cau(env):
    _in(env, 10, [])
    result = post(env, _out(env, 6, [f"X{i}" for i in range(6)]), ack=False)
    assert _serial_warnings(result) == [(42, "X0, X1, X2 và 3 số khác chưa có trong sổ seri")]


def test_seri_cua_phap_nhan_khac_khong_neu_ten_kho(env):
    _in(env, 1, ["B1"], company_id=env.company_b.id)
    _in(env, 1, [])
    result = post(env, _out(env, 1, ["B1"]), ack=False)
    assert _serial_warnings(result) == [(42, "B1 theo sổ seri đang thuộc pháp nhân khác")]


def test_xem_truoc_co_canh_bao_ma_khong_ghi_gi(env):
    from app.modules.stock import posting_service
    from app.modules.stock.model import StockDoc, StockSerial

    _in(env, 2, [])
    doc = _out(env, 1, ["CHUA-CO"])
    result = posting_service.preview_stock_doc(env.db, env.db.get(StockDoc, doc.id), MAKER)
    assert _serial_warnings(result) == [(42, "CHUA-CO chưa có trong sổ seri")]
    env.db.commit()
    assert env.db.query(StockSerial).count() == 0


# ── Hủy phiếu ────────────────────────────────────────────────────────────────────────────────────────

def test_huy_phieu_tra_ve_cho_cu_va_phieu_huy_chep_dong_noi(env):
    from app.modules.stock.model import StockDoc

    receipt = _in(env, 2, ["S1", "S2"])
    issue = _out(env, 1, ["S1"])
    assert post(env, issue).posted
    assert cancel(env, issue).posted
    row = _book(env, "S1")
    assert (int(row.status), row.warehouse_id, row.last_doc_id) == (IN_STOCK, env.kho.id, receipt.id)
    reversal = env.db.query(StockDoc).filter(StockDoc.reverses_doc_id == issue.id).one()
    assert [serials for _, _, serials in _lines(env, reversal)] == [["S1"]]
    assert cancel(env, receipt).posted
    assert int(_book(env, "S1").status) == NOT_IN and _book(env, "S1").warehouse_id is None


def test_huy_phieu_ma_seri_da_di_tiep_giu_cho_moi_roi_tra_het(env):
    receipt = _in(env, 1, ["S1"])
    _in(env, 5, [])                                  # còn hàng khác nên hủy phiếu nhập không bị luật 7 chặn
    issue = _out(env, 1, ["S1"])
    assert post(env, issue).posted
    issue_no = _book(env, "S1") and env.db.merge(issue).doc_no
    result = cancel(env, receipt)
    assert result.posted
    assert [m for _, m in _serial_warnings(result)] == [f"S1 đã đi tiếp bằng {issue_no}, sổ seri giữ chỗ mới"]
    assert int(_book(env, "S1").status) == OUT
    #  Hủy nốt phiếu xuất: phiếu nhập đã hủy từ trước, seri về *Chưa nhập* chứ không về kho của phiếu đã hủy.
    assert cancel(env, issue).posted
    assert int(_book(env, "S1").status) == NOT_IN


def test_nhap_lai_sau_khi_huy_khong_canh_bao(env):
    receipt = _in(env, 1, ["S1"])
    assert cancel(env, receipt).posted
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "unit_cost": "1", "serial_nos": ["S1"]}])
    assert _serial_warnings(post(env, doc, ack=False)) == []
    assert post(env, doc).posted if int(env.db.merge(doc).status) == 1 else True
    assert int(_book(env, "S1").status) == IN_STOCK


# ── P1: lô theo seri, tách dòng ──────────────────────────────────────────────────────────────────────

def test_p1_mot_lo_theo_seri_khong_theo_han(env):
    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 5, ["A1"], lot=a)
    _in(env, 5, ["B1", "B2"], lot=b)
    assert _lines(env, _out(env, 3, ["B1", "B2"])) == [(b.id, D(2), ["B1", "B2"]), (a.id, D(1), [])]
    #  Mỗi lô lấy đúng số seri của nó, phần còn lại theo hạn (V1); hai phần cùng lô thì một dòng.
    #  Số chưa có trong sổ đi theo lô đã biết; không số nào biết lô thì chia theo hạn.
    assert _lines(env, _out(env, 3, ["LA-MOI", "A1"])) == [(a.id, D(3), ["LA-MOI", "A1"])]
    assert _lines(env, _out(env, 1, ["LA-MOI"])) == [(a.id, D(1), ["LA-MOI"])]


def test_p1_nhieu_lo_tach_dong_theo_seri(env):
    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 5, ["A1"], lot=a)
    _in(env, 5, ["B1", "B2"], lot=b)
    _in(env, 5, ["K1"])
    doc = _out(env, 6, ["A1", "B1", "K1", "B2"])
    assert sorted(_lines(env, doc), key=str) == sorted([(a.id, D(3), ["A1"]), (b.id, D(2), ["B1", "B2"]), (None, D(1), ["K1"])], key=str)
    result = post(env, doc, ack=False)
    assert result.posted and _serial_warnings(result) == []
    assert_balance_matches_ledger(env)


def test_p1_so_seri_nhieu_hon_so_luong_de_nguoi_chon(env):
    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 5, ["A1", "A2"], lot=a)
    _in(env, 5, ["B1"], lot=b)
    doc = _out(env, 2, ["A1", "A2", "B1"])
    assert _lines(env, doc) == [(None, D(2), ["A1", "A2", "B1"])]


def test_p1_nguoi_chon_lo_thi_giu(env):
    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 5, ["A1"], lot=a)
    _in(env, 5, ["B1"], lot=b)
    assert _lines(env, _out(env, 1, ["A1"], lot_id=b.id)) == [(b.id, D(1), ["A1"])]


def test_p1_luc_xac_nhan_lay_lai_lo_theo_so_seri_moi(env):
    """Phiếu xuất lưu trước khi seri được nhập: lúc xác nhận máy lấy lô theo sổ seri; seri không mất, dòng không bị gộp."""
    from app.modules.stock import lot_service

    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 5, [], lot=a)
    doc = _out(env, 1, ["B1"])
    assert _lines(env, doc) == [(a.id, D(1), ["B1"])]
    _in(env, 1, ["B1"], lot=b)
    assert lot_service.refresh_auto_lots(env.db, doc.id) is True
    env.db.commit()
    assert _lines(env, doc) == [(b.id, D(1), ["B1"])]
    assert lot_service.refresh_auto_lots(env.db, doc.id) is False


# ── T1, T3 qua đường API ─────────────────────────────────────────────────────────────────────────────

def _update(env, doc, lines, **over):
    from app.modules.stock import doc_service
    from app.modules.stock.model import StockDoc
    from app.modules.stock.schema import StockDocUpdate

    row = env.db.get(StockDoc, doc.id)
    data = StockDocUpdate(lines=lines, **over).model_dump(exclude_unset=True)
    out = doc_service.update_doc(env.db, row, data, MAKER)
    env.db.commit()
    return out if out is not None else row


def test_t3_dong_may_chon_lo_roi_go_seri_thi_lay_lai_lo_theo_seri(env):
    from app.modules.stock.model import StockDocLine

    a, b = _lot(env, "LA"), _lot(env, "LB")
    _in(env, 5, ["A1"], lot=a)
    _in(env, 5, ["B1"], lot=b)
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "2"}])
    first = env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).one()
    assert (first.lot_id, int(first.lot_source)) == (a.id, 2)
    _update(env, doc, [{"id": first.id, "product_id": env.chai.id, "qty": "2", "serial_nos": ["B1"]}])
    assert _lines(env, doc) == [(b.id, D(1), ["B1"]), (a.id, D(1), [])]


def test_t1_phieu_gui_hai_buoc_bo_seri_kem_canh_bao(db, client_as):  # noqa: F811
    from app.modules.stock.model import StockSerial, StockSerialLine
    from nhan_hang_factory import build_stock_env, grant, make_user
    from test_kho_ba_cap_cr810 import _site, _subs, _system

    env = build_stock_env(db)
    _system(db)
    env.admin = make_user(env, "quan_tri_kho")
    for entity, actions in (("warehouse", ("read", "create", "write", "delete")), ("stock", ("read",)),
                            ("stock_doc", ("read", "create", "write", "approve"))):
        grant(env, env.admin, entity, "all", actions)
    nm = _subs(env, _site(env, client_as)["id"])["NM1"]
    tm = _subs(env, _site(env, client_as, code="TM", name="Kho thương mại", warehouse_type=3)["id"])["TM1"]
    _in(env, 5, ["S1", "S2"], warehouse_id=nm.id)
    client = client_as(env.admin)
    line = {"product_id": env.chai.id, "brand_id": env.ida.id, "to_brand_id": env.ida.id, "qty": "2", "serial_nos": ["S1", "S2"]}
    body = {"doc_type": 3, "company_id": env.company.id, "reason_id": env.reasons["CHUYEN_KHO"], "warehouse_id": nm.id,
            "dest_warehouse_id": tm.id, "lines": [line]}
    res = client.post("/api/stock/docs", json=body)
    assert res.status_code == 201, res.text
    data = res.json()["data"]
    assert data["save_warnings"] == ["Chuyển giữa hai kho vật lý đi hai bước chưa ghi số seri: đã bỏ số seri của dòng 1"]
    assert [ln["serial_nos"] for ln in data["lines"]] == [[]]
    line_id = data["lines"][0]["id"]
    res = client.patch(f"/api/stock/docs/{data['id']}", json={"lines": [{**line, "id": line_id}]})
    assert res.status_code == 200 and len(res.json()["data"]["save_warnings"]) == 1
    res = client.patch(f"/api/stock/docs/{data['id']}", json={"lines": [{**line, "id": line_id, "serial_nos": []}]})
    assert res.json()["data"]["save_warnings"] == []
    #  Phiếu nháp lưu trước khi có luật này còn seri: xác nhận bỏ seri kèm cảnh báo, sổ seri không đổi.
    db.add(StockSerialLine(doc_line_id=line_id, serial_no="S1"))
    db.commit()
    env.db = db
    from app.modules.stock.model import StockDoc
    doc = db.get(StockDoc, data["id"])
    result = post(env, doc, ack=False)
    assert not result.posted and [r for r, _ in _serial_warnings(result)] == [42]
    assert post(env, doc, ack=True).posted
    assert db.query(StockSerialLine).filter(StockSerialLine.doc_line_id == line_id).count() == 0
    row = db.query(StockSerial).filter(StockSerial.serial_no == "S1").one()
    assert (int(row.status), row.warehouse_id) == (IN_STOCK, nm.id)


# ── Sửa số nhận ĐMH ──────────────────────────────────────────────────────────────────────────────────

def test_sua_so_nhan_khong_chep_seri_da_di_tiep(db, client_as):  # noqa: F811
    from app.modules.stock import serial_service
    from app.modules.stock.model import StockDoc

    from kho_factory import build_stock_env

    env = build_stock_env(db)
    receipt = _in(env, 2, ["S1", "S2"])
    assert serial_service.moved_on_serials(db, receipt.id) == set()
    assert post(env, _out(env, 1, ["S1"])).posted
    assert serial_service.moved_on_serials(db, db.get(StockDoc, receipt.id).id) == {"s1"}
