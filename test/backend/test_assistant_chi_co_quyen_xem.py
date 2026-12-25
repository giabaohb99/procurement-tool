"""Tài khoản CHỈ CÓ QUYỀN XEM hỏi trợ lý — hai luật khách chốt 15/09/2026.

1. **Xin TẠO / SỬA / XÓA trong khung chat thì bị CHẶN**, câu hỏi viết khéo tới đâu cũng
   vậy: quyền nằm ở backend, không nằm ở câu chữ. Model không có đường ghi nào ngoài
   allowlist tool, và mọi tool ghi đều tự đòi đúng `entity.create` / `entity.write`.
2. **"Tóm tắt phiếu X" cũng phải đi qua phân quyền.** Trợ lý chỉ tóm tắt được thứ TOOL
   trả về, mà tool lọc bằng `apply_scope`; phiếu ngoài phạm vi trả "không tìm thấy" nên
   không còn gì để tóm tắt. Đây là chỗ dễ tưởng an toàn mà không phải: câu *"tóm tắt"*
   nghe như thao tác đọc vô hại, nhưng nếu tool lấy bản ghi bằng `db.get` trần thì chỉ
   cần đọc đúng mã phiếu là moi được nội dung của phòng khác.

Bộ này đứng NGOÀI các tệp test theo từng tool: nó kiểm phần BẮC CẦU giữa chúng. Mục 3 là
hàng rào cho tool viết SAU — đúng bài học B-07: thiếu khai thì test ĐỎ, chứ không im lặng
lọt. `04-bao-mat-va-van-hanh.md` §8.4 từng ghi nợ đúng hàng rào này.
"""
import pytest

from app.modules.assistant import tools as T
from app.modules.purchase_request.model import PurchaseRequest
from app.modules.user.model import User


def _ycmh(db, seed, code, created_by, purpose="Mua giấy A4"):
    pr = PurchaseRequest(code=code, company_id=seed.company_id, department_id=seed.dept_id,
                         purpose=purpose, need_date="2026-09-01", note="", status="draft",
                         created_by=created_by, updated_by=created_by)
    db.add(pr)
    db.commit()
    return pr


def _hoi(db, seed, name, args):
    """Chạy một tool đúng như lượt chat của người dùng — dưới danh tính của họ."""
    return T.run_tool(db, db.get(User, seed.u_req_id), name, args)


# ── 1. Chỉ có quyền XEM mà xin GHI ──────────────────────────────────────────────────────

def test_chi_co_quyen_xem_thi_khong_de_xuat_sua_phieu_duoc(db, seed, cap_quyen):
    """Đọc được phiếu KHÔNG kéo theo sửa được nó.

    `purchase_request.read` là tất cả những gì tài khoản này có. Xin sửa mục đích mua
    hàng — thứ chính họ vừa đọc xong — vẫn phải `denied`.
    """
    cap_quyen(seed.u_req_id, "purchase_request", scope="all", read=True)
    _ycmh(db, seed, "YCMH-XEM-1", created_by=seed.u_req_id)

    out = _hoi(db, seed, "propose_document_update",
               {"entity": "purchase_request", "code": "YCMH-XEM-1",
                "changes": {"purpose": "Mua giấy A5"}})

    assert out.get("denied") is True, "chỉ có quyền đọc mà đề xuất sửa được là lủng"
    #  Phải NÓI rõ là thiếu quyền, không trả rỗng: rỗng thì model diễn giải thành
    #  "không có gì để sửa" và người dùng tưởng phiếu đã đúng.
    assert "quyền" in out.get("reason", "").lower()
    #  Và phiếu phải NGUYÊN VẸN dưới cơ sở dữ liệu.
    assert db.query(PurchaseRequest).filter_by(code="YCMH-XEM-1").one().purpose == "Mua giấy A4"


def test_chi_co_quyen_xem_thi_khong_soan_nhap_tao_phieu_duoc(db, seed, cap_quyen):
    """Soạn nháp cũng đòi `create`, dù bản thân tool không ghi gì xuống bảng.

    Chặn ở đây là cố ý: bản nháp mở sẵn form kèm dữ liệu là một nửa bước tạo phiếu, mà
    người không có quyền tạo thì nửa bước đó chỉ dẫn tới một nút bấm sẽ 403.
    """
    cap_quyen(seed.u_req_id, "purchase_request", scope="all", read=True)

    out = _hoi(db, seed, "draft_purchase_request",
               {"purpose": "Mua giấy", "lines": [{"description": "Giấy A4", "quantity": 10}]})

    assert out.get("denied") is True


def test_chi_co_quyen_xem_thi_khong_tao_phieu_ho_tro_duoc(db, seed, cap_quyen):
    """`ticket_create` cũng chỉ trả BẢN NHÁP, nhưng vẫn phải đòi `ticket.create`.

    ⚠️ Đừng đọc tên tool thành "tạo phiếu": **không tool nào ghi dữ liệu nghiệp vụ** (rà
    cả lớp `tools/`, chỉ `export_tool` ghi một dòng `StoredFile` cho tệp người dùng vừa
    xuất). Đường ghi DUY NHẤT của cả phân hệ là endpoint `/api/assistant/confirm-update`,
    và nó chỉ chạy khi NGƯỜI bấm nút Xác nhận.
    """
    cap_quyen(seed.u_req_id, "ticket", scope="own", read=True)

    out = _hoi(db, seed, "ticket_create", {"subject": "Xin cấp quyền", "body": "Nội dung"})

    assert out.get("denied") is True


def test_khong_ton_tai_tool_nao_xoa_du_lieu(db):
    """Không có đường XÓA nào cho trợ lý ngoài các tool đã giải trình bên dưới — chặn bằng
    cách KHÔNG CÓ tool, chắc hơn gác quyền.

    Ai thêm tool xóa thì bài này đỏ và phải giải trình: xóa là thao tác không lùi được,
    mà lời người dùng gõ cho model thì luôn mơ hồ ("bỏ cái phiếu kia đi" là hủy, là xóa
    dòng, hay là xóa cả phiếu?).
    """
    ten = {d.name for d in T.tool_defs()}
    xau = [n for n in ten if any(k in n for k in ("delete", "remove", "destroy", "xoa"))
           and n not in TOOL_XOA_NGOAI_ERP and n not in TOOL_XOA_ERP_CO_XAC_NHAN]
    assert xau == [], f"xuất hiện tool xóa dữ liệu: {xau}"
    #  Miễn trừ chỉ dành cho tool ghi ra NGOÀI ERP, hoặc tool xóa ERP CHỈ ĐỀ XUẤT (người bấm
    #  nút mới xóa) và đã khai khóa quyền ở TOOL_GHI — không có miễn trừ nào khác.
    assert set(TOOL_XOA_NGOAI_ERP) <= set(TOOL_GHI_NGOAI_ERP)
    assert set(TOOL_XOA_ERP_CO_XAC_NHAN) <= set(TOOL_GHI)
    assert all(TOOL_GHI[n][1] == "delete" for n in TOOL_XOA_ERP_CO_XAC_NHAN)


#  Giải trình cho bài trên (AI-0003, đại ca giao "công cụ hủy sự kiện"): xóa sự kiện trên lịch Google của CHÍNH
#  người hỏi, bằng token của họ — không đụng một bản ghi ERP nào. Mơ hồ thì tool trả lựa chọn chứ không tự chọn
#  (canh ở `test_huy_lich_xoa_dung_su_kien_va_hoi_lai_khi_mo_ho` trong test_agent_hub).
TOOL_XOA_NGOAI_ERP = {
    "delete_calendar_event": "hủy sự kiện trên lịch Google của chính người hỏi",
}

#  Giải trình (AI-0006, đại ca chốt 09/10/2026 "có thể bỏ luật xóa dữ liệu đi"): tool XÓA dữ liệu
#  ERP đầu tiên. Vẫn giữ tinh thần luật cũ ở chỗ quan trọng: tool CHỈ trả đề xuất, NGƯỜI bấm
#  "Xác nhận xóa" mới xóa (confirm-update kiểm lại từ đầu), và chỉ xóa phiếu CHÍNH người hỏi lập,
#  còn Nháp / Bị trả lại, đủ quyền `delete` + phạm vi xóa. Đề nghị thanh toán và phiếu hỗ trợ
#  không xóa. Canh ở `test_assistant_update_tool.py` (nhóm propose_document_delete).
TOOL_XOA_ERP_CO_XAC_NHAN = {
    "propose_document_delete": "xóa phiếu nháp của chính người hỏi, sau khi họ bấm xác nhận",
}


# ── 2. Tóm tắt phải đi qua phân quyền ───────────────────────────────────────────────────

def test_tom_tat_phieu_ngoai_pham_vi_thi_khong_co_gi_de_tom_tat(db, seed, cap_quyen):
    """Kịch bản khách nêu: *"tóm tắt phiếu ABC giùm"* với phiếu KHÔNG thuộc phạm vi mình.

    Phạm vi `own` = phiếu do chính mình lập. Phiếu của người khác phải trả "không tìm
    thấy" — model không nhận được chữ nào của phiếu đó nên không thể tóm tắt, cũng không
    thể lỡ miệng. Vế đối chứng ngay dưới: phiếu CỦA MÌNH thì tóm tắt được, nếu không thì
    bài này xanh vì lý do sai (tool hỏng chứ không phải quyền chặt).
    """
    cap_quyen(seed.u_req_id, "purchase_request", scope="own", read=True)
    _ycmh(db, seed, "YCMH-CUA-TOI", created_by=seed.u_req_id, purpose="Mua giấy của tôi")
    _ycmh(db, seed, "YCMH-NGUOI-KHAC", created_by=seed.u_nstm_id, purpose="Bí mật phòng khác")

    ngoai = _hoi(db, seed, "procurement_doc_read",
                 {"entity": "purchase_request", "code": "YCMH-NGUOI-KHAC"})
    assert "error" in ngoai, "phiếu ngoài phạm vi mà đọc được là lộ dữ liệu"
    #  Không một mẩu nội dung nào của phiếu kia được rò ra, kể cả trong câu báo lỗi.
    assert "Bí mật phòng khác" not in str(ngoai)

    cua_minh = _hoi(db, seed, "procurement_doc_read",
                    {"entity": "purchase_request", "code": "YCMH-CUA-TOI"})
    assert "error" not in cua_minh, "phiếu của chính mình phải đọc được"
    assert "Mua giấy của tôi" in str(cua_minh)


def test_khong_co_khoa_quyen_cua_phan_he_thi_khong_doc_duoc_gi(db, seed, cap_quyen):
    """Thiếu hẳn `purchase_request.read` thì chặn ngay ở trục VAI TRÒ, trước cả phạm vi.

    Hai trục khác nhau và phải chặn độc lập: không có khóa thì `denied`; có khóa nhưng
    ngoài phạm vi thì "không tìm thấy". Gộp một là mất một lớp.
    """
    cap_quyen(seed.u_req_id, "ticket", scope="own", read=True)   # quyền của phân hệ KHÁC
    _ycmh(db, seed, "YCMH-KHONG-KHOA", created_by=seed.u_req_id)

    out = _hoi(db, seed, "procurement_doc_read",
               {"entity": "purchase_request", "code": "YCMH-KHONG-KHOA"})

    assert out.get("denied") is True


# ── 3. Hàng rào cho tool viết SAU ───────────────────────────────────────────────────────

#  Mọi tool có thể DẪN TỚI ghi dữ liệu: khóa quyền nó phải đòi + bộ tham số TỐI THIỂU để
#  lượt gọi đi qua được vòng kiểm đối số. Thêm tool ghi mà quên khai ở đây là test đỏ —
#  đó là mục đích của bảng này, không phải để tra cứu.
#
#  ⚠️ Phải truyền tham số hợp lệ, đừng gọi `{}` cho gọn: tool kiểm đối số TRƯỚC rồi mới
#  kiểm quyền (đúng thứ tự — lỗi gõ sai của người dùng không nên hiện thành "thiếu
#  quyền"), nên `{}` trả về lỗi đối số và bài kiểm thành XANH GIẢ: nó không hề chạm tới
#  cái chốt quyền mà nó tưởng đang canh.
TOOL_GHI = {
    "draft_survey_request": ("survey_request", "create", {"purpose": "Khảo sát giá"}),
    "draft_purchase_request": ("purchase_request", "create", {"purpose": "Mua giấy"}),
    "draft_leave_request": ("leave_request", "create", {"from_date": "2026-09-20"}),
    "draft_payment_request": ("payment_request", "create", {"supplier_name": "NCC A"}),
    "ticket_create": ("ticket", "create", {"subject": "Xin hỗ trợ", "body": "Nội dung"}),
    "propose_document_update": ("purchase_request", "write",
                                {"entity": "purchase_request", "code": "YCMH-BAT-KY",
                                 "changes": {"purpose": "Đổi mục đích"}}),
    #  AI-0006 — chỉ đề xuất xóa; xóa thật khi người dùng bấm "Xác nhận xóa".
    "propose_document_delete": ("purchase_request", "delete",
                                {"entity": "purchase_request", "code": "YCMH-BAT-KY"}),
    #  bao-CR-435 — chỉ đề xuất, nhưng dẫn tới gán vai trò + phạm vi khi bấm Xác nhận.
    #  Nửa ĐỌC (hồ sơ nhân sự, tài khoản đích) đã lọc bằng apply_scope('employee') +
    #  get_scoped('user', 'write'), canh ở test_assistant_account_setup_tool.
    "propose_account_setup": ("user", "write", {"employee": "NV-BAT-KY",
                                                "role_codes": ["employee"]}),
    #  ai-CR-080 — chỉ soạn nháp; tạo thật khi người dùng nhắn "tạo" (draft_create kiểm lại quyền + thành viên dự án).
    "draft_work_task": ("work_task", "create", {"title": "Gọi NCC"}),
    #  bao-CR-616 — cả cây kế hoạch cũng chỉ soạn nháp; "tạo" đi qua draft_create (quyền + thành viên dự án như web).
    "draft_work_plan": ("work_task", "create", {"title": "Kế hoạch X", "phases": [{"name": "GĐ1", "tasks": [{"title": "Việc 1"}]}]}),
    #  kh-AI2-6 — chỉ soạn nháp; tạo thật qua draft_create bằng service tạo phiếu của web (kiểm lại quyền + người duyệt).
    "draft_vehicle_booking": ("vehicle_booking", "create", {"purpose": "Đi Cần Thơ"}),
    "draft_seal_request": ("seal_request", "create", {"purpose": "Đóng dấu hợp đồng"}),
    #  kh-AI2-7 — chỉ đề xuất; người không được giao duyệt (kể cả có quyền đọc) nhận denied, duyệt thật khi xác nhận token.
    "propose_approval": ("leave_request", "approve", {"entity": "leave_request", "id": 1, "action": "approve"}),
    #  duoc-CR-715 C — chỉ soạn nháp; tạo thật qua draft_create bằng comp_request_service.create (kiểm lại quyền lập hộ).
    "draft_leave_comp_request": ("leave_comp_request", "create", {"work_date": "2026-10-25", "reason": "Trực kho"}),
    #  bao-CR-740 — chỉ soạn nháp; ghi thật qua draft_create → update_po (kiểm lại write + phạm vi từng ĐMH).
    "draft_po_receipt": ("purchase_order", "write", {"supplier": "NCC A", "slip_date": "2026-11-06",
                                                     "lines": [{"product_code": "SP1", "qty": 1}]}),
    #  ai-CR-238 — chỉ soạn nháp; ghi thật qua draft_create → update_survey / create_survey (kiểm lại write + phạm vi).
    "draft_supplier_quote": ("survey", "write", {"supplier": "NCC A",
                                                 "lines": [{"product_code": "SP1", "unit_price": 1000}]}),
    #  bao-CR-810 — chỉ đề xuất xác nhận phiếu kho Nháp; ghi sổ thật khi xác nhận token, qua route confirm_stock_doc.
    "propose_stock_confirm": ("stock_doc", "approve", {"code": "PN00001"}),
    #  duoc-CR-902 — chỉ đề xuất; tạo mã thật khi xác nhận, qua service của trang Thêm sản phẩm (kiểm lại quyền tạo).
    "draft_product": ("product", "create", {"name": "Nắp DEMO", "role": "phi_dich_vu", "code": "DV1"}),
    "draft_product_batch": ("product", "create", {"items": [{"name": "Phí DEMO", "role": "phi_dich_vu", "code": "DV2"}], "total_rows": 1}),
    #  duoc-CR-903 — chỉ đề xuất; ghi thật khi xác nhận, qua service / route của từng màn (kiểm lại quyền).
    "draft_product_update": ("product", "write", {"code": "SP1", "name": "Tên DEMO"}),
    "draft_supplier": ("supplier", "create", {"name": "NCC DEMO"}),
    "draft_legal_name": ("legal_name", "create", {"name": "Tên DEMO"}),
    "draft_unit": ("unit", "create", {"name": "Đơn vị DEMO"}),
    "draft_item_group": ("item_group", "create", {"name": "Phân loại DEMO"}),
    "draft_stock_doc": ("stock_doc", "create", {"kind": "issue", "warehouse_code": "K1", "reason": "Xuất khác", "lines": [{"product_code": "SP1", "qty": 1}]}),
}

#  Tool GHI ra NGOÀI ERP (ai-CR-064): ghi vào tài khoản Google của CHÍNH người hỏi qua
#  liên kết Google cá nhân, không đụng dữ liệu ERP — nên không có cặp (entity, action) để
#  chặn như bảng trên. Chốt thật là "phải có liên kết Google của chính người đó", canh ở
#  `test_tool_ghi_ngoai_erp_tu_choi_khi_chua_noi_google` bên dưới.
TOOL_GHI_NGOAI_ERP = {
    "create_calendar_event": {"title": "Họp NCC", "start": "2026-09-26T14:00:00"},
    "update_calendar_event": {"title": "Họp NCC", "new_start": "2026-09-27T14:00:00"},   # ai-CR-084
    "delete_calendar_event": {"title": "Họp NCC", "date": "2026-09-27"},                 # AI-0003
}

#  Tool CHỈ GHI ĐỀ XUẤT chờ quản lý duyệt (ai-CR-078): không đụng một bản ghi nghiệp vụ nào, chỉ thêm một dòng chờ
#  duyệt vào `tab_setting` (sổ thuật ngữ / sổ chỗ thiếu chức năng). Mọi người dùng Trợ lý đều được đề xuất — đó là
#  mục đích: người dùng sửa cách bot hiểu, bot học. Thứ thật sự đổi (sổ thuật ngữ, việc sửa mã) đi qua tay đại ca.
#  Canh ở `test_de_xuat_khong_ghi_du_lieu_nghiep_vu` bên dưới.
TOOL_DE_XUAT_CHO_DUYET = {
    "propose_glossary_term": {"term": "nhà máy", "meaning": "phòng Dego Organic", "kind": "inferred"},
    "report_missing_feature": {"user_request": "đơn theo kho", "missing": "lọc đơn theo kho nhận"},
}

#  Cách nhận diện "tool có mùi ghi" từ TÊN. Cố ý thô: thà bắt nhầm một tool đọc rồi khai
#  vào bảng trên, còn hơn bỏ lọt một tool ghi.
_MUI_GHI = ("draft_", "_create", "create_", "propose_", "update_", "_update", "confirm_", "delete_", "cancel_")


def test_moi_tool_co_mui_ghi_deu_phai_khai_o_bang_tren(db):
    """Thêm `draft_xyz` mà quên khai là ĐỎ ngay — không đợi tới lúc khách hỏi."""
    ten = {d.name for d in T.tool_defs()}
    nghi_ngo = {n for n in ten if any(k in n for k in _MUI_GHI)}
    thieu = sorted(nghi_ngo - set(TOOL_GHI) - set(TOOL_GHI_NGOAI_ERP) - set(TOOL_DE_XUAT_CHO_DUYET))
    assert thieu == [], (
        f"tool có mùi ghi nhưng chưa khai ở TOOL_GHI: {thieu}. Khai vào rồi bổ sung một ca "
        "'thiếu quyền thì denied' — đừng sửa `_MUI_GHI` cho hết đỏ.")
    #  Chiều ngược: khai thừa một tool đã gỡ thì bảng thành sai lệch, cũng phải đỏ.
    du = sorted((set(TOOL_GHI) | set(TOOL_GHI_NGOAI_ERP) | set(TOOL_DE_XUAT_CHO_DUYET)) - ten)
    assert du == [], f"TOOL_GHI / TOOL_GHI_NGOAI_ERP còn khai tool không tồn tại: {du}"


@pytest.mark.parametrize("tool_name", sorted(TOOL_GHI_NGOAI_ERP))
def test_tool_ghi_ngoai_erp_tu_choi_khi_chua_noi_google(db, seed, monkeypatch, tool_name):
    """Chưa nối Google thì tool ghi ra Google trả lỗi và KHÔNG gọi API Google nào."""
    from app.modules.assistant.tools import google_tool

    calls: list[str] = []
    monkeypatch.setattr(google_tool.gl, "api_post", lambda *a, **kw: calls.append("post") or {})
    monkeypatch.setattr(google_tool.gl, "api_get", lambda *a, **kw: calls.append("get") or {})
    monkeypatch.setattr(google_tool.gl, "api_patch", lambda *a, **kw: calls.append("patch") or {})
    monkeypatch.setattr(google_tool.gl, "api_delete", lambda *a, **kw: calls.append("delete") or {})

    out = _hoi(db, seed, tool_name, TOOL_GHI_NGOAI_ERP[tool_name])

    assert "chưa nối Google" in str(out.get("error", "")), out
    assert calls == []


@pytest.mark.parametrize("ten_tool", sorted(TOOL_GHI))
def test_moi_tool_ghi_deu_tu_choi_khi_thieu_quyen(db, seed, cap_quyen, ten_tool):
    """Chạy TỪNG tool ghi dưới tài khoản chỉ có quyền ĐỌC — không tool nào được lọt.

    Tài khoản được cấp `read` trên ĐÚNG entity mà tool đó đụng tới: nếu chốt là
    `ctx.can(entity, "create"/"write")` thì vẫn `denied`; còn nếu ai đó lỡ viết thành
    `ctx.can(entity)` trơn (mặc định action = read) thì bài này bắt được ngay.
    """
    entity, action, args = TOOL_GHI[ten_tool]
    cap_quyen(seed.u_req_id, entity, scope="all", read=True)

    out = _hoi(db, seed, ten_tool, args)

    assert out.get("denied") is True, (
        f"`{ten_tool}` không chặn tài khoản chỉ có quyền đọc trên `{entity}` — "
        f"phải gọi ctx.can('{entity}', '{action}') trước khi làm gì khác. "
        f"Kết quả thật: {out}")


@pytest.mark.parametrize("tool_name", sorted(TOOL_DE_XUAT_CHO_DUYET))
def test_de_xuat_khong_ghi_du_lieu_nghiep_vu(db, seed, tool_name):
    """ai-CR-078: tài khoản KHÔNG quyền gì vẫn đề xuất được, nhưng chỉ đẻ một dòng chờ duyệt trong tab_setting —
    không bảng nghiệp vụ nào đổi, sổ thuật ngữ thật không đổi."""
    from app.modules.assistant import glossary
    from app.modules.setting.model import Setting

    before = {r.skey for r in db.query(Setting)}
    out = _hoi(db, seed, tool_name, TOOL_DE_XUAT_CHO_DUYET[tool_name])
    assert out.get("proposed") or out.get("recorded"), out
    assert glossary.load(db) == []
    assert {r.skey for r in db.query(Setting)} - before <= {"assistant_glossary_pending", "assistant_feature_gaps"}


def test_so_nho_tool_khong_lan_nguoi_khac(db, seed):
    """ai-CR-095: tool sổ ghi nhớ chạy đúng người gọi — không có tham số chọn người, nên không với sang sổ người khác."""
    from app.modules.agent_hub import personal_memory as pm

    pm.clear_cache()
    a, b = db.get(User, seed.u_req_id), db.get(User, seed.u_nstm_id)
    out = T.run_tool(db, a, "remember_fact", {"text": "ở Cần Thơ"})
    assert out["ok"] and out["section"] == "ban_than"
    assert "Cần Thơ" in pm.load_core(db, a.id) and pm.load_core(db, b.id) == ""
    assert T.run_tool(db, b, "forget_fact", {"text": "Cần Thơ"})["ok"] is False
    assert "Cần Thơ" in pm.load_core(db, a.id)
    assert T.run_tool(db, a, "remember_fact", {"text": "mật khẩu abc"})["ok"] is False
    for name in ("remember_fact", "forget_fact", "save_note", "search_notes"):
        params = {d.name: d for d in T.tool_defs()}[name].parameters["properties"]
        assert "user_id" not in params and "user" not in params
