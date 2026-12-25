"""Trục ĐỌC của Trợ lý AI: tool nào cũng phải lọc phạm vi trước khi đưa dữ liệu cho model.

Đây là nửa còn lại của hàng rào bắt đầu ở `test_assistant_chi_co_quyen_xem.py` (trục GHI),
và là nửa **nguy hiểm hơn**: một tool tóm tắt viết vội bằng `db.get(Model, id)` là moi được
chứng từ của phòng khác **qua miệng trợ lý**, không để lại dấu gì trên màn hình — không
403, không log đỏ, không ai biết.

⚠️ **Vì sao KHÔNG quét mã tĩnh.** Cách rẻ là đọc `inspect.getsource(handler)` rồi tìm chữ
`apply_scope`. Đã thử: sai nhiều tới mức vô dụng. `procurement_doc_read` gọi
`ctx.can(entity)` với entity là BIẾN, và lọc phạm vi nằm dưới helper `_fetch_scoped` ở tệp
khác — quét nguồn của riêng handler thì thấy "không có gì", kết luận ngược hẳn sự thật.
Nên bộ này kiểm **hành vi**: dựng hai chủ sở hữu rồi hỏi xem dữ liệu người kia có lọt ra
không.

Hai tầng:
- **Tầng 1 — phân loại bắt buộc.** Mọi tool phải nằm trong đúng một bảng dưới đây. Thêm
  tool mà quên khai là ĐỎ (bài học B-07), không im lặng lọt.
- **Tầng 2 — ca rò rỉ thật.** Với tool đọc chứng từ mà dựng được dữ liệu rẻ, chạy dưới
  phạm vi `own` và khẳng định chuỗi bí mật của người khác KHÔNG xuất hiện.
"""
import pytest

from app.core.config import settings
from app.modules.assistant import tools as T
from app.modules.purchase_request.model import PurchaseRequest
from app.modules.ticket.model import Ticket
from app.modules.user.model import User

from test_assistant_chi_co_quyen_xem import TOOL_GHI

#  HAI mồi, không phải một — chuỗi hiếm để `in`/`not in` khỏi khớp nhầm chữ nghiệp vụ.
#
#  ⚠️ Tách đôi vì hai thứ này có luật khác nhau. Tool trả về MÃ phiếu mà người dùng vừa
#  gõ vào là chuyện bình thường (câu "không tìm thấy 'YCMH-xxx'" phải nhắc lại mã, không
#  thì người đọc chẳng biết hệ thống đang nói về phiếu nào) — nên `MOI_MA` chỉ dùng cho
#  ca DANH SÁCH, nơi mã người khác lọt ra là rò thật. Còn `MOI_NOI_DUNG` thì tuyệt đối
#  không được xuất hiện ở bất kỳ đâu: người hỏi chưa từng gõ nó, thấy nó nghĩa là dữ liệu
#  phiếu đã đi ra.
MOI_MA = "ZZMAPHONGKHAC"
MOI_NOI_DUNG = "ZZNOIDUNGPHONGKHAC"


# ── Tầng 1: phân loại bắt buộc ──────────────────────────────────────────────────────────

#  Đọc BẢN GHI NGHIỆP VỤ gắn chủ sở hữu → BẮT BUỘC lọc phạm vi (`apply_scope` /
#  `get_scoped` / chốt per-record của phân hệ).
TOOL_CHUNG_TU = {
    "procurement_doc_read": "purchase_request",
    "my_procurement_requests": "purchase_request",
    "my_requests_status": "purchase_request",
    "pending_procurement_approvals": "purchase_request",
    "recent_purchase_orders": "purchase_order",
    "my_approval_tasks": "approval_flow",
    "document_read": "document",
    "document_search": "document",
    "my_documents": "document",
    "payable_lookup": "payable",
    "payment_request_read": "payment_request",
    "employee_lookup": "employee",
    "my_leave_summary": "leave_request",
    "my_tickets": "ticket",
    #  ai-CR-140: việc Dự án mình PHỤ TRÁCH trong các dự án mình thấy (visible_list_ids).
    "my_work_tasks": "work_task",
    #  duoc-CR-763: dự án / nhóm dự án mình tham gia — đúng visible_list_ids của màn Dự án (tư cách thành viên).
    "my_projects": "work_task",
    #  bao-CR-740: dòng ĐMH còn thiếu + lần giao của một NCC — apply_scope(PurchaseOrder, 'purchase_order', read).
    "po_open_lines": "purchase_order",
    #  duoc-CR-757: phép + ngày đã nghỉ của nhân sự khác — employee ∩ leave_balance (apply_scope / scope_condition).
    "employee_leave_summary": "leave_balance",
    #  duoc-CR-761: ca theo ngày của nhân sự khác — apply_scope(Employee, 'employee') như màn Xem lịch.
    "employee_work_shifts": "employee",
    #  duoc-CR-784: giá bao bì — sổ giá lọc theo PHÁP NHÂN (scope_condition(ProductPriceLedger, <khóa của màn>) qua
    #  last_prices_controller.view_scope, đúng hàm của màn web); định mức / báo giá / ngưỡng là danh mục dùng chung.
    #  bao-CR-792: mỗi công cụ một khóa theo màn (tra giá kèm n lần mua gần nhất cần thêm packaging_last_price).
    "packaging_price_impact": "packaging_impact",
    "packaging_price_lookup": "packaging_price_list",
    "packaging_product_cost": "packaging_product_summary",
}

#  DANH MỤC / THỐNG KÊ dùng chung toàn công ty: không có cột chủ sở hữu để lọc, phạm vi
#  của chúng là "có khóa entity hay không" (+ cắt cột NCC khi thiếu `supplier.read`).
TOOL_DANH_MUC = {
    "product_search": "danh mục hàng hóa",
    "supplier_search": "danh mục NCC",
    "contract_list_by_expiry": "hợp đồng NCC — dùng chung",
    "contract_count_by_status": "đếm hợp đồng — dùng chung",
    "supplier_contracts": "hợp đồng của một NCC",
    "product_best_price": "giá tốt nhất — tổng hợp lịch sử mua",
    "product_purchase_history": "lịch sử mua một mã hàng",
    "suppliers_for_product": "NCC từng bán một mã hàng",
    "recent_purchases": "lần mua gần nhất toàn hệ",
    "top_suppliers_by_purchase": "xếp hạng NCC theo giá trị mua",
    "purchase_report": "báo cáo tổng quan mua hàng",
    "analytics_query": "thống kê mua hàng tùy biến",
    #  bao-CR-470 — dữ liệu thị trường BÊN NGOÀI (tờ khai hải quan), `customs_price` khai PUBLIC:
    #  không có chủ sở hữu để lọc, phạm vi là "có khóa customs_price.read hay không".
    "customs_price_stats": "giá hải quan theo kỳ — dữ liệu thị trường bên ngoài",
    "customs_buy_timing": "thời điểm mua theo giá hải quan — như trên",
    #  bao-CR-481 — cùng nguồn, cùng khóa customs_price.read.
    "customs_market": "nhà nhập khẩu / đối tác / xuất xứ theo tờ khai — như trên",
    "customs_legal_check": "danh mục pháp lý hóa chất + biểu thuế — danh mục dùng chung",
    #  ai-CR-078 — tên phòng ban / pháp nhân / chức vụ (+ NCC khi có supplier.read); số phiếu theo tên phòng chỉ khi có
    #  quyền xem loại phiếu đó; không trả nội dung phiếu nào.
    "glossary_lookup": "dò nghĩa từ nội bộ trong danh mục dùng chung",
    #  ai-CR-173/174 (phase 23.4/23.5): nguồn web công khai không có chủ sở hữu; phần ERP đi lại đúng các hàm
    #  lịch sử giá ở trên (product/supplier.read); giao hàng và hợp đồng của scorecard có apply_scope theo người hỏi.
    "market_price_search": "giá + link sản phẩm trên web công khai, kèm giá mua gần nhất theo mã hàng",
    "supplier_scorecard": "chấm điểm NCC từ lịch sử mua (+ ĐMH / hợp đồng đã gác phạm vi)",
    #  ai-CR-208 — gọi THẲNG hàm route /summary của 13 báo cáo (apply_scope nằm trong route) sau khi qua
    #  can_view_report + dependency quyền vai trò của route; ca từ chối ở test_assistant_report_summary_cr208.py.
    "report_summary": "13 báo cáo gom sẵn của phân hệ Báo cáo",
    #  ai-CR-210 — sổ bộ dữ liệu: payable / payment_request qua apply_scope; purchase là bảng lịch sử giá (product.read).
    "dataset_query": "tổng hợp trên bộ dữ liệu khai sẵn (mua hàng, công nợ, YCTT)",
    #  ai-CR-211 — danh sách qua đúng hàm route của màn web (require + apply_scope), chi tiết qua bộ đọc đã lọc phạm vi.
    "erp_read": "đọc danh sách / chi tiết chứng từ và danh mục theo danh sách trắng",
    #  ai-CR-220 (K7) — cẩm nang công ty trong Kho skill; chỉ tập `access_service.visible_skills` của người hỏi.
    "list_skills": "danh mục cẩm nang (skill) người hỏi được đọc",
    "read_skill": "nội dung một cẩm nang người hỏi được đọc",
    "read_skill_file": "tệp đính kèm của một cẩm nang người hỏi được đọc",
    #  kh-AI1-2 — số năng lực TỔNG HỢP từ tab_work_cycle + tải đang ôm; gác bằng khóa báo cáo 16, không khóa thì chỉ
    #  trưởng phòng được THỨ TỰ gợi ý trong phòng mình + phòng con (ca thật ở test_assistant_nang_luc_doi_kh_ai1_2.py).
    "team_capacity": "gợi ý người giao việc — khóa báo cáo 16 hoặc trưởng phòng (phòng mình + phòng con)",
    "task_type_stats": "thống kê tốc độ theo loại việc — chỉ khóa báo cáo 16",
    #  bao-CR-703 — sổ việc chạy ngầm của HỆ THỐNG (không phải dữ liệu người dùng), gác setting.read (quản trị).
    "background_jobs": "sổ việc chạy ngầm — chỉ người có setting.read",
    #  kh-AI1-3 — gói team_capacity + task_type_stats (giữ nguyên cửa gác của hai tool đó) + danh mục loại việc + đề xuất
    #  kế hoạch CỦA CHÍNH người hỏi (lọc cứng owner_user_id).
    "plan_context": "bối cảnh lập kế hoạch — work_task.create + cửa gác của team_capacity / task_type_stats",
    #  kh-AI2-3 — cùng bộ đọc erp_read: route danh sách / chi tiết của màn web (require + apply_scope); diễn đàn mở cho
    #  mọi người đăng nhập, route tự lọc theo đối tượng xem bài.
    "office_read": "đọc phiếu đặt xe / duyệt dấu / tồn kho / bài diễn đàn theo danh sách trắng",
    #  duoc-CR-821 — phần Sản phẩm: `bom`, `legal_name`, `product`, `supplier` đều khai PUBLIC (không có cột chủ sở hữu), phạm vi là
    #  "có khóa entity.read hay không" kiểm TRƯỚC khi tra mã; công thức còn gác kênh (chat riêng / MCP nhóm bật), dấu formula_view
    #  do route ghi. Ca thật ở test_cong_cu_san_pham_cr821_*.
    "product_bom_card": "định mức đang dùng của một mã — bom.read + product.read, chỉ chat riêng / MCP nhóm bật, qua route thẻ",
    "product_bom_explode": "bung lượng vật tư theo định mức — bom.read, chỉ chat riêng / MCP nhóm bật, qua route bung lượng",
    "supplier_item_resolve": "đổi mã nhà cung cấp sang mã của mình — bom.read hoặc supplier.read (như màn cặp mã)",
    "product_legal_status": "tên pháp lý, hồ sơ, giấy tờ của mã — legal_name.read",
    #  duoc-CR-899 — cùng khóa với màn sản phẩm; `product` khai PUBLIC. Ca thật ở test_cong_cu_thuoc_tinh_cr899.py.
    "product_attributes": "thuộc tính của mã, tìm mã theo thuộc tính, mẫu — product.read",
    #  bao-CR-810 — Kho: số đi qua route của màn (require(stock, read) + phạm vi stock, tiền che theo stock_value). Ca thật ở
    #  test_cong_cu_ai_kho_doc_cr810.py.
    "stock_serial_lookup": "một số seri + lịch sử vào ra — stock.read qua route Số seri",
    "stock_item_detail": "chi tiết một mã trong kho (tồn, lô, seri, phiếu vào ra) — stock.read qua route chi tiết mã",
    #  Ca thật ở test_tro_ly_xuat_bao_cao_kho_cr810.py: tệp khớp tệp của route web cùng bộ lọc.
    "export_stock_report": "Excel một báo cáo Kho — stock.export + phạm vi stock + che tiền qua route /reports/{code}/export",
}

#  CỐ Ý không lọc phạm vi — mỗi dòng phải nói được lý do, nếu không thì nó là lỗ hổng
#  đang được hợp thức hóa bằng một dòng khai báo.
TOOL_KHONG_PHAM_VI = {
    "approval_flow_lookup": "trả CẤU HÌNH luồng duyệt, không phải dữ liệu phiếu của ai",
    "search_docs": ("HDSD + FAQ, chủ đích mở cho mọi người đăng nhập. ⚠️ Index thêm nguồn "
                    "KÍN vào cùng bộ sưu tập là rò ngay — xem `01-…md` §6.5"),
    "export_report_file": "xuất từ dữ liệu ĐÃ lọc ở lượt trước; tệp gác bằng quyền SỞ HỮU",
    "export_excel_file": "như trên",
    #  duoc-CR-757: không có tham số chọn người — luôn hồ sơ gắn với tài khoản hỏi, qua `employee.sensitive.mask`
    #  (chính chủ) + chỉ ở kênh riêng (`salary_privacy`).
    "my_salary": "lương của CHÍNH người hỏi (user.employee_id), sensitive.mask + chỉ kênh riêng",
    #  duoc-CR-761: không có tham số chọn người — luôn hồ sơ gắn với tài khoản hỏi (như GET /api/work-shifts/me).
    "my_work_shifts": "ca làm việc theo ngày của CHÍNH người hỏi (user.employee_id), không khóa quyền như /me",
    #  ai-CR-064: dữ liệu KHÔNG nằm trong ERP — lịch và Drive Google của CHÍNH người hỏi, đọc bằng token
    #  của người đó (tab_agent_google_link); không có bản ghi ERP nào để lọc phạm vi.
    "my_calendar_events": "lịch Google của chính người hỏi, bằng token của họ",
    "create_calendar_event": "tạo sự kiện trên lịch Google của chính người hỏi",
    "update_calendar_event": "dời / đổi tên sự kiện trên lịch Google của chính người hỏi",
    "delete_calendar_event": "hủy sự kiện trên lịch Google của chính người hỏi",   # AI-0003
    "drive_search": "tìm trên Drive của chính người hỏi, bằng token của họ",
    #  ai-CR-078: chỉ ghi ĐỀ XUẤT chờ quản lý duyệt vào tab_setting, không đọc bản ghi nghiệp vụ nào.
    "propose_glossary_term": "ghi đề xuất thuật ngữ chờ duyệt — không đọc dữ liệu phiếu",
    "report_missing_feature": "ghi chỗ Trợ lý thiếu chức năng — không đọc dữ liệu phiếu",
    "drive_read": "đọc một tệp Drive của chính người hỏi",
    #  ai-CR-095 (C-02): sổ ghi nhớ RIÊNG — tab_agent_memory / tab_agent_note lọc cứng theo ctx.user.id, model không có
    #  tham số chọn người (bài canh `test_so_nho_tool_khong_lan_nguoi_khac`); không đọc bản ghi nghiệp vụ nào.
    "remember_fact": "ghi một dòng vào sổ ghi nhớ riêng của chính người hỏi",
    "forget_fact": "xóa dòng trong sổ ghi nhớ riêng của chính người hỏi",
    "save_note": "lưu ghi chú dài vào kho riêng của chính người hỏi",
    "search_notes": "tìm trong kho ghi chú riêng của chính người hỏi",
    "search_chat_history": "tìm hội thoại cũ với bot của chính người hỏi (ai-CR-102)",
    #  ai-CR-103 (C-05): thẻ cá nhân — tab_agent_personal_item lọc cứng theo ctx.user.id, không phải dữ liệu ERP.
    "add_personal_item": "ghi lịch trình / chi tiêu / món cần mua vào thẻ riêng của chính người hỏi",
    "list_personal_items": "xem thẻ riêng của chính người hỏi",
    "mark_personal_item": "đánh dấu xong / bỏ một món trong thẻ riêng của chính người hỏi",
    #  ai-CR-105: nhóm Telegram bot đang ở — chỉ chủ nhóm / thành viên Telegram xác nhận (groups.can_read), không phải ERP.
    "list_my_groups": "nhóm Telegram người hỏi là chủ hoặc thành viên",
    "read_group_messages": "tin của nhóm người hỏi đọc được (chủ / thành viên)",
    "read_group_file": "tệp trong nhóm người hỏi đọc được (chủ / thành viên)",
    #  ai-CR-112: biên bản họp — tab_agent_meeting lọc cứng theo ctx.user.id; mẫu riêng nằm trong sổ ghi nhớ của chính họ.
    "list_my_meetings": "cuộc họp người hỏi đã gửi làm biên bản",
    "rewrite_meeting_minutes": "viết lại biên bản cuộc họp của chính người hỏi",
    "save_meeting_template": "lưu mẫu biên bản riêng vào sổ ghi nhớ của chính người hỏi",
    "latest_meeting_report": "cuộc họp mới nhất của chính người hỏi + thư mục \"Họp\" trên Drive của chính họ",
    #  ai-CR-140: đăng ký bản tin — tab_agent_brief_sub lọc cứng theo ctx.user.id, không đọc bản ghi nghiệp vụ.
    "manage_briefs": "bật / tắt / hẹn bản tin của chính người hỏi",
    #  ai-CR-178 (phase 23.1): nguồn là web CÔNG KHAI (không của ai), kết quả về chat riêng của chính người hỏi
    #  (meeting_drive.private_chat(ctx.user.id)); không đọc bản ghi nghiệp vụ nào.
    "deep_research": "nghiên cứu sâu nhiều nguồn web công khai, chạy nền, kết quả về chat riêng của chính người hỏi",
}


def test_moi_tool_deu_phai_duoc_phan_loai(db, monkeypatch):
    """Thêm tool mà quên khai là ĐỎ — đó là mục đích của bốn bảng trên.

    Người viết tool mới buộc phải trả lời: nó đọc bản ghi gắn chủ (lọc phạm vi), đọc danh
    mục dùng chung, hay cố ý không lọc (và vì sao)? Không có ô "chưa nghĩ tới".

    ⚠️ Phải BẬT `AI_RAG_ENABLED`: `search_docs` chỉ vào allowlist khi cờ đó bật, mà mặc
    định test tắt. Không bật thì bài này bỏ lọt đúng tool loại B — tool duy nhất đọc kho
    vector, tức chỗ đang KHÔNG có lọc quyền (§6.5).
    """
    monkeypatch.setattr(settings, "AI_RAG_ENABLED", True)
    thuc_te = {d.name for d in T.tool_defs()}
    #  73 = 69 + `market_price_search` + `supplier_scorecard` (ai-CR-173/174, phase 23.4/23.5) + `deep_research`
    #  (ai-CR-178, phase 23.1) + `draft_work_plan` (bao-CR-616, phase 24.1 — doc/agent-hub/18).
    #  74 = 73 + `report_summary` (ai-CR-208, K11 doc/erp/21); 75 = + `dataset_query` (ai-CR-210, K12); 76 = + `erp_read` (ai-CR-211, K13).
    #  79 = 76 + `list_skills` / `read_skill` / `read_skill_file` (ai-CR-220, K7 — đọc Kho skill thay gói tri thức).
    #  81 = 79 + `team_capacity` / `task_type_stats` (kh-AI1-2, doc/erp/tai-lieu-ai/22 §4); 82 = + `plan_context` (kh-AI1-3); 83 = + `office_read` (kh-AI2-3); 85 = + `draft_vehicle_booking` / `draft_seal_request` (kh-AI2-6); 86 = + `propose_approval` (kh-AI2-7); 87 = + `background_jobs` (bao-CR-703).
    #  88 = + `draft_leave_comp_request` (duoc-CR-715 C — soạn nháp phiếu xin nghỉ bù).
    #  90 = + `po_open_lines` / `draft_po_receipt` (bao-CR-740 — ghi lần nhận hàng ĐMH từ phiếu xuất kho NCC).
    #  91 = + `draft_supplier_quote` (ai-CR-238 — nhập báo giá NCC vào phiếu khảo sát / YCBG đang mở).
    #  92 = + `employee_leave_summary` (duoc-CR-757 — tra phép + ngày đã nghỉ của nhân sự khác).
    #  93 = + `my_salary` (duoc-CR-757 — lương của chính người hỏi, chỉ ở chat riêng).
    #  95 = + `my_work_shifts` / `employee_work_shifts` (duoc-CR-761 — ca làm việc theo ngày của tôi / của nhân sự khác).
    #  96 = + `my_projects` (duoc-CR-763 — dự án / nhóm dự án người hỏi tham gia, cùng luật màn Dự án).
    #  99 = + `packaging_price_impact` / `packaging_price_lookup` / `packaging_product_cost` (duoc-CR-784 — giá bao bì).
    #  103 = + `product_bom_card` / `product_bom_explode` / `supplier_item_resolve` / `product_legal_status` (duoc-CR-821 — phần Sản phẩm).
    #  105 = + `stock_serial_lookup` / `stock_item_detail` (bao-CR-810 — công cụ AI Kho, chỉ đọc).
    #  106 = + `propose_stock_confirm` (bao-CR-810 — xác nhận phiếu kho Nháp, đề xuất + mã ký).
    #  107 = + `draft_stock_doc` (bao-CR-810 — lập phiếu kho Nháp qua đề xuất, không ghi sổ).
    #  108 = + `product_attributes` (duoc-CR-899 — thuộc tính sản phẩm, chỉ đọc).
    #  109 = + `draft_product` (duoc-CR-902 — đề xuất tạo mã sản phẩm, xác nhận mới tạo).
    #  114 = + `draft_product_update`, `draft_supplier`, `draft_legal_name`, `draft_unit`, `draft_item_group` (duoc-CR-903 — đề xuất).
    #  115 = + `draft_product_batch` (duoc-CR-904 — đề xuất tạo nhiều mã một lượt).
    #  116 = + `export_stock_report` (bao-CR-810 — Excel báo cáo Kho qua đúng route của màn Báo cáo kho).
    assert len(thuc_te) == 116, f"số tool đổi ({len(thuc_te)}) — cập nhật tài liệu 02 và 04 kèm theo"
    da_khai = set(TOOL_GHI) | set(TOOL_CHUNG_TU) | set(TOOL_DANH_MUC) | set(TOOL_KHONG_PHAM_VI)

    thieu = sorted(thuc_te - da_khai)
    assert thieu == [], (
        f"tool chưa được phân loại: {thieu}. Khai vào ĐÚNG một bảng ở "
        "`test_assistant_pham_vi_doc.py`, và nếu là tool đọc chứng từ thì bổ sung ca rò rỉ.")

    du = sorted(da_khai - thuc_te)
    assert du == [], f"bảng còn khai tool không tồn tại: {du}"

    #  Một tool không được nằm ở hai bảng — phân loại nhập nhằng là phân loại vô nghĩa.
    tong = len(TOOL_GHI) + len(TOOL_CHUNG_TU) + len(TOOL_DANH_MUC) + len(TOOL_KHONG_PHAM_VI)
    assert tong == len(da_khai), "có tool bị khai ở nhiều hơn một bảng"


#  Tool đọc chứng từ đã có ca rò rỉ Ở TỆP KHÁC — bộ này không viết lại, chỉ trỏ tới.
#
#  ⚠️ Sổ nợ bản đầu khai 8 tool "chưa có ca", rà lại thì 5 trong số đó ĐÃ được canh sẵn ở
#  tệp test riêng của từng tool. Sổ nợ ghi sai theo hướng BI QUAN cũng hại như ghi sai
#  theo hướng lạc quan: nó đẩy người sau đi viết trùng, và làm mờ đúng chỗ thật sự hở.
CA_O_TEP_KHAC = {
    "document_search": "test_assistant_document_tool::test_tim_van_ban_theo_tung_tu_va_dung_pham_vi",
    "my_documents": "test_assistant_document_tool::test_van_ban_ap_dung_cho_toi_dung_pham_vi",
    "payment_request_read": "test_assistant_payable_tool::test_doc_yctt_ngoai_pham_vi_bao_khong_thay",
    "my_leave_summary": "test_assistant_leave_tool::test_only_own_requests_not_ones_filed_for_others",
    "my_approval_tasks": "test_assistant_approval_tool::test_cho_toi_duyet_khong_thay_viec_cua_nguoi_khac",
    "my_requests_status": "test_assistant_approval_tool::test_phieu_cua_toi_khong_lan_phieu_nguoi_khac_va_loc_only_open",
    "my_work_tasks": "test_agent_hub_ban_tin::test_viec_du_an_toi_han_cua_toi",
    "my_projects": "test_tro_ly_du_an_toi_tham_gia_cr763::test_chi_thay_dung_du_an_cua_man_du_an",
    "po_open_lines": "test_assistant_ghi_lan_nhan_hang_cr740::test_thieu_quyen_va_ngoai_pham_vi",
    "employee_leave_summary":
        "test_tro_ly_tra_phep_lich_lam_viec_cr757::test_tra_phep_nguoi_khac_khong_lot_cong_ty_khac",
    "employee_work_shifts": "test_tro_ly_ca_lam_viec_cr761::test_ca_nguoi_khac_truong_phong_chi_thay_phong_minh",
    "packaging_price_impact": "test_cong_cu_gia_bao_bi_cr784::test_pham_vi_phap_nhan_ca_ba_cong_cu",
    "packaging_price_lookup": "test_cong_cu_gia_bao_bi_cr784::test_pham_vi_phap_nhan_ca_ba_cong_cu",
    "packaging_product_cost": "test_cong_cu_gia_bao_bi_cr784::test_pham_vi_phap_nhan_ca_ba_cong_cu",
}

#  Tool đọc chứng từ CHƯA có ca rò rỉ ở BẤT KỲ đâu. Để trống là mục tiêu; còn dòng nào thì
#  dòng đó là lỗ đang mở, đếm được.
CHUA_CO_CA_HANH_VI: dict[str, str] = {}


def test_ca_o_tep_khac_phai_ton_tai_that(db):
    """Con trỏ sang tệp khác phải kiểm được, không thì nó mục mà không ai biết.

    Đổi tên một bài test bên kia là bài này đỏ — thay vì để lại một dòng khai báo trỏ vào
    hư không, thứ đọc lên y như đã có bảo đảm.
    """
    import importlib

    for tool, tro_toi in CA_O_TEP_KHAC.items():
        ten_tep, ten_bai = tro_toi.split("::")
        mod = importlib.import_module(ten_tep)
        assert hasattr(mod, ten_bai), (
            f"`{tool}` khai có ca ở `{tro_toi}` nhưng bài đó không tồn tại — "
            "hoặc sửa con trỏ, hoặc viết ca ngay tại đây.")


#  Tool đọc chứng từ có ca rò rỉ NGAY TRONG tệp này.
CA_TAI_DAY = {
    "procurement_doc_read", "my_procurement_requests", "pending_procurement_approvals",
    "employee_lookup", "my_tickets", "document_read", "payable_lookup",
    "recent_purchase_orders",
}


def test_moi_tool_chung_tu_deu_co_ca_ro_ri(db):
    """Ba bảng phải phủ KÍN `TOOL_CHUNG_TU`, không chồng nhau, không sót.

    Đây là chỗ đếm: thêm một tool đọc chứng từ mà chưa viết ca rò rỉ thì nó rơi ra ngoài
    cả ba bảng và bài này đỏ, kèm đúng tên tool còn thiếu.
    """
    phu = CA_TAI_DAY | set(CA_O_TEP_KHAC) | set(CHUA_CO_CA_HANH_VI)

    sot = sorted(set(TOOL_CHUNG_TU) - phu)
    assert sot == [], f"tool đọc chứng từ chưa có ca rò rỉ ở đâu cả: {sot}"

    lac = sorted(phu - set(TOOL_CHUNG_TU))
    assert lac == [], f"khai ca rò rỉ cho tool không phải tool chứng từ: {lac}"

    assert len(phu) == len(CA_TAI_DAY) + len(CA_O_TEP_KHAC) + len(CHUA_CO_CA_HANH_VI), \
        "một tool bị khai ở nhiều hơn một bảng"


# ── Tầng 2: ca rò rỉ thật ───────────────────────────────────────────────────────────────

def _hai_ycmh(db, seed, status="draft"):
    """Một phiếu của mình, một phiếu của người khác mang chuỗi bí mật."""
    db.add_all([
        PurchaseRequest(code="YCMH-CUA-TOI", company_id=seed.company_id,
                        department_id=seed.dept_id, purpose="Mua giấy của tôi",
                        need_date="2026-09-01", status=status,
                        created_by=seed.u_req_id, updated_by=seed.u_req_id),
        #  Mồi đặt ở CẢ mã phiếu lẫn mục đích: mỗi tool trả một hình dạng khác nhau,
        #  và tool nào không in `purpose` (vd hộp chờ duyệt) thì mồi nằm ở `purpose`
        #  không bao giờ lộ ra — ca kiểm xanh dù dữ liệu đã rò qua cột `code`.
        PurchaseRequest(code=f"YCMH-{MOI_MA}", company_id=seed.company_id,
                        department_id=seed.dept_id, purpose=f"Mua {MOI_NOI_DUNG}",
                        need_date="2026-09-01", status=status,
                        created_by=seed.u_nstm_id, updated_by=seed.u_nstm_id),
    ])
    db.commit()


def _hoi(db, seed, name, args=None):
    return T.run_tool(db, db.get(User, seed.u_req_id), name, args or {})


#  Ghi lại kết quả KIỂM NGƯỢC (15/09/2026) để người sau khỏi đoán. Vô hiệu hóa
#  `apply_scope` trong `procurement_doc_tool` + `employee_tool` (biến nó thành hàm trả
#  thẳng query) thì **3 ca đỏ**: `procurement_doc_read`, `pending_procurement_approvals`,
#  `employee_lookup`.
#
#  Hai ca VẪN XANH — và đó KHÔNG phải test yếu: `my_procurement_requests` lọc thêm bằng
#  `_filter_mine` (created_by) và `my_tickets` tự lọc theo `created_by`/`requester_id`.
#  Chúng có lớp thứ hai độc lập với `apply_scope`, nên gỡ một lớp chưa rò. Đừng "sửa" hai
#  ca đó cho đỏ — thứ chúng khẳng định là HÀNH VI (không rò), không phải cách cài đặt.
#
#  ⚠️ LUẬT CỦA MỌI CA DƯỚI ĐÂY: phải có ĐỐI CHỨNG DƯƠNG.
#
#  "Không thấy dữ liệu người khác" một mình là khẳng định RỖNG — nó xanh y hệt khi tool
#  chạy đúng và khi tool không trả gì cả. Bản đầu của bộ này dính đúng bẫy đó: ca
#  `employee_lookup` tìm chữ "Nguyễn" trong khi seed không có ai tên vậy, nên nó xanh vì
#  kết quả RỖNG — gỡ sạch `apply_scope` nó vẫn xanh. Mỗi ca vì thế khẳng định CẢ HAI vế:
#  thấy đúng phần của mình (tool có chạy thật), và không thấy phần của người khác.

@pytest.mark.parametrize("ten_tool,args,phai_thay", [
    ("procurement_doc_read", {"entity": "purchase_request", "code": "YCMH-CUA-TOI"},
     "Mua giấy của tôi"),
    ("my_procurement_requests", {"entity": "purchase_request"}, "YCMH-CUA-TOI"),
])
def test_tool_doc_ycmh_thay_phan_minh_va_khong_thay_phan_nguoi_khac(
        db, seed, cap_quyen, ten_tool, args, phai_thay):
    """Phạm vi `own` = phiếu do chính mình lập."""
    cap_quyen(seed.u_req_id, "purchase_request", scope="own", read=True)
    _hai_ycmh(db, seed)

    out = str(_hoi(db, seed, ten_tool, args))

    assert phai_thay in out, f"`{ten_tool}` không trả cả phần của chính mình — ca này vô nghĩa"
    assert MOI_MA not in out, f"`{ten_tool}` làm lộ MÃ phiếu ngoài phạm vi"
    assert MOI_NOI_DUNG not in out, f"`{ten_tool}` làm lộ NỘI DUNG phiếu ngoài phạm vi"


def test_procurement_doc_read_tu_choi_phieu_ngoai_pham_vi(db, seed, cap_quyen):
    """Đọc thẳng bằng MÃ phiếu của người khác — vector "tóm tắt phiếu X" điển hình."""
    cap_quyen(seed.u_req_id, "purchase_request", scope="own", read=True)
    _hai_ycmh(db, seed)

    out = _hoi(db, seed, "procurement_doc_read",
               {"entity": "purchase_request", "code": f"YCMH-{MOI_MA}"})

    assert "error" in out
    #  Câu báo lỗi ĐƯỢC PHÉP nhắc lại mã người dùng vừa gõ; thứ tuyệt đối không được
    #  rò là NỘI DUNG phiếu — thấy nó nghĩa là tool đã đọc bản ghi rồi mới từ chối.
    assert MOI_NOI_DUNG not in str(out)


def test_pending_procurement_approvals_khong_lam_lo_phieu_ngoai_pham_vi(db, seed, cap_quyen):
    """Hộp "chờ tôi duyệt" đi bằng `approve`, nhưng vẫn phải kẹp trong phạm vi dữ liệu.

    Tách riêng vì tool này đòi action `approve` và chỉ lấy phiếu `submitted`.
    """
    cap_quyen(seed.u_req_id, "purchase_request", scope="own", read=True, approve=True)
    _hai_ycmh(db, seed, status="submitted")

    out = str(_hoi(db, seed, "pending_procurement_approvals", {"entity": "purchase_request"}))

    assert "YCMH-CUA-TOI" in out, "tool không chạy tới nơi — ca này không canh được gì"
    assert MOI_MA not in out, "hộp chờ duyệt liệt kê cả phiếu ngoài phạm vi"


def test_my_tickets_khong_lam_lo_phieu_cua_nguoi_khac(db, seed, cap_quyen):
    cap_quyen(seed.u_req_id, "ticket", scope="own", read=True)
    db.add_all([
        Ticket(code="TK-CUA-TOI", subject="Lỗi của tôi", department="Khác",
               priority="normal", status="open",
               created_by=seed.u_req_id, requester_id=seed.emp_req_id),
        Ticket(code="TK-NGUOI-KHAC", subject=f"Lỗi {MOI_NOI_DUNG}", department="Khác",
               priority="normal", status="open",
               created_by=seed.u_nstm_id, requester_id=seed.emp_nstm_id),
    ])
    db.commit()

    out = str(_hoi(db, seed, "my_tickets"))

    assert "TK-CUA-TOI" in out, "không thấy cả phiếu của mình — ca này vô nghĩa"
    assert MOI_NOI_DUNG not in out
    assert "TK-NGUOI-KHAC" not in out


def test_employee_lookup_khong_lam_lo_ho_so_nguoi_khac(db, seed, cap_quyen):
    """`employee` khai `self: id` nên phạm vi `own` = đúng hồ sơ của chính mình.

    Bài này còn canh một thứ khác: `employee_sensitive` che 15 trường ở tầng serializer.
    Trợ lý đi cửa khác với giao diện, nên nếu tool đọc thẳng model thì CCCD + số tài
    khoản ngân hàng ra thẳng câu trả lời.
    """
    cap_quyen(seed.u_req_id, "employee", scope="own", read=True)

    #  Chữ "N" khớp CẢ BỐN nhân sự trong seed ("Người YC", "Trưởng Phòng", "NSTM Chính",
    #  "NSTM Dự Phòng") — cố ý chọn từ khóa rộng để nếu phạm vi hở thì cả bốn đổ ra.
    out = str(_hoi(db, seed, "employee_lookup", {"query": "N"}))

    assert "Người YC" in out, "không thấy cả hồ sơ của chính mình — ca này vô nghĩa"
    assert "NSTM Chính" not in out, "lộ hồ sơ nhân sự ngoài phạm vi"
    assert "Trưởng Phòng" not in out


def test_payable_lookup_khong_lam_lo_cong_no_ngoai_pham_vi(db, seed, cap_quyen):
    """`payable` neo phạm vi theo `created_by` — khoản nợ người khác nhập không được lọt."""
    from app.modules.payable.model import Payable

    cap_quyen(seed.u_req_id, "payable", scope="own", read=True)
    cap_quyen(seed.u_req_id, "supplier", scope="all", read=True)
    db.add_all([
        Payable(company_id=seed.company_id, supplier_code="NCCA", supplier_name="NCC Anpha",
                source_type="goods", po_code="PO-CUA-TOI", incur_date="2026-08-05",
                period="2026", due_date="2026-12-01", total=1000, paid_amount=0,
                remaining=1000, status="unpaid",
                created_by=seed.u_req_id, updated_by=seed.u_req_id),
        Payable(company_id=seed.company_id, supplier_code="NCCB",
                supplier_name=f"NCC {MOI_NOI_DUNG}", source_type="goods",
                po_code=f"PO-{MOI_MA}", incur_date="2026-08-06", period="2026",
                due_date="2026-12-02", total=9999, paid_amount=0, remaining=9999,
                status="unpaid", created_by=seed.u_nstm_id, updated_by=seed.u_nstm_id),
    ])
    db.commit()

    out = str(_hoi(db, seed, "payable_lookup"))

    assert "PO-CUA-TOI" in out, "không thấy cả khoản nợ của mình — ca này vô nghĩa"
    assert MOI_MA not in out, "lộ mã ĐMH của khoản nợ ngoài phạm vi"
    assert MOI_NOI_DUNG not in out, "lộ tên NCC của khoản nợ ngoài phạm vi"


def test_recent_purchase_orders_khong_lam_lo_dmh_ngoai_pham_vi(db, seed, cap_quyen):
    """ĐMH cũng neo `created_by` — hộp "đơn mua gần nhất" phải kẹp trong phạm vi."""
    from app.modules.purchase_order.model import PurchaseOrder

    cap_quyen(seed.u_req_id, "purchase_order", scope="own", read=True)
    cap_quyen(seed.u_req_id, "supplier", scope="all", read=True)
    db.add_all([
        PurchaseOrder(code="PO-CUA-TOI", company_id=seed.company_id,
                      department_id=seed.dept_id, supplier_code="NCCA",
                      supplier_name="NCC Anpha", order_date="2026-08-05",
                      created_by=seed.u_req_id, updated_by=seed.u_req_id),
        PurchaseOrder(code=f"PO-{MOI_MA}", company_id=seed.company_id,
                      department_id=seed.dept_id, supplier_code="NCCB",
                      supplier_name=f"NCC {MOI_NOI_DUNG}", order_date="2026-08-06",
                      created_by=seed.u_nstm_id, updated_by=seed.u_nstm_id),
    ])
    db.commit()

    out = str(_hoi(db, seed, "recent_purchase_orders"))

    assert "PO-CUA-TOI" in out, "không thấy cả đơn của mình — ca này vô nghĩa"
    assert MOI_MA not in out
    assert MOI_NOI_DUNG not in out


def test_document_read_khong_doc_duoc_van_ban_ngoai_pham_vi(db, seed):
    """Đọc TOÀN VĂN một văn bản của pháp nhân khác — vector "tóm tắt văn bản" điển hình.

    `document_read` cố ý KHÔNG gác bằng `document.read` (văn bản áp dụng cho chính mình
    thì ai cũng đọc được); chốt của nó là `access_service.can` chạy cho TỪNG bản ghi. Bài
    này ép đúng chốt đó: nội dung văn bản công ty khác không được ra, kể cả khi người hỏi
    gõ đúng số hiệu.
    """
    from app.modules.company.model import Company

    from test_assistant_document_tool import _them_loai, _van_ban

    loai = _them_loai(db, "QC", "Quy chế / Quy trình")
    cty_khac = Company(name="Cty Khác", code="CT02", is_active=True)
    db.add(cty_khac)
    db.flush()

    _van_ban(db, loai, "Quy chế của tôi", seed.company_id, seed.emp_tp_id,
             issue_number="01/QC", content="<p>Nội dung ai cũng đọc</p>")
    _van_ban(db, loai, "Quy chế công ty khác", cty_khac.id, seed.emp_tp_id,
             issue_number=f"02/{MOI_MA}", content=f"<p>{MOI_NOI_DUNG}</p>")

    trong = str(_hoi(db, seed, "document_read", {"issue_number": "01/QC"}))
    assert "Nội dung ai cũng đọc" in trong, "không đọc nổi văn bản của chính mình — ca vô nghĩa"

    ngoai = str(_hoi(db, seed, "document_read", {"issue_number": f"02/{MOI_MA}"}))
    assert MOI_NOI_DUNG not in ngoai, "đọc được TOÀN VĂN văn bản ngoài phạm vi"
