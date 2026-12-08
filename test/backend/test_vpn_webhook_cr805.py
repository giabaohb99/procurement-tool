"""duoc-CR-805 — cửa nhận đồng bộ từ webvpn `POST /api/sync/webvpn/events` (webvpn CHÍNH, ERP PHỤ).

Mỗi ca dưới đây là một cách bản gương hỏng âm thầm nếu cửa nhận làm sai: lọt chữ ký, áp trùng, mất thứ tự, đè bản ERP
không báo, xóa cha mà con còn sống, gỡ rồi gắn lại đụng khóa.
"""
import json
import time

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.database import get_db
from app.core.sync_signature import HEADER_SIGNATURE, HEADER_SOURCE, HEADER_TIMESTAMP, build_signature
from app.core.vpn_codes import VpnLinkKind, VpnMatchMethod, VpnSyncState, VpnUserStatus
from app.main import app
from app.modules.company.model import Company
from app.modules.employee.model import Employee
from app.modules.sync_log.constants import SyncStatus
from app.modules.sync_log.model import SyncLog
from app.modules.vpn.model import VpnAccess, VpnLink, VpnRemoteOrg, VpnRemoteUser, VpnServer, VpnSession
from app.modules.vpn.sync_source import SOURCE_WEBVPN, WARN_CONFLICT, WARN_STUB_PARENT
from app.modules.vpn.webhook_controller import PATH_EVENTS

SECRET = "khoa-thu-webvpn"
_seq = iter(range(1, 10_000))


@pytest.fixture
def client(db, monkeypatch):
    monkeypatch.setattr(settings, "SYNC_WEBVPN_ENABLED", True, raising=False)
    monkeypatch.setattr(settings, "SYNC_WEBVPN_SECRET", SECRET, raising=False)
    app.dependency_overrides[get_db] = lambda: db
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.pop(get_db, None)


def ev(entity, data, *, remote_id=None, action="upsert", event_id=None):
    return {"event_id": event_id or f"evt-{next(_seq)}", "occurred_at": "2026-12-07T01:00:00Z", "entity": entity,
            "action": action, "remote_id": remote_id, "data": data}


def server_data(**over):
    data = {"id": 7, "name": "MISA Cty A", "host": "10.0.0.7", "port": 1433, "status": "active",
            "description": None, "netbird_peer_id": "peer-srv-7", "updated_at": "2026-12-07T00:59:00"}
    data.update(over)
    return data


def user_data(**over):
    data = {"id": 3, "employee_code": "NV003", "full_name": "Nguyễn Văn Ba", "email": "ba@dego.vn",
            "role": "staff", "status": "active", "password_hash": "$argon2-khong-duoc-chep"}
    data.update(over)
    return data


def post(client, events, *, secret=SECRET, source=SOURCE_WEBVPN):
    body = json.dumps({"events": events}, ensure_ascii=False)
    stamp = str(int(time.time()))
    return client.post(PATH_EVENTS, content=body.encode("utf-8"), headers={
        "Content-Type": "application/json", HEADER_SOURCE: source, HEADER_TIMESTAMP: stamp,
        HEADER_SIGNATURE: build_signature(secret, stamp, PATH_EVENTS, body)})


def results(resp):
    assert resp.status_code == 200, resp.text
    return resp.json()["data"]["results"]


# ── Chốt cửa ────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("kw", [{"secret": "sai-khoa"}, {"source": "datxe"}])
def test_chu_ky_sai_hoac_sai_nguon_thi_401_va_khong_ghi_gi(client, db, kw):
    resp = post(client, [ev("server", server_data(), remote_id=7)], **kw)
    assert resp.status_code == 401
    assert db.query(SyncLog).count() == 0 and db.query(VpnServer).count() == 0


def test_cau_dao_tat_thi_cua_dong(client, db, monkeypatch):
    monkeypatch.setattr(settings, "SYNC_WEBVPN_ENABLED", False, raising=False)
    assert post(client, [ev("server", server_data(), remote_id=7)]).status_code == 401
    assert db.query(SyncLog).count() == 0


@pytest.mark.parametrize("events", [[], [ev("server", server_data(), remote_id=7)] * 201])
def test_lo_rong_hoac_qua_200_su_kien_bi_tu_choi(client, events):
    assert post(client, events).status_code == 400


# ── Tạo, trùng, không đổi ───────────────────────────────────────────────────

def test_tao_may_chu_roi_gui_lai_cung_ma_su_kien_thi_bo_qua(client, db):
    event = ev("server", server_data(), remote_id=7)
    first, again = results(post(client, [event]))[0], results(post(client, [event]))[0]
    assert first["status"] == SyncStatus.SUCCESS and again["status"] == SyncStatus.SKIPPED
    row = db.query(VpnServer).one()
    assert (row.remote_id, row.name, row.sync_state, row.description) == (7, "MISA Cty A", VpnSyncState.SYNCED, "")
    assert first["local_id"] == row.id


def test_cung_du_lieu_ma_khac_ma_su_kien_thi_bo_qua_vi_khong_doi(client, db):
    results(post(client, [ev("server", server_data(), remote_id=7)]))
    again = results(post(client, [ev("server", server_data(updated_at="2026-12-07T02:00:00"), remote_id=7)]))[0]
    assert again["status"] == SyncStatus.SKIPPED


def test_mot_su_kien_hong_khong_keo_hong_ca_lo(client, db):
    out = results(post(client, [ev("server", server_data(status="dang-chay"), remote_id=7),
                                ev("server", server_data(id=8, name="MISA Cty B"), remote_id=8)]))
    assert [r["status"] for r in out] == [SyncStatus.FAILED, SyncStatus.SUCCESS]
    assert "Giá trị lạ status" in out[0]["message"]
    assert db.query(SyncLog).filter(SyncLog.status == int(SyncStatus.FAILED)).count() == 1


def test_chuoi_dai_qua_cot_thi_loi_khong_cat_ngam(client, db):
    out = results(post(client, [ev("server", server_data(name="x" * 256), remote_id=7)]))[0]
    assert out["status"] == SyncStatus.FAILED and db.query(VpnServer).count() == 0


def test_tai_khoan_tam_khoa_giu_dung_trang_thai_va_mat_khau_chi_luu_ban_ma_hoa(client, db):
    from app.core.app_settings import _decrypt
    results(post(client, [ev("user", user_data(status="suspended"), remote_id=3)]))
    row = db.query(VpnRemoteUser).one()
    assert row.remote_status == VpnUserStatus.SUSPENDED
    #  08/12/2026: mã băm được chép về để ngày ngắt webvpn ERP kiểm được mật khẩu cũ — nhưng CHỈ ở dạng mã hóa Fernet:
    #  không cột nào chứa mã băm trần, giải mã ra đúng mã băm webvpn gửi.
    assert "argon2" not in json.dumps({c: str(getattr(row, c)) for c in row.__table__.columns.keys()})
    assert _decrypt(row.password_hash_enc) == "$argon2-khong-duoc-chep"
    #  Sổ đồng bộ (màn Sổ đồng bộ đọc được) không giữ mã băm.
    assert all("argon2" not in json.dumps(r.payload or "") for r in db.query(SyncLog).all())


def test_doi_mat_khau_ben_webvpn_thi_erp_cap_nhat_su_kien_thieu_ma_bam_thi_giu_ban_cu(client, db):
    from app.core.app_settings import _decrypt
    results(post(client, [ev("user", user_data(), remote_id=3)]))
    same = results(post(client, [ev("user", user_data(), remote_id=3)]))[0]
    assert same["message"] == "Không có gì thay đổi"
    changed = results(post(client, [ev("user", user_data(password_hash="$argon2-moi"), remote_id=3)]))[0]
    assert changed["message"] == "Đã cập nhật"
    row = db.query(VpnRemoteUser).one()
    assert _decrypt(row.password_hash_enc) == "$argon2-moi"
    #  Sự kiện không mang mã băm (snapshot cũ / bên gửi chưa cập nhật) KHÔNG được xóa bản đang có.
    results(post(client, [ev("user", {k: v for k, v in user_data(full_name="Tên mới").items() if k != "password_hash"},
                             remote_id=3)]))
    db.expire_all()
    row = db.query(VpnRemoteUser).one()
    assert row.full_name == "Tên mới" and _decrypt(row.password_hash_enc) == "$argon2-moi"


# ── Mất thứ tự, khớp nhân sự, chụp lại ──────────────────────────────────────

def test_quyen_toi_truoc_nguoi_va_may_chu_thi_dung_dong_tam_roi_dien_sau(client, db):
    company = Company(code="CTY_A", name="Công ty A", is_active=True)
    db.add(company)
    db.flush()
    db.add(Employee(code="NV003", full_name="Nguyễn Văn Ba", company_id=company.id, is_active=True))
    db.commit()

    grant = results(post(client, [ev("access_grant", {"id": 50, "employee_id": 3, "server_id": 7, "allowed": True},
                                     remote_id=50)]))[0]
    assert grant["status"] == SyncStatus.SUCCESS
    assert WARN_STUB_PARENT in db.get(SyncLog, grant["sync_log_id"]).warnings
    access = db.query(VpnAccess).one()
    assert access.employee_id == 0          # người dùng mới là dòng tạm, chưa khớp ai

    results(post(client, [ev("user", user_data(), remote_id=3), ev("server", server_data(), remote_id=7)]))
    assert db.query(VpnRemoteUser).count() == 1 and db.query(VpnServer).count() == 1   # điền vào dòng tạm
    user = db.query(VpnRemoteUser).one()
    assert (user.match_method, user.employee_id) == (VpnMatchMethod.BY_CODE, db.query(Employee).one().id)
    db.refresh(access)
    assert (access.employee_id, access.company_id) == (user.employee_id, company.id)   # chụp lại xuống quyền


def test_cong_ty_khop_theo_ma(client, db):
    db.add(Company(code="CTY_A", name="Công ty A", is_active=True))
    db.commit()
    results(post(client, [ev("company", {"id": 3, "code": "cty_a", "name": "A", "status": "active"}, remote_id=3),
                          ev("department", {"id": 3, "code": "KT", "name": "Kế toán"}, remote_id=3)]))
    orgs = {o.kind: o for o in db.query(VpnRemoteOrg).all()}
    assert len(orgs) == 2                   # cùng id 3 bên webvpn nhưng là hai bản ghi khác loại
    assert orgs[1].erp_id == db.query(Company).one().id and orgs[2].erp_id == 0


# ── Xung đột: webvpn thắng ──────────────────────────────────────────────────

def test_hai_ben_cung_sua_thi_giu_ban_webvpn_va_bao_xung_dot(client, db):
    results(post(client, [ev("server", server_data(), remote_id=7)]))
    row = db.query(VpnServer).one()
    row.name, row.sync_state, row.local_rev = "Tên sửa trên ERP", int(VpnSyncState.PENDING_PUSH), 1
    db.commit()
    out = results(post(client, [ev("server", server_data(name="Tên sửa trên webvpn"), remote_id=7)]))[0]
    db.refresh(row)
    assert (row.name, row.sync_state) == ("Tên sửa trên webvpn", VpnSyncState.SYNCED)
    assert WARN_CONFLICT in db.get(SyncLog, out["sync_log_id"]).warnings and "name" in out["message"]


def test_chi_erp_sua_webvpn_khong_doi_thi_giu_ban_erp_cho_day(client, db):
    results(post(client, [ev("server", server_data(), remote_id=7)]))
    row = db.query(VpnServer).one()
    row.name, row.sync_state = "Tên sửa trên ERP", int(VpnSyncState.PENDING_PUSH)
    db.commit()
    out = results(post(client, [ev("server", server_data(updated_at="2026-12-07T03:00:00"), remote_id=7)]))[0]
    db.refresh(row)
    assert out["status"] == SyncStatus.SKIPPED
    assert (row.name, row.sync_state) == ("Tên sửa trên ERP", VpnSyncState.PENDING_PUSH)


def test_quyen_erp_tao_chua_co_remote_id_duoc_gop_khong_de_dong_thu_hai(client, db):
    results(post(client, [ev("user", user_data(), remote_id=3), ev("server", server_data(), remote_id=7)]))
    user, server = db.query(VpnRemoteUser).one(), db.query(VpnServer).one()
    db.add(VpnAccess(remote_user_id=user.id, server_id=server.id, is_allowed=True,
                     sync_state=int(VpnSyncState.PENDING_PUSH)))
    db.commit()
    out = results(post(client, [ev("access_grant", {"id": 50, "employee_id": 3, "server_id": 7, "allowed": True},
                                   remote_id=50)]))[0]
    access = db.query(VpnAccess).one()
    assert (access.remote_id, access.sync_state) == (50, VpnSyncState.SYNCED)
    assert WARN_CONFLICT not in db.get(SyncLog, out["sync_log_id"]).warnings   # chỉ là webvpn nhận bản ERP


# ── Xóa, xóa dây chuyền, hồi sinh ───────────────────────────────────────────

def test_xoa_nguoi_dung_thi_quyen_xoa_mem_phien_xoa_cung(client, db):
    results(post(client, [
        ev("user", user_data(), remote_id=3), ev("server", server_data(), remote_id=7),
        ev("access_grant", {"id": 50, "employee_id": 3, "server_id": 7}, remote_id=50),
        ev("session", {"id": 90, "employee_id": 3, "server_id": 7, "status": "active",
                       "connected_at": "2026-12-07T01:00:00"}, remote_id=90)]))
    results(post(client, [ev("user", {}, remote_id=3, action="delete")]))
    assert db.query(VpnRemoteUser).one().is_deleted is True
    assert db.query(VpnAccess).one().is_deleted is True
    assert db.query(VpnSession).count() == 0


def test_webvpn_hoan_tac_xoa_thi_hoi_sinh_dung_dong_cu(client, db):
    results(post(client, [ev("server", server_data(), remote_id=7)]))
    old_id = db.query(VpnServer).one().id
    results(post(client, [ev("server", {}, remote_id=7, action="delete")]))
    results(post(client, [ev("server", server_data(), remote_id=7)]))
    row = db.query(VpnServer).one()
    assert (row.id, row.is_deleted) == (old_id, False)


def test_go_roi_gan_lai_lien_ket_khong_dung_khoa(client, db):
    link = {"server_id": 7, "company_id": 3}  # chỉ liên kết máy chủ - tổ chức còn đồng bộ
    results(post(client, [ev("server_company", link)]))
    results(post(client, [ev("server_company", link, action="delete")]))
    again = results(post(client, [ev("server_company", link)]))[0]
    row = db.query(VpnLink).one()
    assert again["status"] == SyncStatus.SUCCESS
    assert (row.kind, row.is_deleted) == (VpnLinkKind.SERVER_ORG, False)


def test_phien_chi_doi_nhip_tim_thi_khong_ghi_lai(client, db):
    session = {"id": 90, "employee_id": 3, "server_id": 7, "status": "active",
               "connected_at": "2026-12-07T01:00:00", "last_heartbeat_at": "2026-12-07T01:00:05"}
    results(post(client, [ev("session", session, remote_id=90)]))
    again = results(post(client, [ev("session", {**session, "last_heartbeat_at": "2026-12-07T01:00:10"},
                                     remote_id=90)]))[0]
    assert again["status"] == SyncStatus.SKIPPED


# ── Rà mã cửa nhận: thứ tự, gửi lại, bí mật, cỡ thân ───────────────────────

def at(event, when):
    return {**event, "occurred_at": when}


def test_lenh_cap_cu_toi_sau_lenh_xoa_khong_lam_dong_song_lai(client, db):
    grant = {"id": 50, "employee_id": 3, "server_id": 7, "allowed": True}
    results(post(client, [at(ev("access_grant", grant, remote_id=50), "2026-12-07T01:00:00.000001Z")]))
    results(post(client, [at(ev("access_grant", {}, remote_id=50, action="delete"), "2026-12-07T01:00:00.000003Z")]))
    late = results(post(client, [at(ev("access_grant", grant, remote_id=50), "2026-12-07T01:00:00.000002Z")]))[0]
    assert late["status"] == SyncStatus.SKIPPED and "cũ hơn" in late["message"]
    assert db.query(VpnAccess).one().is_deleted is True


def test_ban_sua_cu_toi_muon_khong_de_ban_moi(client, db):
    results(post(client, [at(ev("server", server_data(name="Mới"), remote_id=7), "2026-12-07T02:00:00Z")]))
    results(post(client, [at(ev("server", server_data(name="Cũ"), remote_id=7), "2026-12-07T01:00:00Z")]))
    assert db.query(VpnServer).one().name == "Mới"


def test_gui_lai_cung_ma_sau_loi_he_thong_thi_chay_lai_khong_bo_qua(client, db):
    event = ev("server", server_data(), remote_id=7)
    db.add(SyncLog(source=SOURCE_WEBVPN, entity="server", event_id=event["event_id"], status=int(SyncStatus.FAILED),
                   legacy_id="7"))
    db.commit()
    out = results(post(client, [event]))[0]
    assert out["status"] == SyncStatus.SUCCESS and db.query(VpnServer).count() == 1
    assert db.query(SyncLog).filter(SyncLog.source == SOURCE_WEBVPN).count() == 2   # dòng lỗi cũ vẫn giữ


def test_trung_ma_da_thanh_cong_tra_dung_id_erp(client, db):
    event = ev("server", server_data(), remote_id=7)
    first = results(post(client, [event]))[0]
    again = results(post(client, [event]))[0]
    assert again["status"] == SyncStatus.SKIPPED and again["local_id"] == first["local_id"] != 0


def test_thieu_moc_gio_su_kien_thi_loi(client, db):
    event = ev("server", server_data(), remote_id=7)
    event.pop("occurred_at")
    assert results(post(client, [event]))[0]["status"] == SyncStatus.FAILED
    assert db.query(VpnServer).count() == 0


@pytest.mark.parametrize("entity", ["user_company", "user_department", "company_department"])
def test_thanh_vien_to_chuc_cua_nguoi_dung_khong_dong_bo(client, db, entity):
    out = results(post(client, [ev(entity, {"user_id": 3, "company_id": 1, "department_id": 2})]))[0]
    assert out["status"] == SyncStatus.SKIPPED
    assert db.query(VpnLink).count() == 0 and db.query(VpnRemoteUser).count() == 0


def test_so_dong_bo_khong_giu_o_bi_mat(client, db):
    out = results(post(client, [ev("user", user_data(token_version=4, reset_token="abc"), remote_id=3)]))[0]
    payload = db.get(SyncLog, out["sync_log_id"]).payload
    assert "argon2" not in payload and "reset_token" not in payload and "token_version" not in payload
    assert "NV003" in payload


@pytest.mark.parametrize("entity, data", [
    ("access_grant", {"server_id": 7}), ("device", {"netbird_peer_id": "p"}),
    ("session", {"employee_id": 3, "status": "active"}), ("server_domain", {"name": "a.vpn"})])
def test_thieu_id_cha_bat_buoc_thi_loi_khong_chen_dong_mo_coi(client, db, entity, data):
    out = results(post(client, [ev(entity, data, remote_id=99)]))[0]
    assert out["status"] == SyncStatus.FAILED and "Thiếu" in out["message"]


def test_go_lien_ket_chua_tung_thay_khong_dung_dong_tam(client, db):
    out = results(post(client, [ev("server_company", {"server_id": 70, "company_id": 30}, action="delete")]))[0]
    assert out["status"] == SyncStatus.SKIPPED
    assert db.query(VpnServer).count() == 0 and db.query(VpnRemoteOrg).count() == 0


def test_than_qua_2mb_bi_chan_truoc_khi_doc(client, db):
    big = [ev("server", server_data(description="x" * 200), remote_id=i) for i in range(1, 200)]
    big[0]["data"]["note"] = "y" * (2 * 1024 * 1024)
    assert post(client, big).status_code == 413
    assert db.query(SyncLog).count() == 0


def test_webvpn_xac_nhan_ban_da_day_khi_erp_da_sua_tiep_thi_giu_ban_erp(client, db):
    pushed = server_data(name="Bản ERP đã đẩy")
    results(post(client, [at(ev("server", pushed, remote_id=7), "2026-12-07T01:00:00Z")]))
    row = db.query(VpnServer).one()
    pushed_hash = row.remote_hash
    results(post(client, [at(ev("server", server_data(name="Khác"), remote_id=7), "2026-12-07T01:10:00Z")]))
    db.refresh(row)
    row.name, row.sync_state, row.pushed_hash = "ERP sửa tiếp", int(VpnSyncState.PENDING_PUSH), pushed_hash
    db.commit()
    out = results(post(client, [at(ev("server", pushed, remote_id=7), "2026-12-07T01:20:00Z")]))[0]
    db.refresh(row)
    assert out["status"] == SyncStatus.SKIPPED
    assert (row.name, row.sync_state) == ("ERP sửa tiếp", VpnSyncState.PENDING_PUSH)
