from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import DataError
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from fastapi.staticfiles import StaticFiles
import os

from app.core.config import settings
from app.core.limiter import limiter
from app.core.concurrency_gate import ConcurrencyGateMiddleware, resolve_limit
from app.core.rate_limit import RateLimitMiddleware
from app.core.report_cache import ReportSummaryCacheMiddleware
from app.core.request_middleware import RequestContextMiddleware
from app.core.response import error
from app.core.text_limits import body_models_of, describe_data_error, describe_validation_errors
from app.modules.attachment.controller import router as attachment_router
from app.modules.audit.controller import router as audit_router
from app.modules.auth.controller import router as auth_router
from app.modules.login_session.controller import router as login_session_router
from app.modules.system_log.controller import router as system_log_router
from app.modules.job_run.controller import router as job_run_router
from app.modules.release_info.controller import router as release_info_router
from app.modules.doc_catalog.book_controller import router as document_book_router
from app.modules.doc_catalog.issue_code_controller import router as issue_code_router
from app.modules.doc_catalog.numbering_rule_controller import router as numbering_rule_router
from app.modules.doc_catalog.link_rule_controller import router as link_rule_router
from app.modules.doc_catalog.controller import (doc_type_router,
                                               external_party_router,
                                               security_level_router)
from app.modules.doc_catalog.folder_controller import router as doc_folder_router
from app.modules.doc_catalog.folder_document_link_controller import (
    document_folder_router)
from app.modules.doc_catalog.folder_access_controller import router as doc_folder_access_router
from app.modules.document.controller import router as document_router
#  Phase 07 tìm kiếm toàn văn (duoc-CR-477) — `GET /api/documents/search`.
#  ⚠️ PHẢI đăng ký (`include_router`, xem bên dưới) TRƯỚC `document_router`:
#  router đó có route `/{document_id}`, khai sau thì FastAPI đọc "search"
#  thành một `document_id`.
from app.modules.document.search_controller import router as document_search_router
from app.modules.document.approval_preview_controller import router as document_approval_preview_router
from app.modules.document.legacy_pending_approval import router as document_legacy_pending_router
from app.modules.document.link_controller import router as document_link_router
from app.modules.document.scope_controller import router as document_scope_router
from app.modules.document.signature_controller import router as document_signature_router
from app.modules.document.clone_controller import router as document_clone_router
from app.modules.document.dashboard_controller import router as document_dashboard_router
from app.modules.document.files_controller import router as document_files_router
from app.modules.document.template_controller import router as document_template_router
from app.modules.catalog.controller import (brand_router, item_group_router,
                                            unit_router, warehouse_router)
from app.modules.dashboard.controller import router as dashboard_router
from app.modules.inventory.controller import router as inventory_router
from app.modules.stock import references as _stock_references  # noqa: F401  bao-CR-810: sổ chặn xóa của bảng kho mới
from app.modules.legal_name import references as _legal_references  # noqa: F401  duoc-CR-812: sổ chặn xóa của pháp lý
from app.modules.bom import references as _bom_references  # noqa: F401  duoc-CR-814: sổ chặn xóa của định mức
from app.modules.product_supplier_code import references as _psc_references  # noqa: F401  duoc-CR-815: sổ chặn xóa đơn vị bên họ của cặp mã
from app.modules.stock.controller import router as stock_router
from app.modules.stock.lot_controller import router as stock_lot_router
from app.modules.stock.serial_controller import router as stock_serial_router
from app.modules.stock.po_lines_controller import router as stock_po_lines_router
from app.modules.catalog.keeper_controller import router as warehouse_keeper_router
from app.modules.goods_receipt.receiving_controller import router as goods_receiving_router
from app.modules.stock.report_controller import router as stock_report_router
from app.modules.stock.warehouse_controller import router as stock_warehouse_router
from app.modules.stock.unit_suggest_controller import router as stock_unit_suggest_router
from app.modules.production.order_controller import router as production_order_router
from app.modules.production.progress_controller import router as production_progress_router
from app.modules.production.print_controller import router as production_print_router
from app.modules.production.request_controller import router as production_request_router
from app.modules.payable.controller import router as payable_router
from app.modules.payment_request.controller import router as payment_request_router
from app.modules.purchase_order.controller import router as po_router
from app.modules.purchase_order.cost_type import router as po_cost_type_router
from app.modules.purchase_progress.controller import router as purchase_progress_router
from app.modules.survey_progress.controller import router as survey_progress_router
from app.modules.report.controller import router as report_router
from app.modules.report.summary_controller import router as report_summary_router
from app.modules.contract.controller import router as contract_router
from app.modules.meta.controller import router as meta_router
from app.modules.alert.controller import router as alert_router
from app.modules.purchase_request.controller import router as pr_router
from app.modules.company.controller import router as company_router
from app.modules.department.controller import router as department_router
from app.modules.employee.controller import router as employee_router
from app.modules.employee.change_request_controller import router as employee_change_request_router  # duoc-CR-676
from app.modules.labor_contract.controller import router as labor_contract_router
from app.modules.labor_contract.my_contract_controller import router as my_labor_contract_router
from app.modules.labor_contract.template_controller import router as labor_contract_template_router
from app.modules.labor_contract.variable_controller import router as labor_contract_variable_router
#  Quá trình công tác (phase-02, plan 261003-0837) — router RIÊNG, cùng prefix
#  `/api/employees`. Khai include TRƯỚC `employee_router` (xem main() dưới):
#  không có xung đột route thật (đường của router này luôn dài hơn một đoạn
#  `/work-history`), nhưng giữ đúng thứ tự theo chỉ dẫn của phase cho dễ dò.
from app.modules.employee.work_history_controller import router as employee_work_history_router
from app.modules.employee.concurrent_controller import router as employee_concurrent_router  # duoc-CR-755
from app.modules.employee.concurrent_members_controller import router as employee_concurrent_members_router  # duoc-CR-755 (G05)
from app.modules.employee.report_controller import router as employee_report_router
from app.modules.employee.profile_gaps_report_controller import router as profile_gaps_report_router  # duoc-CR-686
from app.modules.labor_contract.report_controller import router as labor_contract_report_router  # duoc-CR-686
from app.modules.labor_register.register_controller import router as labor_register_router  # duoc-CR-687
from app.modules.labor_register.usage_report_controller import router as labor_usage_report_router  # duoc-CR-687
from app.modules.labor_contract.payroll_report_controller import router as payroll_fund_report_router  # duoc-CR-688
from app.modules.employee.benefit_report_controller import router as benefit_audience_report_router  # duoc-CR-688
from app.modules.employee.management_report_controller import router as management_span_report_router  # duoc-CR-688
from app.modules.employee.work_move_report_controller import router as work_move_report_router  # duoc-CR-688
from app.modules.work_schedule.attendance_report_controller import router as attendance_report_router  # duoc-CR-689
from app.modules.employee.change_request_report_controller import router as profile_change_report_router  # duoc-CR-689
from app.modules.meeting_room.report_controller import router as room_usage_report_router  # duoc-CR-689
from app.modules.employee.legal_watch_report_controller import router as legal_watch_report_router  # duoc-CR-689
from app.modules.employee.monthly_reminders_controller import router as monthly_reminders_router  # duoc-CR-689 (E3)
from app.modules.employee.org_chart_controller import router as employee_org_chart_router  # duoc-CR-669
from app.modules.leave.report_controller import router as leave_report_router
from app.modules.leave.balance_report_controller import router as leave_balance_report_router
from app.modules.leave.balance_matrix_controller import router as leave_balance_matrix_router  # duoc-CR-717
from app.modules.leave.holiday_work_report_controller import router as holiday_work_report_router  # duoc-CR-717
from app.modules.vehicle_booking.report_controller import router as vehicle_booking_report_router
from app.modules.seal_request.report_controller import router as seal_request_report_router
from app.modules.document.report_controller import router as document_report_router
from app.modules.approval.report_controller import router as approval_report_router
from app.modules.work.report_controller import router as work_report_router
from app.modules.employee.position_controller import router as job_position_router
from app.modules.employee.position_role_controller import router as job_position_role_router
from app.modules.dossier.type_controller import router as dossier_type_router
from app.modules.dossier.controller import router as dossier_router
from app.modules.dossier.applicability_controller import router as dossier_applicable_router
from app.modules.vehicle_booking.controller import router as vehicle_booking_router
from app.modules.vehicle_booking.catalog_controller import (
    dispatch_router, driver_router, vehicle_router)
from app.modules.seal_request.controller import router as seal_request_router
from app.modules.seal_request.catalog_controller import seal_type_router
from app.modules.seal_clerk.controller import router as seal_clerk_router
from app.modules.coffee_point.controller import router as coffee_point_router
from app.modules.sync_log.controller import router as sync_log_router
from app.modules.legacy_datxe.controller import router as legacy_datxe_router
from app.modules.vpn.webhook_controller import router as vpn_webhook_router  # duoc-CR-805
from app.modules.vpn_app.controller import router as vpn_app_router  # duoc-CR-805: ERP trả lời app nhân viên VPN
from app.modules.vpn_app.errors import VpnAppError, is_vpn_app_route, vpn_app_error_handler
from app.modules.vpn_app.errors import envelope as vpn_app_envelope
from app.modules.vpn_app.session_controller import router as vpn_app_session_router
from app.modules.vpn_app.release_controller import router as vpn_app_release_router
from app.modules.vpn.controller import router as vpn_router  # duoc-CR-805: đọc bản gương VPN
from app.modules.vpn.admin_controller import router as vpn_admin_router  # duoc-CR-805: thao tác gửi lệnh sang webvpn
from app.modules.vpn.peer_controller import router as vpn_peer_router  # duoc-CR-805: thiết bị NetBird đọc sống
from app.modules.agent_hub.controller import router as agent_hub_router  # ai-CR-036
from app.modules.product.controller import router as product_router
from app.modules.product.brand_controller import product_brand_router  # duoc-CR-809
from app.modules.product_attribute.controller import router as product_attribute_router  # duoc-CR-811
from app.modules.product_attribute.finder_controller import router as product_finder_router  # duoc-CR-915
from app.modules.product_attribute.section_controller import router as attribute_section_router  # duoc-CR-895
from app.modules.product_attribute.value_controller import router as product_attribute_value_router  # duoc-CR-811
from app.modules.legal_name.controller import router as legal_name_router  # duoc-CR-812
from app.modules.legal_name.record_controller import router as legal_record_router  # duoc-CR-812
from app.modules.legal_name.document_controller import router as legal_document_router  # duoc-CR-812
from app.modules.legal_name.product_link_controller import router as legal_product_link_router  # duoc-CR-812
from app.modules.legal_name.check_controller import router as legal_check_router  # duoc-CR-812
from app.modules.bom.controller import router as bom_router  # duoc-CR-814
from app.modules.product_supplier_code.action_controller import router as psc_action_router  # duoc-CR-815
from app.modules.product_supplier_code.controller import router as psc_router  # duoc-CR-815
from app.modules.processor_check.license_controller import router as supplier_license_router  # bao-CR-818
from app.modules.processor_check.check_controller import router as processor_check_router  # bao-CR-818
from app.modules.bom.lifecycle_controller import router as bom_lifecycle_router  # duoc-CR-814
from app.modules.bom.explode_controller import router as bom_explode_router  # duoc-CR-814
from app.modules.bom.waste_controller import router as bom_waste_router  # duoc-CR-924
from app.modules.bom.waste_set_controller import router as waste_set_router  # duoc-CR-924
from app.modules.bom.card_controller import router as bom_card_router  # duoc-CR-814
from app.modules.product_history.controller import router as product_history_router  # duoc-CR-816
from app.modules.allowed_processor.controller import router as allowed_processor_router  # duoc-CR-816
from app.modules.product_report.controller import router as product_report_router  # duoc-CR-915
from app.modules.bom.print_export_controller import router as bom_print_export_router  # duoc-CR-816
from app.modules.product.section_summary_controller import router as product_section_summary_router  # duoc-CR-897
from app.modules.product.bulk_controller import router as product_bulk_router  # duoc-CR-909
from app.modules.product.status_controller import router as product_status_router  # duoc-CR-809
from app.modules.purchase_history.controller import router as purchase_history_router
from app.modules.product_price.quote_limit_controller import quote_router as product_price_quote_router  # duoc-CR-784
from app.modules.packaging_cost.batch_purge_controller import router as packaging_batch_purge_router  # duoc-CR-784
from app.modules.packaging_cost.bom_controller import router as packaging_bom_router  # duoc-CR-784
from app.modules.packaging_cost.impact_controller import router as packaging_cost_router  # duoc-CR-784
from app.modules.role.controller import router as role_router
from app.modules.report_access.controller import router as report_access_router
from app.modules.ai_skill.controller import router as ai_skill_router
from app.modules.survey.controller import router as survey_router
from app.modules.survey.controller import report_router as survey_report_router
from app.modules.supplier.controller import router as supplier_router
from app.modules.user.controller import router as user_router
from app.modules.setting.controller import router as setting_router
from app.modules.user_preference.controller import router as user_preference_router
from app.modules.notification.controller import router as notification_router
from app.modules.notification.email_template_controller import router as email_template_router
from app.modules.notification.email_exclusion_controller import router as email_exclusion_router
from app.modules.notification.mailbox_controller import router as mailbox_router
from app.modules.notification.email_log_controller import router as email_log_router
from app.modules.push.controller import router as push_router
from app.modules.category_assignee.controller import router as category_assignee_router
from app.modules.survey_request.controller import router as survey_request_router
from app.modules.survey_request.report_controller import report_router as survey_request_report_router
from app.modules.import_tool.controller import router as import_tool_router
from app.modules.customs.controller import regulation_router as customs_regulation_router
from app.modules.customs.controller import router as customs_router
from app.modules.customs.kind_controller import (formulation_code_router as customs_formulation_code_router,
                                                 kind_keyword_router as customs_kind_keyword_router,
                                                 router as customs_kind_router,
                                                 search_synonym_router as customs_search_synonym_router)
from app.modules.customs.saved_filter_controller import router as customs_saved_filter_router
from app.modules.customs.pesticide_controller import router as customs_pesticide_router
from app.modules.export_log.controller import router as export_log_router
from app.modules.backup.controller import router as backup_router
from app.modules.help_center.controller import router as help_center_router
from app.modules.faq.controller import router as faq_router
from app.modules.ticket.controller import router as ticket_router
from app.modules.comment.controller import router as comment_router
from app.modules.forum.controller import router as forum_router
from app.modules.assistant.controller import router as assistant_router
#  Phân hệ Công việc (CR-216) — hai router cùng prefix `/api/work`: một cho tổ
#  chức (nhóm · list · cấu hình), một cho chính công việc.
from app.modules.work.controller import router as work_router
from app.modules.work.task_controller import router as work_task_router
from app.modules.work.task_type_controller import router as work_task_type_router
#  Phân hệ Nghỉ phép (CR-259) — bốn router: đơn · quỹ · loại nghỉ · lịch lễ,
#  cộng bậc thâm niên đi kèm loại nghỉ.
from app.modules.leave.request_controller import router as leave_request_router
from app.modules.leave.comp_request_controller import router as leave_comp_request_router
from app.modules.leave.encashment_controller import router as leave_encashment_router
from app.modules.leave.inbox_controller import router as leave_inbox_router
from app.modules.leave.balance_controller import router as leave_balance_router
from app.modules.leave.policy_controller import (lines_router as leave_policy_lines_router,
                                                 policy_router as leave_policy_router)
from app.modules.leave.policy_assignment_controller import router as leave_policy_assignment_router
from app.modules.work_schedule.template_controller import router as work_schedule_router
from app.modules.work_schedule.assignment_controller import router as work_schedule_assignment_router
from app.modules.work_schedule.shift_controller import router as work_shift_router  # duoc-CR-761
from app.modules.meeting_room.controller import (meeting_room_router,
                                                 router as room_booking_router)
from app.modules.meeting_room.inbox_controller import router as room_inbox_router
from app.modules.meeting_room import approval_bridge as room_approval_bridge  # noqa: F401
from app.modules.leave.catalog_controller import (block_period_router as leave_block_period_router,
                                                  holiday_router,
                                                  leave_type_router,
                                                  quota_router as leave_type_quota_router,
                                                  seniority_router)
from app.modules.approval.flow_controller import router as approval_flow_router
from app.modules.approval.instance_controller import router as approval_router
from app.modules.approval.delegation_controller import router as delegation_router
#  Nạp để module VĂN BẢN kịp đăng ký hàm chạy khi phiên duyệt kết thúc.
#  Nạp lười (chỉ khi có người bấm gửi duyệt) thì phiên duyệt đầu tiên chạy
#  xong mà văn bản không đổi trạng thái, vì lúc đó chưa ai khai hàm.
from app.modules.document import approval_bridge  # noqa: F401
#  Cùng lý do, cho Nghỉ phép: nạp lười thì phiên duyệt đầu tiên chạy xong mà đơn
#  không đổi trạng thái và quỹ phép không trừ, vì lúc đó chưa ai khai hàm.
from app.modules.leave import approval_bridge as leave_approval_bridge  # noqa: F401
from app.modules.leave import comp_approval_bridge as _leave_comp_bridge  # noqa: F401
from app.modules.leave import encashment_approval_bridge as _leave_encashment_bridge  # noqa: F401
from app.modules.vehicle_booking import approval_bridge as _vehicle_booking_bridge  # noqa: F401
#  Cùng lý do, cho Duyệt dấu: nạp lười thì phiên duyệt đầu tiên chạy xong mà phiếu
#  không đổi trạng thái, vì lúc đó chưa ai khai hàm hook.
from app.modules.seal_request import approval_bridge as _seal_request_bridge  # noqa: F401
#  bao-CR-810 phase-02 mục 12: phiếu kho duyệt sau khi xác nhận (khai hook, hàm đọc, chặn trả lại).
from app.modules.stock import approval_bridge as _stock_doc_bridge  # noqa: F401
from app.modules.production import request_approval_bridge as _production_request_bridge  # noqa: F401
from app.modules.production import order_approval_bridge as _production_order_bridge  # noqa: F401

def build_docs_urls(enabled: bool) -> dict:
    """Đường trang tài liệu API: mở dưới `/api/` khi bật cờ (local + dev), tắt hẳn khi không (prod).

    Xem `Settings.API_DOCS_ENABLED`."""
    if not enabled:
        return {"docs_url": None, "redoc_url": None, "openapi_url": None}
    return {"docs_url": "/api/docs", "redoc_url": "/api/redoc", "openapi_url": "/api/openapi.json"}


app = FastAPI(title="DEGO ERP API", version="0.1.0", **build_docs_urls(settings.API_DOCS_ENABLED))

app.state.limiter = limiter


def _rate_limit_handler(request: Request, exc: RateLimitExceeded):
    """Quá trần gọi: app nhân viên VPN nhận khuôn lỗi webvpn, phần còn lại giữ nguyên câu trả lời của slowapi."""
    if is_vpn_app_route(request):
        return vpn_app_envelope(429, "too_many_requests", "Bạn thao tác quá nhanh, vui lòng thử lại sau ít phút")
    return _rate_limit_exceeded_handler(request, exc)


app.add_exception_handler(RateLimitExceeded, _rate_limit_handler)

#  duoc-CR-805: lỗi của nhánh app nhân viên VPN theo khuôn webvpn ({error, message}), không theo phong bì ERP.
app.add_exception_handler(VpnAppError, vpn_app_error_handler)

#  Starlette chèn middleware thêm sau vào ĐẦU danh sách, nên cái thêm SAU nằm
#  NGOÀI. Xếp thế này thì CORS ở ngoài, ghi nhật ký ở trong — và đúng ở đây thứ
#  tự KHÔNG quan trọng, ghi ra kẻo có người tưởng nó tinh vi: lượt duy nhất CORS
#  nuốt trọn là preflight `OPTIONS`, mà `OPTIONS` vốn không thuộc diện ghi
#  (§4.1); còn request thật thì CORS chỉ gắn thêm header rồi cho đi tiếp.
#  `ReportSummaryCacheMiddleware` (gói A2) đăng ký TRƯỚC — thêm-sau-thành-ngoài nên nó nằm
#  TRONG CÙNG, một cache HIT vẫn chạy qua `RequestContextMiddleware` (ghi `tab_request_log`
#  bình thường, nhanh hơn hẳn — tín hiệu để nhận ra cache có hoạt động) và CORS vẫn bọc đúng.
app.add_middleware(ReportSummaryCacheMiddleware)
#  bao-CR-729 / BM-020: trần tần suất nằm TRONG `RequestContextMiddleware` (đọc `user_id` từ ngữ cảnh nó đã dựng, không
#  giải mã vé lần hai; lượt bị 429 vẫn có dòng `tab_request_log`) và NGOÀI cache báo cáo (lượt trúng cache vẫn bị đếm).
app.add_middleware(RateLimitMiddleware)
app.add_middleware(RequestContextMiddleware)

#  duoc-CR-671: cổng số lượt gọi đồng thời đăng ký SAU nhật ký, TRƯỚC CORS → bọc ngoài
#  `RequestContextMiddleware` (phần ghi nhật ký cũng nằm trong suất đã cấp) nhưng nằm trong CORS,
#  nên câu 503 "đang bận" vẫn mang header CORS — trình duyệt đọc được, không ra lỗi CORS khó hiểu.
#  Xem `core/concurrency_gate.py` vì sao không được bỏ.
app.add_middleware(
    ConcurrencyGateMiddleware,
    limit=resolve_limit(settings.MAX_CONCURRENT_REQUESTS, settings.DB_POOL_SIZE, settings.DB_MAX_OVERFLOW),
    queue_timeout=settings.REQUEST_QUEUE_TIMEOUT,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

os.makedirs("uploads", exist_ok=True)
#  BM-021 (bao-CR-655): `uploads/` là chỗ lùi khi CHƯA nối R2, và `StaticFiles` phục vụ nó KHÔNG hỏi
#  đăng nhập — ai đoán được đường là tải được. Dev/prod đều chạy R2 (thư mục rỗng, kiểm 22/10/2026),
#  nên chỉ gắn khi DEV_MODE (máy local không có R2). Trên dev/prod mà R2 hỏng thì tệp lùi về đây sẽ
#  trả 404 thay vì lộ công khai — đúng chiều an toàn; đính kèm riêng tư vẫn đi
#  `/api/attachments/{id}/download` có kiểm quyền.
if settings.DEV_MODE:
    app.mount("/api/uploads", StaticFiles(directory="uploads"), name="uploads")


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return error(str(exc.detail), code=str(exc.status_code), status_code=exc.status_code)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """bao-CR-538: `message` là câu tiếng Việt chỉ đúng ô sai ("Ô "Mục đích" tối đa 355 ký tự
    (đang nhập 412)", lỗi đầu + "và n lỗi khác") thay cho "Dữ liệu không hợp lệ" trơn.
    `details` GIỮ NGUYÊN danh sách lỗi Pydantic cho máy đọc."""
    errors = exc.errors()
    models = body_models_of(request.scope.get("route"))
    if is_vpn_app_route(request):   # app nhân viên VPN đọc khuôn lỗi webvpn, không đọc phong bì ERP
        return vpn_app_envelope(422, "validation_error", describe_validation_errors(errors, models))
    return error(describe_validation_errors(errors, models), code="validation_error", status_code=422,
                 details=errors)


@app.exception_handler(DataError)
async def data_error_handler(request: Request, exc: DataError):
    """bao-CR-538 — LƯỚI CUỐI: chuỗi lọt qua schema và helper, xuống MySQL mới bị từ chối
    (1406 "Data too long for column …"). Trả 422 câu tiếng Việt thay cho 500 "lỗi không lường
    trước"; ghi WARNING kèm đường API + tên cột để vá chỗ thiếu chặn. Phiên DB đã được
    `get_db` rollback khi lỗi đi ngang qua dependency."""
    import logging
    message, column = describe_data_error(exc)
    logging.getLogger("app.error").warning(
        "DataError lọt xuống DB: %s %s cột=%s — %s", request.method, request.url.path,
        column or "?", getattr(exc, "orig", exc))
    return error(message, code="validation_error", status_code=422,
                 details={"column": column} if column else None)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    """Lỗi KHÔNG lường trước — trả đúng phong bì kèm một MÃ SỰ CỐ tra được.

    Trước 25/08/2026 chỗ này bỏ trống, nên mọi lỗi ngoài dự tính rơi ra ngoài
    thành `500 Internal Server Error` **thân rỗng, không phải JSON**. Giao diện
    không bóc được phong bì nên chỉ hiện đúng một dòng "Request failed with
    status code 500": người dùng không biết chuyện gì, người sửa cũng không có
    gì để lần — phải mò lại từ log container mà không biết dòng nào là của họ.

    Nay mỗi lần nổ sinh một mã ngắn, in ra log **cùng** trả về cho người dùng:
    họ đọc mã đó cho quản trị, quản trị `grep` đúng một dòng là ra vết đầy đủ.

    Vẫn KHÔNG bày ruột gan (tên bảng, câu SQL) ra màn hình — thông điệp kỹ thuật
    chỉ nằm trong log.
    """
    import logging
    import uuid

    ma_su_co = uuid.uuid4().hex[:8].upper()
    logging.getLogger("app.error").exception(
        "[%s] %s %s — %s", ma_su_co, request.method, request.url.path, exc)
    return error(
        f"Hệ thống gặp lỗi không lường trước. Gửi mã sự cố {ma_su_co} cho quản trị "
        "để tra nguyên nhân.",
        code="internal_error", status_code=500, details={"ma_su_co": ma_su_co},
    )


@app.get("/api/health")
def health():
    return {"success": True, "message": "ok"}


app.include_router(auth_router)
#  Báo cáo kiểu Haravan (phase 04–06): mỗi router chỉ có `/summary` + `/summary/export`,
#  đăng ký SỚM để không bị `/{id}` của router chính cùng tiền tố nuốt mất.
app.include_router(employee_report_router)
app.include_router(profile_gaps_report_router)  # duoc-CR-686: TRƯỚC employee_router (/{eid} nuốt profile-gaps)
app.include_router(labor_contract_report_router)  # duoc-CR-686: TRƯỚC labor_contract_router (/{cid})
app.include_router(labor_register_router)  # duoc-CR-687: sổ quản lý lao động (khóa 19)
app.include_router(payroll_fund_report_router)  # duoc-CR-688: quỹ lương theo pháp nhân (khóa 21)
app.include_router(benefit_audience_report_router)  # duoc-CR-688: phúc lợi & sự kiện (khóa 22)
app.include_router(management_span_report_router)  # duoc-CR-688: cơ cấu quản lý (khóa 23)
app.include_router(work_move_report_router)  # duoc-CR-688: điều chuyển & bổ nhiệm (khóa 24)
app.include_router(attendance_report_router)  # duoc-CR-689: có mặt theo ngày (khóa 26)
app.include_router(profile_change_report_router)  # duoc-CR-689: yêu cầu sửa hồ sơ (khóa 27)
app.include_router(room_usage_report_router)  # duoc-CR-689: sử dụng phòng họp (khóa 28)
app.include_router(legal_watch_report_router)  # duoc-CR-689: đối tượng cần chú ý theo luật (khóa 29)
app.include_router(monthly_reminders_router)  # duoc-CR-689: TRƯỚC employee_router (/{eid} nuốt monthly-reminders)
app.include_router(labor_usage_report_router)  # duoc-CR-687: mẫu 01/PLI (khóa 20)
app.include_router(employee_org_chart_router)  # duoc-CR-669: /api/org-chart
app.include_router(leave_report_router)
app.include_router(leave_balance_report_router)
app.include_router(leave_balance_matrix_router)  # duoc-CR-717: /matrix TRƯỚC leave_balance_router (/{bid})
app.include_router(holiday_work_report_router)  # duoc-CR-717: làm việc ngày lễ, ngày nghỉ (khóa 30)
app.include_router(vehicle_booking_report_router)
app.include_router(seal_request_report_router)
app.include_router(document_report_router)
app.include_router(approval_report_router)
app.include_router(work_report_router)
app.include_router(company_router)
app.include_router(department_router)
app.include_router(employee_work_history_router)
app.include_router(employee_concurrent_router)
app.include_router(employee_concurrent_members_router)  # duoc-CR-755: /api/employee-concurrents (cố định, không đụng /{eid})
#  HĐLĐ: chung tiền tố `/api/employees/{eid}/...` — PHẢI trước `employee_router` (nó có `/{eid}`).
app.include_router(labor_contract_router)
app.include_router(my_labor_contract_router)
app.include_router(labor_contract_template_router)
app.include_router(labor_contract_variable_router)
#  duoc-CR-676: `/me/...` và `/change-requests...` chung tiền tố với `/{eid}` — PHẢI trước `employee_router`.
app.include_router(employee_change_request_router)
app.include_router(employee_router)
app.include_router(job_position_router)
app.include_router(job_position_role_router)
app.include_router(dossier_type_router)
#  ⚠️ PHẢI nạp TRƯỚC `dossier_router`: bộ sinh CRUD đăng ký `/api/dossiers/{id}`
#  với `id: int`, mà FastAPI khớp tuyến theo thứ tự nạp — nạp sau thì
#  `/api/dossiers/applicable` rơi vào tuyến `{id}` và trả 422.
app.include_router(dossier_applicable_router)
app.include_router(dossier_router)
app.include_router(supplier_router)
app.include_router(product_router)
app.include_router(product_section_summary_router)  # duoc-CR-897: GET /api/products/{id}/section-summary
app.include_router(product_bulk_router)  # duoc-CR-909: /bulk/*, phải đứng trước /{id}/status
app.include_router(product_status_router)  # duoc-CR-809: POST /api/products/{id}/status
app.include_router(product_brand_router)    # duoc-CR-809: /api/product-brands
app.include_router(product_attribute_router)   # duoc-CR-811: /api/attributes, /api/item-groups/{id}/attributes
app.include_router(product_finder_router)   # duoc-CR-915: /api/product-attributes/search
app.include_router(attribute_section_router)   # duoc-CR-895: /api/attribute-sections
app.include_router(product_attribute_value_router)   # duoc-CR-811: /api/products/{pid}/attributes
app.include_router(legal_name_router)   # duoc-CR-812: /api/legal-names
app.include_router(legal_record_router)   # duoc-CR-812: /api/legal-names/{id}/records, /api/legal-records/{rid}[/parties|/scopes]
app.include_router(legal_document_router)   # duoc-CR-812: /api/legal-records/{rid}/documents, /api/legal-documents/{did}
app.include_router(legal_product_link_router)   # duoc-CR-812: PUT /api/products/legal-name
app.include_router(legal_check_router)   # duoc-CR-812: POST /api/legal-checks
app.include_router(bom_router)   # duoc-CR-814: /api/boms (danh sách, tra ngược, chi tiết, lập, sửa, xóa nháp, lưu dòng)
app.include_router(bom_lifecycle_router)   # duoc-CR-814: /api/boms/{id}/revise|activate|set-default|retire
app.include_router(bom_explode_router)   # duoc-CR-814: POST /api/boms/{id}/explode
app.include_router(waste_set_router)   # duoc-CR-924: /api/waste-sets
app.include_router(bom_waste_router)   # duoc-CR-924: /api/boms/{id}/materials|waste-items
app.include_router(bom_card_router)   # duoc-CR-814: GET /api/products/{pid}/card
app.include_router(bom_print_export_router)   # duoc-CR-816: GET /api/boms/{id}/print|export
app.include_router(product_history_router)   # duoc-CR-816: GET /api/product-history
app.include_router(allowed_processor_router)   # duoc-CR-816: /api/processors/options, /api/allowed-processors
app.include_router(product_report_router)   # duoc-CR-915: /api/product-reports/readiness|cleanup|same-core
app.include_router(psc_action_router)   # duoc-CR-815: /api/product-supplier-codes/approve, /{id}/set-default|stop|reopen
app.include_router(psc_router)   # duoc-CR-815: /api/product-supplier-codes (danh sách, chi tiết, thêm, sửa, xóa)
app.include_router(supplier_license_router)   # bao-CR-818: /api/suppliers/{sid}/licenses, /api/supplier-licenses/{id}, ba đường riêng phòng Sản xuất
app.include_router(processor_check_router)   # bao-CR-818: POST /api/processor-checks, GET /api/processor-documents/due
app.include_router(role_router)
app.include_router(report_access_router)
app.include_router(ai_skill_router)   # bao-CR-621 Kho skill AI
app.include_router(user_router)
app.include_router(audit_router)
app.include_router(login_session_router)   # bao-CR-395: màn Phiên đăng nhập (P3b)
app.include_router(system_log_router)      # bao-CR-407: màn Nhật ký hệ thống (P5)
app.include_router(job_run_router)         # bao-CR-703: Việc chạy ngầm
app.include_router(release_info_router)    # bao-CR-722: phiên bản + ghi chú phát hành
app.include_router(dashboard_router)
app.include_router(pr_router)
app.include_router(attachment_router)
app.include_router(warehouse_keeper_router)   # bao-CR-810: gán thủ kho cho kho; trước warehouse_router để /mine không rơi vào /{oid}
app.include_router(warehouse_router)
app.include_router(unit_router)
app.include_router(item_group_router)
app.include_router(brand_router)
app.include_router(doc_type_router)
app.include_router(external_party_router)
app.include_router(security_level_router)
app.include_router(doc_folder_router)
app.include_router(doc_folder_access_router)
app.include_router(document_folder_router)
app.include_router(document_book_router)
app.include_router(numbering_rule_router)
app.include_router(issue_code_router)
app.include_router(link_rule_router)
app.include_router(document_template_router)
#  ⚠️ THỨ TỰ QUAN TRỌNG. Bốn router dưới đây dùng CHUNG prefix `/api/documents`
#  với `document_router`, mà `document_router` có route động `/{document_id}`.
#  FastAPI khớp theo THỨ TỰ ĐĂNG KÝ, nên nếu `document_router` đứng trước thì
#  `/api/documents/applies-to-me` bị khớp vào `/{document_id}` và chết ở bước
#  ép kiểu số nguyên — 422, không phải 404, nên nhìn log cũng không ra ngay.
#
#  Quy tắc: router nào có đường dẫn TĨNH dưới `/api/documents/...` thì phải
#  đăng ký TRƯỚC `document_router`. Xem `test_thu_tu_route_van_ban.py`.
app.include_router(document_approval_preview_router)
app.include_router(document_legacy_pending_router)
app.include_router(document_link_router)
app.include_router(document_scope_router)
app.include_router(document_signature_router)
app.include_router(document_clone_router)
app.include_router(document_dashboard_router)
#  `/{document_id}/attachments` — path ĐỘNG có thêm một đoạn sau id nên KHÔNG
#  đụng luật thứ tự ở trên (route của `document_router` chỉ khớp đúng MỘT đoạn
#  sau `/api/documents/`), nhưng vẫn xếp cùng chỗ với các router phụ trợ khác
#  cho dễ tìm.
app.include_router(document_files_router)
app.include_router(document_search_router)   # TRƯỚC document_router — xem ghi chú ở import
app.include_router(document_router)
app.include_router(survey_router)
app.include_router(survey_report_router)
app.include_router(po_router)
app.include_router(po_cost_type_router)
app.include_router(purchase_progress_router)
app.include_router(survey_progress_router)
app.include_router(purchase_history_router)
app.include_router(packaging_cost_router)       # duoc-CR-784: tác động giá, bảng giá VTBB, ô chọn mã, xuất Excel
app.include_router(packaging_bom_router)        # duoc-CR-784: định mức bao bì (CRUD)
app.include_router(packaging_batch_purge_router)  # duoc-CR-784: xem trước / xóa dữ liệu theo lô nhập (định mức, báo giá, sổ Misa)
app.include_router(product_price_quote_router)  # duoc-CR-784: báo giá
app.include_router(inventory_router)
app.include_router(stock_po_lines_router)   # bao-CR-810: ô chọn Theo ĐMH của phiếu kho
app.include_router(stock_router)   # bao-CR-810: phiếu kho của Kho sản xuất
app.include_router(stock_lot_router)   # bao-CR-810: gợi ý, tạo, sửa lô (thiết kế 08 mục 4)
app.include_router(stock_serial_router)   # bao-CR-810: số seri (hợp đồng hop-dong-api-seri.md)
app.include_router(goods_receiving_router)   # bao-CR-810: thủ kho nhận hàng theo ĐMH
app.include_router(stock_report_router)   # bao-CR-810: loại nhập xuất, tồn kho
app.include_router(stock_warehouse_router)   # bao-CR-810 phần A: cây kho ba cấp, bảng tồn kho vật lý, Kho tổng
app.include_router(production_request_router)   # Yêu cầu sản xuất (hop-dong-api.md mục 5)
app.include_router(production_order_router)   # Đơn hàng sản xuất (hop-dong-api.md mục 6)
app.include_router(production_progress_router)   # Tiến độ sản xuất (hop-dong-api.md mục 7.4)
app.include_router(production_print_router)   # In Đơn hàng sản xuất (hop-dong-api.md 6.10, 7.5; G6)
app.include_router(stock_unit_suggest_router)   # bao-CR-810: màn Mã chưa có đơn vị, gợi ý đơn vị tồn theo lần mua
app.include_router(payable_router)
app.include_router(payment_request_router)
app.include_router(report_summary_router)  # TRƯỚC report_router — xem docstring đầu summary_controller.py
app.include_router(report_router)
app.include_router(contract_router)
app.include_router(meta_router)
app.include_router(alert_router)
app.include_router(setting_router)
app.include_router(user_preference_router)
app.include_router(notification_router)
app.include_router(email_log_router)   # bao-CR-721: màn Nhật ký email (chỉ đọc)
app.include_router(email_template_router)
app.include_router(email_exclusion_router)
app.include_router(mailbox_router)
app.include_router(push_router)
app.include_router(category_assignee_router)
app.include_router(survey_request_router)
app.include_router(survey_request_report_router)
app.include_router(import_tool_router)
app.include_router(customs_router)
app.include_router(customs_regulation_router)
app.include_router(customs_kind_router)            # bao-CR-494/495
app.include_router(customs_kind_keyword_router)
app.include_router(customs_search_synonym_router)
app.include_router(customs_formulation_code_router)   # duoc-CR-684
app.include_router(customs_saved_filter_router)     # bao-CR-496
app.include_router(customs_pesticide_router)        # mục "Thuốc BVTV" (29/09/2026)
app.include_router(export_log_router)
app.include_router(backup_router)
app.include_router(help_center_router)
app.include_router(faq_router)
app.include_router(ticket_router)
app.include_router(comment_router)
app.include_router(forum_router)
#  ai-CR-182: sổ thay đổi do bot ghi + hoàn tác — bảng ở DB ERP nên luôn phục vụ tại ERP (cả khi đã tách),
#  và phải đứng TRƯỚC router chuyển tiếp `/api/assistant/*` của cổng B.
from app.modules.assistant.change_controller import router as assistant_change_router  # noqa: E402

app.include_router(assistant_change_router)
if settings.agent_is_erp:
    from app.modules.assistant.controller import erp_local_router as assistant_local_router  # noqa: E402

    app.include_router(assistant_local_router)      # ai-CR-119: uploads / files / rag ở lại ERP, còn lại chuyển tiếp
else:
    app.include_router(assistant_router)
app.include_router(work_router)
app.include_router(work_task_router)
app.include_router(work_task_type_router)   # duoc-CR-656: danh mục loại việc
#  ⚠️ Hộp việc duyệt đăng ký TRƯỚC đường đơn nghỉ phép: nó dùng chung tiền tố
#  `/api/leave-requests`, mà bên kia có `/{rid}` nuốt mọi đường một đoạn.
app.include_router(leave_inbox_router)
app.include_router(leave_request_router)
app.include_router(leave_comp_request_router)
app.include_router(leave_encashment_router)
app.include_router(leave_balance_router)
app.include_router(work_schedule_router)
app.include_router(work_schedule_assignment_router)
app.include_router(work_shift_router)   # duoc-CR-761: xếp ca theo ngày
app.include_router(leave_type_router)
app.include_router(leave_type_quota_router)
app.include_router(leave_policy_router)             # duoc-CR-717: chính sách nghỉ phép + dòng của gói
app.include_router(leave_policy_lines_router)
app.include_router(leave_policy_assignment_router)  # duoc-CR-717: phân bổ chính sách (preview/bulk khai trước /{aid})
#  Đặt phòng họp (duoc-CR-279) — phiếu đặt + danh mục phòng.
#  ⚠️ Hộp việc duyệt đăng TRƯỚC: `/inbox/...` là đường tĩnh, mà router phiếu có
#  `/{bid}` nuốt mọi đường một đoạn (cùng bẫy với `/api/leave-requests`).
app.include_router(room_inbox_router)
app.include_router(room_booking_router)
app.include_router(meeting_room_router)
app.include_router(seniority_router)
app.include_router(holiday_router)
app.include_router(leave_block_period_router)
#  Đặt xe nội bộ (DEGO Booking Auto) — phân hệ mới
app.include_router(vehicle_booking_router)
app.include_router(vehicle_router)
app.include_router(driver_router)
app.include_router(dispatch_router)
#  Duyệt dấu (Yêu cầu đóng dấu) — phiếu + danh mục Loại con dấu + phân công văn thư.
app.include_router(seal_request_router)
app.include_router(seal_type_router)
app.include_router(seal_clerk_router)

app.include_router(coffee_point_router)
#  Sổ đồng bộ dùng chung — không thuộc phân hệ nào, mọi hệ ngoài ghi vào đây.
app.include_router(sync_log_router)
#  Cửa nhận của app đặt xe cũ. KHÔNG có phân quyền người dùng — gác bằng chữ ký
#  HMAC chung khóa (`app/core/sync_signature.py`), xem đầu tệp controller.
app.include_router(legacy_datxe_router)
#  duoc-CR-805: cửa nhận đồng bộ từ webvpn (dego-ketoan, bên CHÍNH) — cũng gác bằng HMAC, không phân quyền người dùng.
app.include_router(vpn_webhook_router)
app.include_router(vpn_app_release_router)  # /app-updates, /app-install: máy chủ cập nhật của app nhân viên VPN
app.include_router(vpn_app_session_router)  # /devices, /sessions, /app-sessions của app nhân viên VPN
app.include_router(vpn_app_router)  # gốc tên miền: /auth/login, /users/me… (app nhân viên VPN, chỉ chạy khi bật vpn_app_mode)
app.include_router(vpn_router)
app.include_router(vpn_admin_router)
app.include_router(vpn_peer_router)
if settings.agent_is_erp:
    #  ai-CR-119: ERP đã tách — bot, Trợ lý, MCP sống ở dịch vụ AI; ERP chỉ mở cổng B và chuyển tiếp.
    from app.modules.agent_gateway.controller import router as agent_gateway_router  # noqa: E402
    from app.modules.agent_gateway.proxy import router as agent_proxy_router  # noqa: E402

    app.include_router(agent_gateway_router)
    app.include_router(agent_proxy_router)
else:
    app.include_router(agent_hub_router)
    from app.modules.agent_hub.mcp import router as mcp_router  # noqa: E402 — ai-CR-063 cổng MCP
    app.include_router(mcp_router)
    #  ai-CR-218 (K14): máy chủ cấp quyền OAuth cho cổng MCP (chạy chung tiến trình ERP ở chế độ nhúng).
    from app.modules.agent_hub.oauth_controller import public_router as mcp_oauth_public_router  # noqa: E402
    from app.modules.agent_hub.oauth_controller import router as mcp_oauth_router  # noqa: E402
    app.include_router(mcp_oauth_public_router)
    app.include_router(mcp_oauth_router)
#  Bộ máy phê duyệt dùng chung — không thuộc phân hệ nào, mọi loại chứng từ
#  đều chạy qua nó.
app.include_router(approval_flow_router)
app.include_router(approval_router)
app.include_router(delegation_router)
#  Hồ sơ cách làm việc (duoc-CR-641): thu sự kiện giao diện + API đọc (gác ReportKey.USAGE_PROFILE).
from app.modules.usage_profile.telemetry_controller import router as telemetry_router  # noqa: E402
from app.modules.usage_profile.controller import router as usage_profile_router  # noqa: E402
app.include_router(telemetry_router)
from app.modules.formula_view_session.controller import sessions_router as formula_view_session_router, stats_router as formula_view_stats_router  # noqa: E402,E501  duoc-CR-818
app.include_router(formula_view_session_router)   # duoc-CR-818: /api/formula-view-sessions (mở, nhịp, đóng)
app.include_router(formula_view_stats_router)     # duoc-CR-818: /api/formula-view-stats (số liệu theo bản, chỉ người duyệt)
app.include_router(usage_profile_router)
#  duoc-CR-655: báo cáo "Mức dùng chức năng" (ReportKey 15)
from app.modules.feature_usage.controller import router as feature_usage_router  # noqa: E402
app.include_router(feature_usage_router)
#  duoc-CR-656: năng lực theo loại việc — tải đang ôm (admin)
from app.modules.capability.controller import router as capability_router  # noqa: E402
app.include_router(capability_router)
from app.modules.ai_plan.controller import router as ai_plan_router  # noqa: E402  kh-AI1-3
app.include_router(ai_plan_router)
