"""bao-CR-810 phase-02 phần A2 mục 11.6 — lấy hàng ra khỏi kho con Lỗi là ghi nhận nội bộ: thủ kho kho đó (hoặc phạm vi rộng) làm
được, người chỉ có `create` bị 403 câu riêng (G10); máy gắn loại *Xử lý xong*; danh sách mặc định vẫn hiện; phiếu nháp mã 2 cũ lấy
hàng ra khỏi Lỗi bị chặn tới khi lưu lại.
"""
from decimal import Decimal

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import MAKER, make_doc, post, receipt
from nhan_hang_factory import assign_keeper, build_stock_env, grant, make_user
from test_kho_ba_cap_cr810 import _site, _subs, _system

D = Decimal
ALL_DOC = ("read", "create", "write", "delete", "approve", "cancel")


@pytest.fixture
def env(db, client_as):  # noqa: F811
    env = build_stock_env(db)
    (env.total, env.transit, env.transit_sub, env.port, env.port_sub, env.port_qc) = _system(db)
    env.admin = make_user(env, "quan_tri_kho")
    grant(env, env.admin, "warehouse", "all", ("read", "create", "write", "delete"))
    env.nm = _site(env, client_as)
    env.nms = _subs(env, env.nm["id"])
    #  Hàng lỗi sẵn ở kho con Lỗi NML.
    receipt(env, "10", "10", warehouse_id=env.nms["NM1"].id)
    doc = make_doc(env, 3, "PHAT_HIEN_LOI", [{"qty": "4", "to_brand_id": env.ida.id}], warehouse_id=env.nms["NM1"].id,
                   to_warehouse_id=env.nms["NML"].id, note="Móp")
    assert post(env, doc).posted
    return env


def _move(env, client, to="NM1"):
    return client.post("/api/stock/docs/internal-move", json={
        "company_id": env.company.id, "from_sub_id": env.nms["NML"].id, "to_sub_id": env.nms[to].id,
        "lines": [{"product_id": env.chai.id, "brand_id": env.ida.id, "qty": "3"}]})


def _keeper(env, name, actions=ALL_DOC):
    user = make_user(env, name)
    grant(env, user, "stock_doc", "own", actions)
    grant(env, user, "stock", "own", ("read",))
    assign_keeper(env, env.db.get(type(env.kho), env.nm["id"]), user.id)
    return user


def test_thu_kho_kho_do_lay_hang_ra_khoi_loi_loai_xu_ly_xong(env, client_as):  # noqa: F811
    from app.modules.stock.model import StockReason

    client = client_as(_keeper(env, "thu_kho"))
    res = _move(env, client)
    assert res.status_code == 201, res.text
    doc = res.json()["data"]["doc"]
    reason = env.db.get(StockReason, doc["reason_id"])
    assert (doc["transfer_kind"], doc["status"], reason.code) == (1, 2, "XU_LY_XONG")
    #  Danh sách mặc định (ẩn ghi nhận nội bộ) vẫn hiện phiếu *Xử lý xong*.
    ids = [r["id"] for r in client.get("/api/stock/docs").json()["data"]["items"]]
    assert doc["id"] in ids
    #  Lỗi sang Chờ kiểm: hàng mang tình trạng Chờ kiểm.
    res = client.post("/api/stock/docs/internal-move", json={
        "company_id": env.company.id, "from_sub_id": env.nms["NML"].id, "to_sub_id": env.nms["NMQ"].id,
        "lines": [{"product_id": env.chai.id, "brand_id": env.ida.id, "qty": "1"}]})
    assert res.status_code == 201, res.text


def test_chi_co_create_bi_403_cau_rieng(env, client_as):  # noqa: F811
    maker = _keeper(env, "nguoi_lap", ("read", "create", "write"))
    res = _move(env, client_as(maker))
    assert res.status_code == 403
    assert "lấy hàng ra khỏi kho Lỗi" in res.json()["error"]["message"]


def test_thu_kho_kho_khac_bi_403(env, client_as):  # noqa: F811
    from app.modules.catalog.model import Warehouse

    other = _site(env, client_as, code="TM", name="Kho thương mại", warehouse_type=3)
    user = make_user(env, "thu_kho_tm")
    grant(env, user, "stock_doc", "own", ALL_DOC)
    assign_keeper(env, env.db.get(Warehouse, other["id"]), user.id)
    assert _move(env, client_as(user)).status_code == 403


def test_ghi_nhan_van_cam_dua_vao_loi(env, client_as):  # noqa: F811
    client = client_as(_keeper(env, "thu_kho"))
    res = client.post("/api/stock/docs/internal-move", json={
        "company_id": env.company.id, "from_sub_id": env.nms["NM1"].id, "to_sub_id": env.nms["NML"].id,
        "lines": [{"product_id": env.chai.id, "brand_id": env.ida.id, "qty": "1"}]})
    assert res.status_code == 400 and "Đưa hàng vào kho con Lỗi" in res.text


def test_phieu_nhap_ma_2_cu_lay_ra_khoi_loi_bi_chan_toi_khi_luu_lai(env):
    from app.modules.stock import doc_service
    from app.modules.stock.model import StockDoc

    draft = make_doc(env, 3, "XU_LY_XONG", [{"qty": "1", "to_brand_id": env.ida.id}], warehouse_id=env.nms["NML"].id,
                     to_warehouse_id=env.nms["NM1"].id)
    assert int(draft.transfer_kind) == 0                    # lập tay từ Lỗi: phiếu chuyển thường, có bước xác nhận
    env.db.get(StockDoc, draft.id).transfer_kind = 2        # nháp mã 2 lưu trước khi đổi
    env.db.commit()
    result = post(env, draft)
    assert not result.posted and any(i.rule == 32 for i in result.errors)
    doc_service.update_doc(env.db, env.db.get(StockDoc, draft.id), {"note": "lưu lại"}, MAKER)
    env.db.commit()
    assert int(env.db.get(StockDoc, draft.id).transfer_kind) == 0
    assert post(env, draft).posted
