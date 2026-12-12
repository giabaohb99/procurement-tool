"""bao-CR-810 — báo chuông cho phiếu kho: phiếu chờ xác nhận, phiếu đã xác nhận, phiếu bị hủy.

Luồng phiếu kho không có bước *gửi xác nhận*, nên chuông *chờ xác nhận* kêu một lần lúc người KHÔNG có quyền xác nhận lập
(hoặc sao chép) phiếu nháp; lưu nháp về sau không kêu lại. Chuông hỏng không được làm hỏng thao tác trên phiếu.
"""
import pytest

from hdld_factory import client_as  # noqa: F401 — fixture TestClient đăng nhập giả

ALL = ("read", "create", "write", "delete", "approve", "cancel")
MAKER_ONLY = ("read", "create", "write", "delete")


@pytest.fixture
def kho(db, world):
    from app.modules.catalog.model import Unit, Warehouse
    from app.modules.product.model import Product, ProductBrand
    from app.modules.stock.model import StockReason
    from app.modules.stock.reason_seed import ensure_stock_reasons

    warehouse = Warehouse(code="HL", name="Kho Hà Long", warehouse_type=2, uses_stock_ledger=True)
    chai = Product(code="CPT0001", name="Chai PET", unit="Cái")
    brand = ProductBrand(code="DEGO", name="DEGO", default_company_id=world.co["A"])
    db.add_all([warehouse, chai, brand, Unit(code="DVT01", name="Cái")])
    ensure_stock_reasons(db)
    db.commit()
    reason = db.query(StockReason).filter(StockReason.code == "NHAP_KHAC").one()
    return {"warehouse": warehouse, "chai": chai, "brand": brand, "reason": reason}


@pytest.fixture
def people(world):
    """a3 chỉ lập phiếu; a1, a2 lập và xác nhận được ở công ty A; b1 có đủ quyền nhưng ở công ty B."""
    maker = world.actor("a3")
    maker.grant("stock_doc", "company", actions=MAKER_ONLY)
    checker = world.actor("a1")
    checker.grant("stock_doc", "company", actions=ALL)
    checker_2 = world.actor("a2")
    checker_2.grant("stock_doc", "company", actions=ALL)
    outsider = world.actor("b1")
    outsider.grant("stock_doc", "company", actions=ALL)
    return {"maker": maker, "checker": checker, "checker_2": checker_2, "outsider": outsider}


def _create(client, world, kho) -> dict:
    res = client.post("/api/stock/docs", json={
        "doc_type": 1, "company_id": world.co["A"], "warehouse_id": kho["warehouse"].id, "reason_id": kho["reason"].id,
        "lines": [{"product_id": kho["chai"].id, "brand_id": kho["brand"].id, "qty": "100", "unit_cost": "2345"}]})
    assert res.status_code == 201, res.text
    return res.json()["data"]


def _bells(db, link: str | None = None) -> list:
    from app.modules.notification.model import Notification

    db.expire_all()
    query = db.query(Notification)
    if link:
        query = query.filter(Notification.link == link)
    return query.order_by(Notification.id).all()


def _receivers(db, link: str) -> set[int]:
    return {n.user_id for n in _bells(db, link)}


def test_nguoi_khong_co_quyen_xac_nhan_lap_phieu_thi_bao_nguoi_xac_nhan_cung_cong_ty(db, world, kho, people, client_as):
    doc = _create(client_as(people["maker"]), world, kho)
    link = f"/inventory/docs/{doc['id']}"

    assert _receivers(db, link) == {people["checker"].user.id, people["checker_2"].user.id}
    bell = _bells(db, link)[0]
    assert doc["code"] in bell.title and "chờ xác nhận" in bell.title
    assert "Phiếu nhập" in bell.body and "Kho Hà Long" in bell.body and doc["code"] in bell.body
    assert "2345" not in bell.body and "2.345" not in bell.body          # không đưa giá

    #  Lưu nháp lại không kêu lần nữa.
    res = client_as(people["maker"]).patch(f"/api/stock/docs/{doc['id']}", json={"note": "sửa ghi chú"})
    assert res.status_code == 200, res.text
    assert len(_bells(db, link)) == 2


def test_sao_chep_cua_nguoi_khong_co_quyen_xac_nhan_cung_bao(db, world, kho, people, client_as):
    source = _create(client_as(people["maker"]), world, kho)
    copy = client_as(people["maker"]).post(f"/api/stock/docs/{source['id']}/copy").json()["data"]

    assert _receivers(db, f"/inventory/docs/{copy['id']}") == {people["checker"].user.id, people["checker_2"].user.id}


def test_nguoi_co_quyen_xac_nhan_tu_lap_thi_khong_bao_ai(db, world, kho, people, client_as):
    doc = _create(client_as(people["checker"]), world, kho)

    assert _bells(db, f"/inventory/docs/{doc['id']}") == []


def test_xac_nhan_boi_nguoi_khac_thi_bao_nguoi_lap(db, world, kho, people, client_as):
    doc = _create(client_as(people["maker"]), world, kho)
    link = f"/inventory/docs/{doc['id']}"
    before = {n.id for n in _bells(db, link)}

    res = client_as(people["checker"]).post(f"/api/stock/docs/{doc['id']}/confirm", json={"acknowledged": True})

    assert res.status_code == 200 and res.json()["data"]["posted"], res.text
    new = [n for n in _bells(db, link) if n.id not in before]
    assert [n.user_id for n in new] == [people["maker"].user.id]
    assert "đã được xác nhận" in new[0].title and "Phiếu nhập" in new[0].body and "2345" not in new[0].body


def test_huy_phieu_bao_nguoi_lap_va_nguoi_xac_nhan_tru_nguoi_huy(db, world, kho, people, client_as):
    doc = _create(client_as(people["maker"]), world, kho)
    link = f"/inventory/docs/{doc['id']}"
    client_as(people["checker"]).post(f"/api/stock/docs/{doc['id']}/confirm", json={"acknowledged": True})
    before = {n.id for n in _bells(db, link)}

    res = client_as(people["checker_2"]).post(f"/api/stock/docs/{doc['id']}/cancel", json={"reason": "lập nhầm kho"})

    assert res.status_code == 200, res.text
    new = [n for n in _bells(db, link) if n.id not in before]
    assert {n.user_id for n in new} == {people["maker"].user.id, people["checker"].user.id}
    assert all("đã bị hủy" in n.title and "lập nhầm kho" in n.body for n in new)

    #  Người hủy chính là người xác nhận: chỉ người lập nhận.
    doc_2 = _create(client_as(people["maker"]), world, kho)
    link_2 = f"/inventory/docs/{doc_2['id']}"
    client_as(people["checker"]).post(f"/api/stock/docs/{doc_2['id']}/confirm", json={"acknowledged": True})
    before = {n.id for n in _bells(db, link_2)}
    client_as(people["checker"]).post(f"/api/stock/docs/{doc_2['id']}/cancel", json={"reason": "sai"})
    assert [n.user_id for n in _bells(db, link_2) if n.id not in before] == [people["maker"].user.id]


def test_khac_cong_ty_khong_nhan(db, world, kho, people, client_as):
    doc = _create(client_as(people["maker"]), world, kho)

    assert people["outsider"].user.id not in _receivers(db, f"/inventory/docs/{doc['id']}")


def test_loi_gui_chuong_khong_lui_phieu(db, world, kho, people, client_as, monkeypatch):
    from app.modules.stock import notify_service
    from app.modules.stock.model import StockDoc

    def broken(*args, **kwargs):
        raise RuntimeError("chuông hỏng")

    monkeypatch.setattr(notify_service, "Notification", broken)

    doc = _create(client_as(people["maker"]), world, kho)
    res = client_as(people["checker"]).post(f"/api/stock/docs/{doc['id']}/confirm", json={"acknowledged": True})
    assert res.status_code == 200 and res.json()["data"]["posted"], res.text
    res = client_as(people["checker_2"]).post(f"/api/stock/docs/{doc['id']}/cancel", json={"reason": "sai"})
    assert res.status_code == 200, res.text

    db.expire_all()
    assert db.get(StockDoc, doc["id"]).status == 3       # đã hủy: cả ba thao tác đều đã ghi
    assert _bells(db) == []


# ── Lượt rà độc lập: người nhận phải đúng như nút Xác nhận, bỏ quản trị, bỏ người nghỉ, bỏ người mất quyền đọc ─────────

def test_vai_tro_quan_tri_co_duyet_khong_nhan_chuong_cho_xac_nhan(db, world, kho, people, client_as):
    admin = world.actor("a2")
    admin.grant("stock_doc", "all", actions=ALL, role_code="admin")
    only_admin = world.actor("khongphong")
    only_admin.grant("stock_doc", "all", actions=ALL, role_code="admin_khac_ma")   # vai trò thường phạm vi Tất cả: vẫn nhận
    #  Tài khoản chỉ có vai trò quản trị thì không nhận.
    pure_admin = world.actor("khongcty")
    from app.core.auth import perm_cache_clear
    from app.modules.role.model import Role
    from app.modules.user.model import UserRole
    admin_role = db.query(Role).filter(Role.code == "admin").one()
    db.add(UserRole(user_id=pure_admin.user.id, role_id=admin_role.id))
    db.commit()
    perm_cache_clear(pure_admin.user.id)

    doc = _create(client_as(people["maker"]), world, kho)

    receivers = _receivers(db, f"/inventory/docs/{doc['id']}")
    assert pure_admin.user.id not in receivers
    assert receivers == {people["checker"].user.id, people["checker_2"].user.id, only_admin.user.id}


def test_tai_khoan_tat_va_nhan_su_nghi_khong_nhan(db, world, kho, people, client_as):
    people["checker"].user.is_active = False
    people["checker_2"].employee.is_active = False
    db.commit()

    doc = _create(client_as(people["maker"]), world, kho)

    assert _receivers(db, f"/inventory/docs/{doc['id']}") == set()


def test_nguoi_lap_mat_quyen_doc_khong_nhan_chuong_da_xac_nhan(db, world, kho, people, client_as):
    from app.core.auth import perm_cache_clear
    from app.modules.role.model import Permission

    doc = _create(client_as(people["maker"]), world, kho)
    link = f"/inventory/docs/{doc['id']}"
    before = {n.id for n in _bells(db, link)}
    for role in people["maker"].roles:
        db.query(Permission).filter(Permission.role_id == role.id).update({"can_read": False})
    db.commit()
    perm_cache_clear(people["maker"].user.id)

    res = client_as(people["checker"]).post(f"/api/stock/docs/{doc['id']}/confirm", json={"acknowledged": True})

    assert res.status_code == 200 and res.json()["data"]["posted"], res.text
    assert [n for n in _bells(db, link) if n.id not in before] == []


def test_sao_chep_boi_nguoi_tu_xac_nhan_duoc_thi_khong_bao_ai(db, world, kho, people, client_as):
    source = _create(client_as(people["checker"]), world, kho)
    copy = client_as(people["checker"]).post(f"/api/stock/docs/{source['id']}/copy").json()["data"]

    assert _bells(db, f"/inventory/docs/{copy['id']}") == []


def test_duyet_chi_cua_minh_lap_phieu_cong_ty_khac_thi_van_bao_nguoi_duyet(db, world, kho, people, client_as):
    """Lập được phiếu công ty B (phạm vi Tất cả, chọn công ty B) nhưng Duyệt chỉ *Của mình*: nút Xác nhận chặn phiếu công ty không
    phải của mình, nên người lập KHÔNG tự xác nhận được và chuông phải báo người duyệt của công ty B."""
    maker = world.actor("a3")
    maker.grant("stock_doc", "all", actions=MAKER_ONLY, inc_company=["B"])
    maker.grant("stock_doc", "own", actions=("approve",))

    res = client_as(maker).post("/api/stock/docs", json={
        "doc_type": 1, "company_id": world.co["B"], "warehouse_id": kho["warehouse"].id, "reason_id": kho["reason"].id,
        "lines": [{"product_id": kho["chai"].id, "brand_id": kho["brand"].id, "qty": "1", "unit_cost": "1"}]})
    assert res.status_code == 201, res.text
    doc_id = res.json()["data"]["id"]
    assert client_as(maker).post(f"/api/stock/docs/{doc_id}/confirm", json={"acknowledged": True}).status_code == 403

    assert _receivers(db, f"/inventory/docs/{doc_id}") == {people["outsider"].user.id}


def test_khong_co_nguoi_duyet_thuong_thi_bao_quan_tri_tru_nguoi_lap(db, world, kho, client_as):
    """Chủ dự án chốt 12/12/2026: phiếu chờ xác nhận mà ngoài quản trị không ai xác nhận được thì báo quản trị hệ thống."""
    maker = world.actor("a3")
    maker.grant("stock_doc", "company", actions=MAKER_ONLY)
    admin = world.actor("a1")
    admin.grant("stock_doc", "all", actions=ALL, role_code="admin")
    other_company = world.actor("b1")                       # người duyệt thường nhưng công ty B: không phủ phiếu công ty A
    other_company.grant("stock_doc", "company", actions=ALL)

    doc = _create(client_as(maker), world, kho)

    assert _receivers(db, f"/inventory/docs/{doc['id']}") == {admin.user.id}
    #  Quản trị tự lập thì tự xác nhận được: không báo ai, kể cả quản trị khác.
    from app.core.auth import perm_cache_clear
    from app.modules.role.model import Role
    from app.modules.user.model import UserRole
    second_admin = world.actor("a2")
    db.add(UserRole(user_id=second_admin.user.id, role_id=db.query(Role.id).filter(Role.code == "admin").scalar()))
    db.commit()
    perm_cache_clear(second_admin.user.id)
    own = _create(client_as(admin), world, kho)
    assert _bells(db, f"/inventory/docs/{own['id']}") == []
