"""bao-CR-810 phase-02 phần A — chuyển hai bước qua kho Đang vận chuyển: máy xếp phiếu, tiền phiếu nhận / hao hụt / hủy,
luật 21, 23, 32 đến 37, `POST /docs/{id}/receive`, ô *Thực xuất* ở `/confirm` (G19, G20), chặn hủy (mục 9, N-j), migration
`stock822`.

Tiêu chí: `doc/erp/kho/plans/261212-mo-hinh-kho-va-man-chi-tiet/phase-02-chuyen-hai-buoc-va-mau-in.md` mục 14.4.
"""
import importlib.util
from decimal import Decimal
from pathlib import Path

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import CHECKER, MAKER, cancel, make_doc, post, receipt
from nhan_hang_factory import assign_keeper, build_stock_env, grant, make_user
from test_kho_ba_cap_cr810 import _site, _subs, _system

D = Decimal


@pytest.fixture
def env(db, client_as):  # noqa: F811
    env = build_stock_env(db)
    (env.total, env.transit, env.transit_sub, env.port, env.port_sub, env.port_qc) = _system(db)
    env.admin = make_user(env, "quan_tri_kho")
    grant(env, env.admin, "warehouse", "all", ("read", "create", "write", "delete"))
    grant(env, env.admin, "stock", "all", ("read",))
    env.nm = _site(env, client_as)
    env.tm = _site(env, client_as, code="TM", name="Kho thương mại", warehouse_type=3)
    env.nms, env.tms = _subs(env, env.nm["id"]), _subs(env, env.tm["id"])
    return env


# ---------------------------------------------------------------- khung


def _qv(env, warehouse, *, company=None):
    """(tồn, giá trị) cộng mọi dòng tồn của một kho con."""
    from app.modules.stock.model import StockBalance

    env.db.expire_all()
    rows = env.db.query(StockBalance).filter(StockBalance.warehouse_id == warehouse.id,
                                             StockBalance.company_id == (company or env.company).id).all()
    return sum((D(str(r.qty)) for r in rows), D(0)), sum((D(str(r.value)) for r in rows), D(0))


def _all(env):
    """(tồn, giá trị) của Kho tổng: mọi kho con, mọi công ty."""
    from app.modules.stock.model import StockBalance

    env.db.expire_all()
    rows = env.db.query(StockBalance).all()
    return sum((D(str(r.qty)) for r in rows), D(0)), sum((D(str(r.value)) for r in rows), D(0))


def _stock(env, qty, cost, *, sub="NM1", product=None):
    line = {"product_id": (product or env.chai).id}
    return receipt(env, qty, cost, warehouse_id=env.nms[sub].id if isinstance(sub, str) else sub.id, line=line)


def _send(env, lines, *, src=None, dest=None, actor=MAKER, **over):
    """Phiếu gửi nháp: biểu mẫu gửi Kho đến ở `dest_warehouse_id` (mục 5.4)."""
    full = [{"to_brand_id": env.ida.id, **ln} for ln in lines]
    return make_doc(env, 3, "CHUYEN_KHO", full, actor=actor, warehouse_id=(src or env.nms["NM1"]).id,
                    dest_warehouse_id=(dest or env.tms["TM1"]).id, **over)


def _posted_send(env, qty, **over):
    doc = _send(env, [{"qty": str(qty)}], **over)
    result = post(env, doc)
    assert result.posted, [i.message for i in result.errors]
    return doc


def _line_ids(env, doc):
    from app.modules.stock.model import StockDocLine

    return [ln.id for ln in env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no)]


def _receive(env, send, lines, *, to_sub=None, actor=CHECKER, **over):
    """Gọi đường *Nhận hàng* ở service; `lines` là danh sách (usable, defect, action) theo thứ tự dòng gửi."""
    from app.modules.stock import transit_receive_service
    from app.modules.stock.schema import TransitReceiveIn

    body = [{"line_id": lid, "usable_qty": str(u), "defect_qty": str(d), "shortage_action": a}
            for lid, (u, d, a) in zip(_line_ids(env, send), lines)]
    data = TransitReceiveIn(to_sub_id=(to_sub or env.tms["TM1"]).id, lines=body, **over)
    result = transit_receive_service.receive(env.db, send.id, data, actor)
    if result.posted:
        env.db.commit()
    else:
        env.db.rollback()
    env.db.expire_all()
    return result


def _block(env, doc):
    from app.modules.stock import transit_service
    from app.modules.stock.model import StockDoc

    env.db.expire_all()
    return transit_service.transit_block(env.db, env.db.get(StockDoc, doc.id))


def _doc(env, doc_id):
    from app.modules.stock.model import StockDoc

    env.db.expire_all()
    return env.db.get(StockDoc, doc_id)


def _ledger_sum(env, doc):
    from app.modules.stock.model import StockLedger

    rows = env.db.query(StockLedger).filter(StockLedger.doc_id == doc.id).all()
    outs = sum((D(str(r.amount)) for r in rows if D(str(r.qty)) < 0), D(0))
    ins = sum((D(str(r.amount)) for r in rows if D(str(r.qty)) > 0), D(0))
    return outs, ins


def _cancel_blocked(env, doc) -> str:
    """Hủy bị chặn ở bước kiểm trước khi ghi (mục 9): trả câu báo, cây dữ liệu không đổi."""
    from fastapi import HTTPException

    with pytest.raises(HTTPException) as err:
        cancel(env, doc)
    env.db.rollback()
    assert err.value.status_code == 400
    return str(err.value.detail)


def _moving(env):
    from app.modules.stock import transit_service

    return set(env.db.scalars(transit_service.in_transit_send_ids(env.db)))


def _messages(result):
    return [i.message for i in result.errors]


KEEP, LOSS = 1, 2


# ---------------------------------------------------------------- gửi, nhận, tiền


def test_gui_roi_nhan_du_kho_tong_khong_doi(env):
    _stock(env, 10, 10)
    before = _all(env)
    send = _posted_send(env, 4)
    send = _doc(env, send.id)
    assert (send.to_warehouse_id, send.dest_warehouse_id, int(send.transfer_kind)) == (env.transit_sub.id, env.tms["TM1"].id, 3)
    assert _qv(env, env.nms["NM1"]) == (6, 60) and _qv(env, env.transit_sub) == (4, 40)
    assert _all(env) == before
    block = _block(env, send)
    assert (block["state"], block["dest_site_id"], block["lines"][0]["remaining_qty"]) == (1, env.tm["id"], 4)
    result = _receive(env, send, [(4, 0, None)])
    assert result.posted, _messages(result)
    assert result.finished and not result.has_shortage
    got = result.docs[0]
    assert (int(got.transfer_kind), got.source_id, got.warehouse_id, got.to_warehouse_id) == (
        4, send.id, env.transit_sub.id, env.tms["TM1"].id)
    assert _qv(env, env.transit_sub) == (0, 0) and _qv(env, env.tms["TM1"]) == (4, 40)
    assert _all(env) == before
    block = _block(env, send)
    assert block["state"] == 2 and [f["id"] for f in block["followups"]] == [got.id]
    assert _block(env, got)["send_doc_id"] == send.id


def test_dung_duoc_loi_hao_hut_con_di_hai_chuyen_cung_dong_ton_khac_gia(env):
    _stock(env, 10, 10)
    trip_a = _posted_send(env, 4)                        # ra 40
    _stock(env, 10, 20)                                  # bình quân (60 + 200) / 16 = 16.25
    trip_b = _posted_send(env, 4)                        # ra 65
    assert _qv(env, env.transit_sub) == (8, 105)
    first = _receive(env, trip_a, [(1, 1, KEEP)])
    assert first.posted, _messages(first)
    assert first.has_shortage and not first.finished
    assert _qv(env, env.tms["TM1"]) == (1, 10) and _qv(env, env.tms["TML"]) == (1, 10)
    assert _qv(env, env.transit_sub) == (6, 85)
    line = _block(env, trip_a)["lines"][0]
    assert (line["received_qty"], line["defect_qty"], line["lost_qty"], line["remaining_qty"]) == (1, 1, 0, 2)
    second = _receive(env, trip_a, [(1, 0, LOSS)])
    assert second.posted, _messages(second)
    assert second.finished
    loss = [d for d in second.docs if int(d.doc_type) == 2]
    assert len(loss) == 1 and _ledger_sum(env, loss[0]) == (D(-10), 0)
    assert _qv(env, env.transit_sub) == (4, 65)           # chuyến B giữ nguyên tiền của nó
    #  Kho tổng giảm đúng phần hao hụt.
    assert _all(env) == (19, 290)
    final = _receive(env, trip_b, [(4, 0, None)])
    assert final.posted and _qv(env, env.tms["TM1"]) == (6, 85)
    assert _qv(env, env.transit_sub) == (0, 0)


def test_huy_phieu_nhan_hao_hut_gui_moi_chuyen_giu_dung_tien(env):
    _stock(env, 10, 10)
    trip_a = _posted_send(env, 4)
    _stock(env, 10, 20)
    _posted_send(env, 4)                                 # chuyến B cùng dòng tồn
    got = _receive(env, trip_a, [(2, 0, LOSS)])
    assert got.posted, _messages(got)
    assert "hủy các phiếu nhận trước" in _cancel_blocked(env, trip_a)
    for doc in got.docs:
        result = cancel(env, doc, actor=CHECKER)          # người bấm nhận tự hủy được phiếu máy lập (mục 16 điểm 8)
        assert result.posted, _messages(result)
    assert _qv(env, env.transit_sub) == (8, 105) and _qv(env, env.tms["TM1"]) == (0, 0)
    result = cancel(env, trip_a)
    assert result.posted, _messages(result)
    assert _qv(env, env.transit_sub) == (4, 65)
    nm1 = _qv(env, env.nms["NM1"])
    assert nm1 == (16, 235)                              # 195 + đúng 40 của chuyến A


def test_lan_nhan_cuoi_tien_le_hai_ben_bang_nhau(env):
    _stock(env, 3, D("3.3333"))                           # 3 đơn vị giá trị 10.00 (làm tròn)
    stock_value = _qv(env, env.nms["NM1"])[1]
    send = _posted_send(env, 3)
    assert _qv(env, env.transit_sub)[1] == stock_value
    docs = []
    for _ in range(3):
        result = _receive(env, send, [(1, 0, KEEP)])
        assert result.posted, _messages(result)
        docs += result.docs
    for doc in docs:
        outs, ins = _ledger_sum(env, doc)
        assert -outs == ins, (doc.id, outs, ins)
    assert _qv(env, env.transit_sub) == (0, 0)
    assert _qv(env, env.tms["TM1"]) == (3, stock_value)


def test_dieu_chinh_gia_tri_khi_da_nhan_mot_phan_vao_so_con_phai_nhan(env):
    _stock(env, 10, 10)
    send = _posted_send(env, 4)
    assert _receive(env, send, [(2, 0, KEEP)]).posted
    adjust = make_doc(env, 4, "DC_GIA_TRI", [{"qty": "0", "amount": "6", "ref_line_id": _line_ids(env, send)[0]}],
                      warehouse_id=env.transit_sub.id)
    result = post(env, adjust)
    assert result.posted, _messages(result)
    #  Đã nhận 2 / 4: chỉ nửa số tiền điều chỉnh vào tồn ở Đang vận chuyển (mục 5.5).
    assert _qv(env, env.transit_sub) == (2, 23)
    assert _receive(env, send, [(2, 0, None)]).posted
    assert _qv(env, env.tms["TM1"]) == (4, 43) and _qv(env, env.transit_sub) == (0, 0)


def test_dieu_chinh_gia_tri_chan_huy_phieu_gui_huy_dieu_chinh_roi_huy_duoc(env):
    """C-a: dòng tồn của một chuyến có điều chỉnh giá trị, hủy phiếu gửi bị chặn; hủy điều chỉnh rồi hủy được."""
    _stock(env, 10, 10)
    send = _posted_send(env, 4)
    adjust = make_doc(env, 4, "DC_GIA_TRI", [{"qty": "0", "amount": "8", "ref_line_id": _line_ids(env, send)[0]}],
                      warehouse_id=env.transit_sub.id)
    assert post(env, adjust).posted
    assert "điều chỉnh giá trị" in _cancel_blocked(env, send)
    assert cancel(env, adjust).posted
    result = cancel(env, send)
    assert result.posted, _messages(result)
    assert _qv(env, env.nms["NM1"]) == (10, 100) and _qv(env, env.transit_sub) == (0, 0)


def test_huy_dieu_chinh_sau_khi_chuyen_da_nhan_bi_chan_chua_nhan_thi_huy_duoc(env):
    """N-j: điều chỉnh trỏ dòng gửi; chuyến đã nhận SAU điều chỉnh thì chặn hủy; chưa nhận: hủy được, chuyến khác không đổi."""
    _stock(env, 10, 10)
    trip_a = _posted_send(env, 4)
    trip_b = _posted_send(env, 4)
    adjust_a = make_doc(env, 4, "DC_GIA_TRI", [{"qty": "0", "amount": "4", "ref_line_id": _line_ids(env, trip_a)[0]}],
                        warehouse_id=env.transit_sub.id)
    assert post(env, adjust_a).posted
    adjust_b = make_doc(env, 4, "DC_GIA_TRI", [{"qty": "0", "amount": "2", "ref_line_id": _line_ids(env, trip_b)[0]}],
                        warehouse_id=env.transit_sub.id)
    assert post(env, adjust_b).posted
    assert _receive(env, trip_a, [(1, 0, KEEP)]).posted
    assert "đã nhận hàng sau điều chỉnh" in _cancel_blocked(env, adjust_a)
    transit_before = _qv(env, env.transit_sub)
    assert cancel(env, adjust_b).posted
    assert _qv(env, env.transit_sub) == (transit_before[0], transit_before[1] - 2)
    #  Chuyến A giữ tiền của nó: ba đơn vị còn lại ra 33 (44 - 11 đã nhận).
    assert _receive(env, trip_a, [(3, 0, None)]).posted
    assert _qv(env, env.tms["TM1"]) == (4, 44)
    assert _receive(env, trip_b, [(4, 0, None)]).posted
    assert _qv(env, env.tms["TM1"]) == (8, 84) and _qv(env, env.transit_sub) == (0, 0)


# ---------------------------------------------------------------- ô Thực xuất (luật 37)


def test_thuc_xuat_giu_so_da_sua_va_qty_requested(env):
    from app.modules.stock import posting_service
    from app.modules.stock.model import StockDocLine

    _stock(env, 10, 10)
    send = _send(env, [{"qty": "5"}])
    line_id = _line_ids(env, send)[0]
    #  Lớn hơn số trên phiếu, vượt tồn: chặn, số trên phiếu không đổi.
    for bad in ("6", "11"):
        result = posting_service.post_stock_doc(env.db, send.id, CHECKER, acknowledged=True, actual_qty={line_id: (D(bad), None)})
        env.db.rollback()
        assert not result.posted
    result = posting_service.post_stock_doc(env.db, send.id, CHECKER, acknowledged=True, actual_qty={line_id: (D("3"), None)})
    assert result.posted, _messages(result)
    env.db.commit()
    env.db.expire_all()
    line = env.db.get(StockDocLine, line_id)
    assert (D(str(line.qty)), D(str(line.qty_requested))) == (3, 5)
    assert _qv(env, env.transit_sub) == (3, 30)


def test_thuc_xuat_theo_don_vi_giao_dich(env):
    from app.modules.stock import posting_service
    from app.modules.stock.model import StockDocLine

    _stock(env, 100, 1)
    send = _send(env, [{"qty": "50", "entry_unit_id": env.roll.id, "entry_qty": "5", "entry_factor": "10"}])
    line_id = _line_ids(env, send)[0]
    wrong = posting_service.post_stock_doc(env.db, send.id, CHECKER, acknowledged=True, actual_qty={line_id: (D("30"), None)})
    env.db.rollback()
    assert not wrong.posted                              # dòng có đơn vị giao dịch phải gửi entry_qty
    text = " ".join(i.message for i in wrong.errors)
    assert "màn hình đang là bản cũ, tải lại trang" in text and "entry_qty" not in text     # soát câu báo nhóm C mục 11
    result = posting_service.post_stock_doc(env.db, send.id, CHECKER, acknowledged=True, actual_qty={line_id: (None, D("3"))})
    assert result.posted, _messages(result)
    env.db.commit()
    env.db.expire_all()
    line = env.db.get(StockDocLine, line_id)
    assert (D(str(line.qty)), D(str(line.entry_qty)), D(str(line.qty_requested))) == (30, 3, 50)


# ---------------------------------------------------------------- chặn


def test_phieu_huy_khong_con_tren_duong_khong_nhan_duoc(env):
    _stock(env, 10, 10)
    send = _posted_send(env, 4)
    assert send.id in _moving(env)
    assert cancel(env, send).posted
    assert send.id not in _moving(env)
    with pytest.raises(Exception) as err:
        _receive(env, send, [(4, 0, None)])
    assert getattr(err.value, "status_code", None) == 400
    env.db.rollback()


def test_nhan_vuot_bi_chan_thieu_bat_chon_cach(env):
    _stock(env, 10, 10)
    send = _posted_send(env, 4)
    for lines in ([(5, 0, None)], [(3, 2, None)], [(2, 0, None)]):
        try:
            result = _receive(env, send, lines)
            assert not result.posted
        except Exception as err:                         # noqa: BLE001 — chặn sớm bằng 400 cũng được
            assert getattr(err, "status_code", None) in (400, 422), err
            env.db.rollback()
    assert _qv(env, env.transit_sub) == (4, 40)


def test_mot_buoc_giua_hai_kho_vat_ly_bi_chan_phieu_cu_huy_duoc(env):
    from app.modules.catalog.model import Warehouse

    _stock(env, 10, 10)
    #  Phiếu một bước cũ (xác nhận trước khi đổi): giả bằng cách tạm tách kho đến khỏi cây lúc xác nhận.
    tm1 = env.db.get(Warehouse, env.tms["TM1"].id)
    parent = tm1.parent_id
    tm1.parent_id = None
    env.db.commit()
    old = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "2", "to_brand_id": env.ida.id}], warehouse_id=env.nms["NM1"].id,
                   to_warehouse_id=tm1.id)
    assert post(env, old).posted
    tm1 = env.db.get(Warehouse, tm1.id)
    tm1.parent_id = parent
    env.db.commit()
    assert _doc(env, old.id).to_warehouse_id == tm1.id
    result = cancel(env, old)
    assert result.posted, _messages(result)
    #  Nháp một bước giữa hai kho vật lý (sửa tay qua cơ sở dữ liệu): luật 33 chặn lúc xác nhận.
    draft = _send(env, [{"qty": "2"}])
    row = _doc(env, draft.id)
    row.to_warehouse_id, row.dest_warehouse_id, row.transfer_kind = tm1.id, None, 0
    env.db.commit()
    result = post(env, draft)
    assert not result.posted and any(i.rule == 33 for i in result.errors), _messages(result)


def test_sua_nhap_phieu_gui_giu_ma_3_va_xac_nhan_duoc(env):
    from app.modules.stock import doc_service

    _stock(env, 10, 10)
    draft = _send(env, [{"qty": "2"}])
    doc_service.update_doc(env.db, _doc(env, draft.id), {"note": "đổi ghi chú"}, MAKER)
    env.db.commit()
    doc_service.update_doc(env.db, _doc(env, draft.id), {"lines": [{"product_id": env.chai.id, "brand_id": env.ida.id,
                                                                    "to_brand_id": env.ida.id, "qty": D("3")}]}, MAKER)
    env.db.commit()
    row = _doc(env, draft.id)
    assert (int(row.transfer_kind), row.to_warehouse_id, row.dest_warehouse_id) == (3, env.transit_sub.id, env.tms["TM1"].id)
    result = post(env, draft)
    assert result.posted, _messages(result)


def test_kho_cang_mot_buoc(env):
    receipt(env, 5, 10, warehouse_id=env.port_sub.id)
    doc = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "5", "to_brand_id": env.ida.id}], warehouse_id=env.port_sub.id,
                   dest_warehouse_id=env.tm["id"])
    row = _doc(env, doc.id)
    assert row.dest_warehouse_id is None and int(row.transfer_kind) in (0, 1)
    assert row.to_warehouse_id in {w.id for w in env.tms.values()}
    assert post(env, doc).posted
    assert _qv(env, env.transit_sub) == (0, 0)


def test_lap_tay_sao_chep_ra_khoi_dang_van_chuyen_bi_chan(env):
    from fastapi import HTTPException

    from app.modules.stock import doc_service

    _stock(env, 10, 10)
    send = _posted_send(env, 4)
    with pytest.raises(HTTPException) as err:
        make_doc(env, 3, "CHUYEN_KHO", [{"qty": "1", "ref_line_id": _line_ids(env, send)[0]}], warehouse_id=env.transit_sub.id,
                 to_warehouse_id=env.tms["TM1"].id)
    assert err.value.status_code == 400
    env.db.rollback()
    with pytest.raises(HTTPException):
        make_doc(env, 2, "XUAT_HAO", [{"qty": "1"}], warehouse_id=env.transit_sub.id)
    env.db.rollback()
    got = _receive(env, send, [(2, 0, KEEP)])
    with pytest.raises(HTTPException) as err:
        doc_service.copy_doc(env.db, _doc(env, got.docs[0].id), MAKER)
    assert err.value.status_code == 400
    env.db.rollback()


def test_dieu_chinh_so_luong_o_dang_van_chuyen_bi_chan(env):
    _stock(env, 10, 10)
    send = _posted_send(env, 4)
    adjust = make_doc(env, 4, "DC_KIEM_KE", [{"qty": "-1", "ref_line_id": _line_ids(env, send)[0]}],
                      warehouse_id=env.transit_sub.id)
    result = post(env, adjust)
    assert not result.posted and any(i.rule == 23 for i in result.errors), _messages(result)


def test_huy_phieu_gui_da_nhan_bi_chan(env):
    _stock(env, 10, 10)
    send = _posted_send(env, 4)
    assert _receive(env, send, [(4, 0, None)]).posted
    assert "hủy các phiếu nhận trước" in _cancel_blocked(env, send)
    assert _qv(env, env.tms["TM1"]) == (4, 40)


# ---------------------------------------------------------------- migration


def _migration():
    path = Path(__file__).resolve().parents[2] / "backend" / "migrations" / "versions" / "stock822_chuyen_hai_buoc.py"
    if not path.exists():
        path = Path("/app/migrations/versions/stock822_chuyen_hai_buoc.py")
    spec = importlib.util.spec_from_file_location("stock822", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_migration_chay_hai_lan_khong_doi_them_bo_qua_phieu_huy_va_kho_cang(env):
    from sqlalchemy import update

    from app.modules.stock.model import StockDoc

    _stock(env, 20, 10)
    receipt(env, 5, 10, warehouse_id=env.port_sub.id)
    sent = _posted_send(env, 2)
    draft = _send(env, [{"qty": "1"}])
    cancelled = _posted_send(env, 2)
    assert cancel(env, cancelled).posted
    port = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "1", "to_brand_id": env.ida.id}], warehouse_id=env.port_sub.id,
                    to_warehouse_id=env.tms["TM1"].id)
    #  Đưa về hình dạng trước migration: mã 0, nháp chọn thẳng kho đến ở to_warehouse_id.
    env.db.execute(update(StockDoc).where(StockDoc.id.in_([sent.id, draft.id, cancelled.id, port.id]))
                   .values(transfer_kind=0))
    env.db.execute(update(StockDoc).where(StockDoc.id == draft.id).values(to_warehouse_id=env.tms["TM1"].id,
                                                                          dest_warehouse_id=None))
    env.db.commit()
    reversal = env.db.query(StockDoc).filter(StockDoc.reverses_doc_id == cancelled.id).one()
    reversal_kind = int(reversal.transfer_kind)
    module = _migration()
    conn = env.db.connection()
    first = module.apply(conn)
    env.db.commit()
    rows = {i: _doc(env, i) for i in (sent.id, draft.id, cancelled.id, port.id)}
    assert int(rows[sent.id].transfer_kind) == 3 and int(rows[cancelled.id].transfer_kind) == 3
    assert (int(rows[draft.id].transfer_kind), rows[draft.id].to_warehouse_id, rows[draft.id].dest_warehouse_id) == (
        3, env.transit_sub.id, env.tms["TM1"].id)
    assert int(rows[port.id].transfer_kind) == 0 and rows[port.id].to_warehouse_id == env.tms["TM1"].id
    assert [i for i, _ in first["skipped_reversal"]] == [reversal.id]
    assert int(_doc(env, reversal.id).transfer_kind) == reversal_kind
    second = module.apply(env.db.connection())
    env.db.commit()
    assert [second[k] for k in ("send_label", "receive_label", "draft_to_send")] == [[], [], []], second


# ---------------------------------------------------------------- đường API, phạm vi thủ kho

ALL_DOC = ("read", "create", "write", "delete", "approve", "cancel")


def _people(env):
    """Thủ kho kho đi (NM), thủ kho kho đến (TM): grant *của mình*; quản lý kho: grant toàn bộ, xem được tiền."""
    from app.modules.catalog.model import Warehouse

    people = {}
    for name, site in (("src", env.nm["id"]), ("dst", env.tm["id"])):
        user = make_user(env, f"thukho_{name}")
        grant(env, user, "stock_doc", "own", ALL_DOC)
        grant(env, user, "stock", "own", ("read",))
        assign_keeper(env, env.db.get(Warehouse, site), user.id)
        people[name] = user
    boss = make_user(env, "quan_ly_kho")
    grant(env, boss, "stock_doc", "all", ALL_DOC)
    grant(env, boss, "stock", "all", ("read",))
    grant(env, boss, "stock_value", "all", ("read",))
    people["boss"] = boss
    maker = make_user(env, "nguoi_lap")                    # lập phiếu, không xác nhận được: có chuông chờ xác nhận
    grant(env, maker, "stock_doc", "all", ("read", "create", "write"))
    grant(env, maker, "stock", "all", ("read",))
    people["maker"] = maker
    idle = make_user(env, "thukho_chua_gan")              # vai thủ kho nhưng chưa gán kho nào
    grant(env, idle, "stock_doc", "own", ALL_DOC)
    people["idle"] = idle
    return people


def _api_send(env, client, qty="4", lines=None):
    body = {"doc_type": 3, "company_id": env.company.id, "warehouse_id": env.nms["NM1"].id, "reason_id": env.reasons["CHUYEN_KHO"],
            "dest_warehouse_id": env.tm["id"],
            "lines": lines or [{"product_id": env.chai.id, "brand_id": env.ida.id, "to_brand_id": env.ida.id, "qty": qty}]}
    res = client.post("/api/stock/docs", json=body)
    assert res.status_code == 201, res.text
    return res.json()["data"]


def _bells(env, user):
    from app.modules.notification.model import Notification

    env.db.expire_all()
    return env.db.query(Notification).filter(Notification.user_id == user.id).count()


def test_api_thu_kho_kho_di_xac_nhan_kho_den_nhan(env, client_as):  # noqa: F811
    from app.modules.stock.model import StockDocLine

    who = _people(env)
    _stock(env, 10, 10)
    maker, src, dst = (client_as(who[k]) for k in ("maker", "src", "dst"))
    data = _api_send(env, maker, "5")
    assert data["transfer_kind"] == 3 and data["to_warehouse_id"] == env.transit_sub.id
    #  Chuông chờ xác nhận: thủ kho kho đi có, thủ kho kho đến không.
    assert _bells(env, who["src"]) >= 1 and _bells(env, who["dst"]) == 0 and _bells(env, who["idle"]) == 0
    line_id = data["lines"][0]["id"]
    assert dst.post(f"/api/stock/docs/{data['id']}/confirm", json={"acknowledged": True}).status_code == 403
    #  Ô Thực xuất: thủ kho kho đi (không phải người lập) sửa được; lớn hơn số phiếu bị chặn.
    res = src.post(f"/api/stock/docs/{data['id']}/confirm", json={"acknowledged": True, "lines": [{"line_id": line_id, "qty": "6"}]})
    assert res.status_code in (400, 409) or res.json()["data"].get("posted") is False, res.text
    res = src.post(f"/api/stock/docs/{data['id']}/confirm", json={"acknowledged": True, "lines": [{"line_id": line_id, "qty": "4"}]})
    assert res.status_code == 200, res.text
    env.db.expire_all()
    line = env.db.get(StockDocLine, line_id)
    assert (D(str(line.qty)), D(str(line.qty_requested))) == (4, 5)
    #  Chuông có hàng đang về: thủ kho kho đến; thủ kho chưa gán kho không có.
    assert _bells(env, who["dst"]) >= 1 and _bells(env, who["idle"]) == 0
    body = {"to_sub_id": env.tms["TM1"].id, "lines": [{"line_id": line_id, "usable_qty": "3", "shortage_action": 2}]}
    assert src.post(f"/api/stock/docs/{data['id']}/receive", json=body).status_code == 403
    #  Trùng dòng: 422.
    dup = {**body, "lines": body["lines"] * 2}
    assert dst.post(f"/api/stock/docs/{data['id']}/receive", json=dup).status_code == 422
    res = dst.post(f"/api/stock/docs/{data['id']}/receive", json=body)
    assert res.status_code == 200, res.text
    out = res.json()["data"]
    assert out["send"]["state"] == 2 and len(out["docs"]) == 2
    #  Thủ kho không thấy tiền.
    detail = dst.get(f"/api/stock/docs/{out['docs'][0]['id']}").json()["data"]
    assert all(ln.get("amount") is None for ln in detail["lines"])


def test_api_quan_ly_nhan_thay_thu_kho_kho_den_thay_phieu(env, client_as):  # noqa: F811
    who = _people(env)
    _stock(env, 10, 10)
    boss, dst = client_as(who["boss"]), client_as(who["dst"])
    data = _api_send(env, boss, "4")
    assert post(env, _doc(env, data["id"])).posted
    res = boss.post(f"/api/stock/docs/{data['id']}/receive",
                    json={"to_sub_id": env.tms["TM1"].id, "lines": [{"line_id": data["lines"][0]["id"], "usable_qty": "3",
                                                                    "shortage_action": 2}]})
    assert res.status_code == 200, res.text
    for doc in res.json()["data"]["docs"]:
        assert dst.get(f"/api/stock/docs/{doc['id']}").status_code == 200
    listing = dst.get("/api/stock/docs", params={"transit_state": "2"}).json()["data"]
    assert data["id"] in [r["id"] for r in listing["items"]]


#  Demo 21/12 (N9): danh sách ghi *Đã nhận xong (hao hụt N)* nên máy trả tổng hao hụt của chuyến đã xong.
def test_api_danh_sach_tra_so_hao_hut_cua_chuyen(env, client_as):  # noqa: F811
    who = _people(env)
    _stock(env, 20, 10)
    boss = client_as(who["boss"])
    lossy, full, moving = (_api_send(env, boss, "4") for _ in range(3))
    for data in (lossy, full, moving):
        assert post(env, _doc(env, data["id"])).posted
    for data, usable, action in ((lossy, "3", 2), (full, "4", None)):
        res = boss.post(f"/api/stock/docs/{data['id']}/receive",
                        json={"to_sub_id": env.tms["TM1"].id, "lines": [{"line_id": data["lines"][0]["id"],
                                                                        "usable_qty": usable, "shortage_action": action}]})
        assert res.status_code == 200, res.text
    rows = {r["id"]: r for r in boss.get("/api/stock/docs", params={"page_size": 50}).json()["data"]["items"]}
    assert rows[lossy["id"]]["transit_state"] == 2 and float(rows[lossy["id"]]["transit_lost_qty"]) == 1
    assert rows[full["id"]]["transit_state"] == 2 and float(rows[full["id"]]["transit_lost_qty"]) == 0
    assert rows[moving["id"]]["transit_state"] == 1 and rows[moving["id"]]["transit_lost_qty"] is None


def test_api_nhan_thieu_dong_chi_dong_gui_len(env, client_as):  # noqa: F811
    """A1 chốt 15/12: `lines` có thể thiếu dòng; dòng không gửi lên là lần này chưa nhận, không bắt chọn cách xử lý."""
    who = _people(env)
    _stock(env, 10, 10)
    _stock(env, 10, 10, product=env.nhan)
    boss = client_as(who["boss"])
    lines = [{"product_id": p.id, "brand_id": env.ida.id, "to_brand_id": env.ida.id, "qty": "2"} for p in (env.chai, env.nhan)]
    data = _api_send(env, boss, lines=lines)
    assert post(env, _doc(env, data["id"])).posted
    res = boss.post(f"/api/stock/docs/{data['id']}/receive",
                    json={"to_sub_id": env.tms["TM1"].id, "lines": [{"line_id": data["lines"][0]["id"], "usable_qty": "2"}]})
    assert res.status_code == 200, res.text
    send = res.json()["data"]["send"]
    assert send["state"] == 1 and [ln["remaining_qty"] for ln in send["lines"]] == [0, 2]
    assert boss.get("/api/stock/docs", params={"transit_state": "1"}).json()["data"]["counts"]["in_transit"] == 1


def test_api_kho_cang_thu_kho_kho_den_xac_nhan(env, client_as):  # noqa: F811
    who = _people(env)
    receipt(env, 5, 10, warehouse_id=env.port_sub.id)
    boss, dst = client_as(who["boss"]), client_as(who["dst"])
    body = {"doc_type": 3, "company_id": env.company.id, "warehouse_id": env.port_sub.id, "reason_id": env.reasons["CHUYEN_KHO"],
            "dest_warehouse_id": env.tm["id"],
            "lines": [{"product_id": env.chai.id, "brand_id": env.ida.id, "to_brand_id": env.ida.id, "qty": "5"}]}
    res = boss.post("/api/stock/docs", json=body)
    assert res.status_code == 201, res.text
    data = res.json()["data"]
    assert data["dest_warehouse_id"] is None and data["transfer_kind"] != 3
    res = dst.post(f"/api/stock/docs/{data['id']}/confirm", json={"acknowledged": True})
    assert res.status_code == 200, res.text
    assert _qv(env, env.db.get(type(env.port_sub), data["to_warehouse_id"])) == (5, 50)


def test_cau_dem_chi_khoa_khi_giao_dich_da_doc_truoc_khoa_phieu_gui(env):
    """Bản sửa K1: khóa đầu phiếu gửi là câu đầu tiên của giao dịch thì câu đếm đọc thường; đã đọc gì trước đó, sang giao dịch
    khác, hay hỏi chuyến khác thì vẫn đọc có khóa (bản rà phần A, C1)."""
    from app.modules.stock.model import StockDoc
    from app.modules.stock.transit_service import _count_lock, lock_send_doc

    db = env.db
    db.rollback()
    lock_send_doc(db, 1)
    assert _count_lock(db, 1, True) is False
    assert _count_lock(db, 2, True) is True
    db.commit()
    assert _count_lock(db, 1, True) is True
    db.rollback()
    db.query(StockDoc.id).first()
    lock_send_doc(db, 1)
    assert _count_lock(db, 1, True) is True
    assert _count_lock(db, 1, False) is False
    db.rollback()


def test_ngung_kho_con_phieu_chuyen_dang_toi_thi_chan(env):
    """Rà Agent 4 (25/12): hàng đang trên đường tới kho nằm ở Đang vận chuyển, phiếu gửi không còn nháp; ngưng dùng kho đến (nút
    sửa hoặc dòng CSV *ngừng*) phải báo phiếu chuyển còn đang đi. Nhận xong thì lý do này hết."""
    from app.modules.catalog.model import Warehouse
    from app.modules.catalog.warehouse_rules import deactivate_error

    _stock(env, 10, 1000)
    send = _posted_send(env, 10)
    tm = env.db.get(Warehouse, env.tm["id"])
    why = deactivate_error(env.db, tm)
    assert why and "phiếu chuyển" in why and (send.doc_no or send.code) in why, why
    assert "phiếu chuyển" in (deactivate_error(env.db, env.tms["TM1"]) or "")
    assert deactivate_error(env.db, env.nms["NM2"]) is None                 # kho không có chuyến tới
    assert _receive(env, send, [(10, 0, None)]).posted
    after = deactivate_error(env.db, env.db.get(Warehouse, env.tm["id"])) or ""
    assert "phiếu chuyển" not in after and "còn hàng" in after
