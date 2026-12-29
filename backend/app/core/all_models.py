"""Import mọi model để Base.metadata đầy đủ (dùng cho Alembic autogenerate)."""
from app.core.base_model import Base  # noqa: F401

from app.modules.attachment import model as _attachment  # noqa: F401
from app.modules.audit import model as _audit  # noqa: F401
from app.modules.request_log import model as _request_log  # noqa: F401
from app.modules.login_session import model as _login_session  # noqa: F401
from app.modules.change_log import model as _change_log  # noqa: F401
from app.modules.catalog import model as _catalog  # noqa: F401
from app.modules.company import model as _company  # noqa: F401
from app.modules.department import model as _department  # noqa: F401
from app.modules.employee import model as _employee  # noqa: F401
from app.modules.employee import department_model as _employee_department  # noqa: F401
from app.modules.employee import contact_model as _employee_contact  # noqa: F401
from app.modules.employee import position_model as _job_position  # noqa: F401
from app.modules.employee import work_history_model as _employee_work_history  # noqa: F401
from app.modules.employee import concurrent_model as _employee_concurrent  # noqa: F401  duoc-CR-755
from app.modules.employee import change_request_model as _employee_change_request  # noqa: F401  duoc-CR-676
from app.modules.dossier import type_model as _dossier_type  # noqa: F401
from app.modules.dossier import model as _dossier  # noqa: F401
from app.modules.dossier import progress_model as _dossier_progress  # noqa: F401
from app.modules.supplier import model as _supplier  # noqa: F401
from app.modules.product import model as _product  # noqa: F401
from app.modules.survey import model as _survey  # noqa: F401
from app.modules.purchase_request import model as _pr  # noqa: F401
from app.modules.purchase_order import model as _po  # noqa: F401
from app.modules.purchase_history import model as _purchase_history  # noqa: F401
from app.modules.product_price import model as _product_price  # noqa: F401  duoc-CR-784
from app.modules.packaging_cost import model as _packaging_cost  # noqa: F401  duoc-CR-784
from app.modules.goods_receipt import model as _gr  # noqa: F401
from app.modules.inventory import model as _inventory  # noqa: F401
from app.modules.payable import model as _payable  # noqa: F401
from app.modules.payment_request import model as _payment_request  # noqa: F401
from app.modules.role import model as _role  # noqa: F401
from app.modules.user import model as _user  # noqa: F401
from app.modules.notification import model as _notification  # noqa: F401
from app.modules.dashboard import model as _dashboard  # noqa: F401
from app.modules.notification import mailbox_model as _mailbox  # noqa: F401
from app.modules.notification import email_template_model as _email_template  # noqa: F401
from app.modules.notification import email_exclusion_model as _email_exclusion  # noqa: F401
from app.modules.push import model as _push  # noqa: F401
from app.modules.report import model as _report  # noqa: F401
from app.modules.report_access import model as _report_access  # noqa: F401
from app.modules.contract import model as _contract  # noqa: F401
from app.modules.setting import model as _setting  # noqa: F401
from app.modules.category_assignee import model as _category_assignee  # noqa: F401
from app.modules.survey_request import model as _survey_request  # noqa: F401
from app.modules.survey_request import report_model as _survey_request_report  # noqa: F401
from app.modules.import_tool import model as _import_tool  # noqa: F401
from app.modules.customs import model as _customs  # noqa: F401
from app.modules.export_log import model as _export_log  # noqa: F401
from app.modules.backup import model as _backup  # noqa: F401
from app.modules.help_center import model as _help_center  # noqa: F401
from app.modules.faq import model as _faq  # noqa: F401
from app.modules.ticket import model as _ticket  # noqa: F401
from app.modules.comment import model as _comment  # noqa: F401
from app.modules.doc_catalog import model as _doc_catalog  # noqa: F401
from app.modules.doc_catalog import book_model as _doc_book  # noqa: F401
from app.modules.doc_catalog import security_level_model as _security_level  # noqa: F401
from app.modules.doc_catalog import numbering_rule_model as _numbering_rule  # noqa: F401
from app.modules.doc_catalog import link_rule_model as _doc_type_link_rule  # noqa: F401
from app.modules.doc_catalog import folder_model as _doc_folder  # noqa: F401
from app.modules.doc_catalog import folder_link_model as _doc_folder_link  # noqa: F401
from app.modules.doc_catalog import folder_access_model as _doc_folder_access  # noqa: F401
from app.modules.document import model as _document  # noqa: F401
from app.modules.document import version_model as _document_version  # noqa: F401
from app.modules.document import request_model as _document_request  # noqa: F401
from app.modules.document import access_model as _document_access  # noqa: F401
from app.modules.document import template_model as _document_template  # noqa: F401
from app.modules.document import recipient_model as _document_recipient  # noqa: F401
from app.modules.document import incoming_register_model as _incoming_register  # noqa: F401
from app.modules.document import link_model as _document_link  # noqa: F401
from app.modules.document import scope_model as _document_scope  # noqa: F401
from app.modules.document import signature_model as _document_signature  # noqa: F401
from app.modules.document import clone_plan_model as _document_clone_plan  # noqa: F401
from app.modules.document import search_model as _document_search  # noqa: F401
from app.modules.approval import flow_model as _approval_flow  # noqa: F401
from app.modules.approval import instance_model as _approval_instance  # noqa: F401
from app.modules.approval import delegation_model as _approval_delegation  # noqa: F401
from app.modules.seal_request import model as _seal_request  # noqa: F401
from app.modules.seal_clerk import model as _seal_clerk  # noqa: F401
from app.modules.vehicle_booking import model as _vehicle_booking  # noqa: F401
from app.modules.assistant import model as _assistant  # noqa: F401
# Sổ thay đổi do bot ghi + hoàn tác (ai-CR-182) — bảng ở DB ERP, không phải bảng của dịch vụ AI.
from app.modules.assistant import change_model as _assistant_change  # noqa: F401
# Dấu mỗi bản nháp một phiếu của confirm_draft qua cổng MCP (bao-CR-810) — bảng ở DB ERP.
from app.modules.assistant import once_model as _assistant_once  # noqa: F401
from app.modules.forum import model as _forum  # noqa: F401
from app.modules.user_preference import model as _user_preference  # noqa: F401
# Phân hệ Công việc (CR-216) — ba tệp model, phải nạp ĐỦ CẢ BA hoặc
# `alembic --autogenerate` bỏ sót bảng mà không báo gì.
from app.modules.work import model as _work  # noqa: F401
from app.modules.work import task_model as _work_task  # noqa: F401
from app.modules.work import label_model as _work_label  # noqa: F401
from app.modules.work import link_model as _work_link  # noqa: F401
from app.modules.work import task_type_model as _work_task_type  # noqa: F401  # duoc-CR-656
# Phân hệ Nghỉ phép (CR-259) — ba tệp model, nạp ĐỦ CẢ BA hoặc `alembic
# --autogenerate` bỏ sót bảng mà không báo gì (đúng bẫy đã dính ở Công việc).
from app.modules.leave import catalog_model as _leave_catalog  # noqa: F401
from app.modules.leave import balance_model as _leave_balance  # noqa: F401
from app.modules.leave import request_model as _leave_request  # noqa: F401
from app.modules.leave import comp_request_model as _leave_comp_request  # noqa: F401
from app.modules.leave import encashment_model as _leave_encashment  # noqa: F401
from app.modules.leave import policy_model as _leave_policy  # noqa: F401
from app.modules.meeting_room import model as _meeting_room  # noqa: F401
# Phân hệ Điểm cà phê × POS365 (doc/erp/diem-ca-phe/, CP1)
from app.modules.coffee_point import model as _coffee_point  # noqa: F401
# Sổ đồng bộ dùng chung cho MỌI hệ ngoài (app đặt xe, POS365, đơn hàng...) —
# `tab_pos_sync_run` cũ đã gộp vào đây, xem `modules/sync_log/model.py`.
from app.modules.sync_log import model as _sync_log  # noqa: F401
# Agent Hub (doc/agent-hub/, ai-CR-002) — năm bảng sổ của bot quản lý.
from app.modules.agent_hub import model as _agent_hub  # noqa: F401
# Lịch làm việc (mẫu lịch tuần + gán 4 cấp) — ba bảng `tab_work_schedule*` + hai bảng xếp ca theo ngày
# `tab_work_shift_day` / `tab_work_shift_segment` (duoc-CR-761), cùng một tệp model.
from app.modules.work_schedule import model as _work_schedule  # noqa: F401
# Hợp đồng lao động + mẫu hợp đồng theo pháp nhân — `tab_labor_contract*`.
from app.modules.labor_contract import model as _labor_contract  # noqa: F401
from app.modules.labor_contract import template_model as _labor_contract_template  # noqa: F401
from app.modules.labor_contract import variable_model as _labor_contract_variable  # noqa: F401
# Kho skill AI (bao-CR-621, doc/erp/21) — `tab_ai_skill*`.
from app.modules.ai_skill import model as _ai_skill  # noqa: F401
# Hồ sơ cách làm việc (duoc-CR-641) — `tab_ui_event`, `tab_usage_daily`, `tab_user_usage_snapshot`, `tab_user_usage_label`.
from app.modules.usage_profile import model as _usage_profile  # noqa: F401
from app.modules.feature_usage import model as _feature_usage  # noqa: F401  # duoc-CR-655
from app.modules.ai_usage import model as _ai_usage  # noqa: F401  ai-CR-230
from app.modules.capability import model as _capability  # noqa: F401  # duoc-CR-656
from app.modules.formula_view_session import model as _formula_view_session  # noqa: F401  # duoc-CR-818
from app.modules.ai_plan import model as _ai_plan  # noqa: F401  kh-AI1-3
from app.modules.job_run import model as _job_run  # noqa: F401  bao-CR-703
from app.modules.vpn import model as _vpn  # noqa: F401  duoc-CR-805 (bản gương VPN của webvpn)
from app.modules.vpn import peer_snapshot_model as _vpn_peer  # noqa: F401  duoc-CR-805 (ảnh chụp thiết bị NetBird)
from app.modules.vpn_app import model as _vpn_app  # noqa: F401  duoc-CR-805 (Quên mật khẩu của app nhân viên VPN)
# Sổ kho của phần Kho cho Sản xuất gia công (bao-CR-810) — chín bảng `tab_stock_*`; `tab_product_brand` nằm ở model sản phẩm.
from app.modules.stock import model as _stock  # noqa: F401
# Thuộc tính của mã sản phẩm (duoc-CR-811, P2 phần Sản phẩm) — bốn bảng `tab_attribute*`, `tab_item_group_attribute`.
from app.modules.product_attribute import model as _product_attribute  # noqa: F401
# Pháp lý sản phẩm (duoc-CR-812): năm bảng `tab_legal_*`.
from app.modules.legal_name import model as _legal_name  # noqa: F401

# Định mức sản phẩm (duoc-CR-814): hai bảng `tab_bom`, `tab_bom_line`.
from app.modules.bom import model as _bom  # noqa: F401
from app.modules.bom import waste_model as _bom_waste  # noqa: F401  duoc-CR-924: hao hụt thành phẩm

# Cặp mã nhà cung cấp của sản phẩm (duoc-CR-815): bảng `tab_product_supplier_code`.
from app.modules.product_supplier_code import model as _product_supplier_code  # noqa: F401

# Hợp đồng và giấy phép nơi gia công (bao-CR-818): bảng `tab_supplier_license`.
from app.modules.processor_check import model as _processor_check  # noqa: F401

# Yêu cầu sản xuất và Đơn hàng sản xuất: chín bảng `tab_production_*`.
from app.modules.production import model as _production  # noqa: F401

# Số theo ngày của báo cáo sản phẩm (duoc-CR-916).
from app.modules.product_report import model as _product_report  # noqa: F401
