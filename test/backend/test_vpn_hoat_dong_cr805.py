"""duoc-CR-805 — màn Hoạt động (`vpn/activity_service.list_activity`): gộp kết nối + đăng nhập / đăng xuất app của MỌI người.

Mỗi ca là một cách dòng thời gian sai âm thầm: lộ hoạt động người ngoài phạm vi (kể cả qua ô lọc), lệch ngày vì giờ UTC,
phân trang cắt sai chỗ khi gộp hai bảng, lọc máy chủ mà vẫn lẫn dòng đăng nhập app.
"""
from datetime import date, datetime

from app.core.vpn_codes import VpnLogoutReason, VpnSessionStatus
from app.modules.vpn.activity_service import list_activity
from app.modules.vpn.model import VpnAppSession, VpnRemoteUser, VpnServer, VpnSession


def _seed(db, world):
    misa, fast = VpnServer(name="MISA 1433", port=1433), VpnServer(name="FAST", port=1500)
    db.add_all([misa, fast])
    db.flush()
    users = {}
    for i, key in enumerate(("a1", "b1"), start=1):
        u = VpnRemoteUser(remote_id=i, full_name=f"Người {key}", employee_id=world.emp[key],
                          company_id=world.co["B" if key == "b1" else "A"])
        db.add(u)
        db.flush()
        users[key] = u

    def snap(u):
        return {"remote_user_id": u.id, "employee_id": u.employee_id, "company_id": u.company_id}

    a1, b1 = users["a1"], users["b1"]
    db.add_all([
        #  Giờ UTC. 17:30 UTC ngày 04/12 = 00:30 ngày 05/12 giờ Việt Nam.
        VpnSession(**snap(a1), server_id=misa.id, status=int(VpnSessionStatus.ENDED),
                   connected_at=datetime(2026, 12, 4, 17, 30), duration_seconds=3300, client_ip="1.1.1.1"),
        VpnSession(**snap(a1), server_id=fast.id, status=int(VpnSessionStatus.ACTIVE),
                   connected_at=datetime(2026, 12, 5, 3, 0), client_ip="1.1.1.1"),
        VpnAppSession(**snap(a1), logged_in_at=datetime(2026, 12, 5, 1, 0),
                      logged_out_at=datetime(2026, 12, 5, 2, 0), logout_reason=int(VpnLogoutReason.LOST_CONNECTION)),
        VpnAppSession(**snap(b1), logged_in_at=datetime(2026, 12, 5, 4, 0)),
    ])
    db.commit()
    return misa, users


def _run(db, actor, **kw):
    args = {"remote_user_id": 0, "server_id": 0, "date_from": None, "date_to": None, "offset": 0, "limit": 50}
    return list_activity(db, actor.user, actor.profile(), **{**args, **kw})


def test_gop_moi_loai_su_kien_moi_nhat_truoc(db, world):
    _seed(db, world)
    data = _run(db, world.grant("a2", "vpn_session", scope="all"))
    assert data["total"] == 5   # 2 kết nối + 2 đăng nhập + 1 đăng xuất (phiên app còn mở không có dòng đăng xuất)
    assert [i["kind"] for i in data["items"]] == ["login", "connect", "logout", "login", "connect"]
    logout = data["items"][2]
    assert logout["logout_reason"] == int(VpnLogoutReason.LOST_CONNECTION) and logout["person"]["full_name"]
    assert data["items"][-1]["server_name"] == "MISA 1433" and data["items"][-1]["duration_seconds"] == 3300


def test_pham_vi_cong_ty_khong_lo_hoat_dong_ca_o_loc(db, world):
    _, users = _seed(db, world)
    data = _run(db, world.grant("a2", "vpn_session", scope="company"))
    #  b1 ở công ty B: không có dòng nào, và tên cũng không lọt vào ô lọc Nhân sự.
    assert data["total"] == 4
    assert {i["person"]["remote_user_id"] for i in data["items"]} == {users["a1"].id}
    assert [p["id"] for p in data["filters"]["people"]] == [users["a1"].id]


def test_loc_may_chu_bo_su_kien_app(db, world):
    misa, _ = _seed(db, world)
    data = _run(db, world.grant("a2", "vpn_session", scope="all"), server_id=misa.id)
    assert data["total"] == 1 and data["items"][0]["kind"] == "connect"


def test_khoang_ngay_tinh_theo_gio_viet_nam(db, world):
    _seed(db, world)
    actor = world.grant("a2", "vpn_session", scope="all")
    #  Phiên 17:30 UTC ngày 04/12 là 00:30 ngày 05/12 ở Việt Nam → thuộc ngày 05, không thuộc ngày 04.
    assert _run(db, actor, date_from=date(2026, 12, 4), date_to=date(2026, 12, 4))["total"] == 0
    assert _run(db, actor, date_from=date(2026, 12, 5), date_to=date(2026, 12, 5))["total"] == 5


def test_phan_trang_tren_dong_da_gop(db, world):
    _seed(db, world)
    actor = world.grant("a2", "vpn_session", scope="all")
    first, second = _run(db, actor, limit=3), _run(db, actor, offset=3, limit=3)
    keys = [i["key"] for i in first["items"]] + [i["key"] for i in second["items"]]
    assert first["total"] == 5 and len(keys) == 5 and len(set(keys)) == 5


def test_loc_theo_nguoi(db, world):
    _, users = _seed(db, world)
    data = _run(db, world.grant("a2", "vpn_session", scope="all"), remote_user_id=users["b1"].id)
    assert data["total"] == 1 and data["items"][0]["kind"] == "login"
