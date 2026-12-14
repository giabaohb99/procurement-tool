"""QLSX đợt đầu (kế hoạch 261128 P1, câu 11 + 12 chốt 30/11/2026).

- Câu 12: loại mã có hạn tạo mã mới (`create_until`, BTPM tới 31/12/2026) — quá hạn thì chặn TẠO / GỢI Ý mã mới, không chặn
  gắn loại cho mã cũ.
- Câu 11: bảng mã NCC gia công → mã DEGO. QLDL chốt (`approve`), NCC không xác nhận. Một mã NCC có thể là BỘ nhiều mã DEGO
  (Hà Long: chai + nắp, phát hiện khi nạp thử 1.600 dòng). Sửa mã / số lượng của dòng đã chốt thì quay về Chưa chốt.
"""
from datetime import date

import pytest
from fastapi import HTTPException
from pydantic import ValidationError

from app.core.item_master_codes import ItemCodeRule as R, ItemKind as K, SupplierItemMapStatus as S
from app.modules.item_master import service
from app.modules.item_master.model import ItemCodeType, SupplierItemMap
from app.modules.item_master.schema import ItemCodeTypeCreate, SupplierItemMapCreate
from app.modules.product.model import Product
from app.modules.supplier.model import Supplier
from app.modules.user.model import User
from hdld_factory import client_as  # noqa: F401  (fixture)

MAPS = "/api/supplier-item-maps"


# ── Câu 12: hạn tạo mã mới ──────────────────────────────────────────────────────
@pytest.fixture
def btpm(db):
    t = ItemCodeType(code="BTPM", name="BTP mua", item_kind=int(K.SEMI_FINISHED), code_rule=int(R.SEQUENCE),
                     number_width=4, create_until=date(2026, 12, 31))
    db.add(t)
    db.flush()
    return t


@pytest.mark.parametrize("today,blocked", [(date(2026, 12, 31), False), (date(2027, 1, 1), True)])
def test_qua_han_thi_chan_tao_va_goi_y_ma_moi(db, btpm, monkeypatch, today, blocked):
    monkeypatch.setattr("app.core.vn_time.vn_today", lambda: today)
    if blocked:
        with pytest.raises(HTTPException) as exc:
            service.check_code_matches_type(db, "BTPM0001", btpm.id, creating=True)
        assert "31/12/2026" in exc.value.detail
        with pytest.raises(HTTPException):
            service.suggest_code(db, btpm)
    else:
        assert service.check_code_matches_type(db, "BTPM0001", btpm.id, creating=True).id == btpm.id
        assert service.suggest_code(db, btpm) == "BTPM0001"


def test_qua_han_van_gan_loai_cho_ma_cu_duoc(db, btpm, monkeypatch):
    monkeypatch.setattr("app.core.vn_time.vn_today", lambda: date(2028, 5, 1))
    assert service.check_code_matches_type(db, "BTPM9126", btpm.id, creating=False).id == btpm.id


@pytest.mark.parametrize("bad", [date(1, 1, 1), date(9999, 12, 31)])
def test_schema_han_tao_ma_chan_nam_vo_ly(bad):
    with pytest.raises(ValidationError):
        ItemCodeTypeCreate(code="BTPM", name="x", create_until=bad)


# ── Câu 11: mã NCC gia công ─────────────────────────────────────────────────────
@pytest.fixture
def catalog(db):
    db.add_all([Supplier(code="Hà Long", name="CÔNG TY CỔ PHẦN HÓA CHẤT NÔNG NGHIỆP HÀ LONG"),
                Product(code="CPT0114", name="Chai PET tròn"), Product(code="NAP0048", name="Nắp"),
                Product(code="NTN3458", name="Túi nhôm")])
    db.commit()


@pytest.fixture
def qldl(db, seed, cap_quyen, client_as, catalog):  # noqa: F811
    """QLDL nhập cặp mã (không có quyền chốt)."""
    cap_quyen(seed.u_req_id, "supplier_item_map", scope="all", read=True, create=True, write=True)
    return client_as(db.get(User, seed.u_req_id))


@pytest.fixture
def chot(db, seed, cap_quyen, client_as, catalog):  # noqa: F811
    """Người chốt — một tài khoản KHÁC người nhập (chốt 30/11/2026: tách hai người)."""
    cap_quyen(seed.u_nstm_id, "supplier_item_map", scope="all", read=True, approve=True)
    return client_as(db.get(User, seed.u_nstm_id))


def _body(**over):
    base = {"supplier_code": "Hà Long", "supplier_item_code": "CHIDA00119", "supplier_item_name": "Chai 450ml",
            "product_code": "CPT0114"}
    base.update(over)
    return base


def test_schema_ma_ncc_chan_o_trong_va_so_luong_vo_ly():
    for bad in ({"supplier_item_code": "  "}, {"product_code": ""}, {"qty_per_unit": 0}, {"qty_per_unit": -1},
                {"supplier_item_code": "x" * 51}):
        with pytest.raises(ValidationError):
            SupplierItemMapCreate(**_body(**bad))


def test_khai_ma_ncc_kiem_ncc_va_ma_dego_co_that(db, qldl):
    assert qldl.post(MAPS, json=_body(supplier_code="Không có")).status_code == 400
    assert qldl.post(MAPS, json=_body(product_code="CPT9999")).status_code == 400
    r = qldl.post(MAPS, json=_body())
    assert r.status_code in (200, 201)
    assert r.json()["data"]["status"] == int(S.DRAFT)


def test_mot_ma_ncc_la_bo_nhieu_ma_dego_nhung_khong_trung_y(db, qldl):
    """Hà Long: CHIDA00119 = chai CPT0114 + nắp NAP0048 — hai dòng cùng mã NCC hợp lệ; dòng thứ ba trùng y thì 409."""
    assert qldl.post(MAPS, json=_body()).status_code in (200, 201)
    assert qldl.post(MAPS, json=_body(product_code="NAP0048")).status_code in (200, 201)
    assert qldl.post(MAPS, json=_body()).status_code == 409
    assert db.query(SupplierItemMap).filter_by(supplier_item_code="CHIDA00119").count() == 2


def test_chot_va_bo_chot(db, qldl, chot):
    mid = qldl.post(MAPS, json=_body()).json()["data"]["id"]
    r = chot.post(f"{MAPS}/confirm", json={"ids": [mid]})
    assert r.status_code == 200 and r.json()["data"]["changed"] == 1
    row = db.get(SupplierItemMap, mid)
    db.refresh(row)
    assert row.status == S.CONFIRMED and row.confirmed_by and row.confirmed_at
    assert chot.post(f"{MAPS}/confirm", json={"ids": [mid]}).json()["data"]["changed"] == 0   # đã chốt: bỏ qua
    assert chot.post(f"{MAPS}/unconfirm", json={"ids": [mid]}).json()["data"]["changed"] == 1
    db.refresh(row)
    assert row.status == S.DRAFT and row.confirmed_by == 0 and row.confirmed_at is None
    #  Bỏ chốt không biến người chốt thành người nhập: chốt lại được.
    assert chot.post(f"{MAPS}/confirm", json={"ids": [mid]}).json()["data"]["changed"] == 1


def test_sua_ma_cua_dong_da_chot_thi_phai_chot_lai(db, qldl, chot):
    mid = qldl.post(MAPS, json=_body()).json()["data"]["id"]
    chot.post(f"{MAPS}/confirm", json={"ids": [mid]})
    assert qldl.patch(f"{MAPS}/{mid}", json={"note": "chỉ sửa ghi chú"}).json()["data"]["status"] == int(S.CONFIRMED)
    assert qldl.patch(f"{MAPS}/{mid}", json={"qty_per_unit": 2}).json()["data"]["status"] == int(S.DRAFT)


def test_khong_chot_dong_ngung_dung_hoac_ma_dego_da_mat(db, qldl, chot):
    inactive = SupplierItemMap(supplier_code="Hà Long", supplier_item_code="X1", product_code="CPT0114",
                               status=int(S.INACTIVE))
    orphan = SupplierItemMap(supplier_code="Hà Long", supplier_item_code="X2", product_code="BTPR9030",
                             status=int(S.DRAFT))
    db.add_all([inactive, orphan])
    db.commit()
    assert chot.post(f"{MAPS}/confirm", json={"ids": [inactive.id]}).status_code == 400
    r = chot.post(f"{MAPS}/confirm", json={"ids": [orphan.id]})
    assert r.status_code == 400 and "BTPR9030" in r.json()["error"]["message"]
    rows = qldl.get(f"{MAPS}?supplier_item_code=X2").json()["data"]["items"]
    assert rows[0]["product_exists"] is False


def test_khong_co_quyen_duyet_thi_khong_chot_duoc(db, qldl):
    mid = qldl.post(MAPS, json=_body()).json()["data"]["id"]
    assert qldl.post(f"{MAPS}/confirm", json={"ids": [mid]}).status_code == 403   # quyền kiểm TRƯỚC thân gửi lên


def test_nguoi_nhap_khong_tu_chot_ke_ca_khi_co_quyen_chot(db, seed, cap_quyen, client_as, catalog, chot):  # noqa: F811
    """Một người giữ cả hai vai trò vẫn không tự chốt dòng mình tạo hay sửa; người khác chốt thì được."""
    cap_quyen(seed.u_req_id, "supplier_item_map", scope="all", read=True, create=True, write=True, approve=True)
    both = client_as(db.get(User, seed.u_req_id))
    mid = both.post(MAPS, json=_body()).json()["data"]["id"]
    r = both.post(f"{MAPS}/confirm", json={"ids": [mid]})
    assert r.status_code == 400 and "Người nhập" in r.json()["error"]["message"]
    #  Vai trò chốt không thêm được dòng; người khác người nhập thì chốt được.
    other = chot.post(MAPS, json=_body(product_code="NAP0048"))   # không có quyền tạo
    assert other.status_code == 403
    assert chot.post(f"{MAPS}/confirm", json={"ids": [mid]}).json()["data"]["changed"] == 1


def test_dong_nap_bang_script_ai_co_quyen_cung_chot_duoc(db, qldl, chot):
    row = SupplierItemMap(supplier_code="Hà Long", supplier_item_code="S1", product_code="CPT0114", status=int(S.DRAFT))
    db.add(row)
    db.commit()
    assert row.created_by == 0
    assert chot.post(f"{MAPS}/confirm", json={"ids": [row.id]}).json()["data"]["changed"] == 1


def test_vai_tro_mau_tach_nguoi_nhap_va_nguoi_chot():
    from app.seed import ROLE_DESCRIPTIONS, STD_ROLES

    def actions(role):
        return set(STD_ROLES[role]["perms"]["supplier_item_map"][0])

    assert "approve" not in actions("prod_data_admin") and {"create", "write"} <= actions("prod_data_admin")
    assert "approve" in actions("prod_map_approver") and not {"create", "write"} & actions("prod_map_approver")
    assert "approve" not in actions("pur_admin") and "write" in actions("pur_admin")
    #  Mọi nhân sự xem được bảng (không có giá).
    assert all("read" in info["perms"]["supplier_item_map"][0] for info in STD_ROLES.values())
    assert {"prod_data_admin", "prod_map_approver"} <= set(ROLE_DESCRIPTIONS)


def test_chot_danh_sach_rong_hoac_id_khong_ton_tai(db, chot):
    assert chot.post(f"{MAPS}/confirm", json={"ids": []}).status_code == 422
    assert chot.post(f"{MAPS}/confirm", json={"ids": [987654]}).status_code == 404
