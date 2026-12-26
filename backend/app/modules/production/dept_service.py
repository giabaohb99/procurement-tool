"""Khung ghi của một bộ phận trên Đơn hàng sản xuất (hop-dong-api.md mục 6.9; plan mục 6.4).

Mỗi dòng đơn có một khối cho mỗi bộ phận; bộ phận nào ghi khối đó. Ô của khối dựng theo `tab_production_dept_field`, không viết
cứng. Khóa thật tính từ nhánh duyệt của phiên (thiết kế 4.9): nhánh của bộ phận đã đủ duyệt hoặc được giữ kết quả thì khóa.
Người sửa được: đang giữ việc duyệt nhánh này (`steps_service.my_branch_codes`), nhánh chưa khóa, đơn chưa đóng.
"""
from datetime import date
from decimal import Decimal, InvalidOperation

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.production_codes import (DEPT_STATE_LABELS_BY_SET, DeptCommonState, DeptFieldType, DeptMaterialState,
                                       ProductionDeptStateSet)

from .common import FieldErrors, dec, employee_of_user, lock_order_tree, name_map, require_reason
from .dept_seed import DEPT_WITH_SAMPLE_QTY, DEPTS_WITH_READY_DATES
from .model import ProductionDept, ProductionDeptField, ProductionOrder, ProductionOrderDeptInfo, ProductionOrderLine

ENTITY = "production_order"
TEXT_MAX = 500
#  Trạng thái *đạt* của khối: duyệt mà còn dòng chưa đạt thì nhắc, không chặn (plan mục 6.4).
PASSING_STATES = {
    ProductionDeptStateSet.COMMON: {int(DeptCommonState.OK)},
    ProductionDeptStateSet.MATERIAL: {int(DeptMaterialState.IN_STOCK), int(DeptMaterialState.AT_PROCESSOR)},
}


def dept_or_404(db: Session, code: str) -> ProductionDept:
    dept = (db.query(ProductionDept)
            .filter(ProductionDept.code == (code or "").upper(), ProductionDept.is_active.is_(True)).first())
    if dept is None:
        raise HTTPException(404, "Không có bộ phận này")
    return dept


def _fields(db: Session, dept: ProductionDept) -> list[ProductionDeptField]:
    return (db.query(ProductionDeptField)
            .filter(ProductionDeptField.dept_id == dept.id, ProductionDeptField.is_active.is_(True))
            .order_by(ProductionDeptField.sort_order, ProductionDeptField.id).all())


def branch_info(db: Session, order: ProductionOrder, code: str) -> dict:
    """Tình trạng nhánh của bộ phận trên phiên mới nhất: `locked`, người ký, lúc ký. Phiên đã bị trả lại, từ chối, rút thì mở."""
    from app.modules.approval.instance_model import INSTANCE_APPROVED, INSTANCE_OPEN_STATUSES, TASK_APPROVED, TASK_KEPT
    from app.modules.approval.instance_service import latest_instance
    from app.modules.approval.steps_service import stages_of_instance

    out = {"locked": False, "approved_by_name": "", "approved_at": None}
    instance = latest_instance(db, ENTITY, order.id)
    if instance is None or (instance.status not in INSTANCE_OPEN_STATUSES and instance.status != INSTANCE_APPROVED):
        return out
    for step in stages_of_instance(db, instance):
        for branch in step.get("branches") or []:
            if branch.get("branch_code") != code or branch.get("state") not in ("done", "kept"):
                continue
            signed = [a for a in branch.get("assignees") or [] if a.get("status") in (TASK_APPROVED, TASK_KEPT)]
            signed.sort(key=lambda a: a.get("decided_at") or 0)
            out["locked"] = True
            if signed:
                out["approved_by_name"] = signed[-1].get("name", "")
                out["approved_at"] = signed[-1].get("decided_at")
    return out


def my_codes(db: Session, order: ProductionOrder, user) -> list[str]:
    from app.modules.approval.steps_service import my_branch_codes

    employee = employee_of_user(db, user)
    return my_branch_codes(db, ENTITY, order.id, employee.id if employee else 0)


def frame(db: Session, order: ProductionOrder, dept: ProductionDept, user) -> dict:
    """Gói khung ghi (mục 6.9): định nghĩa ô, bộ trạng thái, khóa, quyền sửa, một dòng mỗi dòng đơn."""
    from app.modules.catalog.model import Unit
    from app.modules.product.model import Product

    fields = _fields(db, dept)
    lines = (db.query(ProductionOrderLine).filter(ProductionOrderLine.order_id == order.id)
             .order_by(ProductionOrderLine.line_no).all())
    infos = {i.order_line_id: i for i in db.query(ProductionOrderDeptInfo).filter(
        ProductionOrderDeptInfo.dept_id == dept.id,
        ProductionOrderDeptInfo.order_line_id.in_([ln.id for ln in lines] or [0]))}
    products = name_map(db, Product, (ln.product_id for ln in lines))
    units = name_map(db, Unit, (ln.unit_id for ln in lines))
    info = branch_info(db, order, dept.code)
    closed = order.closed_at is not None or order.status == 180
    has_dates = dept.code in DEPTS_WITH_READY_DATES
    rows = []
    for ln in lines:
        row_info = infos.get(ln.id)
        row = {"order_line_id": ln.id, "product_code": ln.product_code, "product_name": products.get(ln.product_id, ""),
               "qty_ordered": dec(ln.qty_ordered), "unit_name": units.get(ln.unit_id, "") if ln.unit_id else "",
               "state": row_info.state if row_info else 0,
               "ready_date_internal": row_info.ready_date_internal if row_info else None,
               "ready_date_tax": row_info.ready_date_tax if row_info else None,
               "values": dict(row_info.data or {}) if row_info else {}}
        if dept.code == DEPT_WITH_SAMPLE_QTY:
            row["qty_sample"] = dec(ln.qty_sample)
        rows.append(row)
    labels = DEPT_STATE_LABELS_BY_SET.get(ProductionDeptStateSet(dept.state_set), {})
    return {
        "dept_code": dept.code, "dept_name": dept.name, "stage": dept.stage, "has_ready_dates": has_dates,
        "fields": [{"field_key": f.field_key, "label": f.label, "data_type": f.data_type, "options": f.options}
                   for f in fields],
        "state_options": [{"value": int(k), "label": v} for k, v in labels.items() if int(k) != 0],
        "locked": info["locked"],
        "can_edit": (not info["locked"] and not closed and dept.code in my_codes(db, order, user)),
        "approved_by_name": info["approved_by_name"], "approved_at": info["approved_at"],
        "rows": rows,
    }


def _check_value(field: ProductionDeptField, value, where: str) -> tuple[object, str | None]:
    """Kiểm một giá trị theo kiểu ô. Trả (giá trị đã chuẩn hóa, câu lỗi hoặc None). Trống là xóa ô."""
    if value is None or value == "":
        return None, None
    if field.data_type == int(DeptFieldType.TEXT):
        text = str(value)
        return (text, None) if len(text) <= TEXT_MAX else (None, f"{where}: tối đa {TEXT_MAX} ký tự")
    if field.data_type == int(DeptFieldType.DATE):
        try:
            return date.fromisoformat(str(value)).isoformat(), None
        except ValueError:
            return None, f"{where}: phải là ngày"
    if field.data_type == int(DeptFieldType.NUMBER):
        try:
            return str(Decimal(str(value))), None
        except (InvalidOperation, ValueError):
            return None, f"{where}: phải là số"
    allowed = {str(o.get("value")) for o in (field.options or []) if isinstance(o, dict)}
    return (str(value), None) if str(value) in allowed else (None, f"{where}: giá trị không nằm trong danh sách chọn")


def save_rows(db: Session, order: ProductionOrder, dept: ProductionDept, rows: list[dict], user) -> list[dict]:
    """Lưu phần của bộ phận cho các dòng gửi lên (chưa duyệt, chưa commit). Lỗi gom hết trả một lần; ô lạ bỏ qua kèm cảnh báo."""
    #  Khóa theo chiều chung (dòng đơn rồi đầu đơn) làm câu ĐẦU giao dịch mới, rồi mới kiểm: hai người cùng nhánh bấm Lưu /
    #  Duyệt cùng lúc thì lượt sau chờ, thấy nhánh đã khóa và nhận câu báo rõ (rà của Agent 3, Agent 6). SQLite bỏ qua khóa.
    order_id = order.id
    lock_order_tree(db, [order_id])
    order = db.get(ProductionOrder, order_id)
    #  Kiểm nhánh đã khóa TRƯỚC việc mình giữ: người thắng duyệt xong thì việc của người kia đã hủy, nên phải ra 409 đúng nghĩa
    #  chứ không phải 403 (bài MySQL của Agent 3).
    if branch_info(db, order, dept.code)["locked"]:
        raise HTTPException(409, "Nhánh này vừa có người duyệt, tải lại để xem")
    if dept.code not in my_codes(db, order, user):
        raise HTTPException(403, "Bạn không đang giữ việc duyệt phần này của đơn")
    if order.closed_at is not None or order.status == 180:
        raise HTTPException(409, "Đơn đã đóng hoặc đã hủy")
    fields = {f.field_key: f for f in _fields(db, dept)}
    labels = DEPT_STATE_LABELS_BY_SET.get(ProductionDeptStateSet(dept.state_set), {})
    states = {int(k) for k in labels}
    line_ids = {r[0] for r in db.query(ProductionOrderLine.id).filter(ProductionOrderLine.order_id == order.id)}
    infos = {i.order_line_id: i for i in db.query(ProductionOrderDeptInfo).filter(
        ProductionOrderDeptInfo.dept_id == dept.id, ProductionOrderDeptInfo.order_line_id.in_(line_ids or {0}))}
    has_dates = dept.code in DEPTS_WITH_READY_DATES
    errors, warnings, unknown = [], [], set()
    staged = []
    for i, row in enumerate(rows, start=1):
        prefix = f"rows[{i}]"
        line_id = row.get("order_line_id")
        if line_id not in line_ids:
            errors.append({"field": f"{prefix}.order_line_id", "message": f"Dòng {i}: không thuộc đơn này"})
            continue
        state = int(row.get("state") or 0)
        if state not in states:
            errors.append({"field": f"{prefix}.state", "message": f"Dòng {i}: trạng thái không hợp lệ"})
        values = {}
        for key, value in (row.get("values") or {}).items():
            field = fields.get(key)
            if field is None:
                unknown.add(key)
                continue
            clean, problem = _check_value(field, value, f"Dòng {i}, {field.label}")
            if problem:
                errors.append({"field": f"{prefix}.values.{key}", "message": problem})
            elif clean is not None:
                values[key] = clean
        dates = {}
        for key in ("ready_date_internal", "ready_date_tax"):
            raw = row.get(key)
            if not has_dates or raw in (None, ""):
                dates[key] = None
                continue
            try:
                dates[key] = date.fromisoformat(str(raw))
            except ValueError:
                errors.append({"field": f"{prefix}.{key}", "message": f"Dòng {i}: ngày đủ phải là ngày"})
        staged.append((line_id, state, values, dates))
    if errors:
        raise FieldErrors(errors)
    if unknown:
        warnings.append({"code": "unknown_field", "message": "Bỏ qua ô không có trong khai báo: " + ", ".join(sorted(unknown))})
    actor = getattr(user, "id", 0) or 0
    for line_id, state, values, dates in staged:
        info = infos.get(line_id)
        if info is None:
            info = ProductionOrderDeptInfo(order_line_id=line_id, dept_id=dept.id, created_by=actor)
            db.add(info)
        info.state = state
        info.data = values
        info.ready_date_internal = dates["ready_date_internal"]
        info.ready_date_tax = dates["ready_date_tax"]
        info.updated_by = actor
    db.flush()
    #  Pháp lý để dòng ở *Chưa đủ TT duyệt* thì đơn chưa gửi sang *Bổ sung Pháp lý*, đổi lại thì về như cũ (plan mục 5.1);
    #  cờ đang vướng của yêu cầu đi theo (hàm tính lại yêu cầu chạy trong `refresh_order`).
    from .order_status import refresh_order

    refresh_order(db, order, actor_user=actor, actor_employee=_employee_id(db, user) or None)
    return warnings


def not_passing_warning(db: Session, order: ProductionOrder, dept: ProductionDept) -> list[dict]:
    """Nhắc khi duyệt mà còn dòng chưa ở trạng thái đạt của khối (không chặn)."""
    passing = PASSING_STATES.get(ProductionDeptStateSet(dept.state_set), set())
    lines = db.query(ProductionOrderLine.id, ProductionOrderLine.product_code).filter(
        ProductionOrderLine.order_id == order.id).all()
    states = {i.order_line_id: i.state for i in db.query(ProductionOrderDeptInfo).filter(
        ProductionOrderDeptInfo.dept_id == dept.id,
        ProductionOrderDeptInfo.order_line_id.in_([ln.id for ln in lines] or [0]))}
    missing = [code for line_id, code in lines if states.get(line_id, 0) not in passing]
    if not missing:
        return []
    return [{"code": "not_passing", "message": "Còn dòng chưa ở trạng thái đạt của khối: " + ", ".join(missing)}]


def _employee_id(db: Session, user) -> int:
    employee = employee_of_user(db, user)
    return employee.id if employee else 0


def _instance(db: Session, order: ProductionOrder):
    from app.modules.approval.instance_service import running_instance

    instance = running_instance(db, ENTITY, order.id)
    if instance is None:
        raise HTTPException(409, "Đơn không có phiên duyệt đang chạy")
    return instance


def approve(db: Session, order: ProductionOrder, dept: ProductionDept, rows: list[dict], comment: str,
            user) -> list[dict]:
    """Lưu rồi duyệt nhánh của bộ phận trong cùng giao dịch (bộ máy commit khi duyệt xong)."""
    from app.modules.approval import action_service

    from .order_approval_bridge import entity_context

    warnings = save_rows(db, order, dept, rows, user)
    warnings += not_passing_warning(db, order, dept)
    action_service.approve(db, _instance(db, order), _employee_id(db, user), getattr(user, "id", 0) or 0,
                           entity_context(order), comment or "", branch_code=dept.code)
    return warnings


def send_back(db: Session, order: ProductionOrder, dept: ProductionDept, reason: str, user) -> None:
    from app.modules.approval import action_service

    from .order_approval_bridge import entity_context

    reason = require_reason(reason)
    if dept.code not in my_codes(db, order, user):
        raise HTTPException(403, "Bạn không đang giữ việc duyệt phần này của đơn")
    action_service.send_back(db, _instance(db, order), _employee_id(db, user), getattr(user, "id", 0) or 0, reason,
                             entity_context(order), None, branch_code=dept.code)


def reject(db: Session, order: ProductionOrder, dept: ProductionDept, reason: str, user) -> None:
    from app.modules.approval import action_service

    reason = require_reason(reason)
    if dept.code not in my_codes(db, order, user):
        raise HTTPException(403, "Bạn không đang giữ việc duyệt phần này của đơn")
    action_service.reject(db, _instance(db, order), _employee_id(db, user), getattr(user, "id", 0) or 0, reason,
                          branch_code=dept.code)
