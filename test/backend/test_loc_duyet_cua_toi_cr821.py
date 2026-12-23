"""bao-CR-821 — ô lọc *Duyệt của tôi* + ô lọc *Trưởng phòng phê duyệt* ở danh sách YCBG · YCMH · ĐMH.

Canh các điều:
  - `my_approval=pending` (Chờ tôi duyệt) ra ĐÚNG các phiếu bóng đỏ menu đang đếm;
  - `my_approval=approved` (Tôi đã duyệt) = ô người duyệt là mình VÀ trạng thái đã qua bước duyệt (loại nháp,
    chờ duyệt, bị trả lại, đã từ chối);
  - `approver_employee_id=<id>` lọc phiếu của một trưởng phòng khác, trong phạm vi xem;
  - các ô ghép AND với nhau và với ô Trạng thái; máy chủ nhận cả hai ô loại trừ nhau thì vẫn AND, không lỗi;
  - tài khoản không gắn nhân sự thì ra rỗng; không có quyền duyệt thì *Chờ tôi duyệt* ra rỗng;
  - xuất Excel đi cùng bộ lọc; danh sách YCMH / YCBG có tên Trưởng phòng phê duyệt;
  - Trang chủ: người có quyền duyệt thấy số chờ CHÍNH MÌNH duyệt (bằng số bóng menu), người không có quyền giữ
    số theo phạm vi xem.
"""
import json

import pytest
from starlette.requests import Request

from app.modules.dashboard.controller import menu_badges, overview
from app.modules.purchase_order import controller as po_ctl
from app.modules.purchase_order import export as po_export
from app.modules.purchase_order.model import PurchaseOrder
from app.modules.purchase_request import controller as pr_ctl
from app.modules.purchase_request import export as pr_export
from app.modules.purchase_request.model import PurchaseRequest
from app.modules.survey_request import controller as sr_ctl
from app.modules.survey_request import export as sr_export
from app.modules.survey_request.model import SurveyRequest
from app.modules.user.model import User

#  Mỗi chứng từ: (entity, model, controller, module export, trạng thái sau duyệt đặc trưng).
DOCS = {
    "purchase_order": (PurchaseOrder, po_ctl, po_export, "received"),
    "purchase_request": (PurchaseRequest, pr_ctl, pr_export, "purchasing"),
    "survey_request": (SurveyRequest, sr_ctl, sr_export, "survey_done"),
}


def _request(qs: str = "") -> Request:
    return Request({"type": "http", "method": "GET", "path": "/api/x", "query_string": qs.encode(),
                    "headers": []})


def _add(db, seed, entity, code, status, approver):
    model = DOCS[entity][0]
    extra = {"order_date": "2026-12-01"} if entity == "purchase_order" else {"purpose": "mua"}
    db.add(model(code=code, company_id=seed.company_id, status=status, approver_employee_id=approver,
                 created_by=seed.u_nstm_id, updated_by=seed.u_nstm_id, **extra))


def _codes(db, user, entity, qs: str) -> set[str]:
    _, ctl, _, _ = DOCS[entity]
    return {row.code for row in ctl._list_query(_request(qs), db, user).all()}


def _world(db, seed, cap_quyen, entity, approve=True):
    """Tài khoản người yêu cầu (nhân sự `emp_req`) xem + (tùy) duyệt toàn hệ một chứng từ."""
    user = db.get(User, seed.u_req_id)
    cap_quyen(user.id, entity, scope="all", read=True, approve=approve)
    me, other = seed.emp_req_id, seed.emp_tp_id
    later = DOCS[entity][3]
    _add(db, seed, entity, "CHO-MINH", "submitted", me)
    _add(db, seed, entity, "CHO-NGUOI-KHAC", "submitted", other)
    _add(db, seed, entity, "DA-DUYET-MINH", "approved", me)
    _add(db, seed, entity, "SAU-DUYET-MINH", later, me)
    _add(db, seed, entity, "NHAP-MINH", "draft", me)
    _add(db, seed, entity, "TRA-LAI-MINH", "rejected", me)
    _add(db, seed, entity, "TU-CHOI-MINH", "cancelled", me)
    _add(db, seed, entity, "DA-DUYET-NGUOI-KHAC", "approved", other)
    _add(db, seed, entity, "TRONG", "submitted", 0)
    db.commit()
    return user, other


@pytest.mark.parametrize("entity", list(DOCS))
def test_cho_toi_duyet_khop_bong_menu(db, seed, cap_quyen, entity):
    user, _ = _world(db, seed, cap_quyen, entity)

    got = _codes(db, user, entity, "my_approval=pending")

    assert got == {"CHO-MINH"}
    badges = json.loads(menu_badges(db=db, user=user).body)["data"]
    assert badges[entity] == len(got)


@pytest.mark.parametrize("entity", list(DOCS))
def test_toi_da_duyet_gom_ca_trang_thai_sau_loai_nhap_tra_lai_tu_choi(db, seed, cap_quyen, entity):
    user, _ = _world(db, seed, cap_quyen, entity)

    assert _codes(db, user, entity, "my_approval=approved") == {"DA-DUYET-MINH", "SAU-DUYET-MINH"}


@pytest.mark.parametrize("entity", list(DOCS))
def test_loc_theo_truong_phong_phe_duyet_khac(db, seed, cap_quyen, entity):
    user, other = _world(db, seed, cap_quyen, entity)

    assert _codes(db, user, entity, f"approver_employee_id={other}") == {"CHO-NGUOI-KHAC",
                                                                        "DA-DUYET-NGUOI-KHAC"}


@pytest.mark.parametrize("entity", list(DOCS))
def test_ghep_and_voi_trang_thai_va_voi_o_kia(db, seed, cap_quyen, entity):
    user, other = _world(db, seed, cap_quyen, entity)

    assert _codes(db, user, entity, "my_approval=approved&status=approved") == {"DA-DUYET-MINH"}
    assert _codes(db, user, entity, "my_approval=pending&status=approved") == set()
    #  Hai ô loại trừ nhau ở giao diện; máy chủ nhận cả hai thì AND (không lỗi).
    assert _codes(db, user, entity, f"my_approval=pending&approver_employee_id={other}") == set()
    assert _codes(db, user, entity, f"status=submitted&approver_employee_id={other}") == {"CHO-NGUOI-KHAC"}


@pytest.mark.parametrize("entity", list(DOCS))
def test_gia_tri_la_thi_khong_loc(db, seed, cap_quyen, entity):
    user, _ = _world(db, seed, cap_quyen, entity)

    assert len(_codes(db, user, entity, "my_approval=")) == 9
    assert len(_codes(db, user, entity, "my_approval=abc")) == 9


@pytest.mark.parametrize("entity", list(DOCS))
def test_tai_khoan_khong_gan_nhan_su_ra_rong(db, seed, cap_quyen, entity):
    user, _ = _world(db, seed, cap_quyen, entity)
    user.employee_id = 0

    assert _codes(db, user, entity, "my_approval=pending") == set()
    assert _codes(db, user, entity, "my_approval=approved") == set()


@pytest.mark.parametrize("entity", list(DOCS))
def test_khong_quyen_duyet_thi_cho_toi_duyet_rong(db, seed, cap_quyen, entity):
    """Được chọn làm người duyệt nhưng tài khoản chỉ có quyền xem: không có việc chờ mình duyệt (khớp bóng menu,
    bóng vắng mặt). *Tôi đã duyệt* là sự thật dữ liệu nên vẫn lọc theo ô người duyệt."""
    user, _ = _world(db, seed, cap_quyen, entity, approve=False)

    assert _codes(db, user, entity, "my_approval=pending") == set()
    assert _codes(db, user, entity, "my_approval=approved") == {"DA-DUYET-MINH", "SAU-DUYET-MINH"}


def test_cho_toi_duyet_van_loc_pham_vi_duyet(db, seed, cap_quyen):
    """Được chọn ở ô người duyệt nhưng phạm vi duyệt không phủ phiếu (bóng menu không đếm): lọc cũng không ra."""
    user = db.get(User, seed.u_req_id)
    cap_quyen(user.id, "purchase_request", scope="all", read=True)
    cap_quyen(user.id, "purchase_request", scope="own", approve=True)
    _add(db, seed, "purchase_request", "NGUOI-KHAC-LAP", "submitted", seed.emp_req_id)
    db.add(PurchaseRequest(code="MINH-LAP", purpose="mua", status="submitted",
                           approver_employee_id=seed.emp_req_id, created_by=user.id, updated_by=user.id))
    db.commit()

    assert _codes(db, user, "purchase_request", "my_approval=pending") == {"MINH-LAP"}
    assert json.loads(menu_badges(db=db, user=user).body)["data"]["purchase_request"] == 1


@pytest.mark.parametrize("entity", list(DOCS))
def test_xuat_excel_di_cung_bo_loc(db, seed, cap_quyen, entity, monkeypatch):
    user, _ = _world(db, seed, cap_quyen, entity)
    _, ctl, export_module, _ = DOCS[entity]
    captured: list = []
    monkeypatch.setattr(export_module, "build_rows", lambda _db, docs, *_a: captured.extend(docs) or [])

    ctl.export_xlsx(_request("my_approval=pending"), ids="", cols="", db=db, user=user)

    assert {doc.code for doc in captured} == {"CHO-MINH"}


@pytest.mark.parametrize("entity", ["purchase_request", "survey_request"])
def test_danh_sach_co_ten_truong_phong_phe_duyet(db, seed, cap_quyen, entity):
    user, _ = _world(db, seed, cap_quyen, entity)
    pg = {"page": 1, "page_size": 50, "offset": 0, "limit": 50}
    route = pr_ctl.list_pr if entity == "purchase_request" else sr_ctl.list_
    rows = json.loads(route(_request(), pg=pg, db=db, user=user).body)["data"]["items"]
    names = {row["code"]: row["approver_name"] for row in rows}

    assert names["CHO-MINH"] == "Người YC"
    assert names["CHO-NGUOI-KHAC"] == "Trưởng Phòng"
    assert names["TRONG"] == ""


def _overview(db, user) -> dict:
    return json.loads(overview(db=db, user=user).body)["data"]


def test_trang_chu_nguoi_duyet_thay_so_cho_chinh_minh_duyet(db, seed, cap_quyen):
    user = db.get(User, seed.u_req_id)
    for entity in DOCS:
        cap_quyen(user.id, entity, scope="all", read=True, approve=True)
        _add(db, seed, entity, f"{entity}-CHO-MINH", "submitted", seed.emp_req_id)
        _add(db, seed, entity, f"{entity}-CHO-NGUOI-KHAC", "submitted", seed.emp_tp_id)
    db.commit()

    data = _overview(db, user)
    badges = json.loads(menu_badges(db=db, user=user).body)["data"]

    assert data["kpi"]["pr_pending"] == badges["purchase_request"] == 1
    assert data["kpi"]["sr_pending"] == badges["survey_request"] == 1
    assert data["kpi"]["po_pending"] == badges["purchase_order"] == 1
    assert sorted(data["my_pending_kpis"]) == ["po_pending", "pr_pending", "sr_pending"]


def test_trang_chu_nguoi_khong_quyen_duyet_giu_so_theo_pham_vi_xem(db, seed, cap_quyen):
    user = db.get(User, seed.u_req_id)
    for entity in DOCS:
        cap_quyen(user.id, entity, scope="all", read=True)
        _add(db, seed, entity, f"{entity}-CHO-MINH", "submitted", seed.emp_req_id)
        _add(db, seed, entity, f"{entity}-CHO-NGUOI-KHAC", "submitted", seed.emp_tp_id)
    db.commit()

    data = _overview(db, user)

    assert (data["kpi"]["pr_pending"], data["kpi"]["sr_pending"], data["kpi"]["po_pending"]) == (2, 2, 2)
    assert data["my_pending_kpis"] == []
