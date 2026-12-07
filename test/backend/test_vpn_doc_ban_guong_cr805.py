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
