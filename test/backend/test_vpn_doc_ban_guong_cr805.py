"""duoc-CR-805 — đường ĐỌC bản gương VPN (`vpn/read_service.py`): ma trận quyền lọc đúng phạm vi, số đếm đúng.

Ma trận quyền lộ sang phòng / pháp nhân khác là lộ ai được vào máy chủ kế toán nào — chốt ở đây trên đúng hàm màn gọi.
"""
from app.core.vpn_codes import VpnLinkKind, VpnOrgKind
from app.modules.vpn import read_service
from app.modules.vpn.model import VpnAccess, VpnLink, VpnRemoteOrg, VpnRemoteUser, VpnServer


def _seed(db, world):
    server = VpnServer(name="MISA 1433", host="10.0.0.1", port=1433)
    db.add(server)
    db.flush()
    users = {}
    for key in ("a1", "a3", "b1"):
        u = VpnRemoteUser(remote_id=len(users) + 1, full_name=f"Người {key}", employee_code=key.upper(),
                          employee_id=world.emp[key], company_id=world.co["B" if key == "b1" else "A"])
        db.add(u)
        db.flush()
        users[key] = u
        db.add(VpnAccess(remote_user_id=u.id, server_id=server.id, is_allowed=True,
                         employee_id=u.employee_id, company_id=u.company_id))
    stray = VpnRemoteUser(remote_id=99, full_name="Chưa khớp", employee_id=0, company_id=0)
    db.add(stray)
    org = VpnRemoteOrg(kind=int(VpnOrgKind.DEPARTMENT), remote_id=5, name="Kế toán")
    db.add(org)
    db.flush()
    db.add(VpnLink(kind=int(VpnLinkKind.SERVER_ORG), left_id=server.id, right_id=org.id))
    db.commit()
    return server, users


def _names(matrix):
    return {row["full_name"] for row in matrix["items"]}


def test_truong_phong_chi_thay_nguoi_phong_minh_trong_ma_tran(db, world):
    _seed(db, world)
    actor = world.grant("a2", "vpn_access", scope="dept")
    matrix = read_service.access_matrix(db, actor.user, actor.profile(), search="", server_id=0, only_granted=False,
                                        offset=0, limit=50)
    #  a2 ở A.kt: chỉ thấy a1 (A.kt). a3 (A.mua), b1 (công ty B), người chưa khớp đều không lộ.
    assert matrix["total"] == 1 and _names(matrix) == {"Nhân sự a1"}


def test_pham_vi_all_thay_ca_nguoi_chua_khop_va_o_quyen_dung(db, world):
    server, users = _seed(db, world)
    actor = world.grant("a2", "vpn_access", scope="all")
    matrix = read_service.access_matrix(db, actor.user, actor.profile(), search="", server_id=0, only_granted=False,
                                        offset=0, limit=50)
    assert matrix["total"] == 4 and "Chưa khớp" in _names(matrix)
    row = next(r for r in matrix["items"] if r["remote_user_id"] == users["b1"].id)
    assert row["cells"][str(server.id)]["allowed"] is True
    granted = read_service.access_matrix(db, actor.user, actor.profile(), search="", server_id=server.id,
                                         only_granted=True, offset=0, limit=50)
    assert granted["total"] == 3   # người chưa khớp không có quyền nào


def test_danh_sach_may_chu_dem_nguoi_co_quyen_va_pham_vi(db, world):
    _seed(db, world)
    servers = read_service.list_servers(db)
    assert len(servers) == 1
    assert servers[0]["allowed_count"] == 3 and servers[0]["scopes"][0]["name"] == "Kế toán"


# ── Tab Người có quyền của trang máy chủ: phiên đang mở nằm trên dòng ─────

def _matrix(db, actor, server, **kw):
    params = {"search": "", "server_id": server.id, "only_granted": False, "offset": 0, "limit": 50, **kw}
    return read_service.access_matrix(db, actor.user, actor.profile(), **params)


def _sessions(matrix):
    return {r["full_name"]: r["session"] for r in matrix["items"]}


def test_dong_kem_phien_dang_mo_toi_may_do(db, world):
    server, users = _seed(db, world)
    _with_history(db, server, users["a1"])   # a1: một phiên đang mở + một phiên đã đóng
    actor = world.grant("a2", "vpn_access", scope="all")
    world.grant("a2", "vpn_session", scope="all")
    sessions = _sessions(_matrix(db, actor, server))
    assert sessions["Nhân sự a1"]["client_ip"] == "1.1.1.1"   # phiên đã đóng không tính
    assert sessions["Nhân sự b1"] is None


def test_thieu_quyen_doc_phien_thi_khong_lo_ai_dang_ket_noi(db, world):
    server, users = _seed(db, world)
    _with_history(db, server, users["a1"])
    actor = world.grant("a2", "vpn_access", scope="all")
    assert all(s is None for s in _sessions(_matrix(db, actor, server)).values())


def test_phien_ngoai_pham_vi_doc_phien_khong_hien(db, world):
    server, users = _seed(db, world)
    _with_history(db, server, users["a1"])
    _with_history(db, server, users["b1"])   # b1 ở công ty B cũng đang nối
    actor = world.grant("a2", "vpn_access", scope="all")
    world.grant("a2", "vpn_session", scope="dept")   # a2 chỉ được xem phiên của phòng mình (A.kt)
    sessions = _sessions(_matrix(db, actor, server))
    assert sessions["Nhân sự a1"] is not None and sessions["Nhân sự b1"] is None


def test_loc_dang_ket_noi_va_khong_ket_noi(db, world):
    server, users = _seed(db, world)
    _with_history(db, server, users["a1"])
    actor = world.grant("a2", "vpn_access", scope="all")
    world.grant("a2", "vpn_session", scope="all")
    assert _names(_matrix(db, actor, server, connected=True)) == {"Nhân sự a1"}
    assert _names(_matrix(db, actor, server, connected=False)) == {"Nhân sự a3", "Nhân sự b1"}
    assert _matrix(db, actor, server, connected=None)["total"] == 3


def test_loc_dang_ket_noi_khi_thieu_quyen_doc_phien_tra_rong(db, world):
    server, users = _seed(db, world)
    _with_history(db, server, users["a1"])
    actor = world.grant("a2", "vpn_access", scope="all")
    assert _matrix(db, actor, server, connected=True)["total"] == 0


def test_khong_truyen_may_chu_thi_khong_co_phien(db, world):
    server, users = _seed(db, world)
    _with_history(db, server, users["a1"])
    actor = world.grant("a2", "vpn_access", scope="all")
    world.grant("a2", "vpn_session", scope="all")
    matrix = read_service.access_matrix(db, actor.user, actor.profile(), search="", server_id=0, only_granted=False,
                                        offset=0, limit=50)
    assert all(r["session"] is None for r in matrix["items"])


# ── Chi tiết một nhân sự ────────────────────────────────────────────────────

def _with_history(db, server, user):
    from datetime import datetime

    from app.modules.vpn.model import VpnAppSession, VpnDevice, VpnSession
    db.add_all([
        VpnSession(remote_user_id=user.id, employee_id=user.employee_id, company_id=user.company_id, server_id=server.id,
                   status=1, connected_at=datetime(2026, 12, 7, 1, 0), client_ip="1.1.1.1", device_name="may-a"),
        VpnSession(remote_user_id=user.id, employee_id=user.employee_id, company_id=user.company_id, server_id=server.id,
                   status=2, connected_at=datetime(2026, 12, 6, 1, 0), client_ip="2.2.2.2", device_name="may-b"),
        VpnAppSession(remote_user_id=user.id, employee_id=user.employee_id, company_id=user.company_id, status=2,
                      logged_in_at=datetime(2026, 12, 7, 0, 59), client_ip="1.1.1.1", device_name="may-a"),
        VpnDevice(remote_user_id=user.id, employee_id=user.employee_id, company_id=user.company_id, device_name="may-a"),
    ])
    db.commit()


def test_chi_tiet_nhan_su_du_phan_va_gom_ip(db, world):
    from app.modules.vpn.read_service import person_detail
    server, users = _seed(db, world)
    _with_history(db, server, users["a1"])
    actor = world.actor("a2")
    for entity in ("vpn_access", "vpn_session", "vpn_device"):
        world.grant("a2", entity, scope="all")
    d = person_detail(db, actor.user, actor.profile(), users["a1"])
    assert [s["status"] for s in d["active_sessions"]] == [1]
    assert len(d["sessions"]) == 2 and len(d["app_sessions"]) == 1 and len(d["devices"]) == 1
    ips = {i["ip"]: i for i in d["ips"]}
    assert ips["1.1.1.1"]["count"] == 2 and ips["1.1.1.1"]["devices"] == ["may-a"]
    assert d["ips"][0]["ip"] == "1.1.1.1"   # mới nhất lên đầu


def test_chi_tiet_thieu_quyen_doc_phien_thiet_bi_thi_phan_do_rong(db, world):
    from app.modules.vpn.read_service import person_detail
    server, users = _seed(db, world)
    _with_history(db, server, users["a1"])
    actor = world.grant("a2", "vpn_access", scope="all")
    d = person_detail(db, actor.user, actor.profile(), users["a1"])
    assert d["sessions"] is None and d["devices"] is None and d["ips"] is None
    assert any(a["allowed"] for a in d["access"])


def test_chi_tiet_nguoi_ngoai_pham_vi_khong_lay_duoc_qua_id(db, world):
    from app.core.scoping import get_scoped
    _, users = _seed(db, world)
    actor = world.grant("a2", "vpn_access", scope="dept")
    assert get_scoped(db, VpnRemoteUser, "vpn_access", users["b1"].id, actor.user, actor.profile()) is None
    assert get_scoped(db, VpnRemoteUser, "vpn_access", users["a1"].id, actor.user, actor.profile()) is not None
