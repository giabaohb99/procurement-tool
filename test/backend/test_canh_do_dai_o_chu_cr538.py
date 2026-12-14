"""bao-CR-538 — bài kiểm CANH: ô chữ của schema GHI phải chặn độ dài trước khi xuống MySQL.

Sự cố D30D24DF (30/09/2026): ghi chú 263 ký tự đi qua schema không có `max_length`, xuống MySQL
mới bị từ chối "Data too long" → người dùng thấy "lỗi không lường trước". Đại ca chốt: chặn ở
SCHEMA là tuyến chính, lỗi MySQL chỉ là lưới cuối.

Bài này quét các phân hệ thu mua: với mỗi schema GHI (không phải schema trả ra) và mỗi trường
chữ trùng tên một cột `String(n)` của model cùng phân hệ, gửi chuỗi dài n+1 ký tự thì schema phải
báo `string_too_long` ngay tại trường đó. Đỏ = liệt kê đủ mọi lỗ.

Kiểm bằng VALIDATION chứ không ghi xuống DB: bài kiểm chạy SQLite, mà SQLite không ép độ dài
VARCHAR (CLAUDE.md) — ghi xuống rồi khẳng định là xanh giả.
"""
import importlib
import inspect
import pkgutil

import pytest
from pydantic import BaseModel, ValidationError
from sqlalchemy import String

import app.core.all_models  # noqa: F401
from app.core.base_model import Base

#  Đợt 1 (thu mua) + đợt 2 (đại ca: "làm luôn 26 phân hệ kia"). Phân hệ nào có cột String(n) mà chưa
#  nằm ở đây thì `test_every_module_with_string_columns_is_covered` đỏ.
MODULES = ["survey", "survey_request", "purchase_request", "purchase_order", "payment_request", "supplier",
           "doc_catalog", "product", "work", "help_center", "catalog", "contract", "company", "approval",
           "leave", "coffee_point", "document", "ticket", "meeting_room", "customs", "department",
           "inventory", "attachment", "forum", "assistant", "dossier", "faq", "role", "agent_hub",
           "comment", "employee", "user", "setting", "user_preference",
           "report_access",
           "work_schedule",   # duoc-CR-555/562 (02/10): một model, `reason` 500 — bổ sung ở bao-CR-568
           "labor_contract",
           "ai_skill",       # bao-CR-621 (17/10): Kho skill AI — 5 model, trần 50..500
           "usage_profile",  # duoc-CR-641 (khai ở bao-CR-647) — xem dòng dưới
           "product_price", "packaging_cost",   # duoc-CR-784: sổ giá / báo giá / ngưỡng + định mức bao bì
           "item_master",    # QLSX đợt đầu (kế hoạch 261128): loại mã, thuộc tính, giá trị thuộc tính
           "item_code_request",  # QLSX 261128 P2: phiếu khai mã mới (tên 255, ĐVT 25, mã 50, ghi chú / lý do 500)
           "stock_doc",  # QLSX 261128 P3: loại giao dịch kho, phiếu kho + dòng
           "advance_request",  # phiếu đề nghị tạm ứng thu mua: mã 50, tên 255, diễn giải 355, ngày 10
           "customer", "sales_order", "production_order", "outsource_order", "qc_inspection",   # kế hoạch 261207
           "finished_stock",   # 14/12/2026: lô thành phẩm (số lô 50, mã lệnh 30, ghi chú 500), phương án dùng tồn (lý do 500)
           "finished_bom",   # 261207 đợt 08/12/2026: định mức thành phẩm (mã 50, ĐVT 25, ghi chú dòng 255, ghi chú 500)
           "ai_plan"]        # kh-AI1-3: đề xuất kế hoạch AI — `reject_reason` 500, kế hoạch JSON chặn ở service.normalize
#  ↑ usage_profile: duoc-CR-641 (khai ở bao-CR-647): hồ sơ cách làm việc — UiEvent.route_pattern, UsageDaily.first_route 120
#  ↑ work_schedule: duoc-CR-589 (05/10) — Lịch làm việc, `name` 150 / `note` 500
#  ↑ labor_contract: duoc-CR-606 (07/10) — Hợp đồng lao động; khai ở bao-CR-608 khi bài canh đỏ

#  Tên lớp kết thúc bằng các đuôi này là schema TRẢ RA hoặc lọc — không ghi xuống DB.
READ_SUFFIXES = ("Out", "Response", "Read", "Detail", "Summary", "Row", "Filter", "Query", "Result", "Stats")

#  Schema GHI → các model nó ghi vào. Ghép theo TÊN trường chung một phân hệ thì sai (vd `note`
#  đầu phiếu YCMH khác `note` dòng YCMH), nên khai tay. Một trường có ở nhiều model đích thì lấy
#  trần NHỎ NHẤT. Schema ghi MỚI chưa khai ở đây (hay ở NO_TARGET) làm bài đỏ — buộc người thêm quyết.
TARGETS: dict[str, list[str]] = {
    #  Kế hoạch 261207: schema ghi khác tên model.
    "sales_order.ReasonIn": ["SalesOrder"],   # return_note / cancel_reason 500
    #  14/12/2026: phương án dùng tồn kho — ghi chú duyệt / lý do trả lại 500; mỗi chỗ lấy hàng mang mã kho 50.
    "finished_stock.StockPlanApproveIn": ["StockPlan"], "finished_stock.StockPlanReasonIn": ["StockPlan"],
    "finished_stock.StockPlanAllocationIn": ["StockPlanLine"],
    #  10/12/2026: sản xuất ghi nội dung bổ sung và các lần sản xuất theo từng dòng đơn hàng.
    "sales_order.LineProductionNoteIn": ["SalesOrderLine"],
    "sales_order.SalesOrderLineBatchIn": ["SalesOrderLineBatch"],
    "production_order.ReasonIn": ["ProductionOrder"],   # reject_reason / cancel_reason 500
    #  Điều phối sản xuất (10/12/2026): ghi chú hai bước duyệt / lời KD gửi lại (500) trên đơn sản xuất.
    "production_order.DispatchNoteIn": ["ProductionOrder"],   # admin_note / resubmit_note 500
    "production_order.DispatchAssignIn": ["ProductionOrder"],   # manager_note 500
    "production_order.CoordinatorAssignmentIn": ["ProductionCoordinatorAssignment"],   # note 500
    "outsource_order.ProgressIn": ["OutsourceOrder"],   # progress_note 500
    #  Kế hoạch 261207 (trang sản phẩm mẫu MISA): khối ô dùng chung của ProductCreate / ProductUpdate, và hai thân đổi trạng thái.
    "product.ProductInfoFields": ["Product"],   # production_unit 25 (description TEXT, trần 4000 ở schema)
    "product.StatusChangeIn": ["ProductStatusChange"],   # reason 500
    "product.StatusDecisionIn": ["ProductStatusChange"],   # note ghi decision_note 500
    "outsource_order.CancelIn": ["OutsourceOrder"],   # cancel_reason 500
    "outsource_order.PauseIn": ["OutsourceOrder"],   # note (Str255) ghi progress_note 500
    "qc_inspection.StockInIn": ["OutsourceReceipt"],   # warehouse_code 50 → stock_warehouse_code 50
    "survey.LineApproveItem": ["SurveySupplierLine", "SurveyProductLine"],
    "survey.ProductLineIn": ["SurveyProductLine"],
    "survey.SupplierLineIn": ["SurveySupplierLine"],
    **{f"survey.{n}": ["Survey"] for n in ("ProductSurveyCreate", "ProductSurveyUpdate", "SupplierSurveyCreate",
                                             "SupplierSurveyUpdate", "SurveyCreate", "SurveyUpdate", "_HeaderUpdate",
                                             "_SurveyHeader", "RejectIn")},
    "survey_request.ReportDocIn": ["SurveyReportDoc"], "survey_request.ReportDocPatch": ["SurveyReportDoc"],
    #  duoc-CR-611 (07/10): hồ sơ đầu tiên của khối trống — `title` 255 khớp SurveyReportDoc.title
    "survey_request.ReportFirstDocIn": ["SurveyReportDoc"],
    "survey_request.ReportItemIn": ["SurveyReportItem"], "survey_request.ReportPhaseIn": ["SurveyReportPhase"],
    "survey_request.LineStatusIn": ["SurveyRequestLine"], "survey_request.SurveyRequestLineIn": ["SurveyRequestLine"],
    **{f"survey_request.{n}": ["SurveyRequest"] for n in ("SurveyRequestCreate", "SurveyRequestUpdate", "_Header",
                                                          "RejectIn", "TransferDeptIn")},
    **{f"purchase_request.{n}": ["PurchaseRequest"] for n in ("PRCreate", "PRUpdate", "ApproveIn", "AssignIn",
                                                              "ReasonIn", "RejectIn", "TransferDeptIn", "UrgentIn",
                                                              "SupplierClusterIn", "PRAssignSupplierIn")},
    **{f"purchase_request.{n}": ["PurchaseRequestItem"] for n in ("PRItemIn", "AssignItemIn", "ItemStatusIn",
                                                                  "ItemStatusItem", "PRAssignSupplierLineIn")},
    **{f"purchase_request.{n}": ["PurchaseRequestItemOption"] for n in ("PROptionCompleteIn", "PROptionManualIn",
                                                                        "PROptionSupplierIn", "PROptionSurveyIn",
                                                                        "PROptionUpdateIn", "PROptionDetailsIn")},
    "purchase_order.POCostTypeCreate": ["POCostType"], "purchase_order.POCostTypeUpdate": ["POCostType"],
    "purchase_order.POImportCostIn": ["POCost"], "purchase_order.CostLinesFinalizeIn": ["POCost"],
    "purchase_order.CostStageAdvanceIn": ["POCost"], "purchase_order.CostStageReopenIn": ["POCost"],
    "purchase_order.DeliveryIn": ["PODelivery"], "purchase_order.POItemIn": ["POItem"],
    "purchase_order.ItemProgressIn": ["POItem"],
    **{f"purchase_order.{n}": ["PurchaseOrder"] for n in ("POCreate", "POUpdate", "DocumentStatusIn", "RejectIn")},
    "payment_request.LineIn": ["PaymentRequestLine"],
    "payment_request.AdvanceOffsetIn": ["PaymentRequestAdvance"],
    "advance_request.AdvanceLineIn": ["AdvanceRequestLine"],
    "advance_request.AdvanceRequestCreate": ["AdvanceRequest"], "advance_request.AdvanceRequestUpdate": ["AdvanceRequest"],
    "advance_request.ReasonIn": ["AdvanceRequest"], "advance_request.AdvanceOffsetIn": ["PaymentRequestAdvance"],
    "payment_request.PRequestCreate": ["PaymentRequest"], "payment_request.PRequestUpdate": ["PaymentRequest"],
    **{f"supplier.{n}": ["Supplier"] for n in ("SupplierBase", "SupplierCreate", "SupplierUpdate")},
}
#  Đợt 2 — các phân hệ ngoài thu mua (chỉ khai những lớp KHÔNG tự ghép được, xem `_auto_targets`).
def _same(module: str, model: str, *names: str) -> dict[str, list[str]]:
    return {f"{module}.{n}": [model] for n in names}


TARGETS.update({
    #  duoc-CR-784 (25/11/2026): phân hệ giá bao bì nay có HAI model chữ (đầu phiếu + thành phần) nên không còn tự ghép theo "một model".
    #  Mã thành phần (`bottle_code`...) là trường phẳng ghi sang `tab_packaging_bom_part.part_code` (String 50) — độ dài 50 của từng
    #  trường được canh ở `test_dinh_muc_bao_bi_cr784.py::test_schema_dinh_muc_chan_chuoi_dai_hon_cot`.
    **_same("packaging_cost", "PackagingBom", "BomCreate", "BomUpdate", "ImpactRequest"),
    #  QLSX đợt đầu (261128): năm model chữ nên không tự ghép. Giá trị thuộc tính (`ProductAttributeValueIn.value`) là kiểu hỗn hợp
    #  str | số | bool, trần 255 khớp `tab_product_attribute.value_text`, canh ở validator `_limit` của schema.
    **_same("item_master", "ItemCodeType", "ItemCodeTypeCreate", "ItemCodeTypeUpdate"),
    #  261207 (08/12/2026): định mức thành phẩm — đầu (ghi chú 500) và dòng (mã vật tư 50, ĐVT 25, ghi chú 255).
    **_same("finished_bom", "FinishedBom", "FinishedBomIn"),
    **_same("finished_bom", "FinishedBomLine", "FinishedBomLineIn"),
    **_same("item_master", "Attribute", "AttributeCreate", "AttributeUpdate"),
    **_same("item_master", "AttributeOption", "AttributeOptionIn", "AttributeOptionsPut"),
    **_same("item_master", "CodeTypeAttribute", "CodeTypeAttributeIn", "CodeTypeAttributesPut"),
    **_same("item_master", "ProductAttribute", "ProductAttributeValueIn", "ProductAttributesPut", "DuplicateCheckIn"),
    #  30/11: bảng mã NCC gia công; `SupplierItemMapIdsIn` chỉ mang danh sách id (chốt / bỏ chốt) — xem NO_TARGET.
    **_same("item_master", "SupplierItemMap", "SupplierItemMapCreate", "SupplierItemMapUpdate"),
    **_same("employee", "EmployeeWorkHistory", "WorkHistoryIn", "WorkHistoryUpdate"),
    #  duoc-CR-676: ba nhóm ô yêu cầu sửa hồ sơ mượn cột của hồ sơ nhân sự; thân gửi + lý do từ chối ghi vào bảng yêu cầu.
    **_same("employee", "Employee", "PersonalChange", "BankChange", "DocumentsChange"),
    **_same("employee", "EmployeeChangeRequest", "ChangeRequestIn", "RejectIn"),
    **_same("doc_catalog", "DocFolderAccess", "FolderAccessBulkGrantIn", "FolderAccessBulkSubjectIn",
            "FolderAccessGrantIn", "FolderAccessLevelPatchIn", "FolderAccessRevokeIn"),
    **_same("doc_catalog", "DocFolder", "FolderCreate", "FolderUpdate"),
    **_same("work", "WorkGroup", "GroupCreate", "GroupUpdate"),
    **_same("work", "WorkLabelField", "LabelFieldIn", "LabelFieldUpdate"),
    **_same("work", "WorkLabelOption", "LabelOptionIn", "LabelOptionUpdate"),
    **_same("work", "WorkTaskLabel", "LabelIn"),
    **_same("work", "WorkList", "ListCreate", "ListUpdate"),
    **_same("work", "WorkSection", "SectionIn"),
    **_same("work", "WorkTask", "TaskCreate", "TaskUpdate", "TaskLinkIn", "TaskLinkUpdate"),
    **_same("approval", "ApprovalFlow", "FlowIn"),
    **_same("approval", "ApprovalNode", "NodeIn"),
    **_same("approval", "ApprovalSwitch", "SwitchIn"),
    **_same("approval", "ApprovalAction", "ActionIn", "HandoverIn", "ReasonIn", "ReassignIn"),
    **_same("leave", "LeaveHandover", "HandoverItem"),
    **_same("leave", "LeaveBalance", "LeaveBalanceAdjust", "LeaveBalanceAllocate", "LeaveBalanceCloseYear"),
    **_same("leave", "LeaveTypeSeniority", "SeniorityTierBase", "SeniorityTierCreate", "SeniorityTierUpdate"),
    #  duoc-CR-717: chính sách nghỉ phép (code 30 · name 150 · note 500) + phân bổ (note 500)
    **_same("leave", "LeavePolicy", "PolicyCreate", "PolicyUpdate"),
    **_same("leave", "LeavePolicyAssignment", "AssignmentBase", "AssignmentCreate", "AssignmentUpdate",
            "AssignmentBulk"),
    **_same("coffee_point", "CoffeeLedger", "AdjustIn"),
    **_same("coffee_point", "CoffeeMember", "MemberCreate", "MemberUpdate", "CreatePartnerIn"),
    **_same("coffee_point", "CoffeePolicy", "PolicyIn"),
    **_same("coffee_point", "PosOrder", "MatchIn", "ResolveIn", "SelfOrderIn", "SelfOrderItemIn"),
    **_same("document", "DocumentClonePlan", "CloneCreate", "ClonePlanSave", "CloneStatusUpdate"),
    **_same("document", "DocumentLink", "ExcerptCreate", "LinkCreate"),
    **_same("document", "DocumentAccess", "AccessGrant", "AccessRevokeIn"),
    **{f"document.{n}": ["Document", "DocumentRequest"] for n in ("ApproveIn", "RejectIn", "ReviewedIn")},
    **_same("document", "Document", "ManualIssueNumberUpdate"),
    **_same("document", "DocumentVersion", "VersionCreate", "VersionContentUpdate"),
    **_same("document", "DocumentRecipient", "ScopeCreate"),
    **_same("document", "DocumentSignature", "SignIn"),
    **_same("meeting_room", "RoomBookingAttendee", "AttendeeItem"),
    **_same("meeting_room", "RoomBooking", "RoomBookingReschedule"),
    **_same("customs", "CustomsPesticide", "PesticideIn"),
    **_same("customs", "CustomsPesticideUse", "PesticideUseIn"),
    **_same("customs", "CustomsKindKeyword", "KindKeywordCreate", "KindKeywordUpdate"),
    **_same("customs", "CustomsRegulation", "RegulationCreate", "RegulationUpdate"),
    **_same("customs", "CustomsSavedFilter", "SavedFilterCreate", "SavedFilterUpdate"),
    **_same("customs", "CustomsSearchSynonym", "SearchSynonymCreate", "SearchSynonymUpdate"),
    **_same("customs", "CustomsFormulationCode", "FormulationCodeCreate", "FormulationCodeUpdate"),   # duoc-CR-684
    **_same("department", "DepartmentCompany", "DepartmentCompanyReplace"),
    "inventory.AdjustIn": ["Inventory", "InventoryMove"],
    "attachment.RegisterIn": ["StoredFile", "FileLink"],
    **_same("forum", "ForumBoard", "BoardIn"),
    **_same("forum", "ForumPost", "PostIn", "ModerationIn", "PostPatch"),   # PostPatch: bao-CR-707
    **_same("assistant", "AssistantMessage", "AskIn", "HistoryItem"),
    **_same("dossier", "DossierProgress", "ProgressPayload"),
    **_same("role", "Permission", "PermissionItem"),
    **_same("agent_hub", "AgentUserKey", "AiKeyIn"),
    **_same("agent_hub", "AgentMcpKey", "McpKeyIn"),
    #  ai-CR-212: phát / thu hồi khóa AI hộ — `name` 80, `batch_id` 32 (schema chặn 20, chặt hơn cột).
    **_same("agent_hub", "AgentMcpKey", "KeyIssueIn", "KeyRevokeIn"),
    #  ai-CR-140: bản tin theo chủ đề — `sub_code` 40 (schema chặn 20); `question` ghi vào cột `topic` 300.
    **_same("agent_hub", "AgentBriefSub", "BriefTopicIn"),
    **_same("agent_hub", "AgentChatLink", "LinkNotifyIn"),
    **_same("employee", "Employee", "SelfContactUpdate"),
    **_same("user", "User", "NotifyEmailUpdate", "UserProvision"),
    **_same("user", "UserScope", "ScopeUpdate"),
    **_same("employee", "EmployeeWorkHistory", "WorkHistoryIn", "WorkHistoryUpdate"),   # duoc-CR-585
    **_same("employee", "EmployeeConcurrent", "ConcurrentIn", "ConcurrentPatch"),         # duoc-CR-755
    "purchase_request.PROptionDetailsIn": ["PurchaseRequestItemOption"],                 # bao-CR-583
    **_same("work_schedule", "WorkSchedule", "ScheduleCreate", "ScheduleUpdate"),       # duoc-CR-589
    **_same("work_schedule", "WorkScheduleDay", "DayIn"),
    **_same("work_schedule", "WorkScheduleAssignment", "AssignmentCreate", "AssignmentUpdate", "_Fields"),
    #  duoc-CR-761: xếp ca theo ngày — `note` 255 ghi vào `tab_work_shift_day.note`
    **_same("work_schedule", "WorkShiftDay", "ShiftPut", "ShiftBulk", "_ShiftBody"),
    #  duoc-CR-606 (07/10) — Hợp đồng lao động: mẫu Word + chuyển trạng thái (`reason` → `terminate_reason`)
    **_same("labor_contract", "LaborContractTemplate", "TemplateCreateIn", "TemplateUpdate"),
    #  bao-CR-621 Kho skill AI: bộ / skill / phiên bản / tệp / ai được đọc
    **_same("ai_skill", "AiSkillSet", "SkillSetIn", "SkillSetPatch"),
    **_same("ai_skill", "AiSkill", "SkillIn", "SkillPatch"),
    **_same("ai_skill", "AiSkillVersion", "PublishIn"),
    **_same("ai_skill", "AiSkillFile", "SkillFileIn"),
    **_same("ai_skill", "AiSkillAccess", "AccessGrantIn", "AccessSubjectIn", "AccessRevokeIn"),
    **_same("labor_contract", "LaborContract", "TransitionIn"),
    #  duoc-CR-630 — Danh sách biến mẫu HĐLĐ
    **_same("labor_contract", "LaborContractVariable", "VariableCreate", "VariableUpdate"),
    "ai_plan.PlanRejectIn": ["AiPlanProposal"],
    **_same("work", "WorkTaskType", "TaskTypeCreate", "TaskTypeUpdate"),   # duoc-CR-666
    #  duoc-CR-784: báo giá (phân hệ product_price có hai model nên khai tay); định mức bao bì chỉ một model nên tự ghép
    **_same("product_price", "ProductPriceQuote", "QuoteCreate", "QuoteUpdate"),
})

#  Schema ghi không ghi thẳng cột nào (chỉ gói danh sách con / tham số thao tác).
NO_TARGET = {
    "advance_request.SettlementIn",   # chỉ bọc danh sách phần cấn trừ (id phiếu tạm ứng + số tiền)
    #  Kế hoạch 261207 (chuỗi đơn hàng CRM → điều phối sản xuất).
    "sales_order.StockCheckIn",   # 14/12/2026: chỉ đọc — đối chiếu tồn lúc gõ đơn, không ghi gì
    "sales_order.StockCheckLineIn",   # như trên: mã hàng 50 + số lượng để tra
    "sales_order.StockChoiceIn",   # `note` (Str500) ghi `tab_stock_plan.request_note` 500 và sổ vết 500
    "sales_order.StockChoiceLineIn",   # chỉ id dòng + lựa chọn + số lượng
    "sales_order.BulkIdsIn",   # chỉ danh sách id đơn để gửi yêu cầu sản xuất hàng loạt
    "sales_order.SalesOrderLineBatchesIn",   # chỉ bọc danh sách các lần sản xuất của một dòng
    "production_order.ConfirmIn",   # chỉ id NCC gia công
    "production_order.CoordinatorAssignIn",   # chỉ id dòng + id nhân sự điều phối
    "production_order.CoordinatorReassignIn",   # bọc danh sách trên
    "production_order.FlagIn",   # chỉ cờ đã lập đủ lệnh
    "production_order.MaterialRequestItemIn",   # mã 50 + SL: lập YCMH qua PRCreate / PRItemIn (đã canh ở purchase_request)
    "production_order.MaterialRequestIn",   # bọc danh sách trên + ngày cần (Str10 = need_date 10 của YCMH)
    "outsource_order.TransferLineIn",   # mã 50 + SL: lập phiếu kho qua StockDocCreate / StockDocLineIn (đã canh ở stock_doc)
    "outsource_order.TransferIn",   # bọc danh sách trên + mã kho 50 (= from_warehouse_code 50 của phiếu kho)
    "qc_inspection.CriterionIn",   # một tiêu chí Lab, lồng trong cột JSON `criteria` (trần 50 dòng)
    "item_master.SupplierItemMapIdsIn",   # QLSX 261128: danh sách id để chốt / bỏ chốt + `reason` (Field max 500, ghi sổ vết)
    "item_code_request.ReasonIn",   # QLSX 261128 P2: lý do trả lại / hủy (Str500) — ghi `decision_note` 500 và sổ vết 500
    "stock_doc.CancelIn",   # QLSX 261128 P3: lý do hủy phiếu kho (Str500) — ghi `reason` 500 và sổ vết 500
    "stock_doc.ReasonIn",   # QLSX 261128 P3 lát 2: lý do trả lại / từ chối (Str500) — ghi `return_note` / `reason` 500
    "stock_doc.CompanyTransferIn",   # QLSX 261128 P3 lát 2: chỉ mang id công ty chuyển đi, không ghi cột chữ
    "item_code_request.MisaCodeIn",   # QLSX 261128 P2: mã MISA (Str50) — ghi `misa_code` 50 và `tab_product.code` 50
    "packaging_cost.PurgeBody",   # duoc-CR-784 phase 07: chỉ mang cờ `include_edited` (xóa dữ liệu theo lô nhập) — không có cột chữ
    #  duoc-CR-761: khung giờ tròn (số, ràng 0..24 ở schema) + chép tuần (chỉ id người / ngày / cờ ghi đè) — không có cột chữ
    "work_schedule.SegmentIn", "work_schedule.ShiftCopyWeek",
    #  duoc-CR-694: một phần tử của cột JSON `extra_phones` — độ dài (20/50) ràng thẳng ở schema, không có cột chữ riêng
    "employee.PhoneEntry",
    #  duoc-CR-606: chỉ mang id mẫu / nội dung HTML soạn mẫu (lưu vào tệp Word, không vào cột chữ)
    "labor_contract.GenerateIn", "labor_contract.TemplateContentIn",
    "survey.LineApproveIn", "survey.LineApproveCombined", "survey_request.ReportTemplateApplyIn",
    "survey_request.ReportDocBulkDeleteIn",   # duoc-CR-611: chỉ mang danh sách id hồ sơ cần xóa
    "agent_hub.RevokeIn",   # ai-CR-119: ERP báo nhân sự nghỉ qua cổng máy-nói-máy — chỉ mang user_id
    #  agent_hub: chỉ mang cờ / giờ / số (bật tắt bản tin, giờ gửi, số giờ tóm tắt nhóm, phân loại / ngừng ghi nhóm)
    "agent_hub.BriefDailyIn", "agent_hub.BriefToggleIn", "agent_hub.GroupPatchIn", "agent_hub.GroupSummarizeIn",
    #  ai-CR-138: sửa dòng sổ ghi nhớ — ghi vào một ô Text (memory_view), trần 600 ký tự nằm ở schema
    "agent_hub.MemoryLineIn", "agent_hub.MemoryLineEdit",
    #  ai-CR-218: màn đồng ý OAuth — chỉ mang chuỗi ký yêu cầu (đọc lại, không ghi cột) + mức khóa (số)
    "agent_hub.ConsentIn",
    #  ai-CR-221: công tắc bật / tắt khóa MCP — chỉ một cờ bool, ghi cột `disabled_at` (giờ máy chủ, không lấy từ người gọi)
    "agent_hub.McpKeyPatch",
    #  kh-AI1-3: kế hoạch là JSON — mọi ô chữ trong đó có trần ở `ai_plan.service.normalize` (tên 200/500, mô tả 2000,
    #  lý do 300…), schema chỉ chặn kích thước tổng; `title` cột 200 lấy từ bản đã chuẩn hóa
    "ai_plan.PlanEditIn", "ai_plan.PlanApproveIn",
    #  duoc-CR-641 (bao-CR-647): lô sự kiện giao diện — `UiEventBatch` chỉ bọc danh sách; `UiEventError` lồng trong
    #  sự kiện, ghi vào cột không phải String(n), trần 60 / 200 đã đặt ngay ở schema. `UiEventIn` tự ghép UiEvent
    #  (field `route` 120 khớp cột `route_pattern` 120 nhưng khác tên nên bài không so — trần đã có ở schema).
    "usage_profile.UiEventBatch", "usage_profile.UiEventError",
    "survey_request.ReportInitIn",   # duoc-CR-614: chỉ mang mã mẫu báo cáo (số)
    #  chỉ mang id / thứ tự / lệnh di chuyển — không ghi cột chữ nào
    "doc_catalog.DocumentFolderSetIn", "doc_catalog.FolderLinkIn", "doc_catalog.FolderUnlinkIn",
    "doc_catalog.FolderMoveIn", "doc_catalog.FolderReorderIn", "doc_catalog.FolderReorderItem",
    "work.SectionMove", "work.TaskMove", "work.AssigneesIn", "work.MemberIn", "work.TransferIn",
    "approval.ReorderIn", "coffee_point.ResetExecuteIn", "coffee_point.SyncRunIn",
    "document.PreviewApprovalIn", "attachment.ReorderIn", "forum.ReactionIn", "assistant.ConfirmUpdateIn",
    "role.RoleOrder", "employee.EmployeeContactsIn",
    "employee.EmployeeFamiliesIn", "employee.SelfContactsIn", "user.ActiveUpdate", "user.RoleAssign",
    #  mật khẩu: không lưu nguyên văn (băm) — độ dài kiểm riêng ở luật mật khẩu
    "employee.SetPasswordIn", "user.PasswordReset",
    #  duoc-CR-666/667: điểm kết quả (số); sửa bình luận ghi bảng của phân hệ `comment` (trần 5000 ở schema)
    "work.TaskOutcomeIn", "work.CommentEdit",
    "employee.PositionRolesUpdate",   # duoc-CR-653: chỉ mang danh sách id vai trò
    "employee._GroupBase",   # duoc-CR-676: lớp gốc trừu tượng của ba nhóm ô, tự nó không ghi cột nào
    #  ghi vào bảng không có cột chữ, hoặc vào cột JSON của bảng cha
    "doc_catalog.DocTypeLinkRuleBase", "doc_catalog.DocTypeLinkRuleCreate", "doc_catalog.DocTypeLinkRuleUpdate",
    "leave.LeaveLineItem", "dossier.DossierFieldDef",
    #  duoc-CR-715: hạn mức theo nhóm chỉ mang mã nhóm + số ngày (bảng không có cột chữ)
    "leave.QuotaRuleItem", "leave.QuotaRuleReplace",
    #  duoc-CR-717: dòng của gói chính sách (mã loại + số ngày) và xem trước phân bổ (chỉ đọc, không ghi bảng nào)
    "leave.PolicyLineItem", "leave.PolicyLinesReplace", "leave.AssignmentPreview",
    #  duoc-CR-683: ước lượng số ngày theo nhiều khoảng — chỉ đọc, không ghi bảng nào
    "leave.LeaveEstimateIn", "leave.LeavePeriodItem",
    #  ghi `issue_code` của Công ty / Phòng ban (phân hệ khác) — xem bài kiểm riêng của văn thư
    "doc_catalog.IssueCodeUpdate",
}

#  Phân hệ cố ý không quét: tên → lý do.
SKIPPED_MODULES: dict[str, str] = {}

#  Ngoại lệ có chủ đích: "phân hệ.Lớp.trường" → lý do.
ALLOWED: dict[str, str] = {}


def _models(module: str) -> dict:
    prefix = f"app.modules.{module}."
    return {m.class_.__name__: m.class_ for m in Base.registry.mappers if m.class_.__module__.startswith(prefix)}


def _limit(models: list, field: str) -> int | None:
    lengths = [m.__table__.c[field].type.length for m in models
               if field in m.__table__.c and isinstance(m.__table__.c[field].type, String)
               and m.__table__.c[field].type.length]
    return min(lengths) if lengths else None


def _write_schemas(module: str):
    pkg = importlib.import_module(f"app.modules.{module}")
    seen = set()
    for info in pkgutil.iter_modules(pkg.__path__):
        mod = importlib.import_module(f"app.modules.{module}.{info.name}")
        for name, cls in inspect.getmembers(mod, inspect.isclass):
            if (issubclass(cls, BaseModel) and cls is not BaseModel and cls.__module__ == mod.__name__
                    and not name.endswith(READ_SUFFIXES) and cls not in seen):
                seen.add(cls)
                yield cls


_SCHEMA_SUFFIXES = ("Create", "Update", "Base", "Input", "Patch", "In")


def _auto_targets(module: str, cls_name: str, models: dict) -> list[str] | None:
    """Ghép tự động khi CHẮC: phân hệ một model, hoặc tên schema bỏ đuôi trùng đúng tên model."""
    if len(models) == 1:
        return list(models)
    stem = cls_name.lstrip("_")
    for suffix in _SCHEMA_SUFFIXES:
        if stem.endswith(suffix) and len(stem) > len(suffix):
            stem = stem[: -len(suffix)]
            break
    return [stem] if stem in models else None


def _holes() -> tuple[list[str], list[str]]:
    holes, unmapped = [], []
    for module in MODULES:
        models = {n: m for n, m in _models(module).items()
                  if any(isinstance(c.type, String) and c.type.length for c in m.__table__.columns)}
        for cls in _write_schemas(module):
            key = f"{module}.{cls.__name__}"
            if key in NO_TARGET:
                continue
            names = TARGETS.get(key) or _auto_targets(module, cls.__name__, models)
            if not names:
                unmapped.append(key)
                continue
            targets = [models[n] for n in names if n in models]
            for field, info in cls.model_fields.items():
                limit = _limit(targets, field)
                if not limit or "str" not in repr(info.annotation) or f"{key}.{field}" in ALLOWED:
                    continue
                try:
                    cls.model_validate({field: "x" * (limit + 1)})
                    caught = False
                except ValidationError as exc:
                    caught = any(e["type"] == "string_too_long" and e["loc"][:1] == (field,)
                                 for e in exc.errors())
                if not caught:
                    holes.append(f"{key}.{field} (cột String({limit}))")
    return holes, unmapped


def test_every_write_schema_is_mapped_to_its_table():
    _, unmapped = _holes()
    assert not unmapped, "schema ghi chưa khai bảng đích trong TARGETS / NO_TARGET: " + ", ".join(unmapped)


def test_every_write_schema_caps_string_columns():
    holes, _ = _holes()
    assert not holes, f"{len(holes)} ô chữ chưa chặn độ dài ở schema:\n  " + "\n  ".join(holes)


@pytest.mark.parametrize("module", MODULES)
def test_module_has_string_columns(module):
    """Canh chính bài canh: đổi tên phân hệ / dời model mà bài quét ra rỗng thì xanh giả."""
    assert any(_limit([m], c.name) for m in _models(module).values() for c in m.__table__.columns)


def test_every_module_with_string_columns_is_covered():
    """Phân hệ mới có cột String(n) mà quên thêm vào MODULES thì bài canh không quét tới nó."""
    import app.modules as modules_pkg
    missing = []
    for info in pkgutil.iter_modules(modules_pkg.__path__):
        has_string = any(isinstance(c.type, String) and c.type.length
                         for m in _models(info.name).values() for c in m.__table__.columns)
        has_schema = has_string and any(True for _ in _write_schemas(info.name))
        if has_schema and info.name not in MODULES and info.name not in SKIPPED_MODULES:
            missing.append(info.name)
    assert not missing, "phân hệ có cột String(n) + schema ghi nhưng chưa nằm trong MODULES: " + ", ".join(missing)
