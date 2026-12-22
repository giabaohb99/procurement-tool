"""bao-CR-810 phase-02 phần A — sửa theo báo cáo rà mã (`reports/ra-ma-phase-02-phan-a.md`): C2, C3, N1 đến N4.

C1 (đọc ảnh cũ sau khóa ở MySQL) không tái hiện được trên SQLite: ca của nó ở `test_chuyen_hai_buoc_dong_thoi_cr810_mysql.py`.
Các ca r1, r1b, r2, r4, r5 lấy từ bài tái hiện của người rà.
"""
from decimal import Decimal

import pytest
from fastapi import HTTPException

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import CHECKER, MAKER, cancel, make_doc, post
from test_chuyen_hai_buoc_cr810 import (KEEP, _block, _doc, _line_ids, _messages, _people, _posted_send, _qv, _receive,  # noqa: F401
                                        _send, _stock, env)

D = Decimal


def _value_adjust_on_send(env, send, amount="8", **line):  # noqa: F811
    """Điều chỉnh giá trị ở Đang vận chuyển, chứng từ gốc chọn là chính phiếu gửi (ô chứng từ gốc cho phép)."""
    return make_doc(env, 4, "DC_GIA_TRI", [{"qty": "0", "amount": amount, "ref_line_id": _line_ids(env, send)[0], **line}],
                    warehouse_id=env.transit_sub.id, source_type=7, source_id=send.id)


# ---------------------------------------------------------------- C2: điều chỉnh trỏ phiếu gửi không phải phiếu nhận


def test_c2_dieu_chinh_co_chung_tu_goc_la_phieu_gui_tien_di_dung_chuyen(env):  # noqa: F811
    _stock(env, 10, 10)
    trip_a = _posted_send(env, 4)
    trip_b = _posted_send(env, 4)
    adjust = _value_adjust_on_send(env, trip_a)
    assert post(env, adjust).posted
    block = _block(env, trip_a)
    assert block["followups"] == [] and block["lines"][0]["remaining_qty"] == 4
    assert _block(env, _doc(env, adjust.id)) is None                  # phiếu điều chỉnh không hiện như phiếu nhận
    assert _receive(env, trip_a, [(4, 0, None)]).posted
    assert _qv(env, env.tms["TM1"]) == (4, 48)
    assert _receive(env, trip_b, [(4, 0, None)]).posted
    assert _qv(env, env.tms["TM1"]) == (8, 88)
    assert _qv(env, env.transit_sub) == (0, 0)


def test_c2_dieu_chinh_co_chung_tu_goc_la_phieu_gui_chan_nj_va_nguoi_lap_tu_huy(env):  # noqa: F811
    _stock(env, 10, 10)
    trip_a = _posted_send(env, 4)
    _posted_send(env, 4)
    adjust = _value_adjust_on_send(env, trip_a)
    assert post(env, adjust).posted
    assert _receive(env, trip_a, [(1, 0, KEEP)]).posted
    with pytest.raises(HTTPException) as err:                         # luật 21: người lập không tự hủy
        cancel(env, adjust, actor=MAKER)
    env.db.rollback()
    assert "khác người lập" in str(err.value.detail)
    with pytest.raises(HTTPException) as err:                         # N-j: chuyến đã nhận sau điều chỉnh
        cancel(env, adjust, actor=CHECKER)
    env.db.rollback()
    assert "đã nhận hàng sau điều chỉnh" in str(err.value.detail)


def test_c2_phieu_gui_con_tren_duong_khi_co_dieu_chinh_tro_ve(env):  # noqa: F811
    from app.modules.stock import transit_service

    _stock(env, 10, 10)
    trip_a = _posted_send(env, 4)
    assert post(env, _value_adjust_on_send(env, trip_a)).posted
    assert trip_a.id in set(env.db.scalars(transit_service.in_transit_send_ids(env.db)))


# ---------------------------------------------------------------- C3: luật 23 so khóa dòng tồn của dòng điều chỉnh


def test_c3_dieu_chinh_khac_thuong_hieu_dong_gui_bi_chan(env):  # noqa: F811
    _stock(env, 10, 10)
    trip_a = _posted_send(env, 4)
    trip_b = _send(env, [{"qty": "4", "to_brand_id": env.aba.id}])
    assert post(env, trip_b).posted
    adjust = make_doc(env, 4, "DC_GIA_TRI", [{"qty": "0", "amount": "8", "ref_line_id": _line_ids(env, trip_a)[0],
                                              "brand_id": env.aba.id}], warehouse_id=env.transit_sub.id)
    result = post(env, adjust)
    assert not result.posted
    assert any("phía nhận" in m for m in _messages(result)), _messages(result)


def test_c3_dieu_chinh_dung_khoa_dong_gui_van_xac_nhan_duoc(env):  # noqa: F811
    _stock(env, 10, 10)
    trip_a = _posted_send(env, 4)
    adjust = make_doc(env, 4, "DC_GIA_TRI", [{"qty": "0", "amount": "8", "ref_line_id": _line_ids(env, trip_a)[0]}],
                      warehouse_id=env.transit_sub.id)
    assert post(env, adjust).posted
    assert _qv(env, env.transit_sub) == (4, 48)


# ---------------------------------------------------------------- N1: thẻ Đã xác nhận


def test_n1_the_da_xac_nhan_khong_liet_ke_phieu_gui_dang_van_chuyen(env, client_as):  # noqa: F811
    _stock(env, 10, 10)
    send = _posted_send(env, 4)
    boss = client_as(_people(env)["boss"])

    def ids(query):
        res = boss.get(f"/api/stock/docs?{query}&page_size=100")
        assert res.status_code == 200, res.text
        return {row["id"] for row in res.json()["data"]["items"]}

    assert send.id not in ids("status=2")
    assert send.id in ids("transit_state=1")
    assert send.id in ids("status__in=1,2")                          # mặc định nháp + đã xác nhận vẫn thấy
    assert _receive(env, send, [(4, 0, None)]).posted
    assert send.id in ids("status=2")


# ---------------------------------------------------------------- N2: đổi Kho đến không giữ tình trạng nhận Lỗi cũ


def test_n2_doi_kho_den_tu_loi_cung_kho_sang_kho_khac_hang_tot_khong_thanh_loi(env):  # noqa: F811
    from app.core.product_codes import StockCondition
    from app.modules.stock import doc_service
    from app.modules.stock.model import StockDocLine

    _stock(env, 10, 10)
    draft = _send(env, [{"qty": "2"}], dest=env.nms["NML"], note="lỗi")
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == draft.id).one()
    assert int(line.to_condition) == int(StockCondition.DEFECT)
    doc_service.update_doc(env.db, _doc(env, draft.id), {"dest_warehouse_id": env.tms["TM1"].id}, MAKER)
    env.db.commit()
    env.db.expire_all()
    line = env.db.get(StockDocLine, line.id)
    assert int(line.to_condition) == int(line.condition) == int(StockCondition.NORMAL)
    row = _doc(env, draft.id)
    assert post(env, row).posted
    assert _receive(env, row, [(2, 0, None)]).posted
    assert _qv(env, env.tms["TM1"]) == (2, 20)
    assert _qv(env, env.tms["TML"]) == (0, 0)


def test_n2_migration_stock823_sua_nhap_lech_chay_lai_khong_doi_them(env):  # noqa: F811
    import importlib.util
    from pathlib import Path

    from app.core.product_codes import StockCondition
    from app.modules.stock.model import StockDocLine

    _stock(env, 10, 10)
    draft = _send(env, [{"qty": "2"}])
    line = env.db.query(StockDocLine).filter(StockDocLine.doc_id == draft.id).one()
    line.to_condition = int(StockCondition.DEFECT)            # dữ liệu cũ: nháp đã lệch trước bản sửa
    env.db.commit()
    path = Path(__file__).resolve().parents[2] / "backend" / "migrations" / "versions" / "stock823_tinh_trang_nhan_phieu_gui.py"
    if not path.exists():
        path = Path("/app/migrations/versions/stock823_tinh_trang_nhan_phieu_gui.py")
    spec = importlib.util.spec_from_file_location("stock823", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    conn = env.db.connection()
    assert [i for i, _ in module.apply(conn)] == [line.id]
    env.db.commit()
    env.db.expire_all()
    assert int(env.db.get(StockDocLine, line.id).to_condition) == int(StockCondition.NORMAL)
    assert module.apply(env.db.connection()) == []


# ---------------------------------------------------------------- N3: phiếu gửi cũ không có kho đến


@pytest.mark.parametrize("where", ["transit", "port", "source_site"])
def test_n3_phieu_gui_cu_khong_kho_den_chan_kho_con_nhan_he_thong_va_kho_di(env, where):  # noqa: F811
    from app.modules.stock.model import StockDoc

    _stock(env, 10, 10)
    send = _posted_send(env, 4)
    env.db.get(StockDoc, send.id).dest_warehouse_id = None
    env.db.commit()
    to_sub = {"transit": env.transit_sub, "port": env.port_sub, "source_site": env.nms["NM2"]}[where]
    with pytest.raises(HTTPException) as err:
        _receive(env, send, [(4, 0, None)], to_sub=to_sub)
    env.db.rollback()
    assert err.value.status_code == 400
    assert _qv(env, env.transit_sub) == (4, 40)


def test_n3_phieu_gui_cu_khong_kho_den_nhan_vao_kho_vat_ly_khac_duoc(env):  # noqa: F811
    from app.modules.stock.model import StockDoc

    _stock(env, 10, 10)
    send = _posted_send(env, 4)
    env.db.get(StockDoc, send.id).dest_warehouse_id = None
    env.db.commit()
    assert _receive(env, send, [(4, 0, None)], to_sub=env.tms["TM1"]).posted
    assert _qv(env, env.tms["TM1"]) == (4, 40)


# ---------------------------------------------------------------- N4: không nhập thẳng vào Đang vận chuyển


def test_n4_phieu_nhap_thang_vao_kho_con_dang_van_chuyen_bi_chan(env):  # noqa: F811
    doc = make_doc(env, 1, "NHAP_KHAC", [{"qty": "2", "unit_cost": "5"}], warehouse_id=env.transit_sub.id)
    result = post(env, doc)
    assert not result.posted
    assert any("phiếu nhập thẳng vào kho Đang vận chuyển" in m for m in _messages(result)), _messages(result)
    assert _qv(env, env.transit_sub) == (0, 0)


# ---------------------------------------------------------------- bấm thử phần A: kho con gợi ý khi nhận, `followups[].to_warehouse_id`


def _send_to_site(env):  # noqa: F811
    from app.modules.catalog.model import Warehouse

    _stock(env, 10, 10, sub=env.tms["TM1"])
    send = _send(env, [{"qty": "2"}], src=env.tms["TM1"], dest=env.db.get(Warehouse, env.nm["id"]))
    assert post(env, send).posted
    return send


def test_goi_y_kho_con_nhan_luon_la_ngan_dung_duoc_dau(env):  # noqa: F811
    #  Plan 261216 rút gọn kho con mục 3.1: bỏ hai bậc gợi ý cũ (theo chữ phân loại khai ở kho con, theo kho con đang có tồn của
    #  mã); máy luôn gợi ý ngăn Dùng được đang dùng đứng đầu, dù phân loại hàng gắn ở NM2 và mã đang có tồn ở NM3.
    from app.modules.catalog.model import ItemGroup, WarehouseItemGroup

    group = ItemGroup(code="PLTHU", name="Nhóm thử bao bì")
    env.db.add(group)
    env.db.flush()
    env.db.add(WarehouseItemGroup(warehouse_id=env.nms["NM2"].id, item_group_id=group.id))
    env.chai.item_group, env.chai.item_group_id = "nhóm thử bao bì", None
    env.db.commit()
    _stock(env, 1, 10, sub="NM3")
    assert _block(env, _send_to_site(env))["default_sub_id"] == env.nms["NM1"].id


def test_followups_co_to_warehouse_id(env):  # noqa: F811
    _stock(env, 10, 10)
    send = _posted_send(env, 4)
    assert _receive(env, send, [(3, 1, KEEP)]).posted
    rows = _block(env, send)["followups"]
    assert {(r["to_warehouse_id"], r["to_warehouse_name"], r["to_warehouse_kind"]) for r in rows} == {
        (w.id, w.name, int(w.sub_kind)) for w in (env.tms["TM1"], env.tms["TML"])}


# ---------------------------------------------------------------- lượt 3: L3-H1 (1205 trả 409 ngay), L3-H2 (kẹt khóa ở câu chèn phiếu)


def _mysql_error(code):
    import pymysql
    from sqlalchemy.exc import OperationalError

    return OperationalError("INSERT INTO tab_stock_doc ...", {}, pymysql.err.OperationalError(code, "khóa"))


def _flaky(monkeypatch, module, name, codes):
    """Thay `module.name` bằng hàm ném lần lượt các lỗi MySQL trong `codes` rồi mới gọi hàm thật; trả bộ đếm số lần gọi."""
    real, calls = getattr(module, name), []

    def fake(*args, **kwargs):
        calls.append(1)
        if len(calls) <= len(codes):
            raise _mysql_error(codes[len(calls) - 1])
        return real(*args, **kwargs)

    monkeypatch.setattr(module, name, fake)
    return calls


def test_l3_xac_nhan_1213_chay_lai_1205_tra_409_ngay(env, monkeypatch):  # noqa: F811
    from app.modules.stock import posting_service

    _stock(env, 10, 10)
    send = _send(env, [{"qty": "4"}])
    calls = _flaky(monkeypatch, posting_service, "_post_once", [1205])
    with pytest.raises(HTTPException) as err:
        posting_service.post_stock_doc(env.db, send.id, CHECKER, acknowledged=True)
    env.db.rollback()
    assert err.value.status_code == 409 and len(calls) == 1          # không chờ thêm hai lượt 50 giây
    calls = _flaky(monkeypatch, posting_service, "_post_once", [1213, 1213])
    assert posting_service.post_stock_doc(env.db, send.id, CHECKER, acknowledged=True).posted
    assert len(calls) == 3


def test_l3_nhan_hang_1205_tra_409_ngay(env, monkeypatch):  # noqa: F811
    from app.modules.stock import transit_receive_service

    _stock(env, 10, 10)
    send = _posted_send(env, 4)
    calls = _flaky(monkeypatch, transit_receive_service, "receive_once", [1205])
    with pytest.raises(HTTPException) as err:
        _receive(env, send, [(4, 0, None)])
    assert err.value.status_code == 409 and len(calls) == 1


@pytest.mark.parametrize("codes, status", [([1213], 201), ([1205], 409), ([1213, 1213, 1213], 409)])
def test_l3_ghi_nhan_noi_bo_ket_khoa_o_cau_chen_phieu(env, client_as, monkeypatch, codes, status):  # noqa: F811
    from app.modules.stock import doc_service

    _stock(env, 10, 10)
    boss = client_as(_people(env)["boss"])
    calls = _flaky(monkeypatch, doc_service, "create_doc", codes)
    res = boss.post("/api/stock/docs/internal-move", json={
        "company_id": env.company.id, "from_sub_id": env.nms["NM1"].id, "to_sub_id": env.nms["NM2"].id,
        "lines": [{"product_id": env.chai.id, "brand_id": env.ida.id, "qty": "1"}]})
    assert res.status_code == status, res.text
    assert len(calls) == (2 if status == 201 else len(codes))
