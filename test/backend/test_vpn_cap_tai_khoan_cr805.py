"""duoc-CR-805 (08/12/2026) — cấp tài khoản app VPN cho nhân sự ERP (`vpn/account_service.py`, lệnh `user.create`).

Giả câu trả lời của webvpn bằng cách thay `httpx.post`. Mỗi ca là một cách sai âm thầm: gửi id công ty / phòng ban của ERP
thay vì id webvpn, cấp trùng cho người đã có tài khoản, cấp cho nhân sự ngoài phạm vi xem, gửi lệnh mà hồ sơ thiếu email
rồi để webvpn báo lỗi khó hiểu, webvpn từ chối mà ERP báo thành công.
"""
import json

import httpx
import pytest

from app.core.config import settings
from app.core.vpn_codes import VpnOrgKind
from app.modules.employee.model import Employee
from app.modules.vpn import account_service, command_client
from app.modules.vpn.account_service import VpnAccountInvalid
from app.modules.vpn.command_client import VpnOneWay, VpnRejected, VpnUnavailable
from app.modules.vpn.model import VpnRemoteOrg, VpnRemoteUser
from app.modules.vpn.write_service import VpnWriteNotFound


@pytest.fixture
def two_way(monkeypatch):
    for key, value in {"SYNC_WEBVPN_ENABLED": True, "SYNC_WEBVPN_SECRET": "k", "SYNC_WEBVPN_TWO_WAY": True,
                       "SYNC_WEBVPN_API_BASE": "http://webvpn.test"}.items():
        monkeypatch.setattr(settings, key, value, raising=False)


@pytest.fixture
def orgs(db, world):
    """Công ty A + phòng A.kt đã có bên webvpn (id webvpn 11 / 21); phòng A.mua thì chưa."""
    db.add_all([
        VpnRemoteOrg(remote_id=11, kind=int(VpnOrgKind.COMPANY), name="A", erp_id=world.co["A"]),
        VpnRemoteOrg(remote_id=21, kind=int(VpnOrgKind.DEPARTMENT), name="KT", erp_id=world.dept["A.kt"]),
    ])
    for key in ("a1", "a3", "b1"):
        emp = db.get(Employee, world.emp[key])
        emp.email, emp.phone = f"{key}@dego.vn", "0901 234 567 890 123 456"
    db.commit()


def _answer(monkeypatch, make_result, sent: list):
    def fake_post(url, content, headers, timeout):
        body = json.loads(content)
        sent.extend(body["commands"])
        return httpx.Response(200, json={"results": [make_result(c) for c in body["commands"]]})
    monkeypatch.setattr(command_client.httpx, "post", fake_post)


def _actor(world, scope="all"):
    actor = world.grant("a2", "vpn_access", scope="all", actions=("read", "create"))
    actor.grant("employee", scope=scope, actions=("read",))
    return actor


def test_cap_tai_khoan_gui_ma_nv_va_id_to_chuc_ben_webvpn(db, world, orgs, two_way, monkeypatch):
    sent = []
    _answer(monkeypatch, lambda c: {"command_id": c["command_id"], "status": "applied", "user_id": 77}, sent)
    actor = _actor(world)
    assert account_service.create_account(db, actor.user, actor.profile(), world.emp["a1"]) == 77
    assert sent[0]["type"] == "user.create"
    #  Id công ty / phòng ban là id BÊN WEBVPN (11 / 21), không phải id ERP; số điện thoại cắt về trần 20 của webvpn.
    assert sent[0]["data"] == {"employee_code": "A1", "full_name": "Nhân sự a1", "email": "a1@dego.vn",
                               "company_ids": [11], "department_ids": [21], "phone": "0901 234 567 890 123"}


@pytest.mark.parametrize("prepare, reason", [
    (lambda db, w: setattr(db.get(Employee, w.emp["a1"]), "email", "  "), "Hồ sơ chưa có email"),
    (lambda db, w: db.add(VpnRemoteUser(remote_id=5, employee_code="a1", full_name="cũ")), "Đã có tài khoản VPN"),
    (lambda db, w: db.add(VpnRemoteUser(remote_id=5, email="A1@DEGO.VN", full_name="cũ")), "Đã có tài khoản VPN"),
    (lambda db, w: setattr(db.get(Employee, w.emp["a1"]), "department_id", w.dept["A.mua"]),
     "Phòng ban của nhân sự chưa có bên webvpn"),
    (lambda db, w: setattr(db.get(Employee, w.emp["a1"]), "company_id", 0), "Công ty của nhân sự chưa có bên webvpn"),
])
def test_ho_so_chua_du_thi_chan_truoc_khong_gui_lenh(db, world, orgs, two_way, monkeypatch, prepare, reason):
    prepare(db, world)
    db.commit()
    _answer(monkeypatch, lambda c: pytest.fail("không được gửi"), [])
    actor = _actor(world)
    with pytest.raises(VpnAccountInvalid) as exc:
        account_service.create_account(db, actor.user, actor.profile(), world.emp["a1"])
    assert exc.value.message == reason


def test_nhan_su_ngoai_pham_vi_xem_thi_404_va_khong_co_trong_danh_sach(db, world, orgs, two_way, monkeypatch):
    _answer(monkeypatch, lambda c: pytest.fail("không được gửi"), [])
    actor = _actor(world, scope="company")   # a2 thuộc công ty A
    with pytest.raises(VpnWriteNotFound):
        account_service.create_account(db, actor.user, actor.profile(), world.emp["b1"])
    rows = {r["code"]: r for r in account_service.list_candidates(db, actor.user, actor.profile())}
    assert "B1" not in rows
    assert rows["A1"]["blocker"] == ""
    assert rows["A3"]["blocker"] == "Phòng ban của nhân sự chưa có bên webvpn"
    assert rows["A2"]["blocker"] == "Hồ sơ chưa có email"


def test_webvpn_tu_choi_mot_chieu_va_webvpn_tat(db, world, orgs, two_way, monkeypatch):
    actor = _actor(world)
    _answer(monkeypatch, lambda c: {"command_id": c["command_id"], "status": "rejected",
                                    "message": "Email đã tồn tại", "code": "conflict"}, [])
    with pytest.raises(VpnRejected) as exc:
        account_service.create_account(db, actor.user, actor.profile(), world.emp["a1"])
    assert exc.value.code == "conflict"

    def down(*_a, **_kw):
        raise httpx.ConnectError("webvpn tắt")
    monkeypatch.setattr(command_client.httpx, "post", down)
    with pytest.raises(VpnUnavailable):
        account_service.create_account(db, actor.user, actor.profile(), world.emp["a1"])

    monkeypatch.setattr(settings, "SYNC_WEBVPN_TWO_WAY", False, raising=False)
    with pytest.raises(VpnOneWay):
        account_service.create_account(db, actor.user, actor.profile(), world.emp["a1"])
