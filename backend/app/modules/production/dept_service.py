"""Khung ghi của một bộ phận trên Đơn hàng sản xuất (hop-dong-api.md mục 6.9; plan mục 6.4).

Mỗi dòng đơn có một khối cho mỗi bộ phận; bộ phận nào ghi khối đó. Ô của khối dựng theo `tab_production_dept_field`, không viết
cứng. Khóa thật tính từ nhánh duyệt của phiên (thiết kế 4.9): nhánh của bộ phận đã đủ duyệt hoặc được giữ kết quả thì khóa.
Người sửa được: đang giữ việc duyệt nhánh này (`steps_service.my_branch_codes`), nhánh chưa khóa, đơn chưa đóng.
"""
from datetime import date
from decimal import Decimal, InvalidOperation

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.production_codes import (DEPT_STATE_LABELS_BY_SET, DeptCommonState, DeptFieldType, DeptMaterialState,
                                       ProductionDeptStateSet)

from .common import FieldErrors, dec, employee_of_user, lock_order_tree, name_map, require_reason
from .dept_seed import (DEPT_WITH_SAMPLE_QTY, DEPTS_WITH_READY_DATES, FIELD_LOOKUPS, GRID_COLS, GRID_ROWS, LOOKUP_SOURCES,
                        OTHER_GROUP, READY_GROUP)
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
               "state": _shown_state(dept, row_info.state) if row_info else 0,
               "ready_date_internal": row_info.ready_date_internal if row_info else None,
               "ready_date_tax": row_info.ready_date_tax if row_info else None,
               "values": dict(row_info.data or {}) if row_info else {}}
        if dept.code == DEPT_WITH_SAMPLE_QTY:
            row["qty_sample"] = dec(ln.qty_sample)
        rows.append(row)
    labels = DEPT_STATE_LABELS_BY_SET.get(ProductionDeptStateSet(dept.state_set), {})
    can_edit_dates = (has_dates and info["locked"] and not closed
                      and _employee_id(db, user) in branch_members(db, order, dept.code))
    return {
        "dept_code": dept.code, "dept_name": dept.name, "stage": dept.stage, "has_ready_dates": has_dates,
        "fields": [{"field_key": f.field_key, "label": f.label, "data_type": f.data_type, "options": f.options,
                    "lookup": _lookup_of(f), "group_code": f.group_code or OTHER_GROUP[0],
                    "group_name": f.group_name if f.group_code else OTHER_GROUP[1],
                    "short_label": f.short_label if f.group_code else f.label,
                    "grid_row": f.grid_row or "", "grid_col": f.grid_col or ""} for f in fields],
        "groups": _groups(fields, has_dates),
        "state_options": [{"value": int(k), "label": v} for k, v in labels.items() if int(k) not in _hidden_states(dept)],
        "locked": info["locked"],
        "can_edit": (not info["locked"] and not closed and dept.code in my_codes(db, order, user)),
        "can_edit_dates": can_edit_dates,
        "approved_by_name": info["approved_by_name"], "approved_at": info["approved_at"],
        "rows": rows,
    }


def _hidden_states(dept: ProductionDept) -> set[int]:
    """Plan điều 69: không có lựa chọn *Chờ duyệt* (trùng nghĩa với chưa ghi) ở bộ trạng thái chung; 0 là chưa ghi."""
    if dept.state_set == int(ProductionDeptStateSet.COMMON):
        return {0, int(DeptCommonState.WAITING)}
    return {0}


def _shown_state(dept: ProductionDept, state: int | None) -> int:
    """Dữ liệu cũ mang *Chờ duyệt* trả về như chưa ghi (0)."""
    state = int(state or 0)
    return 0 if state in _hidden_states(dept) else state


def _groups(fields: list[ProductionDeptField], has_dates: bool) -> list[dict]:
    """Nhóm hiển thị theo thứ tự hiện (plan điều 66, hợp đồng 6.9): nhóm hai ngày đủ đầu tiên (nếu khối có), rồi các nhóm theo
    ô đầu tiên của nhóm, nhóm *Khác* (ô chưa có nhóm) ở cuối. Nhóm có ô ở bảng cấu thành thì vẽ thành bảng."""
    out: list[dict] = []
    if has_dates:
        out.append({"code": READY_GROUP[0], "name": READY_GROUP[1], "layout": "ready_dates",
                    "items": [{"key": "ready_date_internal", "label": "Nội bộ"},
                              {"key": "ready_date_tax", "label": "Thuế"}]})
    by_code: dict[str, dict] = {}
    other = None
    for f in fields:
        code = f.group_code or OTHER_GROUP[0]
        group = by_code.get(code)
        if group is None:
            group = {"code": code, "name": f.group_name if f.group_code else OTHER_GROUP[1], "layout": "fields"}
            by_code[code] = group
            if f.group_code:
                out.append(group)
            else:
                other = group
        if f.grid_row and group["layout"] != "grid":
            group.update(layout="grid", rows=[{"code": c, "label": n} for c, n in GRID_ROWS],
                         cols=[{"code": c, "label": n} for c, n in GRID_COLS])
    return out + ([other] if other else [])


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
        state = _shown_state(dept, row.get("state"))   # điều 69: *Chờ duyệt* gửi lên coi như chưa ghi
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
    warnings += _not_in_list_warning(db, fields, staged)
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


def _fill_ok_on_approve(db: Session, order: ProductionOrder, dept: ProductionDept, actor: int) -> None:
    """Plan điều 69: *Lưu và duyệt* mà dòng chưa có kết quả (chưa ghi, hoặc *Chờ duyệt* cũ) thì máy ghi *Duyệt* cho dòng đó.
    Chỉ bộ trạng thái chung; khối Nguyên liệu phải tự chọn tình trạng tồn, thiếu thì nhắc như cũ (`not_passing`)."""
    if dept.state_set != int(ProductionDeptStateSet.COMMON):
        return
    line_ids = [r[0] for r in db.query(ProductionOrderLine.id).filter(ProductionOrderLine.order_id == order.id)]
    infos = {i.order_line_id: i for i in db.query(ProductionOrderDeptInfo).filter(
        ProductionOrderDeptInfo.dept_id == dept.id, ProductionOrderDeptInfo.order_line_id.in_(line_ids or [0]))}
    for line_id in line_ids:
        info = infos.get(line_id)
        if info is None:
            db.add(ProductionOrderDeptInfo(order_line_id=line_id, dept_id=dept.id, state=int(DeptCommonState.OK),
                                           data={}, created_by=actor, updated_by=actor))
        elif _shown_state(dept, info.state) == 0:
            info.state = int(DeptCommonState.OK)
            info.updated_by = actor
    db.flush()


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
    _fill_ok_on_approve(db, order, dept, getattr(user, "id", 0) or 0)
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


# ── ô chọn có gõ tìm (plan điều 61, L15) ────────────────────────────────────

LOOKUP_LIMIT = 20


def _lookup_of(field: ProductionDeptField) -> str | None:
    return FIELD_LOOKUPS.get(field.field_key) if field.data_type == int(DeptFieldType.TEXT) else None


def _catalog_columns(source: str) -> list[tuple]:
    """(model, cột mã, cột giá trị, điều kiện thêm) của từng danh mục. Giá trị lưu: tên công ty, tên nơi gia công, mã bảng."""
    from app.modules.bom.model import Bom
    from app.modules.company.model import Company
    from app.modules.supplier.model import Supplier

    company = (Company, Company.code, Company.name, Company.is_active.is_(True))
    processor = (Supplier, Supplier.code, Supplier.name, Supplier.is_processor.is_(True) & Supplier.is_active.is_(True))
    bom = (Bom, Bom.code, Bom.code, None)
    return {"company": [company], "processor": [processor], "company_or_processor": [company, processor],
            "bom": [bom]}[source]


def dept_lookup(db: Session, user, source: str, q: str = "", product_id: int | None = None) -> list[dict]:
    """Danh sách gợi ý cho ô có `lookup` (hợp đồng 6.9): tối đa 20 mục `{value, label}`, tìm theo mã hoặc tên chứa chữ gõ.
    Bảng định mức lọc theo mã hàng của dòng khi có `product_id`; bản của nguyên liệu, bán thành phẩm chỉ gợi ý khi được xem loại đó.
    Bản của thành phẩm gợi ý cho cả người không có `bom.read`: ô này chỉ cần mã bản (duoc-CR-933)."""
    from sqlalchemy import or_

    from app.modules.bom.content_access import resolve_access
    from app.modules.bom.model import Bom

    if source not in LOOKUP_SOURCES:
        raise HTTPException(400, "Danh mục không hợp lệ")
    text = (q or "").strip()[:100]
    out: list[dict] = []
    for model, code_col, value_col, extra in _catalog_columns(source):
        if model is Bom:
            query = db.query(Bom.code, Bom.product_code)
            allowed = resolve_access(db, user).content_condition()
            if allowed is not None:
                query = query.filter(allowed)
            if product_id:
                query = query.filter(Bom.product_id == product_id)
            if text:
                query = query.filter(or_(Bom.code.like(f"%{text}%"), Bom.product_code.like(f"%{text}%")))
            rows = query.order_by(Bom.code).limit(LOOKUP_LIMIT).all()
            out += [{"value": code, "label": f"{code} · {product_code}" if product_code else code}
                    for code, product_code in rows]
            continue
        query = db.query(code_col, value_col).filter(extra)
        if text:
            query = query.filter(or_(code_col.like(f"%{text}%"), value_col.like(f"%{text}%")))
        out += [{"value": name, "label": f"{code} · {name}"}
                for code, name in query.order_by(value_col).limit(LOOKUP_LIMIT).all()]
    return out[:LOOKUP_LIMIT]


def _norm(text: str) -> str:
    #  Cùng cách so với câu SQL `LOWER(TRIM())` (rà Agent 4): không gộp khoảng trắng giữa chữ, kẻo tên có hai dấu cách liền
    #  nhau không bao giờ khớp.
    return str(text).strip().casefold()


def _not_in_list_warning(db: Session, fields: dict, staged: list) -> list[dict]:
    """Chữ gõ tay ở ô có `lookup` mà không khớp mục nào của danh mục: vẫn lưu, nhắc một câu (không chặn)."""
    wanted: dict[str, set[str]] = {}
    for _line_id, _state, values, _dates in staged:
        for key, value in values.items():
            source = _lookup_of(fields[key])
            if source:
                wanted.setdefault(source, set()).add(_norm(value))
    if not wanted:
        return []
    known: dict[str, set[str]] = {}
    for source, texts in wanted.items():
        found = set()
        for _model, _code, value_col, extra in _catalog_columns(source):
            query = db.query(value_col).filter(func.lower(func.trim(value_col)).in_(list(texts)))
            if extra is not None:
                query = query.filter(extra)
            found |= {_norm(v) for (v,) in query}
        known[source] = found
    missing = []
    for i, (_line_id, _state, values, _dates) in enumerate(staged, start=1):
        for key, value in values.items():
            source = _lookup_of(fields[key])
            if source and _norm(value) not in known[source]:
                missing.append(f"Dòng {i}, {fields[key].label}: {value}")
    if not missing:
        return []
    return [{"code": "not_in_list", "message": "Chưa có trong danh mục: " + "; ".join(missing)}]


# ── ngày đủ sau khi khối đã duyệt (plan điều 61, L16) ───────────────────────


def branch_members(db: Session, order: ProductionOrder, code: str) -> set[int]:
    """Nhân sự được giao việc duyệt nhánh `code` trên phiên mới nhất của đơn (mọi trạng thái việc). Một câu."""
    from app.modules.approval.instance_model import ApprovalInstance, ApprovalTask

    latest = (db.query(ApprovalInstance.id)
              .filter(ApprovalInstance.entity == ENTITY, ApprovalInstance.entity_id == order.id)
              .order_by(ApprovalInstance.id.desc()).limit(1).scalar_subquery())
    rows = db.query(ApprovalTask.assignee_employee_id).filter(ApprovalTask.instance_id == latest,
                                                              ApprovalTask.branch_code == code).distinct()
    return {eid for (eid,) in rows if eid}


def order_for_member(db: Session, order_id: int, user, code: str) -> ProductionOrder | None:
    """Đơn mà người này được giao nhánh `code` trên phiên mới nhất (đường lùi đọc của khung khi khối đã duyệt)."""
    order = db.query(ProductionOrder).filter(ProductionOrder.id == order_id,
                                             ProductionOrder.is_deleted.is_(False)).first()
    if order is None or not _employee_id(db, user):
        return None
    return order if _employee_id(db, user) in branch_members(db, order, code) else None


def save_ready_dates(db: Session, order: ProductionOrder, dept: ProductionDept, rows: list[dict], user) -> int:
    """Sửa riêng hai ngày đủ khi khối đã duyệt (hợp đồng 6.9). Ghi lịch sử từng dòng đổi rồi commit. Trả số dòng đã đổi."""
    from app.core.audit import record

    if dept.code not in DEPTS_WITH_READY_DATES:
        raise HTTPException(400, "Khối này không có ngày đủ")
    order_id = order.id
    lock_order_tree(db, [order_id])
    order = db.get(ProductionOrder, order_id)
    if order.closed_at is not None or order.status == 180:
        raise HTTPException(409, "Đơn đã đóng hoặc đã hủy")
    if not branch_info(db, order, dept.code)["locked"]:
        raise HTTPException(409, "Phần này chưa duyệt, sửa trong khung ghi")
    if _employee_id(db, user) not in branch_members(db, order, dept.code):
        raise HTTPException(403, "Bạn không được giao duyệt phần này của đơn")
    lines = {ln.id: ln for ln in db.query(ProductionOrderLine).filter(ProductionOrderLine.order_id == order.id)}
    infos = {i.order_line_id: i for i in db.query(ProductionOrderDeptInfo).filter(
        ProductionOrderDeptInfo.dept_id == dept.id, ProductionOrderDeptInfo.order_line_id.in_(list(lines) or [0]))}
    errors, staged = [], []
    for i, row in enumerate(rows):
        prefix = f"rows[{i}]"
        line_id = row.get("order_line_id")
        if line_id not in lines:
            errors.append({"field": f"{prefix}.order_line_id", "message": f"Dòng {i + 1}: không thuộc đơn này"})
            continue
        new = {}
        for key in ("ready_date_internal", "ready_date_tax"):
            if key not in row:
                continue
            raw = row[key]
            try:
                new[key] = None if raw in (None, "") else date.fromisoformat(str(raw))
            except ValueError:
                errors.append({"field": f"{prefix}.{key}", "message": f"Dòng {i + 1}: ngày đủ phải là ngày"})
        staged.append((lines[line_id], new))
    if errors:
        raise FieldErrors(errors)
    actor = getattr(user, "id", 0) or 0
    changed = 0
    for line, new in staged:
        info = infos.get(line.id)
        parts = []
        for key, word in (("ready_date_internal", "nội bộ"), ("ready_date_tax", "thuế")):
            old = getattr(info, key) if info else None
            if key in new and new[key] != old:
                parts.append(f"{word} {_day(old)} -> {_day(new[key])}")
        if not parts:
            continue
        if info is None:
            info = ProductionOrderDeptInfo(order_line_id=line.id, dept_id=dept.id, state=0, data={}, created_by=actor)
            db.add(info)
            infos[line.id] = info
        for key, value in new.items():
            setattr(info, key, value)
        info.updated_by = actor
        changed += 1
        record(db, actor, ENTITY, order.id, "update",
               f"Ngày đủ khối {dept.name}, dòng {line.line_no} ({line.product_code}): {'; '.join(parts)}",
               doc_code=order.code or "", commit=False)
    db.commit()
    return changed


def _day(value: date | None) -> str:
    return f"{value:%d/%m/%Y}" if value else "(trống)"
