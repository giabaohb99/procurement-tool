"""duoc-CR-805 — trang Tổng quan Kế toán (`vpn/overview_service.get_overview`).

Hai cách sai âm thầm của trang tổng quan: hiện khối của khóa người xem không có quyền (lộ số), và đếm vượt phạm vi
(trưởng phòng thấy số người có quyền của cả công ty).
"""
from datetime import datetime, timedelta

from app.core.vpn_codes import VpnActiveStatus, VpnAppSessionStatus, VpnSessionStatus, VpnSyncState
from app.modules.vpn.model import VpnAccess, VpnAppSession, VpnDevice, VpnRemoteUser, VpnServer, VpnSession
from app.modules.vpn.overview_service import get_overview


def _seed(db, world):
    misa, old = VpnServer(name="MISA 1433"), VpnServer(name="Cũ", status=int(VpnActiveStatus.INACTIVE))
    db.add_all([misa, old])
    db.flush()
    users = {}
    for i, key in enumerate(("a1", "b1"), start=1):
        u = VpnRemoteUser(remote_id=i, full_name=f"Người {key}", employee_id=world.emp[key],
                          company_id=world.co["B" if key == "b1" else "A"])
        db.add(u)
        db.flush()
        users[key] = u
        snap = {"remote_user_id": u.id, "employee_id": u.employee_id, "company_id": u.company_id}
        db.add_all([
            VpnAccess(**snap, server_id=misa.id, is_allowed=True,
                      sync_state=int(VpnSyncState.PENDING_PUSH if key == "a1" else VpnSyncState.SYNCED)),
            VpnDevice(**snap, device_name=f"may-{key}"),
            VpnSession(**snap, server_id=misa.id, status=int(VpnSessionStatus.ACTIVE),
                       connected_at=datetime.utcnow() - timedelta(minutes=5), client_ip="1.1.1.1"),
            VpnAppSession(**snap, status=int(VpnAppSessionStatus.ACTIVE), logged_in_at=datetime.utcnow()),
        ])
    db.commit()
    return users


def test_chi_co_khoi_cua_khoa_duoc_doc(db, world):
    _seed(db, world)
    actor = world.grant("a2", "vpn_session", scope="all")
    data = get_overview(db, actor.user, actor.profile())
    #  Không có quyền đọc máy chủ / quyền kết nối / thiết bị thì không có cả khóa — không phải số 0.
    assert set(data) == {"mode", "app", "sessions"} and data["mode"] == "admin"
    assert data["sessions"]["active_count"] == 2 and data["sessions"]["app_online"] == 2
    assert data["sessions"]["logins_today"] == 2 and data["sessions"]["active"][0]["server_name"] == "MISA 1433"


def test_pham_vi_cong_ty_chi_dem_nguoi_cung_cong_ty(db, world):
    users = _seed(db, world)
    actor = world.grant("a2", "vpn_access", scope="company")
    for entity in ("vpn_server", "vpn_device", "vpn_session"):
        actor = world.grant("a2", entity, scope="company")
    data = get_overview(db, actor.user, actor.profile())
    assert data["servers"] == {"total": 2, "active": 1}   # danh mục máy chủ không lọc phạm vi
    assert data["access"] == {"people": 1, "grants": 1, "pending": 1, "rejected": 0}
    assert data["devices"] == {"total": 1}
    assert [r["person"]["remote_user_id"] for r in data["sessions"]["active"]] == [users["a1"].id]
    assert data["sync"]["two_way"] in (True, False) and "last_received_at" in data["sync"]


def test_nhan_vien_pham_vi_cua_minh_chi_thay_cua_minh_va_link_tai_app(db, world, monkeypatch):
    from app.core.config import settings
    users = _seed(db, world)
    monkeypatch.setattr(settings, "SYNC_WEBVPN_API_BASE", "https://apivpn.test/", raising=False)
    monkeypatch.setattr(settings, "WEBVPN_APP_DOWNLOAD_URL", "", raising=False)
    actor = world.grant("a1", "vpn_access", scope="own")
    actor = world.grant("a1", "vpn_session", scope="own")
    data = get_overview(db, actor.user, actor.profile())
    #  Không lộ số của cả công ty: chỉ khối của chính mình + cụm tải app.
    assert set(data) == {"mode", "me", "app"} and data["mode"] == "personal"
    assert data["me"]["person"]["remote_user_id"] == users["a1"].id
    assert [a["server_name"] for a in data["me"]["access"]] == ["MISA 1433"]   # máy "Cũ" không có quyền thì bỏ
    assert len(data["me"]["active_sessions"]) == 1 and data["me"]["devices"] is None   # không đọc thiết bị
    assert data["app"]["download_url"] == "https://apivpn.test/app-install/download"


def test_nhan_vien_chua_co_tai_khoan_webvpn_van_co_link_tai(db, world, monkeypatch):
    from app.core.config import settings
    _seed(db, world)
    monkeypatch.setattr(settings, "WEBVPN_APP_DOWNLOAD_URL", "https://ketoan.test/download", raising=False)
    actor = world.grant("a2", "vpn_session", scope="own")
    data = get_overview(db, actor.user, actor.profile())
    assert data["mode"] == "personal" and data["me"] is None
    assert data["app"]["download_url"] == "https://ketoan.test/download"


def test_co_mot_vai_tro_rong_hon_cua_minh_la_xem_quan_tri(db, world):
    _seed(db, world)
    actor = world.grant("a1", "vpn_access", scope="own")
    actor = world.grant("a1", "vpn_session", scope="company")
    data = get_overview(db, actor.user, actor.profile())
    assert data["mode"] == "admin" and "sessions" in data and "me" not in data
