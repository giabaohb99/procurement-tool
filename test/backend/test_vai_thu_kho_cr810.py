"""bao-CR-810 phase-02 mục 7.3 (chủ dự án chốt 15/12/2026): vai thủ kho chính thức `stock_keeper`.

- Đúng bảng quyền mục 7.3; không có `stock_value`, `stock_scrap`, `stock_doc.cancel`, `stock_doc.export`, `stock.write`.
- Seed chạy hai lần không đổi thêm; seed prod (cùng `seed_standard_roles`) tạo vai khi chưa có, không ghi đè vai đã sửa, không gán ai.
- Thủ kho chưa gán kho không thấy phiếu; gán kho rồi thì xác nhận được ở kho mình, không ở kho khác, không hủy được phiếu.
- Người có cả hai vai thủ kho và quản lý sản xuất hủy được phiếu.
Phần *Thực xuất* và *Nhận hàng* của chuyển hai bước thêm khi phần A (Agent 2) lên.
"""
from decimal import Decimal

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả
from kho_factory import make_doc
from nhan_hang_factory import assign_keeper, make_user
from test_pham_vi_cua_minh_luot4_cr810 import _with_company
from test_pham_vi_cua_minh_theo_kho_cr810 import _bal, env  # noqa: F401

D = Decimal
CATALOG = {entity: (["read"], "all") for entity in ("warehouse", "product", "supplier", "company", "unit")}


def _role(db, code):
    from app.modules.role.model import Role

    return db.query(Role).filter(Role.code == code).one()


def _perm_rows(db, code):
    """Quyền của vai trên DB: khóa -> (hành động, phạm vi)."""
    from app.modules.role.model import Permission

    actions = ("read", "create", "write", "delete", "approve", "cancel", "print", "export", "import")
    rows = db.query(Permission).filter(Permission.role_id == _role(db, code).id).all()
    return {p.entity: (sorted(a for a in actions if getattr(p, f"can_{a}")), p.scope) for p in rows}


def _give_roles(env, user, *codes):
    from app.core.auth import perm_cache_clear
    from app.modules.user.model import UserRole

    for code in codes:
        env.db.add(UserRole(user_id=user.id, role_id=_role(env.db, code).id))
    env.db.commit()
    perm_cache_clear(user.id)
    return user


def _seeded(env):
    from app.seed import seed_standard_roles

    seed_standard_roles(env.db)
    return env


def test_vai_thu_kho_dung_bang_quyen_muc_7_3():
    from app.seed import ROLE_DESCRIPTIONS, STD_ROLES

    role = STD_ROLES["stock_keeper"]
    assert role["name"] == "Kho sản xuất — Thủ kho"
    expected = {
        "stock_doc": (["read", "create", "write", "delete", "approve", "print"], "own"),
        "stock": (["read"], "own"),
        "goods_receipt": (["read", "write"], "own"),
        **CATALOG,
    }
    assert {entity: role["perms"][entity] for entity in expected} == expected
    #  Ngoài bảng chỉ còn các khóa seed cấp cho MỌI vai khai sau đó (vòng `setdefault` cuối `seed.py`), như vai *Xem tồn*.
    assert set(role["perms"]) - set(expected) == set(STD_ROLES["stock_viewer"]["perms"]) - {"stock"}
    assert ROLE_DESCRIPTIONS["stock_keeper"].startswith("Thủ kho một hay vài kho được gán")


def test_vai_thu_kho_khong_xem_tien_khong_huy_khong_xuat_khong_sua_ton():
    from app.seed import STD_ROLES

    perms = STD_ROLES["stock_keeper"]["perms"]
    assert "stock_value" not in perms and "stock_scrap" not in perms
    assert not {"cancel", "export"} & set(perms["stock_doc"][0])
    assert not {"write", "approve", "export"} & set(perms["stock"][0])


def test_seed_chay_hai_lan_khong_doi_them(env):
    from app.modules.role.model import Permission, Role
    from app.seed import STD_ROLES

    _seeded(env)
    first = (env.db.query(Role).count(), env.db.query(Permission).count(), _perm_rows(env.db, "stock_keeper"))
    _seeded(env)
    assert (env.db.query(Role).count(), env.db.query(Permission).count(), _perm_rows(env.db, "stock_keeper")) == first
    assert first[2] == {entity: (sorted(actions), scope) for entity, (actions, scope) in STD_ROLES["stock_keeper"]["perms"].items()}


def test_seed_prod_tao_vai_khi_chua_co_khong_ghi_de_khong_gan_ai(env, monkeypatch):
    """`seed_prod.run` gọi đúng `seed_standard_roles` của `seed.py`: vai đã sửa trên màn giữ nguyên, vai không gán cho ai."""
    import app.seed as seed
    import app.seed_prod as seed_prod
    from app.modules.role.model import Permission
    from app.modules.user.model import UserRole

    assert seed_prod.seed_standard_roles is seed.seed_standard_roles
    monkeypatch.setattr(seed, "FORCE_SYNC", False)
    _seeded(env)
    role = _role(env.db, "stock_keeper")
    role.name = "Thủ kho AGRI (sửa tay)"
    row = env.db.query(Permission).filter(Permission.role_id == role.id, Permission.entity == "stock_doc").one()
    row.can_delete = False
    env.db.commit()
    _seeded(env)
    env.db.expire_all()
    assert _role(env.db, "stock_keeper").name == "Thủ kho AGRI (sửa tay)"
    assert "delete" not in _perm_rows(env.db, "stock_keeper")["stock_doc"][0]
    assert env.db.query(UserRole).filter(UserRole.role_id == role.id).count() == 0


def test_thu_kho_chua_gan_kho_khong_thay_phieu_gan_roi_thi_thay(env, client_as):
    _seeded(env)
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "1"}], actor=999, warehouse_id=env.subs["NM1"].id)
    keeper = _give_roles(env, make_user(env, "thukho_moi"), "stock_keeper")
    client = client_as(keeper)
    res = client.get("/api/stock/docs")
    assert res.status_code == 200, res.text
    assert res.json()["data"]["items"] == []
    assign_keeper(env, env.db.get(type(env.kho), env.nm), keeper.id)
    assert [row["id"] for row in client.get("/api/stock/docs").json()["data"]["items"]] == [doc.id]


def test_thu_kho_xac_nhan_o_kho_minh_khong_o_kho_khac_khong_huy_duoc(env, client_as):
    _seeded(env)
    _bal(env, "NM1", 5)
    _bal(env, "TM1", 5)
    keeper = _give_roles(env, make_user(env, "thukho_nm"), "stock_keeper")
    assign_keeper(env, env.db.get(type(env.kho), env.nm), keeper.id)
    client = client_as(keeper)
    mine = make_doc(env, 2, "XUAT_KHAC", [{"qty": "2"}], actor=999, warehouse_id=env.subs["NM1"].id)
    other = make_doc(env, 2, "XUAT_KHAC", [{"qty": "2"}], actor=999, warehouse_id=env.subs["TM1"].id)
    res = client.post(f"/api/stock/docs/{mine.id}/confirm", json={"acknowledged": True})
    assert res.status_code == 200 and res.json()["data"]["posted"], res.text
    assert client.post(f"/api/stock/docs/{other.id}/confirm", json={"acknowledged": True}).status_code in (403, 404)
    assert client.post(f"/api/stock/docs/{mine.id}/cancel", json={"reason": "lập nhầm"}).status_code == 403
    data = client.get(f"/api/stock/docs/{mine.id}").json()["data"]
    assert all(line.get("amount") is None for line in data["lines"])          # không có `stock_value.read`: không thấy tiền


def test_nguoi_co_ca_hai_vai_thu_kho_va_quan_ly_huy_duoc_phieu(env, client_as):
    from kho_factory import post

    _seeded(env)
    _bal(env, "NM1", 5)
    both = _give_roles(env, make_user(env, "thukho_kiem_quan_ly"), "stock_keeper", "stock_manager")
    assign_keeper(env, env.db.get(type(env.kho), env.nm), both.id)
    client = client_as(_with_company(env, both, env.company))
    doc = make_doc(env, 2, "XUAT_KHAC", [{"qty": "2"}], actor=999, warehouse_id=env.subs["NM1"].id)
    assert post(env, doc).posted
    res = client.post(f"/api/stock/docs/{doc.id}/cancel", json={"reason": "nhận sai số"})
    assert res.status_code == 200, res.text
