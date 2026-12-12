"""Khung dùng chung của các ca đồng thời P4 (duoc-CR-814): người dùng tạm, `TestClient`, chạy hai luồng, dựng bộ bản mẫu, các bản thay THỬ
không khóa (dùng làm đối chứng). Tách khỏi `kiem_san_pham_p4_mysql_dong_thoi.py` cho dưới 200 dòng mỗi tệp. Dữ liệu GIẢ, mã tiền tố `ZZP4`."""

import threading
from types import SimpleNamespace

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session



class Harness:
    """Người dùng tạm có khóa `bom` đủ hành động, `product` đọc / sửa / xóa; `get_db` trả phiên đã đọc trước."""

    def __init__(self, engine):
        from app.core.auth import get_current_user
        from app.core.database import SessionLocal, get_db
        from app.main import app
        from app.modules.role.model import Permission, Role
        from app.modules.user.model import User, UserRole
        self.app, self.engine, self.SessionLocal = app, engine, SessionLocal
        self.seq = 0
        with SessionLocal() as db:
            role = Role(code="zz_p4_role", name="ZZ P4")
            db.add(role)
            db.flush()
            full = {"can_read": True, "can_create": True, "can_write": True, "can_delete": True, "can_approve": True}
            db.add_all([Permission(role_id=role.id, entity="bom", scope="all", **full),
                        Permission(role_id=role.id, entity="product", scope="all", can_read=True, can_write=True, can_delete=True)])
            user = User(email="zz_p4@example.invalid", employee_id=0, password_hash="x", is_active=True)
            db.add(user)
            db.flush()
            db.add(UserRole(user_id=user.id, role_id=role.id))
            db.commit()
            self.user_id, self.role_id = user.id, role.id
            self.unit_id = db.execute(text("SELECT id FROM tab_unit ORDER BY id LIMIT 1")).scalar()

        def reading_db():
            session = SessionLocal()
            try:
                session.query(User.id).first()
                yield session
            finally:
                session.close()

        def current_user():
            with SessionLocal() as db:
                row = db.get(User, self.user_id)
                db.expunge(row)
                return row

        app.dependency_overrides[get_db] = reading_db
        app.dependency_overrides[get_current_user] = current_user

    def client(self):
        from fastapi.testclient import TestClient
        return TestClient(self.app)

    def product(self, db: Session, code: str):
        from app.modules.product.model import Product
        self.seq += 1                                         # mã duy nhất qua các lần chạy lại của cùng ca (vòng thật rồi vòng đối chứng)
        code = f"{code}_{self.seq}"
        row = Product(code=code, name=f"{code} (giả)", stock_unit_id=self.unit_id, unit="x")
        db.add(row)
        db.commit()
        return SimpleNamespace(id=row.id, code=code)         # tách khỏi phiên (phiên đóng thì đối tượng ORM hết dùng được)

    def close(self):
        from app.core.auth import get_current_user
        from app.core.database import get_db
        self.app.dependency_overrides.pop(get_db, None)
        self.app.dependency_overrides.pop(get_current_user, None)
        with self.engine.begin() as conn:
            conn.execute(text("DELETE FROM tab_bom WHERE product_code LIKE 'ZZP4%' ORDER BY id DESC"))
            conn.execute(text("DELETE FROM tab_product WHERE code LIKE 'ZZP4%'"))
            conn.execute(text("DELETE FROM tab_user_role WHERE user_id = :u"), {"u": self.user_id})
            conn.execute(text("DELETE FROM tab_permission WHERE role_id = :r"), {"r": self.role_id})
            conn.execute(text("DELETE FROM tab_role WHERE id = :r"), {"r": self.role_id})
            conn.execute(text("DELETE FROM tab_user WHERE id = :u"), {"u": self.user_id})


def run_pair(fn_a, fn_b) -> tuple:
    barrier, out = threading.Barrier(2), {}

    def wrap(key, fn):
        def run():
            barrier.wait(timeout=20)
            try:
                out[key] = fn()
            except Exception as exc:  # noqa: BLE001 — một lỗi chưa bắt (tương đương 500) được ghi lại để đếm
                out[key] = exc
        return run

    threads = [threading.Thread(target=wrap("a", fn_a)), threading.Thread(target=wrap("b", fn_b))]
    [t.start() for t in threads]
    [t.join(timeout=120) for t in threads]
    return out.get("a"), out.get("b")


def later(fn, *args):
    """Hàm không đối số chạy `fn(*args)` với đối số chốt NGAY lúc gọi (tránh bẫy biến vòng lặp của lambda)."""
    return lambda: fn(*args)


def code_of(res) -> object:
    return getattr(res, "status_code", "500")


def no_lock_default_in_set(db, bom):
    from app.core import bom_codes as bc
    from app.modules.bom.common import same_set
    from app.modules.bom.model import Bom
    return list(db.execute(select(Bom).where(*same_set(bom), Bom.status == bc.BomStatus.ACTIVE, Bom.is_default.is_(True))
                           .execution_options(populate_existing=True)).scalars())


def no_lock_rows(db, model, *conditions):
    return list(db.execute(select(model).where(*conditions).order_by(model.id)).scalars())


def no_lock_version(db, product_id: int) -> int:
    from app.modules.bom.model import Bom
    return int(db.execute(select(func.max(Bom.version_no)).where(Bom.product_id == product_id)).scalar() or 0) + 1


def no_lock_graph(original):
    return lambda db, product_id, lock=True: original(db, product_id, lock=False)


def make_set(h: Harness, tag: str, n_active: int = 3, revision_of_first: bool = False) -> dict:
    """Một mã với `n_active` bản hiệu lực (bản đầu mặc định) qua SERVICE; tùy chọn một bản thay nháp của bản đầu."""
    from app.modules.bom import header_service as hs
    from app.modules.bom import lifecycle_service as ls
    with h.SessionLocal() as db:
        prod = h.product(db, f"ZZP4{tag}")
        ids = []
        for _ in range(n_active):
            bom = hs.create_bom(db, {"product_id": prod.id}, h.user_id)
            ls.activate_bom(db, bom.id, h.user_id)
            ids.append(bom.id)
        rev = ls.revise_bom(db, ids[0], h.user_id).bom.id if revision_of_first else None
        return {"product_id": prod.id, "boms": ids, "revision": rev}


def put_line(h: Harness, bom_id: int, component_id: int):
    return h.client().put(f"/api/boms/{bom_id}/lines", json={"items": [{"component_id": component_id, "qty": "1", "line_role": 9}]})




def scalar_free(engine, name: str):
    with engine.connect() as conn:
        return conn.execute(text("SELECT IS_FREE_LOCK(:n)"), {"n": name}).scalar()
