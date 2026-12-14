"""Sổ vết quyết định (QLSX đợt đầu, kế hoạch 261128 P1 mục 1.6, CN-SX-13).

- `record_decision`: bắt lý do với trả lại / từ chối / hủy / sửa sai; sửa sai trỏ đúng dòng của cùng phiếu; trần căn cứ; chụp
  họ tên + vai trò lúc quyết; chỉ gắn tệp của chính người ghi.
- Chỗ dùng đầu tiên: chốt / bỏ chốt cặp mã NCC gia công ghi một dòng vết mỗi cặp, cùng giao dịch với đổi trạng thái (lỗi thì
  không còn vết), nối về dòng nhật ký thao tác.
- Đọc qua `/api/supplier-item-maps/{id}/decisions` gác bằng quyền đọc của phiếu cha; tệp của dòng vết mở được khi đọc được
  phiếu cha; sổ không có đường sửa / xóa.
"""
import pytest
from fastapi import HTTPException

from app.core.decision_codes import DecisionAction as A
from app.core.item_master_codes import SupplierItemMapStatus as S
from app.modules.attachment.model import FileLink, StoredFile
from app.modules.audit.model import AuditLog
from app.modules.decision_log import service as dl
from app.modules.decision_log.model import DecisionLog
from app.modules.item_master.model import SupplierItemMap
from app.modules.product.model import Product
from app.modules.supplier.model import Supplier
from app.modules.user.model import User
from hdld_factory import client_as  # noqa: F401  (fixture)

MAPS = "/api/supplier-item-maps"


@pytest.fixture
def catalog(db):
    db.add_all([Supplier(code="Hà Long", name="Hà Long"), Product(code="CPT0114", name="Chai PET tròn")])
    db.commit()


@pytest.fixture
def qldl(db, seed, cap_quyen, client_as, catalog):  # noqa: F811
    cap_quyen(seed.u_req_id, "supplier_item_map", scope="all", read=True, create=True, write=True)
    return client_as(db.get(User, seed.u_req_id))


@pytest.fixture
def chot(db, seed, cap_quyen, client_as, catalog):  # noqa: F811
    cap_quyen(seed.u_nstm_id, "supplier_item_map", scope="all", read=True, approve=True)
    return client_as(db.get(User, seed.u_nstm_id))


def _stranger(db):
    """Tài khoản không có vai trò nào."""
    u = User(email="nguoi-ngoai@example.com", is_active=True)
    db.add(u)
    db.commit()
    return u


def _new_map(qldl):
    body = {"supplier_code": "Hà Long", "supplier_item_code": "CHIDA00119", "supplier_item_name": "Chai 450ml",
            "product_code": "CPT0114"}
    return qldl.post(MAPS, json=body).json()["data"]["id"]


# ── record_decision ─────────────────────────────────────────────────────────────
@pytest.mark.parametrize("action", [A.RETURN, A.REJECT, A.CANCEL])
def test_viec_can_ly_do_thi_thieu_ly_do_bi_chan(db, seed, action):
    with pytest.raises(HTTPException) as exc:
        dl.record_decision(db, seed.u_req_id, "supplier_item_map", 1, action, reason="   ")
    assert exc.value.status_code == 400 and "phải ghi lý do" in exc.value.detail
    assert db.query(DecisionLog).count() == 0


def test_ghi_dong_vet_chup_ten_vai_tro_va_can_cu(db, seed):
    row = dl.record_decision(db, seed.u_req_id, "supplier_item_map", 7, A.CONFIRM, doc_code="CHIDA00119",
                             evidence={"Mã DEGO": "CPT0114", "Có trong danh mục": True, "Ghi chú": None})
    db.commit()
    assert row.actor_user_id == seed.u_req_id and row.actor_name and row.created_at is not None
    out = dl.list_decisions(db, "supplier_item_map", 7)
    assert len(out) == 1 and out[0]["action_label"] == "Chốt"
    assert out[0]["evidence"] == [{"label": "Mã DEGO", "value": "CPT0114"}, {"label": "Có trong danh mục", "value": "Có"},
                                  {"label": "Ghi chú", "value": ""}]


def test_sua_sai_phai_tro_dong_cua_cung_phieu(db, seed):
    first = dl.record_decision(db, seed.u_req_id, "supplier_item_map", 7, A.CONFIRM)
    other = dl.record_decision(db, seed.u_req_id, "supplier_item_map", 8, A.CONFIRM)
    for kwargs in ({"corrects_id": 0}, {"corrects_id": other.id}, {"corrects_id": 999}):
        with pytest.raises(HTTPException):
            dl.record_decision(db, seed.u_req_id, "supplier_item_map", 7, A.CORRECT, reason="Chốt nhầm cặp", **kwargs)
    with pytest.raises(HTTPException):   # trỏ dòng sửa mà việc không phải sửa sai
        dl.record_decision(db, seed.u_req_id, "supplier_item_map", 7, A.CONFIRM, corrects_id=first.id)
    fix = dl.record_decision(db, seed.u_req_id, "supplier_item_map", 7, A.CORRECT, reason="Chốt nhầm cặp",
                             corrects_id=first.id)
    assert fix.corrects_id == first.id
    db.refresh(first)
    assert first.action == A.CONFIRM   # dòng cũ giữ nguyên, không sửa đè


def test_can_cu_qua_lon_va_viec_la_bi_chan(db, seed):
    with pytest.raises(HTTPException):
        dl.record_decision(db, seed.u_req_id, "x", 1, A.APPROVE, evidence={f"k{i}": "v" for i in range(41)})
    with pytest.raises(HTTPException):
        dl.record_decision(db, seed.u_req_id, "x", 1, A.APPROVE, evidence={"k": "v" * 500, **{f"k{i}": "v" * 500
                                                                                             for i in range(39)}})
    with pytest.raises(HTTPException):
        dl.record_decision(db, seed.u_req_id, "x", 1, 99)


def test_chi_gan_tep_cua_chinh_nguoi_ghi(db, seed):
    mine = StoredFile(filename="bien-ban.pdf", file_key="k1", created_by=seed.u_req_id, updated_by=seed.u_req_id)
    theirs = StoredFile(filename="la.pdf", file_key="k2", created_by=seed.u_nstm_id, updated_by=seed.u_nstm_id)
    db.add_all([mine, theirs])
    db.flush()
    row = dl.record_decision(db, seed.u_req_id, "supplier_item_map", 7, A.CONFIRM, file_ids=[mine.id, theirs.id])
    links = db.query(FileLink).filter_by(entity="decision_log", entity_id=row.id).all()
    assert [lk.file_id for lk in links] == [mine.id]


# ── Chốt mã NCC gia công ghi vết ────────────────────────────────────────────────
def test_chot_va_bo_chot_ghi_vet_noi_nhat_ky(db, qldl, chot):
    mid = _new_map(qldl)
    assert chot.post(f"{MAPS}/confirm", json={"ids": [mid]}).json()["data"]["changed"] == 1
    assert chot.post(f"{MAPS}/unconfirm", json={"ids": [mid], "reason": "NCC báo đổi mã"}).status_code == 200
    rows = chot.get(f"{MAPS}/{mid}/decisions").json()["data"]
    assert [r["action"] for r in rows] == [int(A.CONFIRM), int(A.UNCONFIRM)]
    assert rows[1]["reason"] == "NCC báo đổi mã"
    ev = {i["label"]: i["value"] for i in rows[0]["evidence"]}
    assert ev["Mã DEGO"] == "CPT0114" and ev["Mã của NCC"] == "CHIDA00119" and ev["Số lượng trên một mã NCC"] == "1"
    assert ev["Người nhập"] and ev["Người nhập"] != "Hệ thống"
    log = db.get(AuditLog, rows[0]["audit_log_id"])
    assert log is not None and log.entity == "supplier_item_map" and log.entity_id == mid


def test_chot_loi_thi_khong_con_vet(db, qldl, seed, cap_quyen, client_as):  # noqa: F811
    mid = _new_map(qldl)
    cap_quyen(seed.u_req_id, "supplier_item_map", scope="all", read=True, create=True, write=True, approve=True)
    both = client_as(db.get(User, seed.u_req_id))
    assert both.post(f"{MAPS}/confirm", json={"ids": [mid]}).status_code == 400   # người nhập không tự chốt
    assert db.query(DecisionLog).count() == 0
    assert db.get(SupplierItemMap, mid).status == S.DRAFT


def test_doc_vet_can_quyen_doc_phieu_cha(db, qldl, chot, seed, client_as):  # noqa: F811
    mid = _new_map(qldl)
    chot.post(f"{MAPS}/confirm", json={"ids": [mid]})
    assert chot.get(f"{MAPS}/987654/decisions").status_code == 404
    stranger = client_as(_stranger(db))
    assert stranger.get(f"{MAPS}/{mid}/decisions").status_code == 403


def test_tep_cua_dong_vet_mo_theo_quyen_phieu_cha(db, qldl, chot, seed):
    mid = _new_map(qldl)
    chot.post(f"{MAPS}/confirm", json={"ids": [mid]})
    row = db.query(DecisionLog).one()
    stranger = _stranger(db)
    with pytest.raises(HTTPException) as exc:
        dl.ensure_parent_readable(db, stranger, row.id)
    assert exc.value.status_code == 403
    dl.ensure_parent_readable(db, db.get(User, seed.u_nstm_id), row.id)   # đọc được phiếu cha thì qua
    with pytest.raises(HTTPException) as exc:
        dl.ensure_parent_readable(db, db.get(User, seed.u_nstm_id), 987654)
    assert exc.value.status_code == 404
    unknown = dl.record_decision(db, seed.u_nstm_id, "chua_khai", 1, A.APPROVE)
    with pytest.raises(HTTPException) as exc:   # phiếu cha chưa khai ở PARENT_MODELS: đóng mặc định
        dl.ensure_parent_readable(db, db.get(User, seed.u_nstm_id), unknown.id)
    assert exc.value.status_code == 403


def test_so_vet_khong_co_duong_sua_xoa():
    from fastapi.routing import APIRoute

    from app.core.route_iter import api_routes
    from app.main import app
    paths = [(r.path, m) for r in api_routes(app) if isinstance(r, APIRoute) and "decision" in r.path for m in r.methods]
    assert paths and all(m in ("GET", "HEAD") for _, m in paths)
