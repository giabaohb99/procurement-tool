"""bao-CR-810 (A1 giao 19/12/2026, plan 261219 mục 11) — sửa ngăn đi / ngăn đến của loại nhập xuất.

`PATCH /api/stock/reasons/{id}`: gác `warehouse.write`; chỉ nhận hai ô ngăn; loại phiếu nhập không có ngăn đi; ngăn đến chỉ ở
loại phiếu chuyển; ngăn đi trùng ngăn đến bị chặn; có nhật ký. `GET /api/stock/reasons` mở thêm cho `warehouse.read`.
"""
import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from nhan_hang_factory import build_stock_env, grant, make_user


@pytest.fixture
def env(db):
    return build_stock_env(db)


def _reason(env, code):
    from app.modules.stock.model import StockReason

    env.db.expire_all()
    return env.db.query(StockReason).filter(StockReason.code == code).one()


def _admin(env, client_as, name="quan_ly_danh_muc_kho"):  # noqa: F811
    user = make_user(env, name)
    grant(env, user, "warehouse", "all", ("read", "write"))
    return client_as(user)


def test_sua_ngan_luat_kiem_va_nhat_ky(env, client_as):  # noqa: F811
    from app.modules.audit.model import AuditLog

    client = _admin(env, client_as)
    res = client.get("/api/stock/reasons")
    assert res.status_code == 200, res.text                                # warehouse.read mở được danh sách
    kiem_dat, xuat_sx, nhap_mua = _reason(env, "KIEM_DAT"), _reason(env, "XUAT_SX"), _reason(env, "NHAP_MUA")

    res = client.patch(f"/api/stock/reasons/{kiem_dat.id}", json={"from_sub_kind": 3})
    assert res.status_code == 200, res.text
    assert res.json()["data"]["from_sub_kind"] == 3 and res.json()["data"]["to_sub_kind"] == 1    # ô không gửi giữ nguyên
    log = env.db.query(AuditLog).filter(AuditLog.entity == "stock_reason", AuditLog.entity_id == kiem_dat.id).one()
    assert "ngăn đi Chờ kiểm → Lỗi" in log.message

    assert client.patch(f"/api/stock/reasons/{kiem_dat.id}", json={"from_sub_kind": 1}).status_code == 400   # trùng ngăn đến
    assert client.patch(f"/api/stock/reasons/{xuat_sx.id}", json={"to_sub_kind": 3}).status_code == 400      # xuất không có ngăn đến
    assert client.patch(f"/api/stock/reasons/{nhap_mua.id}", json={"from_sub_kind": 1}).status_code == 400   # nhập không có ngăn đi
    res = client.patch(f"/api/stock/reasons/{xuat_sx.id}", json={"from_sub_kind": None})
    assert res.status_code == 200 and _reason(env, "XUAT_SX").from_sub_kind is None                       # để trống được
    assert client.patch(f"/api/stock/reasons/{xuat_sx.id}", json={"from_sub_kind": 6}).status_code == 422
    assert client.patch(f"/api/stock/reasons/{xuat_sx.id}", json={"name": "Đổi tên"}).status_code == 422
    assert client.patch("/api/stock/reasons/999999", json={"from_sub_kind": 1}).status_code == 404


def test_sua_ngan_can_quyen_ghi_danh_muc_kho(env, client_as):  # noqa: F811
    reader = make_user(env, "chi_doc_kho")
    grant(env, reader, "warehouse", "all", ("read",))
    grant(env, reader, "stock_doc", "all", ("read", "write"))
    reason = _reason(env, "XUAT_SX")
    assert client_as(reader).patch(f"/api/stock/reasons/{reason.id}", json={"from_sub_kind": 3}).status_code == 403
    assert _reason(env, "XUAT_SX").from_sub_kind == 1
