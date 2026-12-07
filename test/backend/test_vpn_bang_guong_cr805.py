"""duoc-CR-805 P2 — bản gương VPN của webvpn (dego-ketoan): bộ mã, ràng buộc khóa, phạm vi dữ liệu.

Webvpn là bên CHÍNH, ERP là bên PHỤ. Ba thứ ở đây mà sai thì đồng bộ hỏng âm thầm:

1. Bảng dịch chữ webvpn → số ERP thiếu một giá trị: lượt kéo gặp chữ lạ, dòng đó không vào được (hoặc tệ hơn, rơi về
   mặc định sai). Danh sách chữ dưới đây chép từ dego-ketoan/server/app — webvpn thêm giá trị mới thì sửa cả hai.
2. Khóa khớp `remote_id` phải cho NHIỀU dòng NULL (dòng ERP tạo, chưa đẩy) nhưng cấm trùng id bên kia; bảng tổ chức
   khớp theo CẶP (loại, id) vì id công ty và id phòng ban bên webvpn trùng dải số.
3. Phạm vi: ma trận quyền kết nối lộ sang phòng / pháp nhân khác là lộ ai được vào máy chủ kế toán nào.
"""
from datetime import datetime

import pytest
from sqlalchemy.exc import IntegrityError

from app.core import vpn_codes as vc
from app.core.base_model import mark_deleted
from app.core.status_catalog import get as get_code_set
from app.modules.vpn.model import (VpnAccess, VpnAppSession, VpnDevice, VpnLink, VpnRemoteOrg, VpnRemoteUser,
                                   VpnServer, VpnSession)

#  Mọi chữ webvpn đang lưu, chép từ khuôn kiểm của dego-ketoan/server/app/schemas (đọc 07/12/2026). Container ERP không thấy
#  repo bên kia nên phải chép tay — webvpn thêm giá trị thì sửa ở đây. Bản đầu chép SAI (thiếu `suspended` của người dùng)
#  và bài này xanh giả; rà mã duoc-CR-805 P2 bắt được.
WEBVPN_ACTIVE_TEXTS = {"active", "inactive"}                      # server_schemas / company_schemas: ^(active|inactive)$
WEBVPN_USER_STATUS_TEXTS = {"active", "inactive", "suspended"}    # employee_schemas: ^(active|inactive|suspended)$
WEBVPN_ROLE_TEXTS = {"admin", "director", "chief_accountant", "manager", "staff"}   # roles.name (seed)
WEBVPN_SESSION_TEXTS = {"active", "ended", "killed"}              # sessions.status
WEBVPN_APP_SESSION_TEXTS = {"active", "ended", "lost"}            # app_sessions.status
WEBVPN_LOGOUT_TEXTS = {"explicit", "app_exit", "lost_connection"}  # app_sessions.logout_reason


# ── 1. Bộ mã ────────────────────────────────────────────────────────────────

@pytest.mark.parametrize("by_text, webvpn_texts", [
    (vc.REMOTE_ACTIVE_STATUS_BY_TEXT, WEBVPN_ACTIVE_TEXTS),
    (vc.REMOTE_USER_STATUS_BY_TEXT, WEBVPN_USER_STATUS_TEXTS),
    (vc.REMOTE_ROLE_BY_TEXT, WEBVPN_ROLE_TEXTS),
    (vc.REMOTE_SESSION_STATUS_BY_TEXT, WEBVPN_SESSION_TEXTS),
    (vc.REMOTE_APP_SESSION_STATUS_BY_TEXT, WEBVPN_APP_SESSION_TEXTS),
    (vc.REMOTE_LOGOUT_REASON_BY_TEXT, WEBVPN_LOGOUT_TEXTS),
])
def test_bang_dich_phu_du_chu_webvpn_va_dao_nguoc_khong_mat(by_text, webvpn_texts):
    assert set(by_text) == webvpn_texts
    #  Hai chữ không được dịch về cùng một số, kẻo chiều đẩy sang không biết trả chữ nào.
    assert len(set(by_text.values())) == len(by_text)
    for text, code in by_text.items():
        assert vc.text_of(by_text, code) == text


def test_tai_khoan_tam_khoa_khong_bi_doc_thanh_dang_dung_va_day_nguoc_khong_mo_khoa():
    code = vc.REMOTE_USER_STATUS_BY_TEXT["suspended"]
    assert code not in (vc.VpnUserStatus.ACTIVE, vc.VpnUserStatus.INACTIVE)
    assert vc.text_of(vc.REMOTE_USER_STATUS_BY_TEXT, code) == "suspended"


def test_so_la_khong_doan_ra_chu():
    assert vc.text_of(vc.REMOTE_SESSION_STATUS_BY_TEXT, 99) == ""
    assert vc.text_of(vc.REMOTE_SESSION_STATUS_BY_TEXT, 0) == ""


@pytest.mark.parametrize("name", ["vpn_sync_state", "vpn_org_kind", "vpn_link_kind", "vpn_match_method",
                                  "vpn_active_status", "vpn_user_status", "vpn_remote_role", "vpn_session_status",
                                  "vpn_app_session_status", "vpn_logout_reason"])
def test_bo_ma_da_dang_ky_de_sinh_sang_giao_dien(name):
    import app.core.code_sets  # noqa: F401  nạp đủ bộ mã như gen_status_ts.py
    code_set = get_code_set(name)
    assert code_set is not None and code_set.codes
    assert all(c.value.isdigit() and int(c.value) > 0 for c in code_set.codes)


# ── 2. Ràng buộc khóa ───────────────────────────────────────────────────────

def test_nhieu_dong_erp_chua_day_cung_ton_tai_nhung_cam_trung_id_webvpn(db):
    db.add_all([VpnServer(name="S1"), VpnServer(name="S2")])   # remote_id NULL × 2
    db.flush()
    db.add(VpnServer(name="S3", remote_id=7))
    db.flush()
    db.add(VpnServer(name="S4", remote_id=7))
    with pytest.raises(IntegrityError):
        db.flush()
    db.rollback()


def test_to_chuc_khop_theo_cap_loai_va_id(db):
    #  Công ty id 3 và phòng ban id 3 bên webvpn là HAI bản ghi khác nhau.
    db.add_all([VpnRemoteOrg(kind=int(vc.VpnOrgKind.COMPANY), remote_id=3, name="Công ty 3"),
                VpnRemoteOrg(kind=int(vc.VpnOrgKind.DEPARTMENT), remote_id=3, name="Phòng 3")])
    db.flush()
    db.add(VpnRemoteOrg(kind=int(vc.VpnOrgKind.COMPANY), remote_id=3, name="Trùng"))
    with pytest.raises(IntegrityError):
        db.flush()
    db.rollback()


def test_mot_nguoi_mot_may_chu_chi_mot_dong_quyen(db):
    db.add(VpnAccess(remote_user_id=1, server_id=1))
    db.flush()
    db.add(VpnAccess(remote_user_id=1, server_id=1, remote_id=50))
    with pytest.raises(IntegrityError):
        db.flush()
    db.rollback()


def test_lien_ket_khong_trung_nhung_cung_cap_khac_loai_thi_duoc(db):
    db.add_all([VpnLink(kind=int(vc.VpnLinkKind.USER_ORG), left_id=1, right_id=2),
                VpnLink(kind=int(vc.VpnLinkKind.SERVER_ORG), left_id=1, right_id=2)])
    db.flush()
    db.add(VpnLink(kind=int(vc.VpnLinkKind.USER_ORG), left_id=1, right_id=2))
    with pytest.raises(IntegrityError):
        db.flush()
    db.rollback()


def test_dong_moi_mac_dinh_da_khop_va_chua_co_dau_vet_ben_kia(db):
    row = VpnServer(name="S")
    db.add(row)
    db.flush()
    assert row.sync_state == vc.VpnSyncState.SYNCED
    assert row.remote_hash == "" and row.remote_id is None and row.last_sync_log_id == 0
    assert row.local_changed_at is None and row.is_deleted is False
    assert row.local_rev == 0


def test_loai_to_chuc_va_lien_ket_quen_gan_thi_khong_am_tham_thanh_cong_ty(db):
    org, link = VpnRemoteOrg(remote_id=1), VpnLink(left_id=1, right_id=1)
    db.add_all([org, link])
    db.flush()
    assert org.kind == 0 and link.kind == 0
    assert 0 not in {int(k) for k in vc.VpnOrgKind} | {int(k) for k in vc.VpnLinkKind}


def test_tu_choi_han_khac_loi_tam_de_luot_day_thoi_thu_lai():
    assert vc.VpnSyncState.PUSH_REJECTED != vc.VpnSyncState.PUSH_FAILED


# ── 3. Phạm vi dữ liệu ──────────────────────────────────────────────────────

def _rows(db, world, model, **extra):
    """Một dòng cho mỗi nhân sự a1, a2 (A.kt), a3 (A.mua), b1 (B.kt) + một dòng người webvpn CHƯA khớp nhân sự ERP."""
    ids = {}
    for key in ("a1", "a2", "a3", "b1"):
        emp_id = world.emp[key]
        co_id = world.co["B" if key == "b1" else "A"]
        row = model(employee_id=emp_id, company_id=co_id, remote_user_id=emp_id, **extra)
        db.add(row)
        db.flush()
        ids[key] = row.id
    row = model(employee_id=0, company_id=0, remote_user_id=999, **extra)
    db.add(row)
    db.flush()
    ids["chua_khop"] = row.id
    db.commit()
    return ids


@pytest.mark.parametrize("entity, model, extra", [
    ("vpn_access", VpnAccess, {"server_id": 1}),
    ("vpn_device", VpnDevice, {}),
    ("vpn_session", VpnSession, {"server_id": 1, "connected_at": datetime(2026, 12, 7, 8, 0)}),
])
@pytest.mark.parametrize("scope, expected", [
    ("own", {"a2"}),
    ("dept", {"a1", "a2"}),
    ("company", {"a1", "a2", "a3"}),
    ("all", {"a1", "a2", "a3", "b1", "chua_khop"}),
])
def test_pham_vi_theo_nhan_su_erp_cua_nguoi_webvpn(db, world, entity, model, extra, scope, expected):
    ids = _rows(db, world, model, **extra)
    actor = world.grant("a2", entity, scope=scope)
    assert actor.sees(model, entity) == {ids[k] for k in expected}


def test_phien_app_dung_chung_khoa_va_cot_cua_phien_ket_noi(db, world):
    ids = _rows(db, world, VpnAppSession)
    actor = world.grant("a2", "vpn_session", scope="dept")
    assert actor.sees(VpnAppSession, "vpn_session") == {ids["a1"], ids["a2"]}


def test_dong_xoa_mem_khong_hien_ca_voi_pham_vi_all(db, world):
    ids = _rows(db, world, VpnAccess, server_id=1)
    mark_deleted(db.get(VpnAccess, ids["b1"]), 0)
    db.commit()
    actor = world.grant("a2", "vpn_access", scope="all")
    assert ids["b1"] not in actor.sees(VpnAccess, "vpn_access")


def test_doi_phong_tren_erp_thi_pham_vi_theo_phong_moi_khong_theo_anh_chup(db, world):
    """Bậc `dept` nối qua `tab_employee` lấy phòng HIỆN TẠI: a3 chuyển sang A.kt thì trưởng phòng A.kt thấy ngay quyền
    của a3, không phải đợi lượt đồng bộ chụp lại."""
    from app.modules.employee.model import Employee

    ids = _rows(db, world, VpnAccess, server_id=1)
    db.get(Employee, world.emp["a3"]).department_id = world.dept["A.kt"]
    db.commit()
    actor = world.grant("a2", "vpn_access", scope="dept")
    assert ids["a3"] in actor.sees(VpnAccess, "vpn_access")


def test_nguoi_webvpn_chua_khop_khong_lo_qua_bac_cong_ty(db, world):
    ids = _rows(db, world, VpnAccess, server_id=1)
    actor = world.grant("a2", "vpn_access", scope="company")
    assert ids["chua_khop"] not in actor.sees(VpnAccess, "vpn_access")


def test_bang_nguoi_dung_webvpn_khong_chep_bi_mat():
    cols = set(VpnRemoteUser.__table__.columns.keys())
    assert not cols & {"password_hash", "token_version", "password", "manage_scope"}
