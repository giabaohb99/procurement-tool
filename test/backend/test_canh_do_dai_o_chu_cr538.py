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
           "vpn",            # duoc-CR-805: bản gương VPN webvpn — đường ghi duy nhất là gạt công tắc (chỉ id + cờ)
           "vpn_app",        # duoc-CR-805 (08/12): ERP trả lời app nhân viên VPN — ghi máy / phiên app, Quên mật khẩu
           "product_attribute",   # duoc-CR-811: tính chất của mã — `name` / `label` 100 (tên `code` do máy sinh, không nhận từ người dùng)
           "legal_name",     # duoc-CR-812: pháp lý sản phẩm — tên 255, hoạt chất / ghi chú 500, bên / giấy tờ 100..255, danh sách bên 50 / phạm vi 200
           "bom",            # duoc-CR-814: định mức sản phẩm — mã 64, ghi chú đầu phiếu 500, mô tả / ghi chú dòng 255, tối đa 200 dòng
           "product_supplier_code",   # duoc-CR-815: cặp mã nhà cung cấp — mã bên họ 100, tên bên họ 255, ghi chú 500 (ghi chú ngưng 200), duyệt tối đa 500 id
           "stock",          # bao-CR-810: phiếu kho của Kho sản xuất — đầu phiếu và dòng phiếu, trần 30..500
           "goods_receipt",  # bao-CR-810: màn thủ kho nhận hàng theo ĐMH — ghi lần giao của ĐMH và dòng chờ của sổ kho
           "processor_check",   # bao-CR-818: giấy phép nơi gia công — tên / nơi cấp / ghi chú gia hạn 255, số giấy 100, ghi chú 500 (một model, tự ghép)
           "production",     # Yêu cầu / Đơn hàng sản xuất — ghi chú 500, mã tham chiếu 50..100, lý do 500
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
    #  duoc-CR-812: pháp lý sản phẩm — mỗi schema ghi một bảng trong năm bảng `tab_legal_*`.
    **{f"legal_name.{n}": ["LegalName"] for n in ("LegalNameCreate", "LegalNameUpdate")},
    **{f"legal_name.{n}": ["LegalRecord"] for n in ("LegalRecordCreate", "LegalRecordUpdate")},
    "legal_name.PartyItem": ["LegalRecordParty"],
    "legal_name.ScopeItem": ["LegalRecordScope"],
    **{f"legal_name.{n}": ["LegalDocument"] for n in ("_DocumentBase", "LegalDocumentCreate", "LegalDocumentUpdate")},
    #  duoc-CR-814: định mức sản phẩm — đầu phiếu ghi `tab_bom` (mã 64, ghi chú 500; lý do hết hiệu lực chép vào đầu `note` rồi cắt 500),
    #  dòng ghi `tab_bom_line` (mô tả, ghi chú 255). `BomCreate` của `packaging_cost` là lớp khác, khai ở `_same` bên dưới.
    **{f"bom.{n}": ["Bom"] for n in ("BomCreate", "BomUpdate", "BomRetire")},
    #  duoc-CR-815: cặp mã nhà cung cấp — ba schema ghi cùng một bảng `tab_product_supplier_code`.
    **{f"product_supplier_code.{n}": ["ProductSupplierCode"] for n in ("PairCreate", "PairUpdate", "PairStop")},
    "bom.BomLineItem": ["BomLine"],
    **{f"bom.{n}": ["WasteSet"] for n in ("WasteSetCreate", "WasteSetUpdate")},   # duoc-CR-924: tên bộ hao hụt 100, tên khoản 60
    "bom.WasteSetItemSave": ["WasteSetItem"],
    **{f"bom.{n}": ["BomWasteItem"] for n in ("BomWasteItemSave", "BomWasteItemAdd", "BomWasteItemUpdate")},
    #  bao-CR-810: phiếu kho — đầu phiếu ghi `tab_stock_doc`, dòng ghi `tab_stock_doc_line`.
    **{f"stock.{n}": ["StockDoc"] for n in ("StockDocCreate", "StockDocUpdate", "_StockDocText")},
    "stock.StockDocLineIn": ["StockDocLine"],
    #  bao-CR-810 phần A: ghi nhận nội bộ (D15) và nhận phiếu chuyển lập phiếu kho; kho vật lý / kho con ghi `tab_warehouse` của
    #  phân hệ catalog; *Lần nhận mới* ghi lần giao của ĐMH. Tên có dấu chấm là model của phân hệ khác (`_target_model`).
    "stock.InternalMoveIn": ["StockDoc"], "stock.TransitReceiveIn": ["StockDoc"], "stock.ScrapDraftIn": ["StockDoc"],
    "stock.InternalMoveLineIn": ["StockDocLine"], "stock.TransitReceiveLineIn": ["StockDocLine"],
    "stock.ScrapDraftLineIn": ["StockDocLine"], "stock.ConfirmLineIn": ["StockDocLine"],
    **{f"stock.{n}": ["catalog.Warehouse"] for n in ("_SiteContact", "SiteCreate", "SiteUpdate", "SiteSubIn", "SubCreate",
                                                      "SubUpdate")},
    "stock.NewDeliveryIn": ["purchase_order.PODelivery"],
    #  bao-CR-810 cụm lô (08 mục 4): tạo, sửa lô ghi `tab_stock_lot`.
    "stock.LotCreateIn": ["StockLot"], "stock.LotPatchIn": ["StockLot"],
    #  bao-CR-810 (3c4fe1410, 21/12): màn Loại nhập xuất sửa tên (100), mô tả (255), hai ngăn, cờ của `tab_stock_reason`.
    "stock.ReasonPatchIn": ["StockReason"],
    #  bao-CR-810 (d588eab17, 21/12): thân `POST /api/products` (mã chuẩn hóa, trần 50 tính sau khi bỏ khoảng trắng) ghi `tab_product`.
    "product.ProductCreateRequest": ["Product"],
    "product_attribute.AttributeTemplateSave": ["AttributeTemplate"],   # duoc-CR-890
    "product_attribute.AttributeSectionSave": ["AttributeSection"],   # duoc-CR-895
    #  bao-CR-810: số gốc của ba ô nhận hàng (so với số đang lưu của lần giao); gán thủ kho cho kho.
    "purchase_order.DeliveryBase": ["PODelivery"],
    "catalog.KeeperIn": ["WarehouseKeeper"],
    #  bao-CR-810: màn thủ kho ghi lần nhận vào lần giao của ĐMH; lý do hủy / bỏ qua ghi `note` 255 của dòng chờ sổ kho
    #  (`stock.PoReceiptDelta`, service cắt 255) và ghi chú phiếu hủy (500).
    "goods_receipt.ReceiptIn": ["purchase_order.PODelivery"],
    "goods_receipt.DeliveryPatch": ["purchase_order.PODelivery"],
    "goods_receipt.ReasonIn": ["stock.PoReceiptDelta"],
    #  bao-CR-810 lô cụm B (08 mục 5): lô của lần nhận ghi `tab_stock_lot`; dòng sửa số từng lô chỉ mang id và số.
    "goods_receipt.ReceiptLotIn": ["stock.StockLot"],
    #  duoc-CR-805 (08/12): app nhân viên VPN ghi danh máy (`tab_vpn_device`) và báo mở app (`tab_vpn_app_session`).
    "vpn_app.DeviceRegisterBody": ["VpnDevice"],
    "vpn_app.AppSessionStartBody": ["VpnAppSession"],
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
    "payment_request.PRequestCreate": ["PaymentRequest"], "payment_request.PRequestUpdate": ["PaymentRequest"],
    **{f"supplier.{n}": ["Supplier"] for n in ("SupplierBase", "SupplierCreate", "SupplierUpdate")},
}
#  Đợt 2 — các phân hệ ngoài thu mua (chỉ khai những lớp KHÔNG tự ghép được, xem `_auto_targets`).
def _same(module: str, model: str, *names: str) -> dict[str, list[str]]:
    return {f"{module}.{n}": [model] for n in names}


TARGETS.update({
    #  Yêu cầu sản xuất (hop-dong-api.md mục 5.5): đầu ghi `tab_production_request`, dòng ghi `tab_production_request_line`;
    #  lý do hủy ghi `decision_reason` (500).
    **_same("production", "ProductionRequest", "RequestIn", "ReasonIn"),
    **_same("production", "ProductionRequestLine", "RequestLineIn"),
    #  Đơn hàng sản xuất (mục 6): đầu ghi `tab_production_order` (ghi chú 500, ghi chú đổi kế hoạch 1000, lý do trạng thái và
    #  lý do đóng 500), dòng ghi `tab_production_order_line` (ghi chú 500).
    **_same("production", "ProductionOrder", "OrderIn", "OrderPatchIn", "OrderStatusIn", "OrderCloseIn"),
    **_same("production", "ProductionOrderLine", "OrderLineIn", "OrderLinePatchIn", "OrderLineChecksIn"),
    #  Lần nhập kho của dòng đơn (mục 7.2): ghi `tab_production_receipt`; bộ bọc chỉ mang danh sách và số.
    **_same("production", "ProductionReceipt", "ReceiptFields", "ReceiptUpdateIn"),
    #  duoc-CR-784 (25/11/2026): phân hệ giá bao bì nay có HAI model chữ (đầu phiếu + thành phần) nên không còn tự ghép theo "một model".
    #  Mã thành phần (`bottle_code`...) là trường phẳng ghi sang `tab_packaging_bom_part.part_code` (String 50) — độ dài 50 của từng
    #  trường được canh ở `test_dinh_muc_bao_bi_cr784.py::test_schema_dinh_muc_chan_chuoi_dai_hon_cot`.
    **_same("packaging_cost", "PackagingBom", "BomCreate", "BomUpdate", "ImpactRequest"),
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
    "bom.BomWasteCopyRequest", "bom.BomWasteSetRequest", "bom.BomWasteRemoveRequest",   # duoc-CR-924: chỉ mang id
    "bom.BomLabelItem", "bom.BomLabelsFix",   # duoc-CR-937: sửa nhãn, chỉ mang id dòng và id mã nhãn
    #  Đơn hàng sản xuất: ba ngày mốc và danh sách id dòng khi tách đơn, không có cột chữ.
    "production.OrderDatesIn", "production.OrderSplitIn",
    #  Khung ghi bộ phận: `values` là JSON (chữ trần 500 kiểm ở service theo kiểu ô); lời duyệt ghi vào bộ máy duyệt.
    "production.DeptRowIn", "production.DeptSaveIn", "production.DeptApproveIn",
    "production.ReceiptBatchIn",
    "production.PriceIn",   # chỉ một ô số
    "production.FreshIn",   # plan điều 61 L25: chỉ mang `content_version` của Gửi duyệt
    "production.DeptReadyDateRowIn", "production.DeptReadyDatesIn",   # plan điều 61: chỉ id dòng và hai ngày
    #  bao-CR-810 màn Mã chưa có đơn vị (`stock/unit_suggest_controller.py`): chỉ mang id mã và id đơn vị (tối đa 500 dòng ở schema).
    "stock.ApplyIn", "stock.ApplyItem",
    #  bao-CR-810 phần A: lớp TRẢ RA của các màn kho (`stock/warehouse_schema.py`), tên không theo đuôi READ_SUFFIXES; không ghi bảng.
    *(f"stock.{n}" for n in ("DocRef", "ItemKpi", "ItemMove", "ItemPeriod", "ItemProduct", "ItemPurchaseOrder", "LookupKpi",
                             "ProductCols", "SerialRanges", "SiteKpi", "SiteRef", "SubQty", "TotalKpi", "TransitLine")),
    #  duoc-CR-815: duyệt cặp mã chỉ mang danh sách id (1 đến 500 ở schema), không có cột chữ. Ghi chú ngưng (`PairStop.note`, 200) ghép vào `note` 500 ở service.
    "product_supplier_code.PairApprove",
    #  duoc-CR-814: bộ dòng chỉ bọc danh sách (tối đa 200 ở schema); yêu cầu bung chỉ mang số (lượng, số tầng, id thương hiệu).
    "bom.BomLinesSave",
    "bom.BomExplodeRequest",
    "bom.BomMaterialRequest",   # duoc-CR-924: tính vật tư, chỉ mang số lượng
    #  duoc-CR-812: bộ bên / phạm vi chỉ bọc danh sách (tối đa 50 / 200 ở schema); gắn tên cho mã chỉ mang id (tối đa 500).
    "legal_name.PartiesSet",
    "legal_name.ScopesSet",
    "legal_name.ProductLegalNameLink",
    "legal_name.LegalCheckRequest",       # chỉ id mã (tối đa 200) + id công ty / nơi làm + cờ detail; kiểm pháp lý không ghi bảng nào
    #  duoc-CR-809: đổi trạng thái mã sản phẩm — ba số thuộc bộ mã + `note` (Str500) chỉ ghép vào `tab_audit_log.message`, không vào cột chữ nào.
    "product.ProductStatusChange",
    #  duoc-CR-909: thao tác hàng loạt — danh sách id (tối đa 500), số trạng thái và `note` (Str500) chỉ ghép vào nhật ký như trên.
    "product.ProductBulkIds", "product.ProductBulkStatusChange",
    #  duoc-CR-811: bộ ô theo phân loại chỉ mang danh sách id tính chất (tối đa 100 ở schema), không có cột chữ.
    "product_attribute.GroupAttributeSet",
    #  duoc-CR-811 (đợt B): giá trị tính chất của mã. `value` là trường đa hình (chữ / số / có-không) nên không trùng tên cột
    #  `value_text`; trần 500 ký tự chữ nằm trong `AttributeValueInput._check_shape` (bài `test_schema_limits_text_and_list_size`).
    "product_attribute.AttributeValueInput",
    "product_attribute.AttributeValuesPatch",
    #  duoc-CR-886: gộp lựa chọn chỉ mang id.
    "product_attribute.AttributeOptionMerge",
    "product_attribute.AttributeSectionOrder",   # duoc-CR-895: chỉ mang danh sách id nhóm
    "product_attribute.AttributeTemplateItem",   # duoc-CR-890: ô của mẫu nằm trong cột JSON, chữ có trần 500 như giá trị của mã
    #  bao-CR-810: xác nhận phiếu kho chỉ mang cờ đã đọc cảnh báo; hủy phiếu mang lý do (255) ghi vào ghi chú của phiếu hủy,
    #  cắt ở 500 trong `posting_service._cancel_once`.
    "stock.StockDocConfirm",
    "stock.StockDocCancel",
    #  bao-CR-810 (9813a416f, 16/12): hỏi máy xếp kho con cho phiếu nhập đang lập; chỉ đọc, mang id và số bộ mã, không ghi bảng.
    "stock.ReceiptRouteIn", "stock.ReceiptRouteLineIn",
    #  bao-CR-810 (18d215ec3, 17/12): lớp TRẢ RA tổng tồn theo đơn vị (tên không theo đuôi READ_SUFFIXES).
    "stock.UnitTotal",
    #  bao-CR-810 seri: hộp nhập seri chỉ hỏi tách chữ / sinh dải, không ghi bảng nào (trần chữ dán 200 KB ở schema).
    "stock.SerialParseIn",
    #  duoc-CR-805: gạt công tắc quyền kết nối — chỉ mang id người, id máy chủ, cờ bật / tắt; không có cột chữ.
    "vpn.VpnAccessToggle",
    #  duoc-CR-805: thao tác quản trị VPN — KHÔNG ghi bảng ERP nào, chỉ gửi lệnh sang webvpn (bản gương đổi theo qua
    #  cửa nhận). Trần độ dài khai theo cột webvpn (tên / địa chỉ / mô tả 255, nhãn tên miền 63, IP 45, lý do chặn 255).
    "vpn.BlockIpBody",
    "vpn.DomainBody",
    "vpn.ServerCreateBody",
    "vpn.ServerUpdateBody",
    #  duoc-CR-805: cấp / thu quyền hàng loạt (id + cờ), đổi tên thiết bị NetBird (lệnh peer.rename sang webvpn), cấp tài
    #  khoản app VPN (chỉ mang id nhân sự) — không ghi cột chữ nào của bảng ERP, webvpn giữ luật độ dài của nó.
    "vpn.VpnAccessBulk",
    "vpn.PeerRenameBody",
    "vpn.AccountCreateBody",
    #  duoc-CR-805 (08/12): app nhân viên VPN gọi thẳng ERP. Đăng nhập / Quên mật khẩu chỉ mang định danh, mật khẩu, mã
    #  OTP, phiên đặt lại (không ghi cột chữ — mật khẩu thành mã băm); nối máy chủ chỉ mang id; phát hành bản app ghi lên
    #  R2, không vào bảng. Hai schema có ghi chữ khai ở TARGETS bên dưới.
    "vpn_app.LoginBody", "vpn_app.ForgotVerifyBody", "vpn_app.ForgotOtpBody", "vpn_app.ForgotResetBody",
    "vpn_app.SessionConnectBody", "vpn_app.AppSessionEndBody", "vpn_app.ReleaseMeta",
    #  bao-CR-794 / duoc-CR-797 (sửa giá ĐMH sau duyệt), khai muộn 30/11 khi bài canh đỏ: dòng chỉ mang id + số (giá, SL, VAT);
    #  `PriceAdjustIn.reason` không vào cột chữ nào của ĐMH, chỉ ghép vào `tab_audit_log.message` (Text, không trần)
    "purchase_order.PriceAdjustIn", "purchase_order.PriceAdjustLineIn",
    "purchase_order.RepriceIn", "purchase_order.RepriceLineIn",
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
    "approval.ReorderIn", "approval.StageModeIn", "coffee_point.ResetExecuteIn", "coffee_point.SyncRunIn",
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


def _target_model(models: dict, name: str):
    """Model đích: tên trần là model của chính phân hệ; `phân_hệ.Lớp` là model của phân hệ khác (schema ghi chéo phân hệ)."""
    if "." in name:
        module, cls_name = name.split(".", 1)
        return _models(module).get(cls_name)
    return models.get(name)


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
            targets = [m for m in (_target_model(models, n) for n in names) if m is not None]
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
