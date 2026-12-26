"""Đo bổ sung H06, H10, H11, H12 của phiếu kiểm Sản xuất mục 9.4 trên bộ dữ liệu lớn ``sx_lon`` (Agent 3, 27/12/2026).

Bộ sinh ``sinh_du_lieu_lon_san_xuat.py`` (của Agent 4) chưa tạo phiên duyệt, tệp, trao đổi, nhật ký. Kịch bản này dựng thêm cho
MỘT đơn nhiều dòng nhất (chỉ chèn, chạy lại thì dùng lại dữ liệu đã dựng, nhận biết bằng mã luồng ``SX-DO-THEM``):

- H06: luồng duyệt Đơn hàng sản xuất hai chặng (Pháp lý; sáu bộ phận chạy cùng lúc) rồi một phiên duyệt chạy qua bộ máy thật,
  Pháp lý và ba bộ phận đã ký;
- H10: 30 tệp đính kèm của đơn; H11: 100 trao đổi; H12: 500 dòng nhật ký thao tác.

Rồi đo bằng đúng hàm ``run_case`` của ``do_hieu_nang_san_xuat.py`` (câu nền đo bằng đường đã xác thực). Ba chốt an toàn như
kịch bản sinh: ``SX_LON_CHO_PHEP=1``, máy cục bộ, tên cơ sở dữ liệu bắt đầu ``sx_lon``.

    SX_LON_CHO_PHEP=1 DB_HOST=sx-lon-db DB_NAME=sx_lon python scripts/do_them_san_xuat.py
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sinh_du_lieu_lon_san_xuat import check_guard  # noqa: E402

FLOW_CODE = "SX-DO-THEM"
BRANCHES = ("NVL", "VTBB", "GIA_VON", "SU_CO", "QLDL", "QLSX")


def seed(db, order_id: int) -> None:
    from app.modules.approval import action_service, instance_service
    from app.modules.approval.flow_model import APPROVER_EMPLOYEE, BRANCH_ALL, ApprovalFlow, ApprovalNode
    from app.modules.approval.instance_model import ApprovalInstance
    from app.modules.attachment.model import FileLink, StoredFile
    from app.modules.audit.model import AuditLog
    from app.modules.comment.model import Comment
    from app.modules.employee.model import Employee

    if db.query(ApprovalFlow).filter(ApprovalFlow.code == FLOW_CODE).first() is not None:
        return
    people = [e.id for e in db.query(Employee).order_by(Employee.id).limit(20)]
    flow = ApprovalFlow(entity="production_order", code=FLOW_CODE, name="Đo thêm: duyệt đơn bảy bộ phận", is_active=True,
                        keep_approved_on_resubmit=True, created_by=1, updated_by=1)
    db.add(flow)
    db.flush()
    db.add(ApprovalNode(flow_id=flow.id, seq=1, name="Pháp lý", branch_code="PHAP_LY", approver_kind=APPROVER_EMPLOYEE,
                        approver_ref=str(people[0]), created_by=1, updated_by=1))
    for i, code in enumerate(BRANCHES, start=1):
        db.add(ApprovalNode(flow_id=flow.id, seq=2, branch_key=f"n{i}", name=code, branch_code=code, branch_mode=BRANCH_ALL,
                            approver_kind=APPROVER_EMPLOYEE, approver_ref=f"{people[2 * i]},{people[2 * i + 1]}",
                            created_by=1, updated_by=1))
    db.commit()
    db.query(ApprovalInstance).filter(ApprovalInstance.entity == "production_order",
                                      ApprovalInstance.entity_id == order_id).delete()
    db.commit()
    instance = instance_service.start(db, "production_order", order_id, {}, people[19], 1, entity_code="DO-THEM")
    action_service.approve(db, instance, people[0], 1, {})
    for i, code in enumerate(BRANCHES[:3], start=1):
        action_service.approve(db, instance, people[2 * i], 1, {}, branch_code=code)

    for i in range(30):
        stored = StoredFile(filename=f"tep-do-them-{i:02d}.pdf", file_key=f"do-them/{order_id}/{i}.pdf", size=1000 + i,
                            content_type="application/pdf", created_by=1, updated_by=1)
        db.add(stored)
        db.flush()
        db.add(FileLink(file_id=stored.id, entity="production_order", entity_id=order_id, doc_type="other",
                        created_by=1, updated_by=1))
    for i in range(100):
        db.add(Comment(entity="production_order", entity_id=order_id, body=f"Trao đổi đo thêm số {i}", created_by=1,
                       updated_by=1))
    for i in range(500):
        db.add(AuditLog(entity="production_order", entity_id=order_id, action="update", message=f"Dòng nhật ký đo thêm {i}",
                        created_by=1, updated_by=1))
    db.commit()


def main() -> int:
    check_guard()
    os.environ.setdefault("REPORT_CACHE_TTL", "0")
    from fastapi.testclient import TestClient
    from sqlalchemy import text

    from app.core.auth import get_current_user
    from app.core.database import SessionLocal, engine
    from app.main import app
    from app.modules.user.model import User
    from do_hieu_nang_san_xuat import run_case, timed

    db = SessionLocal()
    order_id = db.execute(text("SELECT order_id FROM tab_production_order_line GROUP BY order_id "
                               "ORDER BY COUNT(*) DESC LIMIT 1")).scalar()
    seed(db, order_id)
    user = db.query(User).order_by(User.id).first()
    app.dependency_overrides[get_current_user] = lambda: db.get(User, user.id)
    client = TestClient(app)
    for _ in range(2):
        timed(client, engine, "get", "/api/production-orders/meta/statuses")
    _, _, base = timed(client, engine, "get", "/api/production-orders/meta/statuses")
    scope = {"entity": "production_order", "entity_id": order_id}
    cases = [
        {"code": "H06", "path": "/api/approvals/of/production_order/{id}", "ids": [order_id], "ms": 200, "q": 4,
         "need": "stages"},
        {"code": "H10", "path": "/api/attachments", "params": [scope] * 20, "ms": 200, "q": 4},
        {"code": "H11", "path": "/api/comments", "params": [scope] * 20, "ms": 200, "q": 4},
        {"code": "H12", "path": "/api/audit-logs", "params": [scope] * 20, "ms": 200, "q": 4},
    ]
    print(f"Đơn đo: {order_id}; câu nền {base.n}")
    print("| Mã | Đường gọi | Ngưỡng ms | Ngưỡng câu | Lần chậm thứ hai (ms) | Trung vị (ms) | Số câu (trừ nền) | Kết quả |")
    print("|---|---|---|---|---|---|---|---|")
    for case in cases:
        out = run_case(client, engine, case, base.n)
        print(f"| {out['code']} | `{case['path']}` | {case['ms']} | {case['q']} | {out.get('ms', '')} | "
              f"{out.get('ms_median', '')} | {out.get('q', '')} | {out.get('result', '')} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
