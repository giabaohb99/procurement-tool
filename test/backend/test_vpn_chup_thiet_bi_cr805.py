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
