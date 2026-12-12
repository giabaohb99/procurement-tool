# ruff: noqa: B023  (các lambda chạy xong, hai luồng đã `join`, ngay trong vòng lặp tạo ra chúng)
"""Ca (M-T) của P5 (duoc-CR-815) QUA `TestClient` trên MySQL thật: mỗi yêu cầu là một phiên riêng đi hết bước xác thực và quyền, nên đọc khóa,
khóa duy nhất, `flush_or_conflict` và bộ xử lý lỗi toàn cục chạy đúng như thật. `500` nghĩa là bộ xử lý lỗi chung bắt được ngoại lệ chưa lường.

Ca 4 (xóa mã song song với thêm cặp), ca 5 (ngưng cặp mặc định song song với thêm cặp), ca 3 qua API, collation qua API, ghi chú ngưng tràn 500, và hai
ĐỐI CHỨNG (bỏ đọc khóa, thay `flush_or_conflict` bằng `flush` trần) phải ĐỎ. Tài khoản và dữ liệu giả mã `ZZP5*`, dọn sau khi chạy.
"""
import time
from types import SimpleNamespace

from sqlalchemy import text
from sqlalchemy.orm import Session

from scripts import kiem_san_pham_p5_mysql_ca as ca
from scripts import kiem_san_pham_p5_mysql_don_vi as du
from scripts import kiem_san_pham_p5_mysql_dong_thoi as dt

BASE = "/api/product-supplier-codes"
ROLE_CODE = "ZZP5ROLE"


def make_actor(engine) -> SimpleNamespace:
    """Vai trò + tài khoản giả có `product` đọc / ghi / duyệt / xóa và `supplier` đọc, phạm vi tất cả."""
    from app.core.auth import perm_cache_clear
    from app.modules.role.model import Permission, Role
    from app.modules.user.model import User, UserRole
    with Session(engine) as db:
        role = Role(code=ROLE_CODE, name="ZZP5 (giả)")
        db.add(role)
        db.flush()
        for entity, acts in (("product", ("read", "write", "approve", "delete")), ("supplier", ("read",))):
            db.add(Permission(role_id=role.id, entity=entity, scope="all", **{f"can_{a}": True for a in acts}))
        user = User(email="zzp5@invalid.test", password_hash="x", is_active=True)
        db.add(user)
        db.flush()
        db.add(UserRole(user_id=user.id, role_id=role.id))
        db.commit()
        actor = SimpleNamespace(id=user.id, employee_id=None, is_active=True, email=user.email)
    perm_cache_clear(user.id)
    return actor


def drop_actor(engine) -> None:
    with engine.begin() as c:
        c.execute(text("DELETE FROM tab_user_role WHERE role_id IN (SELECT id FROM tab_role WHERE code = :c)"), {"c": ROLE_CODE})
        c.execute(text("DELETE FROM tab_permission WHERE role_id IN (SELECT id FROM tab_role WHERE code = :c)"), {"c": ROLE_CODE})
        c.execute(text("DELETE FROM tab_role WHERE code = :c"), {"c": ROLE_CODE})
        c.execute(text("DELETE FROM tab_product WHERE code LIKE 'ZZP5U%'"))
        c.execute(text("DELETE FROM tab_unit WHERE code LIKE 'ZZP5U%'"))
        c.execute(text("DELETE FROM tab_user WHERE email = 'zzp5@invalid.test'"))


def new_client(actor):
    from fastapi.testclient import TestClient

    from app.core.auth import get_current_user
    from app.main import app
    app.dependency_overrides[get_current_user] = lambda: actor
    return TestClient(app, raise_server_exceptions=False)


def http(fn):
    """Bọc một lời gọi `TestClient` thành hàm trả mã trạng thái (mỗi luồng một client)."""
    return lambda: fn().status_code


def post_body(pid, sid, code, **kw) -> dict:
    return {"product_id": pid, "supplier_id": sid, "supplier_item_code": code, **kw}


def count(engine, sql, **params) -> int:
    with engine.connect() as c:
        return c.execute(text(sql), params).scalar()


def case4(engine, actor, rounds=8) -> None:
    """Xóa mã song song với thêm cặp của mã đó: (xóa 200, thêm 400) hay (xóa 400, thêm 201) hay 409; không 500; không cặp mồ côi."""
    for _ in range(rounds):
        sid, (pid,) = dt.world(engine, 1)
        ra, rb = dt.run_pair(http(lambda: new_client(actor).delete(f"/api/products/{pid}")),
                             http(lambda: new_client(actor).post(BASE, json=post_body(pid, sid, "F-1"))))
        orphan = count(engine, "SELECT COUNT(*) FROM tab_product_supplier_code c LEFT JOIN tab_product p ON p.id = c.product_id "
                               "WHERE c.supplier_id = :s AND p.id IS NULL", s=sid)
        legal = (ra == 409 or rb == 409 or (ra == 200 and rb == 400) or (ra == 400 and rb == 201))
        ca.check(f"ca 4: xóa mã song song thêm cặp, không 500, không mồ côi ({ra}, {rb})", legal and orphan == 0, f"mồ côi {orphan}")


def case5(engine, actor, rounds=8) -> None:
    """Ngưng cặp mặc định song song với thêm cặp cùng bộ: không 500; tối đa một mặc định, và đúng một nếu còn cặp chưa ngưng."""
    for _ in range(rounds):
        sid, (pid,) = dt.world(engine, 1)
        first = dt.make_pair(engine, pid, sid, "E-1")
        ra, rb = dt.run_pair(http(lambda: new_client(actor).post(f"{BASE}/{first}/stop")),
                             http(lambda: new_client(actor).post(BASE, json=post_body(pid, sid, "E-2"))))
        d = count(engine, "SELECT COUNT(*) FROM tab_product_supplier_code WHERE product_id = :p AND is_default = 1", p=pid)
        live = count(engine, "SELECT COUNT(*) FROM tab_product_supplier_code WHERE product_id = :p AND status <> 3", p=pid)
        ok = ra in (200, 409) and rb in (201, 409) and d <= 1 and (live == 0 or d == 1)
        ca.check(f"ca 5: ngưng mặc định song song thêm cặp ({ra}, {rb}), mặc định {d}, còn {live} cặp chưa ngưng", ok)


def case3_and_2_over_http(engine, actor, rounds=6, control=False) -> int:
    """Ca 2 (hai cặp đầu của một bộ) và ca 3 (đặt mặc định hai cặp khác nhau) qua API. Trả số lần ra 500 (cho ca đối chứng)."""
    errors = 0
    for _ in range(rounds):
        sid, (pid,) = dt.world(engine, 1)
        ra, rb = dt.run_pair(http(lambda: new_client(actor).post(BASE, json=post_body(pid, sid, "C-1"))),
                             http(lambda: new_client(actor).post(BASE, json=post_body(pid, sid, "C-2"))))
        d = count(engine, "SELECT COUNT(*) FROM tab_product_supplier_code WHERE product_id = :p AND is_default = 1", p=pid)
        errors += ra == 500 or rb == 500
        if not control:
            ca.check(f"ca 2 (API): hai cặp đầu cùng bộ, không 500, tối đa một mặc định ({ra}, {rb}, mặc định {d})", 500 not in (ra, rb) and d <= 1)
    for _ in range(rounds):
        sid, (pid,) = dt.world(engine, 1)
        dt.make_pair(engine, pid, sid, "D-0")
        y, z = dt.make_pair(engine, pid, sid, "D-1"), dt.make_pair(engine, pid, sid, "D-2")
        ra, rb = dt.run_pair(http(lambda: new_client(actor).post(f"{BASE}/{y}/set-default")),
                             http(lambda: new_client(actor).post(f"{BASE}/{z}/set-default")))
        d = count(engine, "SELECT COUNT(*) FROM tab_product_supplier_code WHERE product_id = :p AND is_default = 1", p=pid)
        errors += ra == 500 or rb == 500
        if not control:
            ca.check(f"ca 3 (API): đặt mặc định hai cặp song song, đúng một mặc định, không 500 ({ra}, {rb})", 500 not in (ra, rb) and d == 1)
    return errors


def control_without_locks(engine, actor) -> None:
    """Đối chứng: bỏ đọc khóa (đọc thường kèm chờ) và thay `flush_or_conflict` / `commit_or_conflict` bằng bản trần thì ca 2, 3 PHẢI ra 500."""
    from sqlalchemy import select

    from app.modules.product_supplier_code import write_rules as wr
    from app.modules.product_supplier_code import write_service as ws
    from app.modules.product_supplier_code.model import ProductSupplierCode as Pair
    real = (wr.lock_set, wr.flush_or_conflict, ws.flush_or_conflict, ws.commit_or_conflict)

    def plain_set(db, product_id, supplier_id, condition):
        rows = list(db.execute(select(Pair).where(Pair.product_id == product_id, Pair.supplier_id == supplier_id,
                                                  Pair.stock_condition == condition).order_by(Pair.id)).scalars())
        time.sleep(0.4)
        return rows
    bare = lambda db, message: db.flush()  # noqa: E731
    wr.lock_set, wr.flush_or_conflict, ws.flush_or_conflict = plain_set, bare, bare
    ws.commit_or_conflict = lambda db, message: db.commit()
    try:
        errors = case3_and_2_over_http(engine, actor, rounds=6, control=True)
    finally:
        wr.lock_set, wr.flush_or_conflict, ws.flush_or_conflict, ws.commit_or_conflict = real
    ca.check(f"đối chứng ca 2, 3 (bỏ đọc khóa, flush trần) phải ĐỎ: có lần ra 500 ({errors}/12)", errors >= 1)


def collation_and_note(engine, actor) -> None:
    sid, (p1, p2) = dt.world(engine, 2)
    c = new_client(actor)
    ca.check("API: thêm A-001 được", c.post(BASE, json=post_body(p1, sid, "A-001")).status_code == 201)
    for dup in ("a-001", "Á-001", "A-001 ", "A-001\xa0", "A-001​"):
        res = c.post(BASE, json=post_body(p1, sid, dup))
        ca.check(f"API: trùng biến thể {dup!r} là 400 (không 500)", res.status_code == 400, str(res.status_code))
    ok = [c.post(BASE, json=post_body(p2, sid, code)).status_code for code in ("D-1", "Đ-1")]
    ca.check("API: D-1 và Đ-1 cùng lưu được (hai mã khác nhau)", ok == [201, 201], str(ok))
    note = c.post(BASE, json=post_body(p2, sid, "N-1", note="n" * 500)).json()["data"]["id"]
    res = c.post(f"{BASE}/{note}/stop", json={"note": "lý do"})
    ca.check("API: ngưng kèm ghi chú làm ghi chú ghép vượt 500 là 400, không 500", res.status_code == 400, str(res.status_code))
    ca.check("API: ngưng không ghi chú vẫn được", c.post(f"{BASE}/{note}/stop").status_code == 200)


def run_all(engine) -> None:
    from app.main import app
    actor = make_actor(engine)
    try:
        collation_and_note(engine, actor)
        case3_and_2_over_http(engine, actor)
        case4(engine, actor)
        case5(engine, actor)
        du.case_unit_change(engine)
        control_without_locks(engine, actor)
    finally:
        app.dependency_overrides.clear()
        dt.cleanup(engine)
        drop_actor(engine)
