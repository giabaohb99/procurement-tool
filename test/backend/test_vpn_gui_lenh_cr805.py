"""duoc-CR-805 — chiều ERP → webvpn (`vpn/outbound_push.push_pending`): gửi lệnh bật / tắt quyền kết nối.

Giả câu trả lời của webvpn bằng cách thay `httpx.post`. Mỗi ca là một cách đồng bộ hai chiều hỏng âm thầm: lệnh áp rồi mà
ERP vẫn treo chờ, bị từ chối mà ERP thử lại mãi, lỗi mạng mà ERP tưởng xong, gạt chen giữa mà bị đánh dấu khớp oan.
"""
import json

import httpx
import pytest

from app.core.config import settings
from app.core.vpn_codes import VpnSyncState
from app.modules.sync_log.model import SyncLog
from app.modules.vpn import command_client, outbound_push
from app.modules.vpn.model import VpnAccess, VpnRemoteUser, VpnServer


@pytest.fixture
def two_way(monkeypatch):
    for key, value in {"SYNC_WEBVPN_ENABLED": True, "SYNC_WEBVPN_SECRET": "k", "SYNC_WEBVPN_TWO_WAY": True,
                       "SYNC_WEBVPN_API_BASE": "http://webvpn.test"}.items():
        monkeypatch.setattr(settings, key, value, raising=False)


def _row(db, *, allowed=True, remote_id=None, rev=1):
    user = VpnRemoteUser(remote_id=3, full_name="Ba")
    server = VpnServer(name="MISA", remote_id=16)
    db.add_all([user, server])
    db.flush()
    row = VpnAccess(remote_user_id=user.id, server_id=server.id, is_allowed=allowed, remote_id=remote_id,
                    sync_state=int(VpnSyncState.PENDING_PUSH), local_rev=rev)
    db.add(row)
    db.commit()
    return row


def _answer(monkeypatch, make_result, sent: list | None = None):
    def fake_post(url, content, headers, timeout):
        body = json.loads(content)
        if sent is not None:
            sent.append((url, headers, body))
        return httpx.Response(200, json={"results": [make_result(c) for c in body["commands"]]})
    monkeypatch.setattr(command_client.httpx, "post", fake_post)


def test_webvpn_ap_xong_thi_da_khop_va_dien_id(db, two_way, monkeypatch):
    row = _row(db)
    sent = []
    _answer(monkeypatch, lambda c: {"command_id": c["command_id"], "status": "applied", "grant_id": 77}, sent)
    stats = outbound_push.push_pending(db)
    db.refresh(row)
    assert stats["applied"] == 1 and (row.sync_state, row.remote_id) == (VpnSyncState.SYNCED, 77)
    url, headers, body = sent[0]
    assert url == "http://webvpn.test/erp-sync/commands" and headers["X-Sync-Source"] == "erp"
    assert body["commands"][0] == {"command_id": f"erp-access-{row.id}-r1", "type": "access_grant.set",
                                   "data": {"user_id": 3, "server_id": 16, "allowed": True}}
    assert db.query(SyncLog).filter(SyncLog.direction == 2).count() == 1


def test_webvpn_tu_choi_thi_thoi_thu_lai(db, two_way, monkeypatch):
    row = _row(db)
    _answer(monkeypatch, lambda c: {"command_id": c["command_id"], "status": "rejected", "message": "Ngoài phạm vi"})
    outbound_push.push_pending(db)
    db.refresh(row)
    assert row.sync_state == VpnSyncState.PUSH_REJECTED
    assert "Ngoài phạm vi" in db.query(SyncLog).one().message
    assert outbound_push.push_pending(db)["sent"] == 0   # không gửi lại dòng đã bị từ chối hẳn


def test_loi_mang_thi_cho_thu_lai(db, two_way, monkeypatch):
    row = _row(db)

    def boom(*a, **k):
        raise httpx.ConnectError("không tới")
    monkeypatch.setattr(command_client.httpx, "post", boom)
    outbound_push.push_pending(db)
    db.refresh(row)
    assert row.sync_state == VpnSyncState.PUSH_FAILED
    _answer(monkeypatch, lambda c: {"command_id": c["command_id"], "status": "applied", "grant_id": 5})
    outbound_push.push_pending(db)
    db.refresh(row)
    assert row.sync_state == VpnSyncState.SYNCED


def test_gat_chen_giua_luc_dang_gui_thi_khong_bi_danh_dau_khop_oan(db, two_way, monkeypatch):
    row = _row(db)

    def applied_but_user_edits(c):
        db.execute(VpnAccess.__table__.update().where(VpnAccess.id == row.id).values(local_rev=2, is_allowed=False))
        db.commit()
        return {"command_id": c["command_id"], "status": "applied", "grant_id": 9}
    _answer(monkeypatch, applied_but_user_edits)
    outbound_push.push_pending(db)
    db.refresh(row)
    assert (row.local_rev, row.sync_state) == (2, VpnSyncState.PENDING_PUSH)


def test_o_erp_tao_dang_tat_thi_khong_gui_ma_coi_nhu_khop(db, two_way, monkeypatch):
    row = _row(db, allowed=False)
    _answer(monkeypatch, lambda c: pytest.fail("không được gửi"))
    stats = outbound_push.push_pending(db)
    db.refresh(row)
    assert stats["skipped"] == 1 and row.sync_state == VpnSyncState.SYNCED


def test_che_do_mot_chieu_thi_khong_gui_gi(db, two_way, monkeypatch):
    monkeypatch.setattr(settings, "SYNC_WEBVPN_TWO_WAY", False, raising=False)
    row = _row(db)
    _answer(monkeypatch, lambda c: pytest.fail("không được gửi"))
    assert outbound_push.push_pending(db)["sent"] == 0
    db.refresh(row)
    assert row.sync_state == VpnSyncState.PENDING_PUSH
