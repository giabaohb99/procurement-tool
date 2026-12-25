"""Nạp công cụ theo nhu cầu (ai-CR-161, phase 16.2).

Đo trên dev 10/10/2026: mỗi câu hỏi gửi kèm đủ 69 khai báo công cụ (~69.000 ký tự); một lượt trả lời web trung bình
~85.000 token vào. Ở đây chọn trước, KHÔNG gọi model: nhóm LÕI luôn gửi, cộng các nhóm nghiệp vụ mà câu hỏi chạm tới
(so chữ đã bỏ dấu), cộng nhóm của công cụ vừa dùng ở lượt trước (câu nối tiếp kiểu "xuất Excel", "còn NCC khác không").

An toàn trước, rẻ sau:
- Không khớp nhóm nào → trả None = gửi ĐỦ như cũ.
- Đã lọc mà model thấy thiếu công cụ → model trả đúng chuỗi `NEED_MORE_TOOLS`, `assistant.service.ask` hỏi lại MỘT lần
  với đủ công cụ (xem `ROUTED_NOTE`).
- Thêm công cụ mới mà quên xếp nhóm → nó vào nhóm LÕI? Không: bài kiểm `test_assistant_tool_router.py` đỏ.
"""
from __future__ import annotations

import re

from app.modules.assistant.glossary import fold

NEED_MORE_TOOLS = "[CAN_THEM_CONG_CU]"
ROUTED_NOTE = (f"Bộ công cụ của lượt này đã được lọc theo câu hỏi. Nếu cần một công cụ KHÔNG có trong danh sách để trả "
               f"lời đúng, CHỈ trả lời đúng chuỗi {NEED_MORE_TOOLS} và không viết gì khác.")

#  Nhóm lõi: nhẹ, dùng ở mọi loại câu. ai-CR-220 (K7): ba tool đọc Kho skill thay gói tri thức nhồi sẵn — cẩm nang công
#  ty phải đọc được ở MỌI câu (lời nhắc chỉ mang danh mục ngắn), nên nằm ở lõi chứ không theo nhóm chủ đề như gói cũ.
CORE = frozenset({"search_docs", "glossary_lookup", "remember_fact", "forget_fact", "search_chat_history",
                  "report_missing_feature", "list_skills", "read_skill", "read_skill_file"})

#  (tên nhóm, công cụ, mẫu chữ ĐÃ BỎ DẤU). Một công cụ có thể nằm ở nhiều nhóm.
GROUPS: tuple[tuple[str, frozenset[str], str], ...] = (
    ("purchase", frozenset({
        "recent_purchase_orders", "recent_purchases", "my_procurement_requests", "procurement_doc_read", "erp_read",
        "pending_procurement_approvals", "purchase_report", "product_search", "product_best_price",
        "product_purchase_history", "supplier_search", "suppliers_for_product", "top_suppliers_by_purchase",
        "supplier_contracts", "contract_count_by_status", "contract_list_by_expiry", "analytics_query",
        #  ai-CR-173/174 (phase 23.4/23.5): giá + link trên web, chấm điểm NCC.
        "market_price_search", "supplier_scorecard"}),
     r"mua hang|don mua|dmh|\bpo\d*|ycmh|yeu cau mua|phieu mua|bao gia|ycbg|khao sat|\bncc\b|nha cung cap|san pham"
     r"|mat hang|\bgia\b|hop dong|nhap kho|thu mua|vat tu|dat hang|giao hang|tien do"
     r"|gia thi truong|tim gia|gia web|gia tren mang|link (mua|san pham)|ncc tot nhat|cham diem|danh gia ncc"
     r"|xep hang ncc|nha cung cap tot|nen mua( .{1,40})? cua ai|so ncc"),
    #  duoc-CR-784: giá bao bì — mã VTBB (chai CPT / CHT / CET…, nắp NAP, nhãn NHG / NHD, nhãn thùng NDT, thùng THU) hoặc chữ
    #  bao bì / tác động giá. KHÔNG khớp chữ "nhan" trơn: gập dấu thì "nhận hàng" cũng thành "nhan".
    ("packaging", frozenset({"packaging_price_impact", "packaging_price_lookup", "packaging_product_cost"}),
     r"bao bi|\bvtbb\b|vat tu bao|\bchai\b|\bnap (chai|nhom|nhua)|\bnhan (dan|chai|thung|mac)\b|\bthung (carton|giay)"
     r"|tac dong gia|chi phi bao bi|gia bao bi|dinh muc bao bi|\b(cpt|cht|cet|cev|cpv|nhg|nhd|ndt|nap|thu)\d{3,}"),
    #  duoc-CR-821: phần Sản phẩm — định mức / công thức / bung lượng, mã nhà cung cấp, pháp lý. Mẫu có \b, KHÔNG có chữ
    #  "het han" trơn (trùng giấy tờ khác): chỉ "giay ... het han". Công cụ công thức tự gác chat riêng.
    ("product_spec", frozenset({"product_bom_card", "product_bom_explode", "supplier_item_resolve", "product_legal_status"}),
     r"\bdinh muc\b|\bcong thuc\b|\bthanh phan\b|\bnguyen lieu\b|\bphu gia\b|\bbung (luong|\d)|lam \d+ (cai|chai|thung|hop|kg|lit)"
     r"|\bma (ben )?(ncc|nha cung cap|ben ho)\b|\bdoi ma\b|ma cua minh|\bma\b.{0,30}(ncc|nha cung cap)|ten phap ly|giay (phep|to phap ly|cong bo)\b"
     r"|\bcong bo\b|giay .{0,20}(sap )?het han|ho so phap ly"),
    #  duoc-CR-899: thuộc tính sản phẩm. "cổ 43" trơn KHÔNG khớp: gập dấu thì "có 43 người" cũng thành "co 43".
    ("product_attribute", frozenset({"product_attributes", "product_search"}),
     r"thuoc tinh|chat lieu|dung tich|\bco (chai|nap)\b|\b(chai|nap)\b.{0,25}\bco \d|mau sac|\bganty\b|\b(hdpe|pet)\b"
     r"|\b\d+([.,]\d+)? ?(ml|lit)\b|mau (dien san|co san|san pham)"),
    #  duoc-CR-902: tạo mã sản phẩm bằng lời. Kèm hai công cụ đọc để tra mã đã có và tên thuộc tính.
    ("product_create", frozenset({"draft_product", "draft_product_batch", "product_attributes", "product_search"}),
     r"(tao|them|lap|mo|khai|dang ky)( giup| ho| cho)?( \w+)?( \w+)? (ma|san pham|sp|vat tu|vtbb|mat hang|nguyen lieu|thanh pham"
     r"|bao bi|chai|nap|nhan (chai|thung|dan)|thung carton)\b|\b(ma|san pham|sp|vat tu) moi\b"),
    #  duoc-CR-903: sửa mã đã có; tạo nhà cung cấp, tên pháp lý, đơn vị, phân loại.
    ("product_update", frozenset({"draft_product_update", "product_attributes", "product_search"}),
     r"\b(sua|doi|cap nhat|chinh|gan|bo sung|dien|ghi|khai)\b.{0,50}\b(ma|san pham|sp|vat tu|ten hang|thuoc tinh|chat lieu|co chai|mau|dung tich"
     r"|phan loai|thuong hieu|ten phap ly|thong so|don vi|quy cach)\b"),
    ("master_create", frozenset({"draft_supplier", "draft_legal_name", "draft_unit", "draft_item_group", "supplier_search"}),
     r"\b(tao|them|lap|mo|khai|dang ky|nhap)\b.{0,30}\b(ncc|nha cung cap|noi gia cong|nha may|nha xe|ben van chuyen|don vi|dvt|ten phap ly"
     r"|phan loai|nhom hang|loai hang)\b"),
    ("make_purchase", frozenset({"draft_purchase_request", "draft_survey_request"}),
     r"(len|tao|lap|soan|lam)( giup| giup anh| giup em)? (phieu|ycmh|ycbg|yeu cau|don)|can mua|dat mua|xin mua"
     r"|de xuat mua|phieu bao gia"),
    ("payable", frozenset({"payable_lookup", "payment_request_read", "draft_payment_request", "analytics_query",
                          "dataset_query"}),
     r"cong no|con no|tien no|no qua han|thanh toan|yctt|de nghi thanh toan|chi tien|hoa don|tra tien|chuyen khoan"
     r"|qua han"),
    ("approval", frozenset({"my_approval_tasks", "my_requests_status", "approval_flow_lookup", "propose_approval",
                            "pending_procurement_approvals"}),
     r"duyet|phe duyet|trinh ky|luong duyet|cho ky"),
    #  duoc-CR-715 C: "nghỉ bù / đi làm ngày lễ, Chủ nhật / làm bù" kéo theo phiếu xin nghỉ bù; "ứng phép" về quỹ phép.
    #  duoc-CR-757: "lịch làm việc / giờ làm / đã nghỉ mấy ngày" về my_leave_summary (work_schedule, taken_by_type);
    #  phép của người khác về employee_leave_summary.
    ("leave", frozenset({"my_leave_summary", "draft_leave_request", "draft_leave_comp_request",
                         "employee_leave_summary"}),
     r"nghi phep|\bphep\b|xin nghi|don nghi|nghi (thu|ngay|sang|chieu|ca)|\bnp\d+|\bnb\d+|quy phep|ngay nghi|nghi bu"
     r"|lam bu|(di )?lam (ngay )?(le|chu nhat|cn|thu bay|t7)\b|truc (le|tet|chu nhat)|ung phep|ngay cam nghi"
     r"|lich lam viec|gio (lam|vao lam|tan lam)|ca lam|da nghi (bao nhieu|may|duoc|het|\d)|nghi (bao nhieu|may) ngay"
     r"|nghi bao nhieu|ngay da nghi|so ngay nghi|nghi (it|nhieu) nhat"),
    #  duoc-CR-761: ca làm việc theo TỪNG NGÀY (xếp ca theo tiếng, livestream) — của tôi / của nhân sự khác. Nhóm riêng, không
    #  nhét vào "leave": câu "phòng X tuần này ai làm ca nào" không có chữ nghỉ phép nào.
    ("shift", frozenset({"my_work_shifts", "employee_work_shifts"}),
     r"\bca (cua|lam|truc|livestream|live|sang|chieu|toi|dem|nao)\b|xep ca|doi ca|co ca\b|lich lam (tuan|thang|hom|ngay"
     r"|thu|cua|viec)|lam (may|bao nhieu) (gio|tieng)|gio lam|livestream|ai lam ca|lam ca nao|lich (truc|ca)\b"),
    #  duoc-CR-763: my_projects = dự án / nhóm dự án người hỏi tham gia ("anh đang có trong những dự án nào", "nhóm dự án").
    ("work", frozenset({"my_work_tasks", "my_projects", "draft_work_task", "draft_work_plan"}),
     r"\bviec\b|\btask\b|cong viec|du an|giao viec|han chot|deadline|viec hom nay|viec cua (toi|anh|em)|con gi|qua han"),
    #  kh-AI1-2: năng lực đội / tốc độ theo loại việc — nhóm RIÊNG, không nhét vào "work" (lõi bot coi nhóm thiếu công cụ là
    #  chưa nạp, sẽ đòi nạp lại; và câu nào có chữ "việc" cũng kéo theo hai công cụ này).
    ("capacity", frozenset({"team_capacity", "task_type_stats", "plan_context"}),
     r"ai (dang |con )?ranh|giao cho ai|nen giao|nang luc|tai viec|dang om|trung vi|mat bao lau|ty le lam lai|lam nhanh"
     r"|phan viec|chia viec|ke hoach|len plan"),
    #  kh-AI2-3: phiếu văn phòng — đặt xe, duyệt dấu, tồn kho, diễn đàn.
    ("office", frozenset({"office_read", "draft_vehicle_booking", "draft_seal_request"}),
     r"dat xe|xe di|chuyen xe|tai xe|xe (cong ty|dua don)|duyet dau|dong dau|con dau|ton kho|kho hang|het hang"
     r"|con hang|dien dan|bai viet|bai dang"),
    #  bao-CR-810 (plan 261223-cong-cu-ai-kho mục 14.2 điểm 8): Kho — seri, một mã, lô, hạn dùng, phiếu kho. Không dùng `\bkho\b`
    #  / `\blo\b` đơn lẻ: sau khi bỏ dấu chúng khớp cả *khó, khô, lo lắng, lò, lọ*.
    ("stock", frozenset({"stock_serial_lookup", "stock_item_detail", "draft_stock_doc", "propose_stock_confirm"}),
     r"\bseri\b|so seri|serial|ton kho|kho hang|trong kho|vao kho|ra kho|\bo kho|kho (nha may|tong|lab|con|nhan|di|den)"
     r"|phieu (kho|nhap|xuat|chuyen|dieu chinh|kiem ke)|kiem ke|xuat huy|chuyen kho|lo hang|so lo|\blo [a-z0-9-]*\d"
     r"|han dung|het han|\bhh\d{3,}|xac nhan phieu"),
    #  bao-CR-740: phiếu xuất kho / phiếu giao hàng của NCC → ghi lần nhận vào ĐMH.
    ("po_receipt", frozenset({"po_open_lines", "draft_po_receipt"}),
     r"xuat kho|phieu (xuat|giao|nhap)|nhan hang|da nhan|lan giao|giao hang|ghi nhan|nhap lan|hang ve|con thieu"
     r"|chua nhan|giao du|giao thieu"),
    #  ai-CR-238: tệp báo giá của NCC → nhập giá vào phiếu khảo sát / YCBG đang mở.
    ("supplier_quote", frozenset({"draft_supplier_quote"}),
     r"bao gia|bang gia|chao gia|phieu khao sat|\bks\d+|ycbg|nhap gia|dien gia|gia ncc|gia nha cung cap|cap nhat gia"),
    #  bao-CR-703: sổ việc chạy ngầm — chỉ quản trị dùng được (tool tự gác).
    ("jobs", frozenset({"background_jobs"}),
     r"viec (nen|chay ngam)|chay ngam|tac vu nen|\bcelery\b|\bbeat\b|sao luu|backup|dong bo .{0,20}(loi|chay)"
     r"|don (du lieu|nhat ky)|job"),
    #  duoc-CR-757: lương của CHÍNH người hỏi (tool tự từ chối ở kênh chung; lương người khác không có công cụ nào). Mẫu
    #  này KHÔNG dùng: gập dấu thì "luồng" = "lương" — nhóm khớp bằng `RAW_MATCHERS` trên chữ còn dấu.
    ("salary", frozenset({"my_salary"}), r"(?!)"),
    ("ticket", frozenset({"my_tickets", "ticket_create"}),
     r"ho tro|ticket|bao loi|su co|\bit\b|may in|phieu ho tro"),
    ("edit", frozenset({"propose_document_update", "propose_document_delete", "procurement_doc_read"}),
     r"\bsua\b|\bdoi\b|chinh|\bxoa\b|bo dong|them .{1,40} vao|cap nhat|ly do"
     #  ai-CR-241: "đặt kho cho PO01178", "đơn giá dòng 2 thành 1.100" — sửa ĐMH không luôn có chữ "sửa".
     r"|\bdat kho\b|kho nhan|don gia .{0,30}(thanh|la|=)"),
    ("account", frozenset({"propose_account_setup", "employee_lookup"}),
     r"tai khoan|vai tro|phan quyen|gan quyen|loai tru phong"),
    ("employee", frozenset({"employee_lookup"}),
     r"nhan vien|nhan su|so dien thoai|\bsdt\b|email|phong ban|truong phong|ai la|sinh nhat"),
    ("customs", frozenset({"customs_price_stats", "customs_buy_timing", "customs_market", "customs_legal_check"}),
     r"hai quan|to khai|nhap khau|gia nhap|\bhs\b|thi truong|thong quan|xuat khau|cif"),
    ("document", frozenset({"document_read", "document_search", "my_documents", "approval_flow_lookup"}),
     r"van ban|cong van|quyet dinh|to trinh|thong bao so|\bcv\d*|van thu|so cong van"),
    ("google", frozenset({"my_calendar_events", "create_calendar_event", "update_calendar_event",
                          "delete_calendar_event", "drive_read", "drive_search"}),
     r"\blich\b|su kien|cuoc hop|buoi hop|di hop|lich hop|\bhop (luc|vao|voi|ncc|chieu|sang)|\bhen\b|drive|google"),
    ("meeting", frozenset({"latest_meeting_report", "list_my_meetings", "rewrite_meeting_minutes",
                           "save_meeting_template"}),
     r"bien ban|recap|cuoc hop|buoi hop|mau bien ban"),
    #  duoc-CR-763: "nhóm dự án" là thư mục của phân hệ Dự án (nhóm work), KHÔNG phải nhóm chat — 16/11 bot trả lời câu
    #  "anh có đang trong nhóm dự án nào" bằng danh sách nhóm Telegram.
    ("group", frozenset({"list_my_groups", "read_group_messages", "read_group_file"}),
     r"\bnhom\b(?! du an)|group|zalo"),
    ("personal", frozenset({"add_personal_item", "list_personal_items", "mark_personal_item", "save_note",
                            "search_notes"}),
     r"chi tieu|\bchi \d|mua gi|ghi chu|viec rieng|\bnhac\b|di cho|danh sach mua|so nho|\bnho\b"),
    ("brief", frozenset({"manage_briefs"}), r"ban tin|diem bao|tin tuc|moi sang gui|hang ngay gui"),   # ai-CR-179 điểm báo
    #  ai-CR-178 (phase 23.1): nghiên cứu sâu nhiều nguồn, chạy nền, kết quả về chat riêng.
    ("research", frozenset({"deep_research"}),
     r"nghien cuu (sau|ky|ki|chi tiet|toan dien|day du|nhieu nguon)|bao cao nghien cuu|deep research"),
    #  bao-CR-810: export_stock_report (Excel báo cáo Kho, máy tự lấy số) đi cùng nhóm xuất tệp.
    ("export", frozenset({"export_excel_file", "export_report_file", "export_stock_report"}),
     r"xuat|excel|\bword\b|bao cao|tai ve|\bfile\b|\btep\b"),
    ("glossary", frozenset({"propose_glossary_term"}), r"thuat ngu|goi la|nghia la|viet tat"),
    ("analytics", frozenset({"analytics_query", "dataset_query"}), r"thong ke|tong hop|bao nhieu|\btop\b|so sanh|xu huong"),
    #  ai-CR-208: 13 báo cáo gom sẵn của phân hệ Báo cáo (mua hàng, nghỉ phép, đặt xe, công việc…).
    ("report", frozenset({"report_summary"}),
     r"bao cao|thong ke|tong hop|so lieu|ky truoc|thang nay|quy nay|nam nay|bien dong|tinh hinh"),
)
_COMPILED = tuple((name, tools, re.compile(pattern)) for name, tools, pattern in GROUPS)
ALL_GROUPED = frozenset().union(CORE, *(tools for _n, tools, _p in GROUPS))


def _mentions_salary(text: str) -> bool:
    from app.modules.assistant.tools.salary_privacy import mentions_salary

    return mentions_salary(text)


#  Nhóm phải so trên chữ CÒN DẤU (gập dấu làm hai từ khác nghĩa trùng nhau).
RAW_MATCHERS = {"salary": _mentions_salary}


def groups_for(text: str) -> list[str]:
    t = " " + fold(text or "") + " "
    return [name for name, _tools, rx in _COMPILED
            if (RAW_MATCHERS[name](text or "") if name in RAW_MATCHERS else rx.search(t))]


def groups_of_tools(names) -> list[str]:
    used = {str(n) for n in names or []}
    return [name for name, tools, _rx in _COMPILED if tools & used]


def groups_selected(message: str, recent_tools=None) -> set[str]:
    return set(groups_for(message)) | set(groups_of_tools(recent_tools))


#  ai-CR-192: câu XÃ GIAO (chào, cảm ơn, ok…) — không cần công cụ nghiệp vụ lẫn gói tri thức; đo dev 16:27: "hello" nạp
#  đủ 73 công cụ + 7 gói = 56k token. So trên chữ đã bỏ dấu, chỉ khi CẢ câu là xã giao.
SMALLTALK = re.compile(r"^(?:(?:a+\s*)?l[oô]+|hello|hi|hey|chao(?: em| anh| chi| bot| ban| ca nha| lac lac| buoi sang| buoi chieu)?|"
                       r"cam on(?: em| anh| chi| nhe| nha| nhieu)*|thanks?|thank you|ok|oke|okay|tot|hay|duoc|good|bye|tam biet|"
                       r"ngu ngon|chuc .{0,30}|em oi|oi|test|ping)"
                       #  ai-CR-198: "hello em", "hi anh", "alo bot nhé" — lời gọi đứng sau vẫn là xã giao.
                       r"(?: (?:em|anh|chi|ban|bot|oi|nhe|nha|a|ah|lac lac))*[\s.!?,~]*$")


def is_smalltalk(text: str) -> bool:
    return bool(SMALLTALK.match(" ".join(fold(text or "").split())))


RECENT_WINDOW_MIN = 15


def recent_tools(db, user_id: int) -> list[str]:
    """Công cụ của câu hỏi gần nhất (≤ 15 phút) của người này — câu nối tiếp ("xuất Excel", "còn NCC khác không") cần
    lại đúng nhóm đó. Lấy từ sổ ý định (ai-CR-137). Hỏng thì [] — chỉ làm mất phần nối tiếp, không làm hỏng câu."""
    try:
        from datetime import timedelta

        from app.modules.agent_hub.model import AgentIntent
        from app.modules.agent_hub.timeutil import now_utc

        row = (db.query(AgentIntent).filter(AgentIntent.user_id == int(user_id or 0),
                                            AgentIntent.created_at >= now_utc() - timedelta(minutes=RECENT_WINDOW_MIN))
               .order_by(AgentIntent.id.desc()).first())
        return [str(t) for t in (row.tools or [])] if row is not None else []
    except Exception:  # noqa: BLE001
        return []


def select(message: str, recent_tools=None) -> set[str] | None:
    """Tên công cụ gửi kèm câu này; None = gửi đủ (không khớp nhóm nào — an toàn hơn đoán).

    ai-CR-183: không khớp nhóm nào nhưng người này VỪA dùng công cụ (≤ 15 phút) → câu nối tiếp ("hạn là thứ 6 tuần
    sau, em tạo luôn nhé") đi với lõi + nhóm cũ, không gửi đủ 72 công cụ (đo 13/10: 9 → 72 giữa hai câu cùng một việc
    làm prompt phình và mất bộ đệm)."""
    picked = set(groups_for(message)) | set(groups_of_tools(recent_tools))
    if not picked:
        return None
    out = set(CORE)
    for name, tools, _rx in _COMPILED:
        if name in picked:
            out |= tools
    return out
