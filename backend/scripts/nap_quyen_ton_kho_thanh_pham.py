"""Cấp khóa quyền `finished_lot`, `stock_plan` (tồn thành phẩm theo lô, phương án dùng tồn) cho vai trò mẫu trên DB ĐANG CHẠY.

Seed không ghi đè phân quyền đã có, nên DB cũ không tự nhận khóa mới. Script này chỉ THÊM dòng quyền còn thiếu theo đúng
`STD_ROLES` (vai trò đã có dòng của khóa đó thì giữ nguyên, kể cả đã sửa tay), cộng vai trò quản trị được toàn quyền.
Chạy lại bao nhiêu lần cũng được.

    docker compose exec -T api python scripts/nap_quyen_ton_kho_thanh_pham.py
"""
import sys

sys.path.insert(0, ".")

import app.core.all_models  # noqa: E402,F401
from app.core.database import SessionLocal  # noqa: E402
from app.modules.role.model import Permission, Role  # noqa: E402
from app.seed import STD_ROLES  # noqa: E402

ENTITIES = ("finished_lot", "stock_plan")
ALL_ACTIONS = ["read", "create", "write", "delete", "approve", "cancel", "print", "export"]
ADMIN_ROLE_CODES = ("admin", "ADMINISTRATOR")


def grant_missing(entity: str) -> None:
    db = SessionLocal()
    try:
        wanted = {code: info["perms"][entity] for code, info in STD_ROLES.items() if entity in info["perms"]}
        for code in ADMIN_ROLE_CODES:
            wanted.setdefault(code, (ALL_ACTIONS, "all"))
        for code, (actions, scope) in wanted.items():
            role = db.query(Role).filter(Role.code == code).first()
            if not role:
                continue
            if db.query(Permission).filter(Permission.role_id == role.id, Permission.entity == entity).first():
                print(f"giữ nguyên  {entity} · {code}")
                continue
            db.add(Permission(
                role_id=role.id, entity=entity, scope=scope,
                can_read="read" in actions, can_create="create" in actions, can_write="write" in actions,
                can_delete="delete" in actions, can_approve="approve" in actions, can_cancel="cancel" in actions,
                can_print="print" in actions, can_export="export" in actions, can_import=False))
            print(f"đã cấp      {entity} · {code}: {', '.join(actions)} · phạm vi {scope}")
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    for name in ENTITIES:
        grant_missing(name)
