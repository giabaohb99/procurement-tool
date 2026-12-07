"""duoc-CR-805 — nạp ảnh chụp trọn dữ liệu quản lý máy chủ của webvpn (`vpn/snapshot_loader.py`).

Lượt nạp đầu đã chạy thật vào ERP local ngày 07/12/2026 (3 máy chủ, 68 quyền, 43 phiên…). Các ca dưới giữ cho lượt nạp
lại / lượt đối chiếu sau này không phá bản gương: chạy thử phải lùi sạch, nạp lại vô hại, ảnh chụp cũ không đè webhook mới.
"""
import pytest

from app.modules.sync_log.constants import SyncStatus
from app.modules.sync_log.model import SyncLog
from app.modules.vpn.inbound_service import apply_event
from app.modules.vpn.model import VpnAccess, VpnLink, VpnRemoteUser, VpnServer
from app.modules.vpn.snapshot_loader import load_snapshot
from app.modules.vpn import inbound_mappers as mp


def snapshot(exported_at="2026-12-07T02:00:00", **tables):
    base = {
        "user": [{"id": 3, "employee_code": "NV003", "full_name": "Ba", "email": "ba@x.vn", "role": "staff",
                  "status": "active", "updated_at": "2026-12-01T00:00:00"}],
        "server": [{"id": 16, "name": "MISA 1433", "host": "10.0.0.16", "port": 1433, "status": "active"}],
        "company": [{"id": 1, "code": "CTY", "name": "Cty", "status": "active"}],
        "server_company": [{"server_id": 16, "company_id": 1}],
        "access_grant": [{"id": 50, "employee_id": 3, "server_id": 16, "allowed": True}],
    }
    base.update(tables)
    return {"exported_at": exported_at, "tables": base}


def test_chay_thu_lui_sach_khong_ghi_ban_guong_lan_so(db):
    summary = load_snapshot(db, snapshot(), dry_run=True)
    assert summary["stats"]["access_grant"] == {"written": 1}
    assert db.query(VpnServer).count() == 0 and db.query(VpnAccess).count() == 0
    assert db.query(SyncLog).count() == 0


def test_nap_that_dung_thu_tu_khong_dung_dong_tam_va_nap_lai_vo_hai(db):
    first = load_snapshot(db, snapshot())
    assert not first["errors"] and all("vpn_stub_parent" not in s for s in first["stats"].values())
    assert db.query(VpnLink).count() == 1
    access = db.query(VpnAccess).one()
    assert access.remote_user_id == db.query(VpnRemoteUser).one().id
    run = db.get(SyncLog, first["sync_log_id"])
    assert run.status == SyncStatus.SUCCESS and run.written == 5
    again = load_snapshot(db, snapshot())
    assert set().union(*[s.keys() for s in again["stats"].values()]) == {"skipped"}


def test_anh_chup_cu_khong_de_webhook_moi_hon(db):
    load_snapshot(db, snapshot(exported_at="2026-12-07T02:00:00"))
    apply_event(db, "server", "upsert", 16, {"name": "Đổi qua webhook", "host": "10.0.0.16", "status": "active"},
                mp.moment({"t": "2026-12-07T03:00:00"}, "t"))
    db.commit()
    load_snapshot(db, snapshot(exported_at="2026-12-07T02:30:00"))
    assert db.query(VpnServer).one().name == "Đổi qua webhook"


def test_dong_loi_khong_keo_hong_ca_luot(db):
    summary = load_snapshot(db, snapshot(server=[
        {"id": 16, "name": "MISA 1433", "host": "h", "status": "active"},
        {"id": 17, "name": "Lạ", "host": "h", "status": "dang-chay"}]))
    assert summary["stats"]["server"]["written"] == 1 and summary["stats"]["server"]["failed"] == 1
    assert db.query(VpnServer).count() == 1
    assert db.get(SyncLog, summary["sync_log_id"]).status == SyncStatus.FAILED


@pytest.mark.parametrize("bad", [{"tables": {}}, {"exported_at": "2026-12-07T02:00:00", "tables": {"roles": []}}])
def test_anh_chup_thieu_moc_hoac_co_bang_la_bi_tu_choi(db, bad):
    with pytest.raises(ValueError):
        load_snapshot(db, bad, dry_run=True)
