"""bao-CR-819 — SỬA HỢP ĐỒNG KHÔNG ĐƯỢC ĐẨY NÓ RA NGOÀI PHẠM VI CỦA MÌNH.

Lỗ hổng: `PATCH /api/contracts/{cid}` kiểm phạm vi trên hợp đồng TRƯỚC khi sửa, nhưng không
kiểm lại sau khi đổi `company_id`. Người có `contract.write` phạm vi công ty A đổi được
hợp đồng sang công ty B (ngoài phạm vi), tức ghi dữ liệu vào chỗ mình không được ghi, rồi
chính họ không thấy lại hợp đồng đó nữa.

Cách vá theo đúng đường lập hợp đồng (CR-117): áp giá trị mới, `flush`, hỏi lại
`apply_scope(..., "write")`; lọt ra ngoài thì rollback và trả 403.

Khuôn hồ sơ quyền và cách giả lập `get_perm_profile` lấy từ `test_pham_vi_hop_dong_cr117.py`.
"""
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.modules.contract import controller as ct
from app.modules.contract.model import Contract
from app.modules.contract.schema import ContractUpdate

USER_ID = 10
CTY_A, CTY_B, CTY_C = 101, 202, 303

_ACTIONS = ("read", "create", "write", "delete", "approve", "cancel", "print", "export")


def _profile(scope="company", company_id=CTY_A, inc=None):
    """Hồ sơ quyền tối thiểu, đúng hình dạng `get_perm_profile` trả về."""
    perms = {a: True for a in _ACTIONS}
    perms["scope"] = scope
    return {
        "grants": [{"role_id": 1, "perms": {"contract": perms},
                    "scope": {"inc": inc or {}, "exc": {}}}],
        "company_id": company_id, "dept_id": 0, "dept_name": "",
        "employee_id": 0, "emp_code": "", "emp_name": "",
    }


@pytest.fixture
def hd_a(db):
    """Một hợp đồng của pháp nhân A."""
    c = Contract(code="HD-A1", company_id=CTY_A, party_type="supplier",
                 title="Hợp đồng HD-A1", status="active", created_by=99)
    db.add(c)
    db.commit()
    return c


@pytest.fixture
def gia_lap_ho_so(monkeypatch):
    """Thay `get_perm_profile` trong module controller — hàm thật đọc DB và có bộ đệm 60s."""
    def _dat(profile):
        monkeypatch.setattr(ct, "get_perm_profile", lambda db, user: profile)
        return SimpleNamespace(id=USER_ID)
    return _dat


def _company_of(db, cid):
    db.expire_all()
    return db.get(Contract, cid).company_id


def test_pham_vi_cong_ty_a_doi_sang_cong_ty_b_bi_chan(db, hd_a, gia_lap_ho_so):
    user = gia_lap_ho_so(_profile(scope="company", company_id=CTY_A))

    with pytest.raises(HTTPException) as e:
        ct.update_(hd_a.id, ContractUpdate(company_id=CTY_B), db, user)
    assert e.value.status_code in (403, 422)
    assert _company_of(db, hd_a.id) == CTY_A


def test_bi_chan_thi_cac_truong_khac_gui_kem_cung_khong_luu(db, hd_a, gia_lap_ho_so):
    """Chặn là hủy cả lượt sửa, không được để lọt nửa chừng (đổi tên mà giữ công ty)."""
    user = gia_lap_ho_so(_profile(scope="company", company_id=CTY_A))

    with pytest.raises(HTTPException):
        ct.update_(hd_a.id, ContractUpdate(company_id=CTY_B, title="Đổi lén"), db, user)
    db.expire_all()
    assert db.get(Contract, hd_a.id).title == "Hợp đồng HD-A1"


def test_pham_vi_cong_ty_sua_truong_khac_van_duoc(db, hd_a, gia_lap_ho_so):
    user = gia_lap_ho_so(_profile(scope="company", company_id=CTY_A))

    ct.update_(hd_a.id, ContractUpdate(title="Tên mới"), db, user)
    db.expire_all()
    assert db.get(Contract, hd_a.id).title == "Tên mới"


def test_doi_sang_cong_ty_trong_pham_vi_van_duoc(db, hd_a, gia_lap_ho_so):
    """Người được chọn đích danh hai pháp nhân A và B: chuyển A sang B là hợp lệ."""
    user = gia_lap_ho_so(_profile(scope="all", inc={"company": [CTY_A, CTY_B]}))

    ct.update_(hd_a.id, ContractUpdate(company_id=CTY_B), db, user)
    assert _company_of(db, hd_a.id) == CTY_B


def test_chon_dich_danh_hai_cong_ty_doi_sang_cong_ty_thu_ba_bi_chan(db, hd_a, gia_lap_ho_so):
    user = gia_lap_ho_so(_profile(scope="all", inc={"company": [CTY_A, CTY_B]}))

    with pytest.raises(HTTPException) as e:
        ct.update_(hd_a.id, ContractUpdate(company_id=CTY_C), db, user)
    assert e.value.status_code in (403, 422)
    assert _company_of(db, hd_a.id) == CTY_A


def test_admin_pham_vi_tat_ca_doi_cong_ty_van_duoc(db, hd_a, gia_lap_ho_so):
    """Cấu hình hiện hành của quản lý thu mua / quản trị: bản vá không được đổi hành vi này."""
    user = gia_lap_ho_so(_profile(scope="all"))

    ct.update_(hd_a.id, ContractUpdate(company_id=CTY_B), db, user)
    assert _company_of(db, hd_a.id) == CTY_B
