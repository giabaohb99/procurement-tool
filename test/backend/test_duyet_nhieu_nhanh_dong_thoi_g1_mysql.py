"""G1 B19 (rà Agent 5 L1) — hai người ký hai nhánh CUỐI của chặng chạy cùng lúc, cùng một khoảnh khắc, trên MySQL thật.

Không khóa dòng phiên thì ở REPEATABLE READ mỗi giao dịch thấy nhánh kia còn chờ: cả hai đều không đi tiếp, phiếu treo
ở "đủ chữ ký mà vẫn đang chạy". Phải ra: phiếu Đã duyệt đúng một lần, hook *đã duyệt* chạy đúng một lần.

Mặc định BỎ QUA. Chạy khi đặt `CR810_MYSQL=1` (cùng biến với bài đồng thời của Kho), mật khẩu ở `CR810_MYSQL_PASSWORD`.
"""
import os
import threading
import uuid
from urllib.parse import quote_plus

import pytest

pytestmark = pytest.mark.skipif(os.environ.get("CR810_MYSQL") != "1", reason="bài MySQL: đặt CR810_MYSQL=1 để chạy")

ACTOR = 1
ENTITY = "g1_dua"


@pytest.fixture
def mysql():
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker

    import app.main  # noqa: F401 — nạp đủ bảng vào Base.metadata
    from app.core.base_model import Base

    host = os.environ.get("CR810_MYSQL_HOST", "db")
    password = quote_plus(os.environ["CR810_MYSQL_PASSWORD"])
    name = f"g1_dua_{uuid.uuid4().int % 10**8}"
    root = create_engine(f"mysql+pymysql://root:{password}@{host}:3306/?charset=utf8mb4", pool_pre_ping=True)
    with root.begin() as conn:
        conn.execute(text(f"CREATE DATABASE `{name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
    engine = create_engine(f"mysql+pymysql://root:{password}@{host}:3306/{name}?charset=utf8mb4", pool_pre_ping=True,
                           pool_size=5)
    try:
        Base.metadata.create_all(engine)
        yield sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    finally:
        engine.dispose()
        with root.begin() as conn:
            conn.execute(text(f"DROP DATABASE IF EXISTS `{name}`"))
        root.dispose()


@pytest.mark.parametrize("round_no", range(3))
def test_b19_hai_nhanh_cuoi_ky_cung_luc_duyet_dung_mot_lan(mysql, monkeypatch, round_no):
    from app.modules.approval import action_service, entity_hooks, instance_service
    from app.modules.approval.flow_model import APPROVER_EMPLOYEE, BRANCH_ALL, ApprovalFlow, ApprovalNode
    from app.modules.approval.instance_model import INSTANCE_APPROVED, ApprovalInstance
    from app.modules.employee.model import Employee

    fired = []
    lock = threading.Lock()

    def on_approved(db, entity_id, instance):
        with lock:
            fired.append(instance.id)

    monkeypatch.setitem(entity_hooks._HOOKS, ENTITY, {"approved": on_approved})

    with mysql() as db:
        flow = ApprovalFlow(entity=ENTITY, code="G1-DUA", name="Đua", is_active=True,
                            created_by=ACTOR, updated_by=ACTOR)
        db.add(flow)
        signers = [Employee(code=f"G1D{round_no}{i}", full_name=f"Người ký {i}", is_active=True) for i in (1, 2)]
        db.add_all(signers)
        db.flush()
        ids = [row.id for row in signers]
        for key, employee_id, code in (("n1", ids[0], "NVL"), ("n2", ids[1], "VTBB")):
            db.add(ApprovalNode(flow_id=flow.id, seq=1, branch_key=key, name=code, approver_kind=APPROVER_EMPLOYEE,
                                approver_ref=str(employee_id), branch_mode=BRANCH_ALL, branch_code=code,
                                created_by=ACTOR, updated_by=ACTOR))
        db.commit()
        instance = instance_service.start(db, ENTITY, 900 + round_no, {}, 99, ACTOR)
        instance_id = instance.id

    barrier = threading.Barrier(2)
    errors = []

    def sign(employee_id):
        with mysql() as db:
            try:
                row = db.get(ApprovalInstance, instance_id)
                barrier.wait(timeout=10)
                action_service.approve(db, row, employee_id, ACTOR, {})
            except Exception as error:  # noqa: BLE001 — gom lỗi để bài báo rõ
                db.rollback()
                errors.append(repr(error))

    threads = [threading.Thread(target=sign, args=(employee_id,)) for employee_id in ids]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=60)

    assert not errors, errors
    with mysql() as db:
        assert db.get(ApprovalInstance, instance_id).status == INSTANCE_APPROVED
    assert fired == [instance_id]
