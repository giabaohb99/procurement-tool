"""bao-CR-810 (A1 giao 19/12/2026, plan 261219 mục 11) — sửa ngăn đi / ngăn đến của loại nhập xuất.

`PATCH /api/stock/reasons/{id}`: gác `warehouse.write`; chỉ nhận hai ô ngăn; loại phiếu nhập không có ngăn đi; ngăn đến chỉ ở
loại phiếu chuyển; ngăn đi trùng ngăn đến bị chặn; có nhật ký. Loại máy gọi đích danh (`BIN_LOCKED_REASONS`, phương án B) bị khóa:
400. `GET /api/stock/reasons` mở thêm cho `warehouse.read` và trả `bins_locked`. Bài canh: mã loại nào được gọi đích danh trong
`app/` thì phải nằm trong danh sách khóa.
"""
import re
from pathlib import Path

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
    locked = {r["code"] for r in res.json()["data"]["items"] if r["bins_locked"]}
    assert {"XUAT_HUY", "KIEM_DAT", "CHUYEN_KHO"} <= locked and "CHUYEN_TH" not in locked
    chuyen_th, xuat_xl, nhap_khac = _reason(env, "CHUYEN_TH"), _reason(env, "XUAT_XL_LOI"), _reason(env, "NHAP_KHAC")

    res = client.patch(f"/api/stock/reasons/{chuyen_th.id}", json={"from_sub_kind": 2, "to_sub_kind": 1})
    assert res.status_code == 200, res.text
    res = client.patch(f"/api/stock/reasons/{chuyen_th.id}", json={"from_sub_kind": 3})
    assert res.json()["data"]["from_sub_kind"] == 3 and res.json()["data"]["to_sub_kind"] == 1    # ô không gửi giữ nguyên
    logs = env.db.query(AuditLog).filter(AuditLog.entity == "stock_reason", AuditLog.entity_id == chuyen_th.id).all()
    assert len(logs) == 2 and "ngăn đi Chờ kiểm → Lỗi" in logs[-1].message

    assert client.patch(f"/api/stock/reasons/{chuyen_th.id}", json={"from_sub_kind": 1}).status_code == 400   # trùng ngăn đến
    assert client.patch(f"/api/stock/reasons/{xuat_xl.id}", json={"to_sub_kind": 1}).status_code == 400       # xuất không có ngăn đến
    assert client.patch(f"/api/stock/reasons/{nhap_khac.id}", json={"from_sub_kind": 1}).status_code == 400   # nhập không có ngăn đi
    res = client.patch(f"/api/stock/reasons/{xuat_xl.id}", json={"from_sub_kind": None})
    assert res.status_code == 200 and _reason(env, "XUAT_XL_LOI").from_sub_kind is None                   # để trống được
    assert client.patch(f"/api/stock/reasons/{xuat_xl.id}", json={"from_sub_kind": 6}).status_code == 422
    assert client.patch(f"/api/stock/reasons/{xuat_xl.id}", json={"name": "Đổi tên"}).status_code == 422
    assert client.patch("/api/stock/reasons/999999", json={"from_sub_kind": 1}).status_code == 404


def test_loai_he_thong_khoa_doi_ngan(env, client_as):  # noqa: F811
    client = _admin(env, client_as, "quan_ly_kho_khoa")
    for code in ("XUAT_HUY", "KIEM_DAT", "XUAT_TRA"):
        reason = _reason(env, code)
        before = (reason.from_sub_kind, reason.to_sub_kind)
        res = client.patch(f"/api/stock/reasons/{reason.id}", json={"from_sub_kind": None})
        assert res.status_code == 400 and "Loại hệ thống" in res.text, res.text
        reason = _reason(env, code)
        assert (reason.from_sub_kind, reason.to_sub_kind) == before


def test_sua_ngan_can_quyen_ghi_danh_muc_kho(env, client_as):  # noqa: F811
    reader = make_user(env, "chi_doc_kho")
    grant(env, reader, "warehouse", "all", ("read",))
    grant(env, reader, "stock_doc", "all", ("read", "write"))
    reason = _reason(env, "XUAT_XL_LOI")
    assert client_as(reader).patch(f"/api/stock/reasons/{reason.id}", json={"from_sub_kind": 1}).status_code == 403
    assert _reason(env, "XUAT_XL_LOI").from_sub_kind == 3


def test_canh_ma_goi_dich_danh_phai_nam_trong_danh_sach_khoa():
    """Mã loại nào xuất hiện thành chuỗi trong `app/` (ngoài hai bảng nạp sẵn của reason_seed) thì máy đang dựa vào nó: phải khóa."""
    from app.modules.stock import reason_seed

    app_dir = Path(reason_seed.__file__).resolve().parents[2]
    codes = {row[0] for row in reason_seed.SYSTEM_REASONS}
    pattern = re.compile(r'"(' + "|".join(sorted(codes, key=len, reverse=True)) + r')"')
    used: dict[str, str] = {}
    for path in app_dir.rglob("*.py"):
        if path.name == "reason_seed.py":
            continue
        for code in pattern.findall(path.read_text(encoding="utf-8")):
            used.setdefault(code, str(path.relative_to(app_dir)))
    #  Hằng `REASON_* = "..."` ở reason_seed cũng là gọi đích danh.
    seed_text = Path(reason_seed.__file__).read_text(encoding="utf-8")
    for code in re.findall(r'^REASON_[A-Z_]+ = "([A-Z_]+)"', seed_text, flags=re.M):
        used.setdefault(code, "reason_seed.py")
    missing = {code: where for code, where in used.items() if code not in reason_seed.BIN_LOCKED_REASONS}
    assert not missing, f"Mã loại được gọi đích danh mà chưa khóa đổi ngăn: {missing}"
    assert reason_seed.BIN_LOCKED_REASONS <= codes
