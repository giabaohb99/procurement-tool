"""Kiểm (M) của P6 phần Sản phẩm (duoc-CR-816) trên MySQL THẬT, database TẠM. Chế độ `seed`, `core`, `history`.

    P=$(docker compose exec -T api printenv DB_ROOT_PASSWORD)
    docker compose exec -T db sh -c "mysql -uroot -p$P -e 'CREATE DATABASE sp_p6_1212; GRANT ALL ON sp_p6_1212.* TO \\"app\\"@\\"%\\"'"
    # Cấu trúc: DB `procurement` cục bộ có thể CŨ hơn mã (thiếu `tab_bom*`...). Dựng thẳng từ mô hình cho chắc:
    docker compose exec -T api sh -c "DB_USER=root DB_PASSWORD=\\$DB_ROOT_PASSWORD DB_NAME=sp_p6_1212 python -c 'import app.core.all_models; from app.core.base_model import Base; from app.core.database import engine; Base.metadata.create_all(engine)'"
    # (hoặc: mysqldump --no-data procurement | mysql sp_p6_1212, rồi `alembic stamp <đầu của bản chép>` và `alembic upgrade head` với DB_NAME=sp_p6_1212)
    docker compose exec -T api sh -c "DB_USER=root DB_PASSWORD=\\$DB_ROOT_PASSWORD DB_NAME=sp_p6_1212 python -m scripts.kiem_san_pham_p6_mysql seed --db sp_p6_1212"
    ... core --db sp_p6_1212        # rồi: DROP DATABASE sp_p6_1212

Chỉ nhận database tên bắt đầu `sp_p6_` hoặc `rv_`; `sp_thu`, `procurement`, `prod_snap` bị TỪ CHỐI trước khi mở kết nối nào. Không đọc, không in dữ
liệu thật: database tạm chỉ có cấu trúc, mọi dữ liệu do script dựng (mã giả số 9). Báo cáo chỉ in số đếm và mã `mfg_%`.

`seed`: (ca 2) thêm đúng bốn vai `mfg_*` và đúng số dòng quyền, chạy lại thêm 0, vai có sẵn không đổi; (ca 3) vai đã sửa tay giữ nguyên;
(ca 4) `SEED_FORCE_SYNC` chèn lại dòng quyền đã gỡ hẳn, các dòng còn lại không đổi.
`history`: (ca 5) đo đường lịch sử trên dữ liệu tổng hợp (200.000 dòng thay đổi, 50.000 dòng hành động) kèm `EXPLAIN` — xem `kiem_san_pham_p6_history.py`.
`core`: (ca 6) che lúc đọc với `snapshot_json` JSON và `request_id` BINARY(16) của MySQL; (ca 7) chống lặp `formula_view` theo đồng hồ MySQL,
`record_many` một câu chèn.
"""
import argparse
import sys
import uuid
from datetime import datetime

WRITE_PREFIXES = ("sp_p6_", "rv_")
DENIED = ("sp_thu", "procurement", "prod_snap")
FAILS: list[str] = []


def write_target_error(db_name: str) -> str | None:
    """Câu từ chối nếu `db_name` KHÔNG được ghi; None nếu được. Hàm thuần."""
    if db_name in DENIED:
        return f"TỪ CHỐI: {db_name} là database dùng thật / chỉ đọc"
    if not db_name or not db_name.startswith(WRITE_PREFIXES):
        return f"TỪ CHỐI: chỉ nhận database có tên bắt đầu bằng {' hoặc '.join(WRITE_PREFIXES)} (nhận {db_name!r})"
    return None


def check(label: str, ok: bool, detail: str = "") -> None:
    print(("[OK ] " if ok else "[LỆCH] ") + label + (f" — {detail}" if detail else ""))
    if not ok:
        FAILS.append(label)


def _perm_state(db) -> dict:
    from app.modules.role.model import Permission, Role
    out = {}
    for role, perm in db.query(Role, Permission).join(Permission, Permission.role_id == Role.id).all():
        out[(role.code, perm.entity)] = tuple(getattr(perm, f"can_{a}") for a in ("read", "create", "write", "delete", "approve", "print", "export"))
    return out


def run_seed() -> None:
    from app import seed
    from app.core.database import SessionLocal
    from app.modules.role.model import Permission, Role
    mfg = {c: seed.STD_ROLES.pop(c) for c in list(seed.STD_ROLES) if c.startswith("mfg_")}
    with SessionLocal() as db:
        seed.seed_standard_roles(db)                                              # trạng thái "đã chạy trước P6"
        before = _perm_state(db)
        n_roles = db.query(Role).count()
        seed.STD_ROLES.update(mfg)
        seed.seed_standard_roles(db)
        after = _perm_state(db)
        added = {k for k in after if k not in before}
        check("ca 2: thêm đúng bốn vai mfg_*", db.query(Role).count() == n_roles + 4 and {k[0] for k in added} == set(mfg))
        expected = sum(len(info["perms"]) for info in mfg.values())
        check("ca 2: đúng số dòng quyền của bốn vai", len(added) == expected, f"{len(added)} / {expected}")
        check("ca 2: vai có sẵn không đổi một dòng nào", all(after[k] == v for k, v in before.items()) and len(after) == len(before) + len(added))
        seed.seed_standard_roles(db)
        check("ca 2: chạy lại thêm 0, đổi 0", _perm_state(db) == after)
        role = db.query(Role).filter_by(code="mfg_manager").one()
        perm = db.query(Permission).filter_by(role_id=role.id, entity="bom").one()
        perm.can_approve = False
        db.commit()
        seed.seed_standard_roles(db)
        db.refresh(perm)
        check("ca 3: vai sửa tay giữ nguyên bản sửa", perm.can_approve is False)
        editor = db.query(Role).filter_by(code="mfg_bom_editor").one()
        db.query(Permission).filter_by(role_id=editor.id, entity="legal_name").delete()
        db.commit()
        snapshot = _perm_state(db)
        seed.FORCE_SYNC = True
        try:
            seed.seed_standard_roles(db)
        finally:
            seed.FORCE_SYNC = False
        now = _perm_state(db)
        check("ca 4: SEED_FORCE_SYNC chèn lại dòng đã gỡ hẳn", ("mfg_bom_editor", "legal_name") in now and ("mfg_bom_editor", "legal_name") not in snapshot)
        check("ca 4: dòng khác không đổi (kể cả bản sửa tay)", all(now[k] == v for k, v in snapshot.items()))
    print("mã vai mfg_% trong database tạm:", sorted(c for c in {k[0] for k in now} if c.startswith("mfg_")))


def run_core() -> None:
    from sqlalchemy import event, func, select, text
    from app.core.audit import record_many
    from app.core.change_log_read_policy import viewer_gates
    from app.core.database import SessionLocal
    from app.modules.audit.model import AuditLog
    from app.modules.bom.formula_view_log import log_formula_views
    from app.modules.change_log.model import ChangeLog
    from app.modules.request_log.model import RequestLog
    from app.modules.system_log import service
    from app.modules.user.model import User

    with SessionLocal() as db:
        inserts: list[str] = []
        hook = lambda conn, cur, stmt, *a: inserts.append(stmt) if stmt.lstrip().upper().startswith("INSERT INTO TAB_AUDIT_LOG") else None   # noqa: E731
        event.listen(db.get_bind(), "before_cursor_execute", hook)
        n = log_formula_views(db, 9001, list(range(900001, 900151)), "bung lượng")
        event.remove(db.get_bind(), "before_cursor_execute", hook)
        check("ca 7: 150 bản ra đúng 100 dòng", n == 100)
        check("ca 7: một câu chèn tab_audit_log", len(inserts) == 1, f"{len(inserts)} câu")
        check("ca 7: mở lại trong 10 phút không ghi thêm", log_formula_views(db, 9001, [900001], "mở chi tiết") == 0)
        db.execute(text("UPDATE tab_audit_log SET created_at = NOW() - INTERVAL 11 MINUTE WHERE entity_id = 900001 AND action = 'formula_view'"))
        db.commit()
        check("ca 7: dòng cũ 11 phút thì ghi thêm", log_formula_views(db, 9001, [900001], "mở chi tiết") == 1)
        check("ca 7: đồng hồ MySQL tính được mốc", db.scalar(select(func.now())) is not None and isinstance(db.scalar(select(func.now())), datetime))
        record_many(db, 9001, "bom", [900200], "formula_view", lambda i: "x")
        db.commit()

        rid = uuid.uuid4().bytes
        db.add(RequestLog(request_id=rid, source=1, created_at=datetime.now(), user_id=1, ip="10.0.0.1", method="PUT", path="/api/boms/1/lines",
                          route="/api/boms/{bom_id}/lines", query_string="", http_status=200, error_code="", duration_ms=5, audit_count=0, change_count=2))
        db.add(ChangeLog(request_id=rid, table_name="tab_bom_line", row_id=1, op=2, field="qty", before_value="1", after_value="2", created_by=1))
        db.add(ChangeLog(request_id=rid, table_name="tab_bom_line", row_id=2, op=1, snapshot_json={"id": "2", "qty": "3", "line_role": "9"}, created_by=1))
        user = User(email="p6-giả@example.invalid", password_hash="x", is_active=True)
        db.add(user)
        db.commit()
        row = service.find_request(db, rid)
        detail = service.build_detail(db, row, with_change_log=True, viewer=(user, {}))
        qty = [c for c in detail["changes"] if c["op"] == 2][0]
        snap = [c for c in detail["changes"] if c["op"] == 1][0]
        check("ca 6: op=2 bị che với người thiếu bom.read (MySQL)", qty["after_value"] is None and qty["mask_reason"] == "no_permission")
        check("ca 6: snapshot JSON che khóa gác, giữ khóa khác", snap["snapshot_json"] == {"id": "2", "qty": "***", "line_role": "9"})
        check("ca 6: người xem không có cổng nào", viewer_gates(db, user) == frozenset())
        db.query(ChangeLog).filter(ChangeLog.request_id == rid).delete()
        db.query(RequestLog).filter(RequestLog.request_id == rid).delete()
        db.query(AuditLog).filter(AuditLog.entity_id >= 900001).delete()
        db.delete(user)
        db.commit()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("mode", choices=("seed", "core", "history"))
    parser.add_argument("--db", required=True, help="tên database; phải trùng DB_NAME của tiến trình")
    args = parser.parse_args(argv)
    error = write_target_error(args.db)
    if error:
        print(error)
        return 2
    from app.core.config import settings
    if args.db != settings.DB_NAME:
        print(f"TỪ CHỐI: --db {args.db} khác DB_NAME={settings.DB_NAME} của tiến trình (khai DB_NAME={args.db})")
        return 2
    import app.core.all_models  # noqa: F401
    if args.mode == "history":
        from scripts.kiem_san_pham_p6_history import run_history
        run_history(check)
    else:
        run_seed() if args.mode == "seed" else run_core()
    print("KẾT QUẢ:", "đạt" if not FAILS else f"LỆCH {len(FAILS)}: {FAILS}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
