"""Chế độ `history` (M-D) của `kiem_san_pham_p6_mysql.py`: đo đường lịch sử theo bản ghi trên MySQL THẬT, database TẠM, dữ liệu TỔNG HỢP
có phân bố giống thật (duoc-CR-816, phase-03 mục 4 ca 5).

Dựng: 200.000 dòng `tab_change_log`, 50.000 dòng `tab_audit_log`. Một bản "phổ biến" (id 900001) có 5.000 dòng `formula_view` và 300 lượt
sửa (mỗi lượt kèm dòng thay đổi của đầu phiếu và bốn dòng định mức); hàng nghìn bản khác thưa (vài dòng). Rồi gọi `build_history` cho bản
phổ biến (`views=all`, `views=none`) và bản thưa, in thời gian, số câu SQL và `EXPLAIN` của hai câu chính. Mọi giá trị do script sinh (id số 9);
không đọc dữ liệu thật. Database tạm bị xóa bởi người chạy sau lượt.

Đạt khi: dưới 150 ms mỗi trang 50; số câu SQL bằng nhau giữa trang 3 dòng và 50 dòng; câu `tab_audit_log` không quét ngược khóa chính.
"""
import random
import statistics
import time
import uuid
from datetime import datetime, timedelta

HOT_BOM = 900001
BUDGET_MS = 150.0


def _chunks(rows: list[dict], size: int = 5000):
    for i in range(0, len(rows), size):
        yield rows[i:i + size]


def seed_synthetic(db) -> list[bytes]:
    """Chèn dữ liệu tổng hợp. Trả danh sách `request_id` của 300 lượt sửa bản phổ biến."""
    from sqlalchemy import insert

    from app.modules.audit.model import AuditLog
    from app.modules.change_log.model import ChangeLog
    rng = random.Random(816)
    now = datetime(2026, 12, 1, 9, 0, 0)
    audits, changes, hot_rids = [], [], []
    for i in range(5000):
        audits.append({"entity": "bom", "entity_id": HOT_BOM, "action": "formula_view", "message": "Xem công thức (mở chi tiết)", "created_by": 1,
                           "created_at": now + timedelta(seconds=i * 7), "request_id": uuid.uuid4().bytes, "action_group": 1, "actor_kind": 1})
    for i in range(300):
        rid = uuid.uuid4().bytes
        hot_rids.append(rid)
        audits.append({"entity": "bom", "entity_id": HOT_BOM, "action": "bom_change", "message": "Sửa dòng", "created_by": 1,
                           "created_at": now + timedelta(minutes=i), "request_id": rid, "action_group": 2, "actor_kind": 1})
        changes.append({"request_id": rid, "table_name": "tab_bom", "row_id": HOT_BOM, "op": 2, "field": "note", "before_value": "a", "after_value": "b", "created_by": 1})
        for line in range(4):
            changes.append({"request_id": rid, "table_name": "tab_bom_line", "row_id": HOT_BOM * 10 + line, "op": 2, "field": "qty", "before_value": "1",
                                "after_value": "2", "created_by": 1})
    entities = ("bom", "product", "legal_name")
    while len(audits) < 50000:
        audits.append({"entity": rng.choice(entities), "entity_id": rng.randint(1, 3000), "action": rng.choice(("update", "bom_change", "formula_view")),
                           "message": "Sửa", "created_by": rng.randint(1, 50), "created_at": now - timedelta(minutes=rng.randint(1, 500000)),
                           "request_id": uuid.uuid4().bytes, "action_group": 2, "actor_kind": 1})
    tables = ("tab_bom_line", "tab_product", "tab_attribute_value", "tab_legal_record", "tab_supplier", "tab_purchase_order")
    while len(changes) < 200000:
        changes.append({"request_id": uuid.uuid4().bytes, "table_name": rng.choice(tables), "row_id": rng.randint(1, 100000), "op": 2, "field": "note",
                            "before_value": "x", "after_value": "y", "created_by": rng.randint(1, 50)})
    for batch in _chunks(audits):
        db.execute(insert(AuditLog), batch)
    for batch in _chunks(changes):
        db.execute(insert(ChangeLog), batch)
    db.commit()
    return hot_rids


def _timed(fn, runs: int = 7) -> tuple[float, list[str]]:
    """Trung vị mili giây của `runs` lần gọi, kèm các câu SQL của lần cuối."""
    samples, last = [], []
    for _ in range(runs):
        statements: list[str] = []
        t0 = time.perf_counter()
        fn(statements)
        samples.append((time.perf_counter() - t0) * 1000)
        last = statements
    return statistics.median(samples), last


def _check_resolver_on_mysql(db, user, spec, check) -> None:
    """Ca 6 (M-D): quy dòng con về cha với `snapshot_json` kiểu JSON và `request_id` BINARY(16) của MySQL, một lượt chạm hai bản."""
    from app.modules.audit.model import AuditLog
    from app.modules.change_log.model import ChangeLog
    from app.modules.product_history.service import build_history
    rid = uuid.uuid4().bytes
    db.add(AuditLog(entity="bom", entity_id=HOT_BOM, action="bom_change", message="Lượt chạm hai bản", created_by=1, request_id=rid))
    for bom_id, row_id in ((HOT_BOM, 7001), (900002, 7002)):
        db.add(ChangeLog(request_id=rid, table_name="tab_bom_line", row_id=row_id, op=1, created_by=1,
                         snapshot_json={"id": str(row_id), "bom_id": str(bom_id), "qty": "***"}))
    db.commit()
    first = build_history(db, user, spec, HOT_BOM, before_id=None, limit=1, views="all")["items"][0]
    check("ca 6: lượt chạm hai bản chỉ còn dòng con của bản đang xem (MySQL)", [c["row_id"] for c in first["changes"]] == [7001],
          f"{[c['row_id'] for c in first['changes']]}")


def _cleanup(db) -> None:
    """Xóa vai, người dùng thử và dữ liệu tổng hợp (chạy cả khi hỏng giữa chừng)."""
    from sqlalchemy import text

    from app.modules.role.model import Permission, Role
    from app.modules.user.model import User, UserRole
    for user in db.query(User).filter(User.email == "p6-giả@example.invalid").all():
        db.query(UserRole).filter_by(user_id=user.id).delete()
        db.delete(user)
    for role in db.query(Role).filter(Role.code == "p6_tmp").all():
        db.query(Permission).filter_by(role_id=role.id).delete()
        db.delete(role)
    for table in ("tab_change_log", "tab_audit_log"):
        db.execute(text(f"DELETE FROM {table} WHERE 1=1"))
    db.commit()


def run_history(check) -> None:
    from sqlalchemy import event, text
    from app.core.database import SessionLocal
    from app.modules.product_history.parent_resolver import SPECS
    from app.modules.product_history.service import build_history
    from app.modules.role.model import Permission, Role
    from app.modules.user.model import User, UserRole

    with SessionLocal() as db:
        _cleanup(db)                                  # lần chạy trước hỏng giữa chừng để lại vai, người thử: dọn trước
        try:
            seed_synthetic(db)
            role = Role(code="p6_tmp", name="Vai thử P6")
            db.add(role)
            db.flush()
            db.add_all([Permission(role_id=role.id, entity=e, can_read=True, scope="all") for e in ("product", "bom", "legal_name", "supplier")])
            user = User(email="p6-giả@example.invalid", password_hash="x", is_active=True)
            db.add(user)
            db.flush()
            db.add(UserRole(user_id=user.id, role_id=role.id))
            db.commit()
            spec = SPECS["bom"]
            _check_resolver_on_mysql(db, user, spec, check)

            def counted(**kw):
                def fn(statements):
                    hook = lambda c, cur, stmt, *a: statements.append(stmt)   # noqa: E731
                    event.listen(db.get_bind(), "before_cursor_execute", hook)
                    try:
                        build_history(db, user, spec, kw.pop("object_id", HOT_BOM), **{"before_id": None, "limit": 50, "views": "all", **kw})
                    finally:
                        event.remove(db.get_bind(), "before_cursor_execute", hook)
                return fn

            build_history(db, user, spec, HOT_BOM, before_id=None, limit=50, views="all")        # làm nóng bộ đệm quyền, kế hoạch
            for label, kw in (("bản phổ biến, views=all", {}), ("bản phổ biến, views=none", {"views": "none"}),
                              ("bản phổ biến, views=only", {"views": "only"}), ("bản thưa", {"object_id": 17})):
                ms, stmts = _timed(counted(**kw))
                print(f"  {label}: {ms:.1f} ms, {len(stmts)} câu SQL")
                check(f"ca 5: {label} dưới {BUDGET_MS:.0f} ms", ms < BUDGET_MS, f"{ms:.1f} ms")
            _, s3 = _timed(counted(limit=3), 3)
            _, s50 = _timed(counted(limit=50), 3)
            check("ca 5: số câu SQL trang 3 dòng bằng trang 50 dòng", len(s3) == len(s50), f"{len(s3)} / {len(s50)}")

            for name, sql in (("tab_audit_log", f"EXPLAIN SELECT id FROM tab_audit_log WHERE entity='bom' AND entity_id={HOT_BOM} ORDER BY id DESC LIMIT 51"),
                              ("tab_audit_log (bản thưa)", "EXPLAIN SELECT id FROM tab_audit_log WHERE entity='bom' AND entity_id=17 ORDER BY id DESC LIMIT 51"),
                              ("tab_audit_log (formula_view)", f"EXPLAIN SELECT id FROM tab_audit_log WHERE entity='bom' AND entity_id={HOT_BOM} AND action <> 'formula_view' ORDER BY id DESC LIMIT 51"),
                              ("tab_change_log", "EXPLAIN SELECT id FROM tab_change_log WHERE request_id IN (UNHEX(REPEAT('AB',16)), UNHEX(REPEAT('CD',16))) ORDER BY id LIMIT 2001")):
                plan = db.execute(text(sql)).mappings().one()
                print(f"  EXPLAIN {name}: type={plan['type']} key={plan['key']} rows={plan['rows']} extra={plan['Extra']}")
                if name.startswith("tab_audit_log"):
                    check(f"ca 5: EXPLAIN {name} không quét ngược khóa chính", plan["key"] not in (None, "PRIMARY"), f"key={plan['key']}")
                else:
                    check(f"ca 5: EXPLAIN {name} dùng chỉ mục request_id", plan["key"] not in (None, "PRIMARY"), f"key={plan['key']}")
        finally:
            db.rollback()
            _cleanup(db)
