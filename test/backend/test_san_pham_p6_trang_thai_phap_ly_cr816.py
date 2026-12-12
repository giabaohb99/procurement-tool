"""duoc-CR-816 P6-07: đổi `legal_status` cần `legal_name.write`, đổi trạng thái sử dụng / thiết kế cần `product.write`;
kiểm theo trường THỰC SỰ đổi (gửi lại nguyên giá trị không đòi quyền) — (S) SQLite."""
from app.modules.audit.model import AuditLog
from hdld_factory import client_as  # noqa: F401
from san_pham_p1_factory_cr809 import add_product, fk_db  # noqa: F401


def _client(world, client_as, key, *, product=None, legal=None):  # noqa: F811
    #  Mọi tài khoản có `product.read` (vai Nhân sự): đường đọc mã bằng quyền đọc, nên người chỉ có `legal_name.write` vẫn tìm thấy mã.
    world.grant(key, "product", "all", actions=product or ("read",))
    if legal:
        world.grant(key, "legal_name", "all", actions=legal)
    return client_as(world.actor(key))


def _post(c, pid, **body):
    return c.post(f"/api/products/{pid}/status", json=body)


def test_legal_writer_changes_legal_status_but_not_biz_status(db, world, client_as):  # noqa: F811
    c = _client(world, client_as, "a1", legal=("read", "write"))
    p = add_product(db, "HH9036")
    res = _post(c, p.id, legal_status=2)
    assert res.status_code == 200 and res.json()["data"]["legal_status"] == 2
    assert db.query(AuditLog).filter_by(entity="product", entity_id=p.id, action="product_status").count() == 1
    res = _post(c, p.id, biz_status=3, note="Ngưng")
    assert res.status_code == 403 and "product.write" in res.json()["error"]["message"]


def test_product_writer_cannot_change_legal_status(db, world, client_as):  # noqa: F811
    c = _client(world, client_as, "a1", product=("read", "write"))
    p = add_product(db, "HH9036")
    res = _post(c, p.id, legal_status=2)
    assert res.status_code == 403 and "legal_name.write" in res.json()["error"]["message"]
    db.expire_all()
    assert db.get(type(p), p.id).legal_status == 0


def test_resending_unchanged_values_needs_no_key_so_full_form_does_not_403(db, world, client_as):  # noqa: F811
    p = add_product(db, "HH9036", legal_status=2)
    legal = _client(world, client_as, "a1", legal=("read", "write"))
    res = _post(legal, p.id, biz_status=1, design_status=0, legal_status=1, note="Thiếu giấy")       # chỉ legal_status khác
    assert res.status_code == 200, res.text
    prod = _client(world, client_as, "a2", product=("read", "write"))
    res = _post(prod, p.id, biz_status=3, design_status=0, legal_status=1, note="Ngưng")             # legal giữ nguyên, biz đổi
    assert res.status_code == 200, res.text
    res = _post(prod, p.id, biz_status=3, design_status=0, legal_status=1)                           # không đổi gì
    assert res.status_code == 200 and res.json()["message"] == "Không có gì thay đổi"


def test_holder_of_both_keys_changes_all_three_and_holder_of_neither_gets_403(db, world, client_as):  # noqa: F811
    p = add_product(db, "HH9036")
    both = _client(world, client_as, "a1", product=("read", "write"), legal=("read", "write"))
    res = _post(both, p.id, biz_status=3, design_status=5, legal_status=1, note="Đổi hết")
    assert res.status_code == 200, res.text
    none = _client(world, client_as, "a2", product=("read",))
    assert _post(none, p.id, biz_status=1).status_code == 403
    assert _post(none, 999999, biz_status=1).status_code == 403                                      # 403 ở dependency, trước 404


def test_unknown_product_is_404_for_a_permitted_user(db, world, client_as):  # noqa: F811
    c = _client(world, client_as, "a1", legal=("read", "write"))
    assert _post(c, 999999, legal_status=2).status_code == 404
