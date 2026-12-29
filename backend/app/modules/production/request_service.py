"""Ghi Yêu cầu sản xuất: lập, sửa, gửi duyệt, hủy (hop-dong-api.md mục 5.5).

Controller đã gác quyền và phạm vi; ở đây chỉ luật nghiệp vụ. Lỗi kiểm dữ liệu gom hết rồi trả một lần (`FieldErrors`).
"""
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.production_codes import ProductionRequestStatus
from app.core.vn_time import vn_today

from . import request_approval_bridge as bridge
from .common import FieldErrors, bump_content, check_fresh, employee_of_user, lock_fresh, require_reason
from .model import ProductionOrderLineRequest, ProductionRequest, ProductionRequestLine
from .recompute import recompute_requests
from .schema import RequestIn, RequestLineIn

ENTITY = "production_request"
EDITABLE_STATUSES = (ProductionRequestStatus.DRAFT, ProductionRequestStatus.RETURNED)
#  Hủy được khi chưa dòng nào lên đơn; yêu cầu đã xong hoặc đã hủy thì thôi.
CANCELLABLE_STATUSES = (ProductionRequestStatus.DRAFT, ProductionRequestStatus.PENDING, ProductionRequestStatus.RETURNED,
                        ProductionRequestStatus.APPROVED)
#  Plan điều 33: thương hiệu bắt buộc khi gửi duyệt (nháp được thiếu) vì phiếu kho của đơn cần thương hiệu ở từng dòng.
BRAND_REQUIRED = "Chưa chọn thương hiệu"
#  Plan điều 59 bản 0.10 và điều 61 L05 (plan 0.13): duyệt nhãn, khảo sát, hai mã dự trù (`label_plan_ref`, `semi_plan_ref`)
#  ghi trên dòng đơn hàng. Lập và sửa yêu cầu bỏ qua bốn ô đó: dòng mới để mặc định, dòng cũ giữ nguyên (màn mới không gửi
#  hai mã dự trù; ghi theo giá trị gửi lên thì mất mã cũ, rà của Agent 4).
LINE_FIELDS = ("product_id", "pack_size", "need_date", "wish_processor_id", "request_kind", "bdm_btp_code",
               "other_material_note", "customer_material_note", "min_sale_price", "note")
NO_QTY = "chưa có số lượng"
THOUSANDTH = Decimal("0.001")


def _validate(db: Session, data: RequestIn, for_submit: bool) -> tuple[list[dict], dict]:
    """Kiểm đầu và dòng. Trả (lỗi, sản phẩm theo id). Lưu nháp chỉ kiểm thứ làm hỏng dữ liệu; gửi duyệt kiểm đủ."""
    from app.modules.company.model import Company
    from app.modules.product.model import Product, ProductBrand
    from app.modules.supplier.model import Supplier

    errors: list[dict] = []
    if db.get(Company, data.company_id) is None:
        errors.append({"field": "company_id", "message": "Chưa chọn công ty"})
    if data.brand_id and db.get(ProductBrand, data.brand_id) is None:
        errors.append({"field": "brand_id", "message": "Thương hiệu không có trong danh mục"})
    if not data.lines:
        errors.append({"field": "lines", "message": "Yêu cầu chưa có sản phẩm nào"})
    if for_submit and not data.brand_id:
        errors.append({"field": "brand_id", "message": BRAND_REQUIRED})
    product_ids = {ln.product_id for ln in data.lines}
    products = {p.id: p for p in db.query(Product).filter(Product.id.in_(product_ids))} if product_ids else {}
    processor_ids = {ln.wish_processor_id for ln in data.lines if ln.wish_processor_id}
    processors = ({s.id for s in db.query(Supplier.id).filter(Supplier.id.in_(processor_ids))}
                  if processor_ids else set())
    for i, ln in enumerate(data.lines, start=1):
        prefix = f"lines[{i}]"
        if ln.product_id not in products:
            errors.append({"field": f"{prefix}.product_id", "message": f"Dòng {i}: mã hàng không có trong danh mục"})
        if ln.wish_processor_id and ln.wish_processor_id not in processors:
            errors.append({"field": f"{prefix}.wish_processor_id",
                           "message": f"Dòng {i}: nơi gia công đề xuất không có trong danh mục"})
        if for_submit:
            if _qty_of(ln) <= 0:
                errors.append({"field": f"{prefix}.qty", "message": f"Dòng {i}: {NO_QTY}"})
            if ln.pack_size < 1:
                errors.append({"field": f"{prefix}.pack_size", "message": f"Dòng {i}: chưa có quy cách thùng"})
            if ln.need_date is None:
                errors.append({"field": f"{prefix}.need_date", "message": f"Dòng {i}: chưa có ngày yêu cầu sẵn kho"})
    return errors, products


def _qty_of(data: RequestLineIn) -> Decimal:
    """Số chai, gói sẽ lưu: số gửi lên nếu có (số gốc, plan điều 59), không thì số thùng nhân quy cách."""
    if data.qty is not None:
        return data.qty.quantize(THOUSANDTH)
    return (data.qty_carton * Decimal(data.pack_size)).quantize(THOUSANDTH)


def _apply_line(line: ProductionRequestLine, data: RequestLineIn, product) -> None:
    for name in LINE_FIELDS:
        setattr(line, name, getattr(data, name))
    line.request_kind = int(data.request_kind)
    if line.id is None:     # dòng mới luôn Chưa duyệt, Chưa khảo sát, chưa có mã dự trù; dòng cũ giữ số đang lưu
        line.label_approval = 0
        line.packaging_survey = 0
        line.label_plan_ref = ""
        line.semi_plan_ref = ""
    line.product_code = product.code if product is not None else line.product_code
    if line.unit_id is None and product is not None:
        line.unit_id = product.stock_unit_id
    line.qty = _qty_of(data)
    #  Có số chai thì số thùng là số tính ra (làm tròn ba số lẻ), không nhân ngược; chưa có quy cách thì giữ số thùng gửi lên.
    line.qty_carton = ((line.qty / Decimal(data.pack_size)).quantize(THOUSANDTH)
                       if data.qty is not None and data.pack_size >= 1 else data.qty_carton)


def _ordered_line_ids(db: Session, line_ids: list[int]) -> set[int]:
    """Dòng yêu cầu đã nối vào một dòng đơn (đã lên đơn) thì không xóa được."""
    if not line_ids:
        return set()
    rows = (db.query(ProductionOrderLineRequest.request_line_id)
            .filter(ProductionOrderLineRequest.request_line_id.in_(line_ids)).distinct())
    return {r[0] for r in rows}


def _save_lines(db: Session, req: ProductionRequest, data: RequestIn, products: dict, actor: int) -> None:
    existing = {ln.id: ln for ln in db.query(ProductionRequestLine).filter(ProductionRequestLine.request_id == req.id)}
    sent_ids = {ln.id for ln in data.lines if ln.id}
    unknown = sent_ids - set(existing)
    if unknown:
        raise FieldErrors([{"field": "lines", "message": "Có dòng không thuộc yêu cầu này, tải lại trang rồi sửa lại"}])
    removed = [lid for lid in existing if lid not in sent_ids]
    blocked = _ordered_line_ids(db, removed)
    if blocked:
        codes = ", ".join(existing[lid].product_code for lid in sorted(blocked))
        raise FieldErrors([{"field": "lines", "message": f"Không xóa được dòng đã lên đơn: {codes}"}])
    for lid in removed:
        db.delete(existing[lid])
    db.flush()
    #  Đánh lại số dòng theo thứ tự gửi lên; tạm đẩy số cũ ra xa để không đụng ràng buộc duy nhất (request_id, line_no).
    for ln in existing.values():
        if ln.id in sent_ids:
            ln.line_no = (ln.line_no or 0) + 1000
    db.flush()
    for no, item in enumerate(data.lines, start=1):
        line = existing.get(item.id) if item.id else None
        if line is None:
            line = ProductionRequestLine(request_id=req.id, created_by=actor)
            db.add(line)
        line.line_no = no
        line.updated_by = actor
        _apply_line(line, item, products.get(item.product_id))


def allowed_companies(db: Session, user, req: ProductionRequest | None = None) -> list[dict]:
    """Công ty người lập ghi yêu cầu vào được (plan điều 42). Hai điều cùng lúc: nằm trong phạm vi `create` của khóa (hàm
    chung với đơn, điều 34), và là công ty của chính hồ sơ người lập (công ty chính, công ty kiêm nhiệm) vì phạm vi phòng của
    trưởng phòng và người cùng phòng lọc theo các công ty đó. Người có phạm vi toàn bộ thì mọi công ty trong phạm vi.
    Vai Kinh doanh phạm vi *của mình* không ràng công ty nên điều thứ hai là chốt chặn thật của ca này."""
    from app.core.auth import get_perm_profile
    from app.core.scoping import _own_companies, has_global_scope

    from .common import companies_in_scope

    profile = get_perm_profile(db, user)
    if req is None:
        #  Lập mới: phòng, người lập là của chính người đang lập.
        employee = employee_of_user(db, user)
        action = "create"
        fixed = {"department_id": (employee.department_id if employee else 0) or 0,
                 "requester_id": employee.id if employee else 0}
    else:
        #  Sửa: giữ phòng, người lập, người tạo của yêu cầu (trưởng phòng sửa nháp của nhân viên, phiếu Q25).
        action = "write"
        fixed = {"department_id": req.department_id or 0, "requester_id": req.requester_id or 0,
                 "created_by": req.created_by or 0}
    rows = companies_in_scope(db, user, profile, ProductionRequest, ENTITY, action, fixed)
    own = set(_own_companies(profile))
    if has_global_scope(profile, ENTITY, action) or not own:
        return rows
    return [r for r in rows if r["id"] in own]


def save_request(db: Session, req: ProductionRequest | None, data: RequestIn, user, *,
                 commit: bool = True) -> tuple[ProductionRequest, list]:
    """Lập (`req` là None) hoặc sửa. `submit` thì gửi duyệt ngay sau khi lưu. Trả (yêu cầu, cảnh báo)."""
    actor = getattr(user, "id", 0) or 0
    if req is not None:
        lock_fresh(db, ProductionRequest, [req.id])   # L25: hai người lưu cùng lúc thì đi lần lượt, người sau thấy bản mới
        check_fresh(req, data.content_version)
    if req is not None and req.status not in EDITABLE_STATUSES:
        raise HTTPException(409, "Chỉ sửa được yêu cầu nháp hoặc bị trả lại")
    errors, products = _validate(db, data, for_submit=data.submit)
    #  Plan điều 42, cùng lượt với các lỗi khác (hợp đồng mục 2: trả hết lỗi một lần).
    if not any(e["field"] == "company_id" for e in errors) and data.company_id not in {
            c["id"] for c in allowed_companies(db, user, req)}:
        errors.append({"field": "company_id", "message": "Công ty nằm ngoài phạm vi dữ liệu của bạn"})
    if errors:
        raise FieldErrors(errors)
    creating = req is None
    if creating:
        #  Thiết kế 4.1: người lập và phòng bắt buộc (phạm vi phòng, trưởng phòng duyệt đều dựa vào phòng).
        employee = employee_of_user(db, user)
        if employee is None or not employee.department_id:
            raise FieldErrors([{"field": "requester_id",
                                "message": "Tài khoản chưa gắn hồ sơ nhân sự có phòng ban nên chưa lập được yêu cầu. "
                                           "Nhờ Nhân sự gắn hồ sơ rồi lập lại"}])
        req = ProductionRequest(created_by=actor, status=int(ProductionRequestStatus.DRAFT),
                                requester_id=employee.id, department_id=employee.department_id)
        db.add(req)
    req.company_id = data.company_id
    req.brand_id = data.brand_id or None
    if creating:
        #  L08 (plan điều 61): máy đặt ngày lập là hôm nay khi tạo, giữ ngày cũ khi sửa; bỏ qua ngày gửi lên (ngày lùi làm sai
        #  số ngày sản xuất).
        req.request_date = vn_today()
    req.note = data.note
    req.updated_by = actor
    if not creating:
        bump_content(req)   # L25: mỗi lượt lưu ra số mới, kể cả khi chỉ đổi dòng
    db.flush()
    if creating:
        req.code = f"YCSX{req.id:05d}"
    _save_lines(db, req, data, products, actor)
    db.flush()
    if creating:
        record(db, actor, ENTITY, req.id, "create", "Lập yêu cầu", doc_code=req.code or "", commit=False)
    else:
        record(db, actor, ENTITY, req.id, "update", "Sửa yêu cầu", doc_code=req.code or "", commit=False)
    if not commit:     # nơi gọi ghi thêm rồi commit một lần (nhân bản, plan điều 58); không gửi duyệt
        db.flush()
        return req, []
    db.commit()
    warnings: list[dict] = _need_before_request(req, data)
    if data.submit:
        warnings += submit_request(db, req, user, locked=True)
    db.refresh(req)
    return req, warnings


def _need_before_request(req: ProductionRequest, data: RequestIn) -> list[dict]:
    """L09 (plan điều 61): ngày yêu cầu sẵn kho trước ngày lập thì nhắc theo ô, không chặn (số ngày sản xuất ra âm)."""
    out = []
    for i, ln in enumerate(data.lines, start=1):
        if ln.need_date and req.request_date and ln.need_date < req.request_date:
            out.append({"code": "need_before_request", "field": f"lines[{i}].need_date",
                        "message": f"Dòng {i}: ngày yêu cầu sẵn kho {ln.need_date:%d/%m/%Y} trước ngày lập "
                                   f"{req.request_date:%d/%m/%Y}"})
    return out


def submit_request(db: Session, req: ProductionRequest, user, content_version: int | None = None, *,
                   locked: bool = False) -> list[dict]:
    """Gửi duyệt. Chưa khai luồng thì không chặn: yêu cầu ở lại nháp và trả cảnh báo `no_flow`. `content_version` là số màn đọc
    lúc tải (L25); `locked` khi nơi gọi vừa lưu trong cùng lượt (lưu kèm gửi duyệt) nên không khóa và kiểm lại."""
    actor = getattr(user, "id", 0) or 0
    if not locked:
        lock_fresh(db, ProductionRequest, [req.id])
        check_fresh(req, content_version)
    if req.status not in EDITABLE_STATUSES:
        raise HTTPException(409, "Chỉ gửi duyệt được yêu cầu nháp hoặc bị trả lại")
    lines = db.query(ProductionRequestLine).filter(ProductionRequestLine.request_id == req.id).all()
    errors = []
    if not req.brand_id:
        errors.append({"field": "brand_id", "message": BRAND_REQUIRED})
    if not lines:
        errors.append({"field": "lines", "message": "Yêu cầu chưa có sản phẩm nào"})
    for ln in lines:
        prefix = f"lines[{ln.line_no}]"
        if (ln.qty or 0) <= 0:
            errors.append({"field": f"{prefix}.qty", "message": f"Dòng {ln.line_no}: {NO_QTY}"})
        if (ln.pack_size or 0) < 1:
            errors.append({"field": f"{prefix}.pack_size", "message": f"Dòng {ln.line_no}: chưa có quy cách thùng"})
        if ln.need_date is None:
            errors.append({"field": f"{prefix}.need_date",
                           "message": f"Dòng {ln.line_no}: chưa có ngày yêu cầu sẵn kho"})
    if errors:
        raise FieldErrors(errors)
    previous = req.status
    req.status = int(ProductionRequestStatus.PENDING)
    req.decision_reason = ""
    req.updated_by = actor
    db.flush()
    if not bridge.submit_for_approval(db, req, actor):
        req.status = previous
        db.commit()
        return [{"code": "no_flow",
                 "message": "Chưa khai luồng duyệt cho Yêu cầu sản xuất nên yêu cầu chưa được gửi. Nhờ quản trị khai "
                            "luồng ở màn Luồng phê duyệt rồi bấm Gửi duyệt lại."}]
    record(db, actor, ENTITY, req.id, "submit", "Gửi duyệt", doc_code=req.code or "", commit=False)
    db.commit()
    return []


def nothing_ordered(lines: list[ProductionRequestLine]) -> bool:
    """Điều kiện hủy dùng chung cho nút (`can_cancel`) và máy chủ: không dòng nào còn số đã lên đơn. Đơn đã hủy mà chưa nhận
    gì thì số đã lên đơn của nó về 0 (hàm tính lại), nên hủy hết đơn là hủy được yêu cầu."""
    return all((ln.qty_ordered or 0) <= 0 for ln in lines)


def cancel_request(db: Session, req: ProductionRequest, reason: str, user) -> None:
    """Hủy khi chưa dòng nào lên đơn. Đang chờ duyệt thì rút luôn phiên duyệt."""
    actor = getattr(user, "id", 0) or 0
    reason = require_reason(reason)
    if req.status not in CANCELLABLE_STATUSES:
        raise HTTPException(409, "Yêu cầu này không hủy được nữa")
    lines = db.query(ProductionRequestLine).filter(ProductionRequestLine.request_id == req.id).all()
    if not nothing_ordered(lines):
        raise HTTPException(409, "Yêu cầu đã có dòng lên đơn nên không hủy được. Hủy đơn trước, hoặc dùng Bỏ phần "
                                 "còn lại cho số chưa lên đơn")
    bridge.withdraw_if_running(db, req, actor, reason)
    req.status = int(ProductionRequestStatus.CANCELLED)
    req.decision_reason = reason.strip()[:500]
    req.updated_by = actor
    recompute_requests(db, [req.id])   # cột máy tính (`is_open`) chỉ hàm tính lại ghi
    record(db, actor, ENTITY, req.id, "cancel", reason.strip(), doc_code=req.code or "", commit=False)
    db.commit()


def copy_request(db: Session, src: ProductionRequest, user) -> ProductionRequest:
    """Nhân bản (plan điều 58): lập yêu cầu NHÁP mới qua đúng `save_request` (kiểm công ty trong phạm vi tạo, mã hàng, nơi gia
    công như bấm Lưu). Chép công ty, thương hiệu, ghi chú và các ô của dòng; để trống ngày sẵn kho, hai ô mã dự trù, duyệt
    nhãn, khảo sát bao bì; số máy cộng về 0. Ngày yêu cầu hôm nay, người yêu cầu và phòng theo người bấm. Ghi lịch sử hai bên."""
    from .schema import RequestIn, RequestLineIn

    lines = (db.query(ProductionRequestLine).filter(ProductionRequestLine.request_id == src.id)
             .order_by(ProductionRequestLine.line_no).all())
    if len(lines) > 200:
        raise FieldErrors([{"field": "lines", "message": f"Yêu cầu có {len(lines)} dòng, quá 200 dòng của một yêu cầu "
                                                         "nên không nhân bản được; lập yêu cầu mới rồi chép từng phần"}])
    data = RequestIn(company_id=src.company_id, brand_id=src.brand_id, request_date=vn_today(), note=src.note or "",
                     lines=[RequestLineIn(product_id=ln.product_id, qty_carton=ln.qty_carton or 0, qty=ln.qty or 0,
                                          pack_size=ln.pack_size or 0, wish_processor_id=ln.wish_processor_id,
                                          request_kind=ln.request_kind or 1, bdm_btp_code=ln.bdm_btp_code or "",
                                          other_material_note=ln.other_material_note or "",
                                          customer_material_note=ln.customer_material_note or "",
                                          min_sale_price=ln.min_sale_price, note=ln.note or "") for ln in lines])
    new, _warnings = save_request(db, None, data, user, commit=False)   # một giao dịch với hai dòng lịch sử
    actor = getattr(user, "id", 0) or 0
    record(db, actor, ENTITY, src.id, "update", f"Nhân bản thành yêu cầu {new.code}", doc_code=src.code or "", commit=False)
    record(db, actor, ENTITY, new.id, "update", f"Nhân bản từ yêu cầu {src.code}", doc_code=new.code or "", commit=False)
    db.commit()
    db.refresh(new)
    return new



# ── trả lại yêu cầu đã duyệt (plan điều 71) ─────────────────────────────────


def live_order_codes(db: Session, request_id: int) -> list[str]:
    """Mã các đơn CHƯA HỦY (kể cả đã đóng) đang chứa dòng của yêu cầu. Một câu."""
    from app.core.production_codes import ProductionOrderStatus

    from .model import ProductionOrder, ProductionOrderLine

    rows = (db.query(ProductionOrder.code)
            .join(ProductionOrderLine, ProductionOrderLine.order_id == ProductionOrder.id)
            .join(ProductionOrderLineRequest, ProductionOrderLineRequest.order_line_id == ProductionOrderLine.id)
            .join(ProductionRequestLine, ProductionRequestLine.id == ProductionOrderLineRequest.request_line_id)
            .filter(ProductionRequestLine.request_id == request_id, ProductionOrder.is_deleted.is_(False),
                    ProductionOrder.status != int(ProductionOrderStatus.CANCELLED))
            .distinct().order_by(ProductionOrder.code).all())
    return [code or "" for (code,) in rows]


def return_approved(db: Session, req: ProductionRequest, reason: str, user) -> None:
    """Trưởng phòng Kinh doanh trả lại yêu cầu ĐÃ DUYỆT, chưa lên đơn (plan điều 71): yêu cầu về *Bị trả lại*, dòng rời thẻ
    *Chờ lên đơn*, người lập sửa rồi gửi duyệt lại. Kiểm dưới khóa: khóa các dòng yêu cầu làm câu đầu (cùng chiều với lập đơn,
    `order_service.save_order` khóa dòng yêu cầu trước), nên người đang lên đơn cùng lúc thì một trong hai đi sau và thấy bản
    mới. Đã có đơn chưa hủy (kể cả đã đóng) thì 409."""
    actor = getattr(user, "id", 0) or 0
    reason = require_reason(reason)
    req_id = req.id
    line_ids = [r[0] for r in db.query(ProductionRequestLine.id).filter(ProductionRequestLine.request_id == req_id)]
    lock_fresh(db, ProductionRequestLine, line_ids)
    db.query(ProductionRequest.id).filter(ProductionRequest.id == req_id).with_for_update().all()
    db.expire_all()
    req = db.get(ProductionRequest, req_id)
    if req.status != int(ProductionRequestStatus.APPROVED):
        raise HTTPException(409, "Chỉ trả lại được yêu cầu đã duyệt mà chưa lên đơn")
    codes = live_order_codes(db, req_id)
    if codes:
        raise HTTPException(409, f"Yêu cầu đã lên đơn {', '.join(codes)} nên không trả lại được; cần đổi thì hủy đơn "
                                 "trước hoặc ghi ở phần Trao đổi")
    req.status = int(ProductionRequestStatus.RETURNED)
    req.decision_reason = reason[:500]
    req.updated_by = actor
    recompute_requests(db, [req.id])   # dòng rời thẻ Chờ lên đơn (`is_open`)
    record(db, actor, ENTITY, req.id, "return", f"Trả lại yêu cầu đã duyệt: {reason}", doc_code=req.code or "",
           commit=False)
    db.commit()
