# -*- coding: utf-8 -*-
"""Đếm tài khoản có quyền `stock` / `stock_doc` phạm vi *của mình* (bao-CR-810 phần A cụm b, D13 / G5). CHỈ ĐỌC.

Từ cụm b phạm vi *của mình* của hai khóa này tính theo kho được giao làm thủ kho: tồn chỉ ở kho mình (chưa gán kho thì rỗng),
phiếu = phiếu mình lập hợp phiếu ở kho mình. Script này cho biết bao nhiêu người bị ảnh hưởng trước khi đưa lên dev / prod.
Phạm vi `assigned`, `proc` của hai khóa này cũng rơi về *của mình* nên đếm chung. Không in tên, thư điện tử.
Chạy ở DB local được; DB dev / prod phải hỏi chủ dự án qua Điều phối trước.

    docker compose exec -T api python scripts/kho_dem_pham_vi_own.py
"""
import sys

sys.path.insert(0, "/app")

import app.core.all_models  # noqa: E402,F401
from app.core.database import SessionLocal  # noqa: E402
from app.modules.catalog.model import WarehouseKeeper  # noqa: E402
from app.modules.role.model import Permission  # noqa: E402
from app.modules.user.model import User, UserRole  # noqa: E402

ENTITIES = ("stock", "stock_doc")
OWN_LIKE = ("own", "assigned", "proc")


def main() -> None:
    db = SessionLocal()
    try:
        keepers = {u for (u,) in db.query(WarehouseKeeper.user_id).distinct().all()}
        for entity in ENTITIES:
            rows = (db.query(UserRole.user_id, Permission.scope)
                    .join(Permission, Permission.role_id == UserRole.role_id)
                    .join(User, User.id == UserRole.user_id)
                    .filter(Permission.entity == entity, Permission.can_read.is_(True), User.is_active.is_(True)).all())
            scopes: dict[int, set[str]] = {}
            for user_id, scope in rows:
                scopes.setdefault(user_id, set()).add(scope or "all")
            own_only = {u for u, s in scopes.items() if s <= set(OWN_LIKE)}
            print(f"{entity}: {len(scopes)} tài khoản có quyền đọc; {len(own_only)} chỉ có phạm vi của mình "
                  f"({len(own_only & keepers)} đã được giao kho, {len(own_only - keepers)} chưa)")
            if own_only:
                print(f"  id tài khoản chỉ có phạm vi của mình: {sorted(own_only)}")
    finally:
        db.close()


if __name__ == "__main__":
    main()
