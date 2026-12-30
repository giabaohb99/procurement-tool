"""bao-CR-810 phase-02 mục 7.3 (chủ dự án chốt 15/12/2026): vai thủ kho chính thức `stock_keeper`.

- Đúng bảng quyền mục 7.3; không có `stock_value`, `stock_scrap`, `stock_doc.cancel`, `stock_doc.export`, `stock.write`.
- Seed chạy hai lần không đổi thêm; seed prod (cùng `seed_standard_roles`) tạo vai khi chưa có, không ghi đè vai đã sửa, không gán ai.
- Thủ kho chưa gán kho không thấy phiếu; gán kho rồi thì xác nhận được ở kho mình, không ở kho khác, không hủy được phiếu.
- Người có cả hai vai thủ kho và quản lý sản xuất hủy được phiếu.
- Chuyển hai bước (phần A, 0aa993f23): thủ kho kho đi (không phải người lập) xác nhận xuất có sửa *Thực xuất*; thủ kho kho đến
  không xác nhận xuất được; bấm *Nhận hàng* ở kho mình được, ở kho khác không; thủ kho không thấy tiền ở phiếu gửi, khối `transit`,
  phiếu nhận.
"""
from decimal import Decimal

import pytest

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
    from app.seed import ROLE_DESCRIPTIONS, STD_ROLES, derive_product_tab_perms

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
    #  Và các khóa tab sản phẩm suy từ `product`, `supplier` (duoc-CR-927), không có công thức.
    tabs = set(derive_product_tab_perms(role["perms"]))
    assert not {"bom", "bom_material", "bom_formula"} & tabs
    assert set(role["perms"]) - set(expected) - tabs == set(STD_ROLES["stock_viewer"]["perms"]) - {"stock"}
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


# ── Chuyển hai bước qua Đang vận chuyển (phase-02 phần A) ────────────────────────────────────────────────────────────

@pytest.fixture
def tenv(db, client_as):  # noqa: F811
    """Hai kho vật lý NM (kho đi), TM (kho đến) cùng các kho hệ thống, như `test_chuyen_hai_buoc_cr810`; vai mẫu đã seed."""
    from nhan_hang_factory import build_stock_env, grant
    from test_kho_ba_cap_cr810 import _site, _subs, _system

    env = build_stock_env(db)
    (env.total, env.transit, env.transit_sub, env.port, env.port_sub, env.port_qc) = _system(db)
    env.admin = make_user(env, "quan_tri_kho")
    grant(env, env.admin, "warehouse", "all", ("read", "create", "write", "delete"))
    grant(env, env.admin, "stock", "all", ("read",))
    env.nm = _site(env, client_as)
    env.tm = _site(env, client_as, code="TM", name="Kho thương mại", warehouse_type=3)
    env.nms, env.tms = _subs(env, env.nm["id"]), _subs(env, env.tm["id"])
    return _seeded(env)


def _keeper_of(env, name, site):
    from app.modules.catalog.model import Warehouse

    user = _give_roles(env, make_user(env, name), "stock_keeper")
    assign_keeper(env, env.db.get(Warehouse, site["id"]), user.id)
    return user


def _transit_people(env):
    """Thủ kho NM, thủ kho TM (vai mẫu); người lập chỉ lập phiếu; quản lý xem được tiền để đối chứng."""
    from nhan_hang_factory import grant

    people = {"src": _keeper_of(env, "thukho_nm", env.nm), "dst": _keeper_of(env, "thukho_tm", env.tm)}
    people["maker"] = make_user(env, "nguoi_lap")
    grant(env, people["maker"], "stock_doc", "all", ("read", "create", "write"))
    grant(env, people["maker"], "stock", "all", ("read",))
    people["boss"] = make_user(env, "quan_ly_kho")
    grant(env, people["boss"], "stock_doc", "all", ("read",))
    grant(env, people["boss"], "stock_value", "all", ("read",))
    return people


def _sent(env, client_as, people, qty="5"):
    """Nhập 10 chai giá 10 vào NM1, người lập lập phiếu gửi NM1 sang kho TM."""
    from test_chuyen_hai_buoc_cr810 import _api_send, _stock

    _stock(env, 10, 10)
    return _api_send(env, client_as(people["maker"]), qty)


def _confirm(client, data, qty):
    return client.post(f"/api/stock/docs/{data['id']}/confirm",
                       json={"acknowledged": True, "lines": [{"line_id": data["lines"][0]["id"], "qty": qty}]})


def _receive_body(env, data, usable="3"):
    return {"to_sub_id": env.tms["TM1"].id,
            "lines": [{"line_id": data["lines"][0]["id"], "usable_qty": usable, "shortage_action": 2}]}


def _money_keys(value, path=""):
    """Đường dẫn các khóa tiền (tên có `amount`, `cost`, `value`) đang mang số hoặc chuỗi khác rỗng, đi hết cây dữ liệu."""
    out = []
    if isinstance(value, dict):
        for key, item in value.items():
            here = f"{path}.{key}"
            if (any(word in key for word in ("amount", "cost", "value")) and not isinstance(item, (bool, dict, list))
                    and item not in (None, "", 0, "0")):     # cờ đúng / sai như `extra_cost_in_stock` không phải tiền
                out.append(here)
            out += _money_keys(item, here)
    elif isinstance(value, list):
        for i, item in enumerate(value):
            out += _money_keys(item, f"{path}[{i}]")
    return out


def test_thu_kho_kho_di_xac_nhan_xuat_sua_thuc_xuat(tenv, client_as):  # noqa: F811
    from app.modules.stock.model import StockDocLine

    env, people = tenv, _transit_people(tenv)
    data = _sent(env, client_as, people)
    src, dst = client_as(people["src"]), client_as(people["dst"])
    #  Thủ kho kho đến không xác nhận xuất thay kho đi.
    assert _confirm(dst, data, "4").status_code == 403
    #  Thủ kho kho đi không phải người lập: sửa *Thực xuất* 5 thành 4 rồi xác nhận được.
    res = _confirm(src, data, "4")
    assert res.status_code == 200 and res.json()["data"]["posted"], res.text
    env.db.expire_all()
    line = env.db.get(StockDocLine, data["lines"][0]["id"])
    assert (D(str(line.qty)), D(str(line.qty_requested))) == (4, 5)


def test_thu_kho_kho_den_nhan_hang_o_kho_minh_kho_khac_khong(tenv, client_as):  # noqa: F811
    env, people = tenv, _transit_people(tenv)
    data = _sent(env, client_as, people)
    src, dst = client_as(people["src"]), client_as(people["dst"])
    assert _confirm(src, data, "5").status_code == 200
    #  Nút *Nhận hàng*: máy chủ chỉ bật cho thủ kho kho đến.
    assert src.get(f"/api/stock/docs/{data['id']}").json()["data"]["transit"]["can_receive"] is False
    assert dst.get(f"/api/stock/docs/{data['id']}").json()["data"]["transit"]["can_receive"] is True
    #  Thủ kho kho khác (kho đi NM) bấm *Nhận hàng*: 403, chuyến vẫn đang đi.
    assert src.post(f"/api/stock/docs/{data['id']}/receive", json=_receive_body(env, data)).status_code == 403
    res = dst.post(f"/api/stock/docs/{data['id']}/receive", json=_receive_body(env, data))
    assert res.status_code == 200, res.text
    out = res.json()["data"]
    assert out["send"]["state"] == 2 and [ln["remaining_qty"] for ln in out["send"]["lines"]] == [0]


def test_thu_kho_khong_thay_tien_o_phieu_gui_khoi_transit_phieu_nhan(tenv, client_as):  # noqa: F811
    env, people = tenv, _transit_people(tenv)
    data = _sent(env, client_as, people)
    src, dst, boss = (client_as(people[k]) for k in ("src", "dst", "boss"))
    assert _confirm(src, data, "5").status_code == 200
    res = dst.post(f"/api/stock/docs/{data['id']}/receive", json=_receive_body(env, data))
    assert res.status_code == 200, res.text
    out = res.json()["data"]
    assert _money_keys(out) == []
    for client in (src, dst):
        send = client.get(f"/api/stock/docs/{data['id']}").json()["data"]
        assert send["transit"] and _money_keys(send["transit"]) == []
        assert _money_keys(send) == [], _money_keys(send)
        for doc in out["docs"]:
            follow = dst.get(f"/api/stock/docs/{doc['id']}").json()["data"]
            assert _money_keys(follow) == [], _money_keys(follow)
    #  Đối chứng: quản lý có `stock_value.read` thấy tiền của phiếu gửi (5 chai x 10).
    lines = boss.get(f"/api/stock/docs/{data['id']}").json()["data"]["lines"]
    assert D(str(lines[0]["amount"])) == 50
