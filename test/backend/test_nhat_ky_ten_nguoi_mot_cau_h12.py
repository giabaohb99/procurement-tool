"""Nhật ký thao tác: tên người thao tác của cả trang lấy bằng một câu (đo H12 phiếu kiểm Sản xuất 9.4, 26/12/2026).

Trước đây `list_logs` gọi `resolve_actor` từng dòng: 100 dòng ra 300 câu. `resolve_actors` phải cho ĐÚNG cùng chữ với
`resolve_actor` ở mọi ca (hệ thống, tài khoản đã xóa, chưa gắn nhân sự, gắn nhân sự, nhân sự đã mất), và số câu của trang
không tăng theo số dòng.
"""
import json

from sqlalchemy import event

from app.core.audit import resolve_actor, resolve_actors
from app.modules.audit.model import AuditLog
from app.modules.employee.model import Employee
from app.modules.user.model import User


def _users(db):
    emp = Employee(code="NVH12", full_name="Người Thử H12", is_active=True)
    db.add(emp)
    db.flush()
    linked = User(email="h12-co-nv@dego.test", employee_id=emp.id, is_active=True, password_hash="x")
    plain = User(email="h12-khong-nv@dego.test", employee_id=None, is_active=True, password_hash="x")
    lost = User(email="h12-nv-mat@dego.test", employee_id=987654, is_active=True, password_hash="x")
    blank = User(email="", employee_id=None, is_active=True, password_hash="x")
    db.add_all([linked, plain, lost, blank])
    db.commit()
    return [linked.id, plain.id, lost.id, blank.id]


def test_ten_giong_het_resolve_actor_moi_ca(db):
    ids = _users(db) + [0, 99999999]
    names = resolve_actors(db, ids)
    for uid in ids:
        assert names[uid] == resolve_actor(db, uid), uid


def test_trang_nhat_ky_so_cau_khong_tang_theo_so_dong(db, world):
    from test_va_nhat_ky_thao_tac import read_logs

    ids = _users(db)
    admin = world.grant("a2", "setting", scope="all", actions=("read",))   # người xem toàn hệ

    def count_for(n):
        db.query(AuditLog).delete()
        for i in range(n):
            db.add(AuditLog(entity="product", entity_id=1, action="update", message=f"dòng {i}",
                            created_by=ids[i % len(ids)], updated_by=0))
        db.commit()
        db.expire_all()
        seen = []

        def hook(conn, cursor, statement, params, context, many):
            seen.append(statement)
        engine = db.get_bind()
        event.listen(engine, "before_cursor_execute", hook)
        try:
            data = read_logs(db, admin.user)
        finally:
            event.remove(engine, "before_cursor_execute", hook)
        return len(data), len(seen), data

    count_for(4)   # lượt đầu còn nạp bộ nhớ đệm quyền, không đếm
    small, q_small, _ = count_for(4)
    big, q_big, data = count_for(40)
    assert (small, big) == (4, 40)
    assert q_big == q_small, f"số câu tăng theo số dòng: {q_small} -> {q_big}"
    by = {row["by_id"]: row["by"] for row in data}
    assert by[ids[0]] == "Người Thử H12" and by[ids[1]] == "h12-khong-nv@dego.test"
    assert json.dumps(data, default=str)

