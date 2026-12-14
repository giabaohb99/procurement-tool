"""Phiếu khai mã mới có duyệt (QLSX đợt đầu, kế hoạch 261128 P2, CN-SX-03).

Luồng Nháp → Chờ duyệt → Chờ mã MISA → Đã kích hoạt, nhánh trả lại / hủy; mỗi bước một dòng sổ vết. Tạm chốt A2: Kế toán
ghi mã MISA, hệ kích hoạt ngay (tạo mã hàng + thuộc tính). Kết cục của bộ máy duyệt gọi thẳng hàm hook với một phiên giả.
"""
import io
from types import SimpleNamespace

import pytest

from app.core.decision_codes import DecisionAction as A
from app.core.item_master_codes import AttributeDataType as T, ItemCodeRequestStatus as S, ItemCodeRule as R
from app.core.item_master_codes import ItemKind as K
from app.modules.decision_log.model import DecisionLog
from app.modules.item_code_request import approval_bridge
from app.modules.item_code_request.model import ItemCodeRequest
from app.modules.item_master.model import Attribute, AttributeOption, CodeTypeAttribute, ItemCodeType, ProductAttribute
from app.modules.product.model import Product
from app.modules.user.model import User
from hdld_factory import client_as  # noqa: F401  (fixture)

URL = "/api/item-code-requests"


@pytest.fixture
def cpt(db):
    t = ItemCodeType(code="CPT", name="Chai PET tròn", item_kind=int(K.PACKAGING), code_rule=int(R.SEQUENCE),
                     number_width=4)
    co = Attribute(code="co_chai", name="Cổ chai", data_type=int(T.NUMBER))
    mau = Attribute(code="mau", name="Màu", data_type=int(T.SELECT))
    db.add_all([t, co, mau])
    db.flush()
    trang = AttributeOption(attribute_id=mau.id, value="Trắng")
    db.add(trang)
    db.add_all([CodeTypeAttribute(code_type_id=t.id, attribute_id=co.id, is_required=True, is_identity=True, sort_order=1),
                CodeTypeAttribute(code_type_id=t.id, attribute_id=mau.id, is_required=True, is_identity=True,
                                  sort_order=2)])
    db.commit()
    return SimpleNamespace(type_id=t.id, co=co.id, mau=mau.id, trang=trang.id)


def _user(db, email):
    u = User(email=email, is_active=True)
    db.add(u)
    db.commit()
    return u


@pytest.fixture
def actors(db, seed, cap_quyen, client_as, cpt):  # noqa: F811
    cap_quyen(seed.u_req_id, "item_code_request", scope="own", read=True, create=True)
    cap_quyen(seed.u_nstm_id, "item_code_request", scope="all", read=True, approve=True, cancel=True)
    kt = _user(db, "ke-toan@example.com")
    cap_quyen(kt.id, "item_code_request", scope="all", read=True, write=True, export=True)
    return SimpleNamespace(khai=client_as(db.get(User, seed.u_req_id)), duyet=client_as(db.get(User, seed.u_nstm_id)),
                           kt=client_as(kt), cpt=cpt)


def _body(cpt, **over):
    base = {"code_type_id": cpt.type_id, "name": "Chai PET tròn cổ 35 500ml trắng", "unit": "Cái",
            "attributes": [{"attribute_id": cpt.co, "value": "35"}, {"attribute_id": cpt.mau, "value": cpt.trang}]}
    base.update(over)
    return base


def _new(actors, **over):
    r = actors.khai.post(URL, json=_body(actors.cpt, **over))
    assert r.status_code == 200, r.text
    return r.json()["data"]


def _actions(db, rid):
    return [d.action for d in db.query(DecisionLog).filter_by(entity="item_code_request", entity_id=rid)
            .order_by(DecisionLog.id)]


def test_di_tron_luong_va_kich_hoat_ma(db, actors):
    req = _new(actors)
    assert req["status"] == S.DRAFT and req["proposed_code"] == "CPT0001" and req["code"].startswith("KMM")
    rid = req["id"]
    assert actors.khai.post(f"{URL}/{rid}/submit").json()["data"]["status"] == S.PENDING
    assert actors.duyet.post(f"{URL}/{rid}/approve").json()["data"]["status"] == S.APPROVED
    r = actors.kt.post(f"{URL}/{rid}/misa", json={"misa_code": "cpt0001"})
    assert r.status_code == 200, r.text
    data = r.json()["data"]
    assert data["status"] == S.ACTIVATED and data["misa_code"] == "CPT0001" and data["product_id"]
    p = db.query(Product).filter_by(code="CPT0001").one()
    assert p.code_type_id == actors.cpt.type_id and p.unit == "Cái"
    assert db.query(ProductAttribute).filter_by(product_id=p.id).count() == 2
    assert _actions(db, rid) == [A.SUBMIT, A.APPROVE, A.ACTIVATE]
    decisions = actors.khai.get(f"{URL}/{rid}/decisions").json()["data"]
    assert decisions[-1]["evidence"][0] == {"label": "Mã MISA", "value": "CPT0001"}


def test_nhap_thieu_bat_buoc_luu_duoc_nhung_khong_gui_duoc(db, actors):
    req = _new(actors, attributes=[{"attribute_id": actors.cpt.co, "value": "35"}])
    r = actors.khai.post(f"{URL}/{req['id']}/submit")
    assert r.status_code == 422 and "Màu" in r.json()["error"]["message"]
    assert _actions(db, req["id"]) == []


def test_trung_dinh_danh_voi_ma_da_co_thi_khong_gui_duoc(db, actors):
    cpt = actors.cpt
    p = Product(code="CPT0009", name="Chai cũ", code_type_id=cpt.type_id)
    db.add(p)
    db.flush()
    db.add_all([ProductAttribute(product_id=p.id, attribute_id=cpt.co, value_text="35", value_num=35),
                ProductAttribute(product_id=p.id, attribute_id=cpt.mau, value_text="Trắng", value_option_id=cpt.trang)])
    db.commit()
    req = _new(actors)
    r = actors.khai.post(f"{URL}/{req['id']}/submit")
    assert r.status_code == 409 and "CPT0009" in r.json()["error"]["message"]


def test_nguoi_khai_khong_tu_duyet(db, actors, seed, cap_quyen):
    cap_quyen(seed.u_req_id, "item_code_request", scope="all", read=True, approve=True)
    req = _new(actors)
    actors.khai.post(f"{URL}/{req['id']}/submit")
    r = actors.khai.post(f"{URL}/{req['id']}/approve")
    assert r.status_code == 400 and "không tự duyệt" in r.json()["error"]["message"]


def test_tra_lai_bat_buoc_ly_do_roi_sua_gui_lai(db, actors):
    rid = _new(actors)["id"]
    actors.khai.post(f"{URL}/{rid}/submit")
    assert actors.duyet.post(f"{URL}/{rid}/return", json={"reason": " "}).status_code == 400
    r = actors.duyet.post(f"{URL}/{rid}/return", json={"reason": "Sai màu, kiểm lại mẫu"})
    assert r.json()["data"]["status"] == S.RETURNED and r.json()["data"]["decision_note"] == "Sai màu, kiểm lại mẫu"
    assert actors.duyet.patch(f"{URL}/{rid}", json={"name": "Người khác sửa"}).status_code == 403
    assert actors.khai.patch(f"{URL}/{rid}", json={"name": "Chai PET tròn cổ 35 500ml trắng trong"}).status_code == 200
    assert actors.khai.post(f"{URL}/{rid}/submit").json()["data"]["status"] == S.PENDING
    assert _actions(db, rid) == [A.SUBMIT, A.RETURN, A.SUBMIT]


def test_ghi_ma_misa_sai_bi_chan(db, actors):
    rid = _new(actors)["id"]
    assert actors.kt.post(f"{URL}/{rid}/misa", json={"misa_code": "CPT0001"}).status_code == 400   # chưa duyệt
    actors.khai.post(f"{URL}/{rid}/submit")
    actors.duyet.post(f"{URL}/{rid}/approve")
    assert actors.kt.post(f"{URL}/{rid}/misa", json={"misa_code": "NAP0001"}).status_code == 400    # sai tiền tố
    assert actors.kt.post(f"{URL}/{rid}/misa", json={"misa_code": "CPT01"}).status_code == 400      # sai mẫu số
    db.add(Product(code="CPT0002", name="Đã có"))
    db.commit()
    assert actors.kt.post(f"{URL}/{rid}/misa", json={"misa_code": "CPT0002"}).status_code == 409
    assert actors.khai.post(f"{URL}/{rid}/misa", json={"misa_code": "CPT0003"}).status_code == 403  # không có quyền ghi
    assert db.get(ItemCodeRequest, rid).status == S.APPROVED


def test_pham_vi_nguoi_khai_chi_thay_phieu_minh(db, actors, cap_quyen, client_as):  # noqa: F811
    rid = _new(actors)["id"]
    other = _user(db, "thiet-ke@example.com")
    cap_quyen(other.id, "item_code_request", scope="own", read=True, create=True)
    c = client_as(other)
    assert c.get(f"{URL}/{rid}").status_code == 404
    assert c.get(URL).json()["data"]["total"] == 0
    assert actors.duyet.get(URL).json()["data"]["total"] == 1


def test_huy_can_ly_do_va_phieu_huy_khong_gui_lai_duoc(db, actors):
    rid = _new(actors)["id"]
    assert actors.khai.post(f"{URL}/{rid}/cancel", json={"reason": ""}).status_code == 400
    assert actors.khai.post(f"{URL}/{rid}/cancel", json={"reason": "Khai trùng"}).json()["data"]["status"] == S.CANCELLED
    assert actors.khai.post(f"{URL}/{rid}/submit").status_code == 400
    assert _actions(db, rid) == [A.CANCEL]


def test_ket_cuc_cua_bo_may_duyet(db, actors):
    ids = []
    for _ in range(3):
        rid = _new(actors)["id"]
        actors.khai.post(f"{URL}/{rid}/submit")
        ids.append(rid)
    approver = SimpleNamespace(updated_by=db.query(User).filter_by(email="ke-toan@example.com").one().id,
                               finish_reason="")
    approval_bridge._on_approved(db, ids[0], approver)
    approval_bridge._on_returned(db, ids[1], SimpleNamespace(updated_by=approver.updated_by, finish_reason="Thiếu ảnh"))
    approval_bridge._on_rejected(db, ids[2], SimpleNamespace(updated_by=approver.updated_by, finish_reason="Không cần"))
    db.commit()
    assert [db.get(ItemCodeRequest, i).status for i in ids] == [S.APPROVED, S.RETURNED, S.CANCELLED]
    assert _actions(db, ids[1])[-1] == A.RETURN and _actions(db, ids[2])[-1] == A.REJECT


def test_xuat_danh_sach_cho_misa(db, actors):
    import openpyxl

    rid = _new(actors)["id"]
    _new(actors, name="Phiếu còn nháp")
    actors.khai.post(f"{URL}/{rid}/submit")
    actors.duyet.post(f"{URL}/{rid}/approve")
    r = actors.kt.get(f"{URL}/export/misa")
    assert r.status_code == 200
    ws = openpyxl.load_workbook(io.BytesIO(r.content)).active
    assert ws.max_row == 2 and ws.cell(row=2, column=3).value == "CPT0001"
    assert actors.khai.get(f"{URL}/export/misa").status_code == 403
