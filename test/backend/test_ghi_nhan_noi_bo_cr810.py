"""bao-CR-810 phần A, D15 (plan bản 0.5 mục 4.1, 05-man-hinh bản 0.4): chuyển giữa hai kho con cùng kho vật lý.

- Ghi nhận nội bộ: `POST /api/stock/docs/internal-move` lập và xác nhận ngay, không cần quyền xác nhận; danh sách ẩn mặc định.
- Đưa hàng vào kho con Lỗi / Hủy cùng kho vật lý: máy xếp phiếu là *chuyển lỗi / hủy*, phải ghi lý do (luật 32).
- Chuyển kho: thương hiệu bên nhận trống thì lấy thương hiệu bên gửi ngay lúc lưu (A1 chốt 14/12/2026).
"""
from decimal import Decimal

import pytest
from fastapi import HTTPException

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import CHECKER, MAKER, make_doc, post, receipt
from nhan_hang_factory import grant, make_user
from test_kho_ba_cap_cr810 import _site, _subs, env  # noqa: F401 — fixture kho ba cấp dùng chung

D = Decimal


def _keeper(env):
    """Thủ kho chỉ có quyền lập phiếu (không có quyền xác nhận)."""
    user = make_user(env, "thu_kho_ghi_nhan")
    grant(env, user, "stock_doc", "all", ("read", "create"))
    return user


def _qty(env, warehouse_id):
    from app.modules.stock.model import StockBalance

    env.db.expire_all()
    return sum((b.qty for b in env.db.query(StockBalance).filter(StockBalance.warehouse_id == warehouse_id)), D(0))


def _move(env, client, src, dst, qty="4", **line):
    body = {"company_id": env.company.id, "from_sub_id": src.id, "to_sub_id": dst.id,
            "lines": [{"product_id": env.chai.id, "brand_id": env.ida.id, "qty": qty, **line}]}
    return client.post("/api/stock/docs/internal-move", json=body)


def _doc_count(env):
    from app.modules.stock.model import StockDoc

    env.db.expire_all()
    return env.db.query(StockDoc).count()


def test_ghi_nhan_noi_bo_xac_nhan_ngay_va_an_khoi_danh_sach(env, client_as):
    from app.core.product_codes import StockCondition
    from app.modules.stock.model import StockLedger

    subs = _subs(env, _site(env, client_as)["id"])
    receipt(env, "10", "100", warehouse_id=subs["NM1"].id)
    client = client_as(_keeper(env))
    res = _move(env, client, subs["NM1"], subs["NMQ"])
    assert res.status_code == 201, res.text
    doc = res.json()["data"]["doc"]
    assert (doc["status"], doc["transfer_kind"], doc["transfer_kind_label"]) == (2, 1, "Ghi nhận nội bộ")
    assert doc["doc_no"] and doc["lines"][0]["to_condition"] == int(StockCondition.PENDING_QC)
    assert (_qty(env, subs["NM1"].id), _qty(env, subs["NMQ"].id)) == (6, 4)
    assert env.db.query(StockLedger).filter(StockLedger.doc_id == doc["id"]).count() == 2   # sổ vẫn có dòng
    #  Ra khỏi Chờ kiểm về Dùng được cũng là ghi nhận nội bộ.
    back = _move(env, client, subs["NMQ"], subs["NM2"], qty="1", condition=int(StockCondition.PENDING_QC))
    assert back.status_code == 201, back.text
    listed = {d["id"] for d in client.get("/api/stock/docs").json()["data"]["items"]}
    assert doc["id"] not in listed and len(listed) == 1                 # chỉ còn phiếu nhập
    internal = client.get("/api/stock/docs", params={"transfer_kind": 1}).json()["data"]["items"]
    assert doc["id"] in {d["id"] for d in internal} and len(internal) == 2


def test_ghi_nhan_noi_bo_chan_loi_huy_khac_kho_vat_ly_va_thieu_ton(env, client_as):
    nm = _subs(env, _site(env, client_as)["id"])
    tm = _subs(env, _site(env, client_as, code="TM", name="Kho thương mại", warehouse_type=3)["id"])
    receipt(env, "10", "100", warehouse_id=nm["NM1"].id)
    client = client_as(_keeper(env))
    before = _doc_count(env)
    for dst, word in ((nm["NML"], "phiếu chuyển lỗi / hủy"), (nm["NMH"], "phiếu chuyển lỗi / hủy"),
                      (tm["TM1"], "cùng một kho vật lý")):
        res = _move(env, client, nm["NM1"], dst)
        assert res.status_code == 400 and word in res.json()["error"]["message"], res.text
    res = _move(env, client, nm["NM1"], nm["NM2"], qty="11")
    assert res.status_code == 400 and "Không đủ tồn" in res.json()["error"]["message"]
    assert _doc_count(env) == before and _qty(env, nm["NM1"].id) == 10   # lỗi chặn: không để lại phiếu nháp
    nobody = make_user(env, "khong_quyen_lap")
    assert _move(env, client_as(nobody), nm["NM1"], nm["NM2"]).status_code == 403


def test_vao_loi_huy_la_phieu_chuyen_dang_huy_bat_ly_do(env, client_as):
    from app.modules.stock import doc_service

    nm = _subs(env, _site(env, client_as)["id"])
    tm = _subs(env, _site(env, client_as, code="TM", name="Kho thương mại", warehouse_type=3)["id"])
    receipt(env, "10", "100", warehouse_id=nm["NM1"].id)
    doc = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "2"}], warehouse_id=nm["NM1"].id, to_warehouse_id=nm["NML"].id)
    assert (doc.status, doc.transfer_kind) == (1, 2)                     # vẫn là nháp, đi đường xác nhận như cũ
    result = post(env, doc)
    assert not result.posted and [i.rule for i in result.errors] == [32]
    assert "ghi lý do" in result.errors[0].message
    doc_service.update_doc(env.db, doc, {"note": "Bao bị rách khi bốc xếp"}, MAKER)
    env.db.commit()
    assert post(env, doc).posted and _qty(env, nm["NML"].id) == 2
    #  Đổi kho đến khỏi Lỗi thì máy xếp lại là chuyển thường; Lỗi của kho vật lý khác không phải chuyển lỗi / hủy.
    other = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "1"}], warehouse_id=nm["NM1"].id, to_warehouse_id=nm["NMH"].id)
    assert other.transfer_kind == 2
    doc_service.update_doc(env.db, other, {"to_warehouse_id": nm["NM2"].id}, MAKER)
    assert other.transfer_kind == 0
    far = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "1"}], warehouse_id=nm["NM1"].id, to_warehouse_id=tm["TML"].id)
    #  phase-02 phần A: sang kho vật lý khác là phiếu gửi qua Đang vận chuyển, kho đến giữ ở `dest_warehouse_id`.
    assert (far.transfer_kind, far.to_warehouse_id, far.dest_warehouse_id) == (3, env.transit_sub.id, tm["TML"].id)


def test_phieu_chuyen_thuong_vao_loi_tao_truoc_khi_co_cot_bi_chan(env, client_as):
    """Phiếu nháp lưu trước khi có luật (kiểu 0) mà kho đến là Lỗi cùng kho vật lý: luật 32 chặn, lưu lại thì máy xếp đúng."""
    from app.modules.stock import doc_service

    nm = _subs(env, _site(env, client_as)["id"])
    receipt(env, "10", "100", warehouse_id=nm["NM1"].id)
    doc = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "2"}], warehouse_id=nm["NM1"].id, to_warehouse_id=nm["NML"].id,
                   note="Hàng móp")
    doc.transfer_kind = 0
    env.db.commit()
    result = post(env, doc)
    assert not result.posted and "lưu lại phiếu" in result.errors[0].message
    doc_service.update_doc(env.db, doc, {}, MAKER)
    env.db.commit()
    assert doc.transfer_kind == 2 and post(env, doc).posted


def test_huy_ghi_nhan_noi_bo_phieu_huy_cung_an(env, client_as):
    from app.modules.stock import posting_service
    from app.modules.stock.model import StockDoc

    nm = _subs(env, _site(env, client_as)["id"])
    receipt(env, "10", "100", warehouse_id=nm["NM1"].id)
    doc_id = _move(env, client_as(_keeper(env)), nm["NM1"], nm["NM2"]).json()["data"]["doc"]["id"]
    result = posting_service.cancel_stock_doc(env.db, doc_id, CHECKER, "Ghi nhầm kho con")
    assert result.posted, [i.message for i in result.errors]
    env.db.commit()
    reversal = env.db.query(StockDoc).filter(StockDoc.reverses_doc_id == doc_id).one()
    assert reversal.transfer_kind == 1 and (_qty(env, nm["NM1"].id), _qty(env, nm["NM2"].id)) == (10, 0)


def test_thuong_hieu_ben_nhan_mac_dinh_theo_ben_gui(env, client_as):
    from app.modules.stock import doc_service
    from app.modules.stock.model import StockDocLine

    nm = _subs(env, _site(env, client_as)["id"])

    def lines(doc):
        env.db.expire_all()
        return [(ln.brand_id, ln.to_brand_id) for ln in env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id)
                .order_by(StockDocLine.line_no)]

    doc = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "1"}, {"qty": "1", "to_brand_id": env.aba.id}],
                   warehouse_id=nm["NM1"].id, to_warehouse_id=nm["NM2"].id)
    assert lines(doc) == [(env.ida.id, env.ida.id), (env.ida.id, env.aba.id)]
    ids = [ln.id for ln in env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no)]
    #  Đổi thương hiệu bên gửi mà không gửi ô bên nhận: dòng đang theo bên gửi thì theo tiếp, dòng ghi rõ bên nhận thì giữ.
    doc_service.update_doc(env.db, doc, {"lines": [
        {"id": ids[0], "product_id": env.chai.id, "brand_id": env.aba.id, "qty": D(1)},
        {"id": ids[1], "product_id": env.chai.id, "brand_id": env.ida.id, "qty": D(1)}]}, MAKER)
    assert lines(doc) == [(env.aba.id, env.aba.id), (env.ida.id, env.aba.id)]
    #  Phiếu nhập không đụng ô bên nhận.
    receipt_doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "1", "unit_cost": "1"}], warehouse_id=nm["NM1"].id)
    assert lines(receipt_doc) == [(env.ida.id, None)]


def test_chuyen_kho_giu_lo_ben_nhan(env, client_as):
    """Bản rà vòng 3 mục 1: biểu mẫu không có ô lô bên nhận; trước đây chuyển 4 của lô L1 thì kho nhận nhận 4 không lô."""
    from app.modules.stock.model import StockBalance, StockLot

    nm = _subs(env, _site(env, client_as)["id"])
    lot = StockLot(product_id=env.chai.id, product_code=env.chai.code, lot_no="L1")
    env.db.add(lot)
    env.db.commit()
    receipt(env, "10", "100", warehouse_id=nm["NM1"].id, line={"lot_id": lot.id})
    doc = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "4", "lot_id": lot.id}], warehouse_id=nm["NM1"].id,
                   to_warehouse_id=nm["NM2"].id)
    assert post(env, doc).posted
    env.db.expire_all()
    got = env.db.query(StockBalance).filter(StockBalance.warehouse_id == nm["NM2"].id).one()
    assert (got.lot_id, got.brand_id, got.qty) == (lot.id, env.ida.id, 4)
    #  Ghi nhận nội bộ cũng giữ lô.
    res = _move(env, client_as(_keeper(env)), nm["NM1"], nm["NM3"], qty="2", lot_id=lot.id)
    assert res.status_code == 201, res.text
    env.db.expire_all()
    assert env.db.query(StockBalance).filter(StockBalance.warehouse_id == nm["NM3"].id).one().lot_id == lot.id


def test_danh_sach_phieu_co_ten_kho_vat_ly(env, client_as):
    """Danh sách phiếu hiện *Kho vật lý › Kho con*: `warehouse_site_name`, `to_warehouse_site_name`; rỗng ở kho con hệ thống."""
    nm = _subs(env, _site(env, client_as, name="Agama")["id"])
    tm = _subs(env, _site(env, client_as, code="TM", name="Kho thương mại", warehouse_type=3)["id"])
    #  Phiếu gửi sang kho vật lý khác (phase-02 phần A): máy đặt kho nhận là kho con Đang vận chuyển.
    make_doc(env, 3, "CHUYEN_KHO", [{"qty": "1"}], warehouse_id=nm["NM1"].id, dest_warehouse_id=tm["TM1"].id)
    reader = make_user(env, "doc_phieu")
    grant(env, reader, "stock_doc", "all", ("read",))
    row = client_as(reader).get("/api/stock/docs").json()["data"]["items"][0]
    assert (row["warehouse_site_name"], row["warehouse_name"]) == ("Agama", nm["NM1"].name)
    assert (row["to_warehouse_site_name"], row["to_warehouse_name"]) == ("", "Hàng đang đi đường")


def test_lay_hang_ra_khoi_loi_huy_phai_la_phieu_chuyen_loi_huy(env, client_as):
    """Bản rà vòng 4 N4-1 (A1 chốt): ghi nhận nội bộ chỉ giữa các kho con không phải Lỗi / Hủy; ra khỏi Lỗi / Hủy cũng bắt lý do."""
    from app.modules.stock import doc_service

    nm = _subs(env, _site(env, client_as)["id"])
    for sub in ("NML", "NMH"):
        receipt(env, "5", "100", warehouse_id=nm[sub].id)
    client = client_as(_keeper(env))
    for src in ("NML", "NMH"):
        res = _move(env, client, nm[src], nm["NM1"])
        assert res.status_code == 400 and "lấy hàng ra khỏi" in res.json()["error"]["message"], res.text
    doc = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "2"}], warehouse_id=nm["NML"].id, to_warehouse_id=nm["NM1"].id)
    assert doc.transfer_kind == 2
    result = post(env, doc)
    assert not result.posted and "ghi lý do" in result.errors[0].message
    doc_service.update_doc(env.db, doc, {"note": "Sửa xong, đưa về dùng"}, MAKER)
    env.db.commit()
    assert post(env, doc).posted and _qty(env, nm["NM1"].id) == 2
    #  N4-4: phiếu chuyển lỗi / hủy đã xác nhận không xóa được lý do; sửa sang lý do khác thì được.
    with pytest.raises(HTTPException) as err:
        doc_service.update_doc(env.db, doc, {"note": "  "}, MAKER)
    assert err.value.status_code == 400 and "giữ lý do" in err.value.detail
    env.db.rollback()
    doc_service.update_doc(env.db, doc, {"note": "Đã sửa xong, đưa về dùng"}, MAKER)


def test_doi_lo_ben_gui_keo_ben_nhan_ke_ca_khi_gui_lai_o_cu(env, client_as):
    """Bản rà vòng 4 N4-2: biểu mẫu gửi lại `to_lot_id` cũ (L1) khi đổi lô bên gửi sang L2: bên nhận phải theo L2."""
    from app.modules.stock import doc_service
    from app.modules.stock.model import StockDocLine, StockLot

    nm = _subs(env, _site(env, client_as)["id"])
    l1, l2 = (StockLot(product_id=env.chai.id, product_code=env.chai.code, lot_no=no) for no in ("L1", "L2"))
    env.db.add_all([l1, l2])
    env.db.commit()
    doc = make_doc(env, 3, "CHUYEN_KHO", [{"qty": "1", "lot_id": l1.id}, {"qty": "1", "lot_id": l1.id, "to_lot_id": l2.id}],
                   warehouse_id=nm["NM1"].id, to_warehouse_id=nm["NM2"].id)
    ids = [ln.id for ln in env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id).order_by(StockDocLine.line_no)]
    doc_service.update_doc(env.db, doc, {"lines": [
        {"id": ids[0], "product_id": env.chai.id, "brand_id": env.ida.id, "lot_id": l2.id, "to_lot_id": l1.id, "qty": D(1)},
        {"id": ids[1], "product_id": env.chai.id, "brand_id": env.ida.id, "lot_id": l2.id, "to_lot_id": l2.id, "qty": D(1)}]},
        MAKER)
    env.db.commit()
    env.db.expire_all()
    got = [(ln.lot_id, ln.to_lot_id) for ln in env.db.query(StockDocLine).filter(StockDocLine.doc_id == doc.id)
           .order_by(StockDocLine.line_no)]
    assert got == [(l2.id, l2.id), (l2.id, l2.id)]


def test_ghi_nhan_noi_bo_trung_dong_ton_thi_lap_lai_ca_phieu(env, client_as, monkeypatch):
    """Bản rà vòng 4 N4-3: hai người cùng tạo một dòng tồn thì lập lại cả phiếu; mãi không được thì 409, không để lại phiếu."""
    from app.modules.stock import posting_service

    nm = _subs(env, _site(env, client_as)["id"])
    receipt(env, "10", "100", warehouse_id=nm["NM1"].id)
    client = client_as(_keeper(env))
    real, calls = posting_service._post_once, []

    def flaky(*args, **kwargs):
        calls.append(1)
        if len(calls) == 1:
            raise posting_service._Retry()
        return real(*args, **kwargs)

    monkeypatch.setattr(posting_service, "_post_once", flaky)
    before = _doc_count(env)
    res = _move(env, client, nm["NM1"], nm["NM2"])
    assert res.status_code == 201, res.text
    assert _doc_count(env) == before + 1 and _qty(env, nm["NM2"].id) == 4

    def always(*args, **kwargs):
        raise posting_service._Retry()

    monkeypatch.setattr(posting_service, "_post_once", always)
    res = _move(env, client, nm["NM1"], nm["NM2"])
    assert res.status_code == 409 and "bấm lại" in res.json()["error"]["message"], res.text
    assert _doc_count(env) == before + 1
