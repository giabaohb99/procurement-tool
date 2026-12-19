"""bao-CR-810 — phiếu kho chọn kho vật lý, loại nhập xuất quyết định ngăn đi và ngăn đến.

Plan `doc/erp/kho/plans/261219-o-chon-kho-theo-kho-vat-ly/plan.md` mục 5, 6, 7. Nhà máy NM dựng theo mẫu cũ (NM1 đến NM4 Dùng
được, NMQ Chờ kiểm, NML Lỗi, NMH Chờ hủy); kho thương mại TM theo mẫu mới (TM1, TML, TMH, không có Chờ kiểm); kho AG chỉ có ngăn
Dùng được. Phiếu gửi `warehouse_id` là kho vật lý, máy đặt ngăn.
"""
from decimal import Decimal

import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import MAKER, cancel, make_doc, post, receipt
from nhan_hang_factory import build_stock_env, grant, make_user
from test_kho_ba_cap_cr810 import _site, _system

D = Decimal
ISSUE, TRANSFER, ADJUSTMENT = 2, 3, 4
ALL_DOC = ("read", "create", "write", "delete", "approve", "cancel")


@pytest.fixture
def env(db, client_as):  # noqa: F811
    env = build_stock_env(db)
    (env.total, env.transit, env.transit_sub, env.port, env.port_sub, env.port_qc) = _system(db)
    env.admin = make_user(env, "quan_tri_kho")
    grant(env, env.admin, "warehouse", "all", ("read", "create", "write", "delete"))
    grant(env, env.admin, "stock", "all", ("read",))
    env.nm = _site(env, client_as)
    env.tm = _site(env, client_as, code="TM", name="Kho thương mại", warehouse_type=3)
    env.ag = _site(env, client_as, code="AG", name="Agrifuture", warehouse_type=1,
                   subs=[{"name": "Dùng được", "sub_kind": 1}])
    env.boss = make_user(env, "quan_ly_kho")
    grant(env, env.boss, "stock_doc", "all", ALL_DOC)
    grant(env, env.boss, "stock", "all", ("read",))
    return env


def _w(env, code):
    from app.modules.catalog.model import Warehouse

    return env.db.query(Warehouse).filter(Warehouse.code == code).one()


def _doc(env, doc_type, reason, *, site="nm", qty="2", **over):
    over.setdefault("warehouse_id", getattr(env, site)["id"])
    return make_doc(env, doc_type, reason, [{"qty": qty}], **over)


def _codes(env, doc):
    env.db.refresh(doc)
    get = lambda wid: _w_by_id(env, wid)  # noqa: E731
    return get(doc.warehouse_id), get(doc.to_warehouse_id), get(doc.dest_warehouse_id)


def _w_by_id(env, warehouse_id):
    from app.modules.catalog.model import Warehouse

    return env.db.get(Warehouse, warehouse_id).code if warehouse_id else None


def _update(env, doc, **values):
    from app.modules.stock import doc_service

    doc_service.update_doc(env.db, doc, values, MAKER)
    env.db.commit()
    return doc


def _qty(env, code):
    from sqlalchemy import func

    from app.modules.stock.model import StockBalance

    env.db.expire_all()
    return D(str(env.db.query(func.coalesce(func.sum(StockBalance.qty), 0))
                 .filter(StockBalance.warehouse_id == _w(env, code).id).scalar()))


# ── Bảng mục 5 ────────────────────────────────────────────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("reason, expected", [
    ("XUAT_SX", "NM1"), ("XUAT_TANG", "NM1"), ("XUAT_MAU", "NM1"), ("XUAT_CP", "NM1"), ("XUAT_BAN_NB", "NM1"),
    ("XUAT_BAN_GC", "NM1"), ("XUAT_PHOI", "NM1"), ("XUAT_XL_LOI", "NML"), ("XUAT_HUY", "NMH"),
    ("XUAT_TRA", "NM1"), ("XUAT_HAO", "NM1"), ("XUAT_KHAC", "NM1"),
])
def test_phieu_xuat_suy_ngan_di_theo_loai(env, reason, expected):
    assert _codes(env, _doc(env, ISSUE, reason)) == (expected, None, None)


@pytest.mark.parametrize("reason, source, expected, kind", [
    ("KIEM_DAT", None, ("NMQ", "NM1", None), 0),
    ("PHAT_HIEN_LOI", None, ("NM1", "NML", None), 2),
    ("XU_LY_XONG", None, ("NML", "NM1", None), 0),
    ("CHUYEN_HUY", None, ("NM1", "NMH", None), 2),
    ("CHUYEN_HUY", 3, ("NML", "NMH", None), 2),
])
def test_phieu_chuyen_trong_mot_kho_suy_ngan_di_ngan_den(env, reason, source, expected, kind):
    doc = _doc(env, TRANSFER, reason, source_sub_kind=source, note="Lý do")
    assert _codes(env, doc) == expected
    assert int(doc.transfer_kind) == kind


def test_seed_va_duong_loai_tra_hai_cot(env, client_as):  # noqa: F811
    from app.modules.stock.model import StockReason
    from app.modules.stock.reason_seed import ensure_stock_reasons

    res = client_as(env.boss).get("/api/stock/reasons")
    assert res.status_code == 200, res.text
    items = {r["code"]: (r["from_sub_kind"], r["to_sub_kind"]) for r in res.json()["data"]["items"]}
    assert items["XUAT_HUY"] == (5, None) and items["KIEM_DAT"] == (2, 1) and items["CHUYEN_HUY"] == (None, 5)
    assert items["XUAT_TRA"] == (None, None) and items["NHAP_MUA"] == (None, None)
    #  Seed chỉ chèn loại mới: quản trị đã sửa thì giữ.
    tra = env.db.query(StockReason).filter(StockReason.code == "XUAT_TRA").one()
    tra.from_sub_kind = 3
    env.db.commit()
    assert ensure_stock_reasons(env.db) == 0
    env.db.expire_all()
    assert env.db.query(StockReason.from_sub_kind).filter(StockReason.code == "XUAT_TRA").scalar() == 3


# ── Loại để trống ngăn đi: ô Lấy từ ───────────────────────────────────────────────────────────────────────────────────

def test_loai_trong_ngan_di_dung_ngan_nguoi_lap_chon(env):
    assert _codes(env, _doc(env, ISSUE, "XUAT_TRA", source_sub_kind=3))[0] == "NML"
    assert _codes(env, _doc(env, ADJUSTMENT, "DC_KIEM_KE", source_sub_kind=3))[0] == "NML"
    #  Loại đã gắn ngăn đi thì bỏ qua ô Lấy từ.
    assert _codes(env, _doc(env, ISSUE, "XUAT_SX", source_sub_kind=3))[0] == "NM1"


def test_kho_thieu_ngan_bao_dung_cau(env):
    from fastapi import HTTPException

    with pytest.raises(HTTPException) as exc:
        _doc(env, TRANSFER, "PHAT_HIEN_LOI", site="ag")
    assert exc.value.status_code == 400
    assert exc.value.detail == "Kho Agrifuture chưa có ngăn Lỗi; thêm ở Danh mục kho"
    env.db.rollback()
    with pytest.raises(HTTPException) as exc:
        _doc(env, TRANSFER, "KIEM_DAT", site="tm")
    assert exc.value.detail == "Kho thương mại chưa có ngăn Chờ kiểm; thêm ở Danh mục kho"
    env.db.rollback()


# ── Không ghi đè các đường đặt sẵn ngăn ───────────────────────────────────────────────────────────────────────────────

def test_khong_ghi_de_duong_dat_san_ngan(env):
    from app.modules.stock import doc_service

    def raw(**over):
        data = {"doc_type": ISSUE, "company_id": env.company.id, "warehouse_id": env.nm["id"],
                "reason_id": env.reasons["XUAT_SX"], "lines": [{"product_id": env.chai.id, "brand_id": env.ida.id, "qty": 1}]}
        data.update(over)
        doc = doc_service.create_doc(env.db, data, MAKER, from_receive=data.pop("from_receive", False))
        env.db.commit()
        return doc

    assert raw(is_auto=True).warehouse_id == env.nm["id"]                    # phiếu máy sinh
    assert raw(from_receive=True).warehouse_id == env.nm["id"]               # đường Nhận hàng
    internal = raw(doc_type=TRANSFER, transfer_kind=1, reason_id=env.reasons["XU_LY_XONG"], warehouse_id=_w(env, "NMQ").id,
                   to_warehouse_id=_w(env, "NM2").id)
    assert _codes(env, internal)[:2] == ("NMQ", "NM2")                       # ghi nhận nội bộ
    #  Chuyển hủy lập sẵn ngăn (đường scrap-draft): giữ ngăn đi NM2; sửa ghi chú cũng giữ.
    scrap = _doc(env, TRANSFER, "CHUYEN_HUY", warehouse_id=_w(env, "NM2").id, to_warehouse_id=_w(env, "NMH").id, note="Móp")
    assert _codes(env, scrap)[:2] == ("NM2", "NMH")
    _update(env, scrap, note="Móp nặng")
    assert _codes(env, scrap)[:2] == ("NM2", "NMH")


def test_doi_loai_thi_ngan_doi_theo(env):
    doc = _doc(env, ISSUE, "XUAT_SX")
    assert _codes(env, doc)[0] == "NM1"
    _update(env, doc, reason_id=env.reasons["XUAT_XL_LOI"])
    assert _codes(env, doc)[0] == "NML"
    _update(env, doc, reason_id=env.reasons["XUAT_TRA"])        # loại để trống: giữ ngăn đang lưu cùng kho vật lý
    assert _codes(env, doc)[0] == "NML"
    _update(env, doc, source_sub_kind=1)
    assert _codes(env, doc)[0] == "NM1"
    _update(env, doc, warehouse_id=env.nm["id"], source_sub_kind=3)
    assert _codes(env, doc)[0] == "NML"
    _update(env, doc, warehouse_id=env.tm["id"])                 # đổi kho vật lý: ngăn cũ khác kho, về Dùng được
    assert _codes(env, doc)[0] == "TM1"
    #  Phiếu chuyển đổi sang loại chuyển trong một kho: kho đến cũ bị thay bằng ngăn đến cùng kho.
    move = _doc(env, TRANSFER, "CHUYEN_KHO", dest_warehouse_id=env.tm["id"], to_warehouse_id=env.tm["id"])
    assert _codes(env, move) == ("NM1", "VANCHUYEN1", "TM")
    _update(env, move, reason_id=env.reasons["PHAT_HIEN_LOI"], to_warehouse_id=None, dest_warehouse_id=None, note="Vỡ")
    assert _codes(env, move) == ("NM1", "NML", None)
    assert int(move.transfer_kind) == 2


def test_phieu_cu_lech_ngan_canh_bao_khong_chan(env):
    receipt(env, 5, "10", warehouse_id=_w(env, "NML").id, line={"condition": 2})
    doc = _doc(env, ISSUE, "XUAT_CP", warehouse_id=_w(env, "NML").id)      # gọi thẳng với một ngăn: máy không suy
    assert _codes(env, doc)[0] == "NML"
    result = post(env, doc)
    assert result.posted
    assert [w.rule for w in result.warnings if w.rule == 40] == [40]


# ── Chuyển, xác nhận, hủy ─────────────────────────────────────────────────────────────────────────────────────────────

def test_phat_hien_loi_bat_ghi_chu_xac_nhan_tru_dung_ngan_va_huy(env):
    receipt(env, 10, "10", warehouse_id=_w(env, "NM1").id)
    doc = _doc(env, TRANSFER, "PHAT_HIEN_LOI", qty="4")
    assert int(doc.transfer_kind) == 2
    blocked = post(env, doc)
    assert not blocked.posted and any(i.rule == 32 for i in blocked.errors)
    _update(env, doc, note="Nứt chai")
    assert post(env, doc).posted
    assert (_qty(env, "NM1"), _qty(env, "NML")) == (D(6), D(4))
    assert cancel(env, doc).posted
    assert (_qty(env, "NM1"), _qty(env, "NML")) == (D(10), D(0))


def test_chuyen_kho_khac_hai_buoc_kho_cang_mot_buoc(env):
    doc = _doc(env, TRANSFER, "CHUYEN_KHO", dest_warehouse_id=env.tm["id"], to_warehouse_id=env.tm["id"])
    assert _codes(env, doc) == ("NM1", "VANCHUYEN1", "TM")
    assert int(doc.transfer_kind) == 3
    #  Lấy từ Lỗi sang kho khác: vẫn hai bước.
    defect = _doc(env, TRANSFER, "CHUYEN_KHO", source_sub_kind=3, dest_warehouse_id=env.tm["id"], to_warehouse_id=env.tm["id"])
    assert _codes(env, defect) == ("NML", "VANCHUYEN1", "TM")
    port = _doc(env, TRANSFER, "CHUYEN_KHO", warehouse_id=env.port.id, dest_warehouse_id=env.nm["id"],
                to_warehouse_id=env.nm["id"])
    assert _codes(env, port) == ("KHOCANG1", "NM1", None)
    assert int(port.transfer_kind) == 0


def test_xuat_huy_o_kho_vat_ly_lay_ngan_cho_huy_qua_luat_35(env):
    receipt(env, 10, "10", warehouse_id=_w(env, "NM1").id)
    into = _doc(env, TRANSFER, "CHUYEN_HUY", qty="3", note="Hết hạn")
    assert _codes(env, into) == ("NM1", "NMH", None)
    assert post(env, into).posted
    scrap = _doc(env, ISSUE, "XUAT_HUY", qty="3")
    assert _codes(env, scrap)[0] == "NMH"
    result = post(env, scrap)
    assert result.posted, [i.message for i in result.errors]
    assert not any(i.rule in (35, 40) for i in result.errors + result.warnings)
    assert (_qty(env, "NM1"), _qty(env, "NMH")) == (D(7), D(0))
    assert cancel(env, scrap).posted
    assert _qty(env, "NMH") == D(3)


# ── Đường API ─────────────────────────────────────────────────────────────────────────────────────────────────────────

def test_duong_api_nhan_source_sub_kind_tra_kho_vat_ly(env, client_as):  # noqa: F811
    client = client_as(env.boss)
    body = {"doc_type": ISSUE, "company_id": env.company.id, "warehouse_id": env.nm["id"], "reason_id": env.reasons["XUAT_TRA"],
            "source_sub_kind": 3, "lines": [{"product_id": env.chai.id, "brand_id": env.ida.id, "qty": "1"}]}
    res = client.post("/api/stock/docs", json=body)
    assert res.status_code == 201, res.text
    data = res.json()["data"]
    assert (data["warehouse_id"], data["warehouse_site_id"], data["warehouse_kind"]) == (_w(env, "NML").id, env.nm["id"], 3)
    patch = client.patch(f"/api/stock/docs/{data['id']}", json={"warehouse_id": env.nm["id"], "source_sub_kind": 1})
    assert patch.status_code == 200, patch.text
    assert patch.json()["data"]["warehouse_id"] == _w(env, "NM1").id
    assert client.patch(f"/api/stock/docs/{data['id']}", json={"source_sub_kind": 9}).status_code == 422
    #  Loại chuyển trong một kho: không gửi kho đến, máy đặt.
    move = client.post("/api/stock/docs", json={**body, "doc_type": TRANSFER, "reason_id": env.reasons["KIEM_DAT"],
                                                "source_sub_kind": None, "to_warehouse_id": None, "dest_warehouse_id": None})
    assert move.status_code == 201, move.text
    out = move.json()["data"]
    assert (out["warehouse_id"], out["to_warehouse_id"], out["to_warehouse_site_id"]) == (
        _w(env, "NMQ").id, _w(env, "NM1").id, env.nm["id"])
