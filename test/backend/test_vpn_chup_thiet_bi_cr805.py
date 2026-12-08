"""duoc-CR-805 (08/12/2026) — màn Thiết bị đọc ẢNH CHỤP NetBird trong ERP (`tab_vpn_peer`), không còn phụ thuộc webvpn sống.

Mỗi ca là một cách hỏng âm thầm: webvpn chập chờn một lần mà ERP xóa trắng danh sách; máy đã gỡ khỏi NetBird vẫn nằm lì
trong bảng; một giá trị dài bất thường từ NetBird làm hỏng cả lượt chụp; lượt nền chết vì webvpn tắt.
"""
import httpx

from app.core.config import settings
from app.modules.vpn import peer_service
from app.modules.vpn.peer_snapshot_model import VpnPeerSnapshot

import pytest


@pytest.fixture
def webvpn(monkeypatch):
    for key, value in {"SYNC_WEBVPN_ENABLED": True, "SYNC_WEBVPN_SECRET": "k",
                       "SYNC_WEBVPN_API_BASE": "http://webvpn.test"}.items():
        monkeypatch.setattr(settings, key, value, raising=False)

    def answer(peers=None, fail=False):
        def fake_get(url, headers, timeout):
            if fail:
                raise httpx.ConnectError("webvpn tắt")
            return httpx.Response(200, json={"peers": peers})
        monkeypatch.setattr(peer_service.httpx, "get", fake_get)
    return answer


PEER_A = {"id": "pA", "name": "DegoMarketing", "ip": "100.85.27.15", "connected": True, "os": "Windows 11",
          "version": "0.74.7", "last_seen": "2026-12-08T01:35:21Z", "is_server": False}
PEER_S = {"id": "pS", "name": "TuriniPC", "ip": "100.85.220.34", "connected": True, "is_server": True}


def test_chup_lai_thay_toan_bo_may_da_go_khoi_netbird_bi_bo(db, webvpn):
    webvpn([PEER_A, PEER_S])
    assert peer_service.capture_peers(db) == 2
    webvpn([{**PEER_A, "connected": False}])           # TuriniPC đã gỡ khỏi NetBird
    data = peer_service.get_peer_list(db)
    assert data["live"] is True and [p["id"] for p in data["items"]] == ["pA"]
    assert data["items"][0]["connected"] is False and data["items"][0]["last_seen"] == "2026-12-08T01:35:21Z"
    assert db.query(VpnPeerSnapshot).count() == 1


def test_webvpn_tat_thi_giu_lan_chup_cu_va_bao_live_false(db, webvpn):
    webvpn([PEER_A, PEER_S])
    peer_service.capture_peers(db)
    webvpn(fail=True)
    data = peer_service.get_peer_list(db)
    #  Lỗi cũ có thể mắc: xóa trắng bảng vì một lần mạng chập chờn — người xem tưởng công ty không còn máy nào.
    assert data["live"] is False and "webvpn tắt" in data["error"]
    assert sorted(p["name"] for p in data["items"]) == ["DegoMarketing", "TuriniPC"]
    assert data["captured_at"].endswith("Z")


def test_gia_tri_qua_dai_bi_cat_khong_hong_ca_luot_va_peer_trung_chi_mot_dong(db, webvpn):
    webvpn([{**PEER_A, "name": "x" * 600, "os": "y" * 300}, PEER_A, {"name": "khong co id"}])
    assert peer_service.capture_peers(db) == 1
    row = db.query(VpnPeerSnapshot).one()
    assert len(row.os) == 100 and row.connected is True


def test_luot_nen_khong_nem_loi_khi_webvpn_tat(db, webvpn, monkeypatch):
    webvpn(fail=True)
    monkeypatch.setattr("app.core.database.SessionLocal", lambda: db)
    peer_service.capture_in_background()   # không ném
    assert db.query(VpnPeerSnapshot).count() == 0


# ── Thiết bị đã đăng nhập ở trang chi tiết nhân sự (08/12/2026) ────────────────

def test_thiet_bi_da_dang_nhap_gom_theo_may_va_ghep_anh_chup(db, webvpn):
    from datetime import datetime
    from types import SimpleNamespace as NS

    from app.modules.vpn.login_devices import load_peer_index, summarize_login_devices
    from app.modules.vpn.read_service import utc_text
    webvpn([PEER_A])
    peer_service.capture_peers(db)
    app = [NS(device_name="degomarketing.netbird.selfhosted", logged_in_at=datetime(2026, 12, 8, 1, 50), client_ip="1.1.1.1"),
           NS(device_name="DEGOMARKETING.netbird.selfhosted", logged_in_at=datetime(2026, 11, 27, 9), client_ip="2.2.2.2"),
           NS(device_name="may-cu.netbird.selfhosted", logged_in_at=datetime(2026, 11, 1), client_ip="3.3.3.3"),
           NS(device_name="", logged_in_at=datetime(2026, 12, 1), client_ip="9.9.9.9")]
    sess = [NS(device_name="degomarketing.netbird.selfhosted", connected_at=datetime(2026, 12, 8, 2), client_ip="1.1.1.1")]
    rows = summarize_login_devices(sess, app, load_peer_index(db), utc_text)
    #  Hai cách viết hoa của cùng một máy là MỘT máy; dòng không tên máy bị bỏ; máy mới dùng nhất đứng đầu.
    assert [r["name"] for r in rows] == ["DegoMarketing", "may-cu"]
    first, old = rows
    assert first["logins"] == 2 and first["ips"] == ["1.1.1.1", "2.2.2.2"] and first["last_seen"] == "2026-12-08T02:00:00Z"
    assert (first["os"], first["online"], first["virtual_ip"]) == ("Windows 11", True, "100.85.27.15")
    #  Máy không còn trên NetBird: không đoán Offline.
    assert old["online"] is None and old["os"] == ""


# ── Giám sát truy cập gom theo người (08/12/2026) ─────────────────────────────

def test_giam_sat_gom_theo_nguoi_dang_mo_app_va_noi_nhieu_may(db, world):
    from datetime import datetime

    from app.core.vpn_codes import VpnAppSessionStatus, VpnSessionStatus
    from app.modules.vpn.model import VpnAppSession, VpnRemoteUser, VpnServer, VpnSession
    from app.modules.vpn.online_service import online_people
    a = VpnRemoteUser(remote_id=1, full_name="A", employee_id=world.emp["a1"], company_id=world.co["A"])
    b = VpnRemoteUser(remote_id=2, full_name="B", employee_id=world.emp["a3"], company_id=world.co["A"])
    s1, s2, s3 = (VpnServer(remote_id=i, name=f"MISA {i}") for i in (1433, 1444, 1455))
    db.add_all([a, b, s1, s2, s3])
    db.flush()
    db.add_all([
        VpnAppSession(remote_id=10, remote_user_id=a.id, employee_id=a.employee_id, company_id=a.company_id,
                      device_name="degomarketing.netbird.selfhosted", client_ip="1.1.1.1",
                      status=int(VpnAppSessionStatus.ACTIVE), logged_in_at=datetime(2026, 12, 8, 1, 50)),
        *[VpnSession(remote_id=20 + i, remote_user_id=a.id, employee_id=a.employee_id, company_id=a.company_id,
                     server_id=sv.id, status=int(VpnSessionStatus.ACTIVE), connected_at=datetime(2026, 12, 8, 1, 51),
                     device_name="degomarketing.netbird.selfhosted", client_ip="1.1.1.1")
          for i, sv in enumerate((s3, s1, s2))],
        #  B chỉ mở app, chưa nối máy nào — vẫn là người đang online.
        VpnAppSession(remote_id=11, remote_user_id=b.id, employee_id=b.employee_id, company_id=b.company_id,
                      device_name="desktop-x.netbird.selfhosted", client_ip="2.2.2.2",
                      status=int(VpnAppSessionStatus.ACTIVE), logged_in_at=datetime(2026, 12, 8, 1, 0)),
        #  Phiên đã đóng không được tính.
        VpnSession(remote_id=30, remote_user_id=b.id, employee_id=b.employee_id, company_id=b.company_id,
                   server_id=s1.id, status=int(VpnSessionStatus.ENDED), connected_at=datetime(2026, 12, 7)),
    ])
    db.commit()
    boss = world.grant("a2", "vpn_session", scope="all")
    data = online_people(db, boss.user, boss.profile())
    assert data["online_count"] == 2
    first, second = data["online"]
    assert first["remote_user_id"] == a.id and first["device_label"] == "degomarketing"
    assert [s["server_name"] for s in first["servers"]] == ["MISA 1433", "MISA 1444", "MISA 1455"]
    assert first["since"] == "2026-12-08T01:50:00Z" and first["client_ip"] == "1.1.1.1"
    assert second["remote_user_id"] == b.id and second["servers"] == []
