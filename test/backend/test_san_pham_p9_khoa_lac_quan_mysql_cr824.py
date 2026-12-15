"""duoc-CR-824 đợt 1a, ca (M): hai phiên THẬT cùng sửa một nháp trên MySQL (khóa tên + khóa dòng + so chữ ký). Bộ SQLite không có khóa
tên và không có đồng hồ MySQL, nên ca tuần tự ở `test_san_pham_p9_khoa_lac_quan_cr824.py` chưa chứng minh được thứ tự khóa.

Chỉ chạy khi đặt `CR824_MYSQL=1` và `CR824_MYSQL_ROOT_PASSWORD` (không in ra, không lưu): dựng DB tạm `sp_cr824_<số>`, tạo bảng cần thiết,
chạy, rồi XÓA DB tạm. Khóa tên lấy trên máy chủ thật nhưng mang tên của DB tạm nên không chặn việc của DB `procurement`."""
import os
import threading
import time
from datetime import datetime, timedelta

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine, event, func, select, text
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

pytestmark = pytest.mark.skipif(os.environ.get("CR824_MYSQL") != "1" or not os.environ.get("CR824_MYSQL_ROOT_PASSWORD"),
                                reason="đặt CR824_MYSQL=1 và CR824_MYSQL_ROOT_PASSWORD để thử trên MySQL")
USER_A, USER_B = 101, 102


@pytest.fixture
def mysql_world(monkeypatch):
    from app.core.base_model import Base
    import app.core.all_models  # noqa: F401
    from app.modules.bom import write_guard
    from app.modules.bom.model import Bom, BomLine
    from app.modules.catalog.model import Unit
    from app.modules.employee.model import Employee
    from app.modules.product.model import Product
    from app.modules.user.model import User

    name = f"sp_cr824_{int(time.time())}"
    base = f"mysql+pymysql://root:{os.environ['CR824_MYSQL_ROOT_PASSWORD']}@{settings.DB_HOST}:{settings.DB_PORT}"
    admin = create_engine(f"{base}/", isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        conn.execute(text(f"CREATE DATABASE `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
    engine = create_engine(f"{base}/{name}?charset=utf8mb4", pool_size=10)

    @event.listens_for(engine, "connect")
    def _no_fk(dbapi_conn, _record):          # DB tạm chỉ có vài bảng: bỏ kiểm khóa ngoài sang bảng không dựng
        with dbapi_conn.cursor() as cur:
            cur.execute("SET FOREIGN_KEY_CHECKS = 0")

    #  Khóa tên mang tên DB tạm: không đụng tới khóa `procurement:bom_write` của ứng dụng đang chạy.
    monkeypatch.setattr(write_guard, "lock_name", lambda: f"{name}:bom_write")
    try:
        with engine.begin() as conn:                      # đủ mọi bảng: bộ đồng bộ của Product đọc cả bảng phân loại, thương hiệu...
            Base.metadata.create_all(conn, checkfirst=True)
        make = sessionmaker(bind=engine, expire_on_commit=False)
        with make() as db:
            kg = Unit(code="Kg", name="Kg", is_active=True, category=2)
            db.add_all([kg, Unit(code="Chai", name="Chai", is_active=True, category=1)])
            db.flush()
            owner = Product(code="TP-M1", name="Thành phẩm thử", stock_unit_id=kg.id, unit="Kg", item_role=4)
            comps = [Product(code=f"NL-M{i}", name=f"Nguyên liệu {i}", stock_unit_id=kg.id, unit="Kg", item_role=2) for i in range(4)]
            db.add_all([owner, *comps])
            db.flush()
            db.add(Employee(code="NV-M1", full_name="Người Sửa A"))
            db.flush()
            emp_id = db.query(Employee.id).filter_by(code="NV-M1").scalar()
            db.add(User(id=USER_A, email="a@sp-cr824.test", employee_id=emp_id))
            db.add(User(id=USER_B, email="b@sp-cr824.test", employee_id=0))
            db.commit()
            ids = SimpleNs(owner=owner.id, comps=[c.id for c in comps], unit=kg.id)
        yield make, ids
    finally:
        engine.dispose()
        with admin.connect() as conn:
            conn.execute(text(f"DROP DATABASE IF EXISTS `{name}`"))
        admin.dispose()


class SimpleNs:
    def __init__(self, **kw):
        self.__dict__.update(kw)


def _items(ids, picked, qty="1"):
    return [{"component_id": ids.comps[i], "qty": qty, "unit_id": ids.unit, "line_role": 9, "qty_basis": 1, "supplied_by": 0}
            for i in picked]


def _draft(make, ids):
    from app.modules.bom import header_service as hs, line_service as lns
    from app.modules.bom.lines_signature import lines_signature
    from app.modules.bom.model import BomLine

    with make() as db:
        bom = hs.create_bom(db, {"product_id": ids.owner, "base_unit_id": ids.unit}, USER_A)
        lns.save_lines(db, bom.id, _items(ids, [0, 1]), USER_A)
        sig = lines_signature(db.scalars(select(BomLine).where(BomLine.bom_id == bom.id)).all())
        return bom.id, sig


def _signature(make, bom_id):
    from app.modules.bom.lines_signature import lines_signature
    from app.modules.bom.model import BomLine

    with make() as db:
        return lines_signature(db.scalars(select(BomLine).where(BomLine.bom_id == bom_id)).all())


def _save(make, bom_id, items, user, expected, out, key):
    from app.modules.bom import line_service as lns

    try:
        with make() as db:
            lns.save_lines(db, bom_id, items, user, expected)
        out[key] = "ok"
    except HTTPException as err:
        out[key] = (err.status_code, str(err.detail))


def test_two_real_sessions_one_wins_other_gets_409_and_nothing_hangs(mysql_world):
    """Năm vòng: hai luồng cùng mở nháp (cùng chữ ký), cùng bấm Lưu một lúc. Đúng MỘT bên thắng, bên kia nhận 409 câu nêu người sửa
    cuối; không treo (join có trần), không khóa chết, không bên thứ ba nào nhận 409 *Đang có người khác lưu*; dòng của bên thắng còn nguyên."""
    from app.modules.bom.lines_signature import STALE_MESSAGE_PREFIX
    from app.modules.bom.model import BomLine
    from app.modules.bom.write_guard import BUSY_MESSAGE

    make, ids = mysql_world
    bom_id, sig = _draft(make, ids)
    for round_no in range(5):
        out: dict = {}
        mine_a = _items(ids, [0, 1, 2], qty=f"{round_no + 2}")           # A thêm một dòng
        mine_b = _items(ids, [0, 1, 3], qty=f"{round_no + 7}")           # B thêm dòng khác
        threads = [threading.Thread(target=_save, args=(make, bom_id, mine_a, USER_A, sig, out, "a")),
                   threading.Thread(target=_save, args=(make, bom_id, mine_b, USER_B, sig, out, "b"))]
        started = time.time()
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=30)
        assert not any(t.is_alive() for t in threads), "treo hoặc khóa chết"
        assert time.time() - started < 20
        results = [out["a"], out["b"]]
        winners = [r for r in results if r == "ok"]
        losers = [r for r in results if r != "ok"]
        assert len(winners) == 1 and len(losers) == 1, out
        status, message = losers[0]
        assert status == 409 and message.startswith(STALE_MESSAGE_PREFIX) and BUSY_MESSAGE not in message, out
        winner_key = "a" if out["a"] == "ok" else "b"
        with make() as db:
            comp_ids = sorted(ln.component_id for ln in db.scalars(select(BomLine).where(BomLine.bom_id == bom_id)))
        expect = mine_a if winner_key == "a" else mine_b
        assert comp_ids == sorted(i["component_id"] for i in expect)      # nguyên bộ của bên thắng, không lẫn dòng bên thua
        sig = _signature(make, bom_id)                                     # vòng sau cả hai mở lại từ bản mới


def test_stale_message_names_editor_prints_vietnam_time_and_second_save_with_fresh_signature_works(mysql_world):
    from app.modules.bom.lines_signature import STALE_MESSAGE_PREFIX
    from app.modules.bom.model import Bom

    make, ids = mysql_world
    bom_id, sig = _draft(make, ids)
    out: dict = {}
    _save(make, bom_id, _items(ids, [0, 1, 2]), USER_A, sig, out, "a")                  # A lưu trước: đổi chữ ký, updated_by = A
    assert out["a"] == "ok"
    _save(make, bom_id, _items(ids, [0, 3]), USER_B, sig, out, "b")                     # B còn giữ chữ ký cũ
    status, message = out["b"]
    assert status == 409 and message.startswith(STALE_MESSAGE_PREFIX)
    assert "Người Sửa A" in message                                                    # tên nhân sự của người sửa cuối
    with make() as db:
        db_now = db.execute(select(func.now())).scalar()
        edited = db.get(Bom, bom_id).updated_at
    assert abs(edited - db_now) < timedelta(minutes=2)                                 # updated_at đặt tường minh bằng đồng hồ MySQL
    vn_now = datetime.utcnow() + timedelta(hours=7)
    stamps = {(vn_now - timedelta(minutes=m)).strftime("%H:%M") for m in (0, 1, 2)}
    assert any(s in message for s in stamps), (message, stamps)                        # giờ Việt Nam, không phải giờ UTC
    _save(make, bom_id, _items(ids, [0, 3]), USER_B, _signature(make, bom_id), out, "b2")
    assert out["b2"] == "ok"
