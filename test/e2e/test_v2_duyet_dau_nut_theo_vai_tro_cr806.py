"""duoc-CR-806 — Duyệt dấu: dải nút theo vai trò trên trang chi tiết phiếu (frontend-v2).

Yêu cầu (phản hồi Nhân sự trên deverp, phiếu DD872):
  1. Người yêu cầu sửa được phiếu Chờ duyệt.
  2. Ẩn khối Luồng duyệt nhiều bước; người yêu cầu thấy Chỉnh sửa + Hủy yêu cầu; TBP được
     chỉ định cho ĐÚNG phiếu đó thấy Duyệt + Yêu cầu chỉnh sửa + Từ chối.

Mỗi bài chạy HAI LẦN: đường duyệt một bước cũ (cờ bộ máy tắt — mặc định local) và luồng
nhiều bước hai chặng giống DD872 (chặng 1 = TBP chọn trên phiếu, chặng 2 = admin đóng vai
Pháp lý). Luồng tạm được dựng trước và gỡ sau, cờ bộ máy trả về đúng trạng thái cũ.

Vai trò (dữ liệu demo local):
  · TESTREQ — người yêu cầu (có create/write, KHÔNG có approve);
  · DEMOTP  — Trần Trưởng Phòng, TBP được chọn trên phiếu (người duyệt mặc định của TESTREQ);
  · admin   — có quyền approve phạm vi tất cả nhưng KHÔNG được giao phiếu (đường một bước);
              ở luồng nhiều bước thì là người duyệt chặng 2.

Không đăng nhập qua form: `/api/auth/login` giới hạn 10 lần/phút mà cả tệp cần hơn thế.
Phiên được mở thật bằng `start_session` trong container api (vé gắn phiên như đăng nhập
thường), rồi nạp vào localStorage trước khi trang chạy. Phiếu tạo qua API của chính người
yêu cầu (tạo nháp → đính chứng từ → gửi duyệt), cuối bài xóa mềm.

Chạy (stack docker + giao diện v2 đang chạy; mặc định cổng 5174 của `npm run dev` trên máy,
đổi bằng E2E_V2_URL, vd http://localhost:8083 cho container erp):
    pytest test/e2e/test_v2_duyet_dau_nut_theo_vai_tro_cr806.py --browser-channel chrome -v
"""
import json
import os
import subprocess
import uuid
from pathlib import Path

import pytest
from playwright.sync_api import Browser, Page, Playwright, expect

V2_URL = os.environ.get("E2E_V2_URL", "http://localhost:5174")
REPO_ROOT = Path(__file__).resolve().parents[2]
#  Vào route lần đầu Vite mới dịch nhánh phân hệ — có thể >30s (xem test_v2_pham_vi_giao_dien.py).
CHO_MS = 90000

REQUESTER, APPROVER, OTHER = "TESTREQ", "DEMOTP", "admin"
FLOW_CODE = "E2E-CR806"

#  PNG 1x1 — đủ để cổng gửi duyệt thấy "có ít nhất 1 chứng từ".
PNG_1PX = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010806000000"
    "1f15c4890000000d49444154789c6360000002000154a24f5d0000000049454e44ae426082")


# ── Chạy Python trong container api ──────────────────────────────────────────

def run_in_api(script: str) -> str:
    """Chạy một đoạn Python trong container api, trả stdout (dòng cuối là JSON)."""
    done = subprocess.run(
        ["docker", "compose", "exec", "-T", "api", "python", "-"],
        input="import app.core.all_models  # noqa\n" + script,
        text=True, capture_output=True, cwd=REPO_ROOT, timeout=120,
    )
    if done.returncode != 0:
        raise RuntimeError(f"Lỗi chạy trong container api:\n{done.stderr[-2000:]}")
    return done.stdout.strip().splitlines()[-1]


MINT_SESSIONS = """
import json
from app.core.auth import create_access_token, create_refresh_token
from app.core.database import SessionLocal
from app.modules.login_session.service import start_session
from app.modules.user.model import User
db = SessionLocal()
out = {}
for code in CODES:
    u = db.query(User).filter(User.email == code).first()
    s = start_session(db, u, ip="127.0.0.1", user_agent="e2e-cr806")
    db.commit()
    out[code] = {"id": u.id, "employee_id": u.employee_id,
                 "access": create_access_token(u.id, s.token_id, s.token_version),
                 "refresh": create_refresh_token(u.id, s.token_id, s.token_version)}
print(json.dumps(out))
"""

#  Đặt local về đúng đường duyệt cần thử. In ra trạng thái CŨ (cờ + luồng tạm) để trả về
#  NGUYÊN TRẠNG — người chạy có thể đang bật luồng tạm để thử tay, gỡ bừa là phiếu mới của
#  họ lặng lẽ rơi về đường một bước.
SET_PATH = """
import json
from app.core.database import SessionLocal
from app.modules.approval.flow_model import (APPROVER_EMPLOYEE, APPROVER_FIELD, SKIP_NONE,
                                             ApprovalFlow, ApprovalNode, ApprovalSwitch)
db = SessionLocal()
sw = db.query(ApprovalSwitch).filter(ApprovalSwitch.entity == "seal_request").first()
flow = db.query(ApprovalFlow).filter(ApprovalFlow.entity == "seal_request",
                                     ApprovalFlow.code == FLOW_CODE).first()
before = {"switch": bool(sw and sw.is_enabled), "flow_active": bool(flow and flow.is_active)}
if sw is None:
    sw = ApprovalSwitch(entity="seal_request", is_enabled=False); db.add(sw)
sw.is_enabled = ENGINE_ON
if ENGINE_ON:
    if flow is None:
        flow = ApprovalFlow(entity="seal_request", code=FLOW_CODE, name="E2E CR806 hai chặng",
                            priority=9999)
        db.add(flow); db.flush()
    flow.is_active = True
    db.query(ApprovalNode).filter(ApprovalNode.flow_id == flow.id).delete()
    db.add(ApprovalNode(flow_id=flow.id, seq=1, name="Trưởng bộ phận (chọn trên phiếu)",
                        approver_kind=APPROVER_FIELD, approver_ref="first_approver_employee_id",
                        skip_duplicate=SKIP_NONE))
    db.add(ApprovalNode(flow_id=flow.id, seq=2, name="Pháp lý kiểm tra",
                        approver_kind=APPROVER_EMPLOYEE, approver_ref=str(STEP2_EMPLOYEE_ID),
                        skip_duplicate=SKIP_NONE))
db.commit()
print(json.dumps(before))
"""

RESTORE_PATH = """
import json
from app.core.database import SessionLocal
from app.modules.approval.flow_model import ApprovalFlow, ApprovalSwitch
db = SessionLocal()
sw = db.query(ApprovalSwitch).filter(ApprovalSwitch.entity == "seal_request").first()
if sw is not None:
    sw.is_enabled = BEFORE["switch"]
db.query(ApprovalFlow).filter(ApprovalFlow.entity == "seal_request",
                              ApprovalFlow.code == FLOW_CODE).update({"is_active": BEFORE["flow_active"]})
db.commit()
print(json.dumps({"ok": True}))
"""


# ── Fixture ──────────────────────────────────────────────────────────────────

@pytest.fixture(scope="module")
def sessions():
    script = f"CODES = {json.dumps([REQUESTER, APPROVER, OTHER])}\n" + MINT_SESSIONS
    return json.loads(run_in_api(script))


@pytest.fixture(scope="module", params=["mot_buoc", "nhieu_buoc"])
def path(request, sessions):
    """Đường duyệt của phiếu: một bước cũ, hoặc luồng nhiều bước hai chặng như DD872.

    Cả hai lượt đều ĐẶT trạng thái (không giả định local đang tắt) rồi trả về nguyên trạng.
    """
    script = (f"FLOW_CODE = {FLOW_CODE!r}\n"
              f"ENGINE_ON = {request.param == 'nhieu_buoc'!r}\n"
              f"STEP2_EMPLOYEE_ID = {sessions[OTHER]['employee_id']}\n" + SET_PATH)
    before = json.loads(run_in_api(script))
    yield request.param
    run_in_api(f"FLOW_CODE = {FLOW_CODE!r}\nBEFORE = {before!r}\n" + RESTORE_PATH)


@pytest.fixture()
def api(playwright: Playwright, sessions):
    """Gọi API dưới tên từng người: `api(code).get(...)`."""
    contexts = {}

    def as_user(code: str):
        if code not in contexts:
            contexts[code] = playwright.request.new_context(
                base_url=V2_URL,
                extra_http_headers={"Authorization": f"Bearer {sessions[code]['access']}"})
        return contexts[code]

    yield as_user
    for ctx in contexts.values():
        ctx.dispose()


def ok_data(response):
    assert response.ok, f"{response.status} {response.text()[:300]}"
    return response.json()["data"]


@pytest.fixture()
def seal(api, sessions, path):
    """Phiếu Chờ duyệt mới của TESTREQ, TBP = DEMOTP. Cuối bài xóa mềm bằng admin."""
    req_api = api(REQUESTER)
    me = ok_data(req_api.get("/api/auth/me"))
    company_id = me.get("company_id") or 1
    created = ok_data(req_api.post("/api/seal-requests", data={
        "purpose": f"E2E CR806 {path} {uuid.uuid4().hex[:6]}",
        "company_ids": [company_id],
        "first_approver_id": sessions[APPROVER]["id"],
        "note": "E2E ghi chú người gửi",
    }))
    #  Xóa trong `finally`: lỗi giữa chừng (đính tệp, gửi duyệt, sai đường duyệt) mà không
    #  dọn thì phiếu rác ở lại local — đã gặp 09/12/2026, sót 2 phiếu.
    try:
        ok_data(req_api.post("/api/attachments", multipart={
            "entity": "seal_request", "entity_id": str(created["id"]), "doc_type": "signed_doc",
            "files": {"name": "chung-tu.png", "mimeType": "image/png", "buffer": PNG_1PX},
        }))
        submitted = ok_data(req_api.post(f"/api/seal-requests/{created['id']}/submit"))
        assert submitted["status"] == 2
        assert submitted["approval_running"] is (path == "nhieu_buoc")
        yield submitted
    finally:
        #  Đường xóa dọn luôn phiên duyệt — không thì việc treo trong hộp của DEMOTP.
        api(OTHER).delete(f"/api/seal-requests/{created['id']}")


@pytest.fixture()
def open_as(browser: Browser, api, sessions):
    """Mở trang chi tiết phiếu dưới tên một người — phiên nạp sẵn vào localStorage."""
    contexts = []

    def _open(code: str, seal_id: int) -> Page:
        user = ok_data(api(code).get("/api/auth/me"))
        s = sessions[code]
        context = browser.new_context()
        context.add_init_script(
            "localStorage.setItem('erp.access_token', %s);"
            "localStorage.setItem('erp.refresh_token', %s);"
            "localStorage.setItem('erp.user', %s);"
            % (json.dumps(s["access"]), json.dumps(s["refresh"]), json.dumps(json.dumps(user))))
        contexts.append(context)
        page = context.new_page()
        page.goto(f"{V2_URL}/approval-seal/{seal_id}")
        page.wait_for_load_state("networkidle", timeout=CHO_MS)
        return page

    yield _open
    for context in contexts:
        context.close()


# ── Bộ chọn nút ──────────────────────────────────────────────────────────────

def button(page: Page, name: str):
    return page.get_by_role("button", name=name, exact=True)


def expect_requester_buttons(page: Page, visible: bool) -> None:
    for name in ("Chỉnh sửa", "Hủy yêu cầu"):
        if visible:
            expect(button(page, name)).to_be_visible(timeout=CHO_MS)
        else:
            expect(button(page, name)).to_have_count(0)


def expect_approver_buttons(page: Page, visible: bool) -> None:
    for name in ("Duyệt", "Yêu cầu chỉnh sửa", "Từ chối"):
        if visible:
            expect(button(page, name)).to_be_visible(timeout=CHO_MS)
        else:
            expect(button(page, name)).to_have_count(0)


def wait_detail(page: Page, seal: dict) -> None:
    expect(page.get_by_role("heading", name=seal["purpose"])).to_be_visible(timeout=CHO_MS)


def shoot(page: Page, name: str) -> None:
    """Chụp cột phải (Lịch sử phê duyệt + Tiến trình) khi đặt E2E_SHOT_DIR — để người duyệt
    giao diện xem tận mắt. Không đặt thì bỏ qua, bài kiểm không phụ thuộc ảnh."""
    folder = os.environ.get("E2E_SHOT_DIR")
    if not folder:
        return
    page.set_viewport_size({"width": 1440, "height": 1700})
    column = page.get_by_text("Lịch sử phê duyệt", exact=True).locator(
        "xpath=ancestor::div[contains(@class,'flex-col')][last()]")
    target = column if column.count() else page
    target.screenshot(path=os.path.join(folder, f"{name}.png"))


def status_of(api, seal_id: int) -> int:
    return ok_data(api(REQUESTER).get(f"/api/seal-requests/{seal_id}"))["status"]


def confirm_in_dialog(page: Page, button_name: str, reason: str | None = None) -> None:
    """Bấm nút xác nhận trong hộp thoại rồi CHỜ hộp thoại đóng.

    ⚠️ Hộp thoại Radix mở thì phần còn lại của trang bị `aria-hidden`, nên mọi câu
    "nút ở đầu trang đã biến mất" (`to_have_count(0)`) qua ngay trong lúc yêu cầu còn
    đang gửi. Lần chạy đầu bài Yêu cầu chỉnh sửa đọc trạng thái khi máy chủ chưa ghi
    xong và đỏ giả. Hộp thoại chỉ đóng khi mutation thành công, nên chờ nó đóng là chờ
    đúng lúc dữ liệu đã đổi.
    """
    dialog = page.get_by_role("dialog")
    expect(dialog).to_be_visible(timeout=CHO_MS)
    if reason is not None:
        dialog.get_by_role("textbox").fill(reason)
    dialog.get_by_role("button", name=button_name, exact=True).click()
    expect(page.get_by_role("dialog")).to_have_count(0, timeout=CHO_MS)


# ── Bài kiểm ─────────────────────────────────────────────────────────────────

def test_requester_sees_edit_and_cancel_but_no_flow_block(open_as, seal):
    page = open_as(REQUESTER, seal["id"])
    wait_detail(page, seal)
    expect_requester_buttons(page, True)
    expect_approver_buttons(page, False)
    #  Khối "Luồng duyệt nhiều bước" đã bỏ (ở luồng nhiều bước thẻ Lịch sử phê duyệt vẫn còn).
    expect(page.get_by_text("Luồng duyệt nhiều bước", exact=False)).to_have_count(0)
    expect(page.get_by_text("Đang chờ người duyệt của bước hiện tại")).to_have_count(0)


def test_requester_edits_pending_and_resubmits(open_as, seal, api, path):
    before = ok_data(api(REQUESTER).get(f"/api/approvals/of/seal_request/{seal['id']}")) \
        if path == "nhieu_buoc" else None
    page = open_as(REQUESTER, seal["id"])
    wait_detail(page, seal)
    #  Chế độ XEM trước: chưa có ô nhập mục đích.
    purpose_box = page.get_by_placeholder("VD: Đóng dấu hợp đồng mua bán với NCC A")
    expect(purpose_box).to_have_count(0)
    button(page, "Chỉnh sửa").click()
    expect(purpose_box).to_be_visible(timeout=CHO_MS)
    new_purpose = seal["purpose"] + " đã sửa"
    purpose_box.fill(new_purpose)
    button(page, "Lưu và gửi duyệt lại").click()
    #  Lưu xong quay về chế độ xem với nội dung mới.
    expect(page.get_by_role("heading", name=new_purpose)).to_be_visible(timeout=CHO_MS)
    expect(button(page, "Chỉnh sửa")).to_be_visible(timeout=CHO_MS)

    detail = ok_data(api(REQUESTER).get(f"/api/seal-requests/{seal['id']}"))
    assert detail["status"] == 2 and detail["purpose"] == new_purpose
    if path == "nhieu_buoc":
        after = ok_data(api(REQUESTER).get(f"/api/approvals/of/seal_request/{seal['id']}"))
        assert after["id"] != before["id"], "phải trình lại thành phiên mới"
        assert after["current_seq"] == 1


def test_requester_cancels_with_reason(open_as, seal, api):
    page = open_as(REQUESTER, seal["id"])
    wait_detail(page, seal)
    button(page, "Hủy yêu cầu").click()
    confirm_in_dialog(page, "Xác nhận", "E2E: lập nhầm phiếu")
    expect(button(page, "Hủy yêu cầu")).to_have_count(0, timeout=CHO_MS)
    expect(button(page, "Chỉnh sửa")).to_have_count(0)
    assert status_of(api, seal["id"]) == 6  # Đã hủy


def test_designated_approver_sees_trio_and_approves(open_as, seal, api, path):
    page = open_as(APPROVER, seal["id"])
    wait_detail(page, seal)
    expect_approver_buttons(page, True)
    expect_requester_buttons(page, False)

    button(page, "Duyệt").click()
    dialog = page.get_by_role("dialog")
    #  Ô tick mặc định CHƯA tick — nút Duyệt trong hộp khóa tới khi tick (case DEMOTP).
    expect(dialog.get_by_role("checkbox")).not_to_be_checked()
    expect(dialog.get_by_role("button", name="Duyệt", exact=True)).to_be_disabled()
    dialog.get_by_text("Tôi xác nhận đã xem và hiểu nội dung của yêu cầu này, đồng ý thực hiện "
                       "phê duyệt theo thẩm quyền của mình").click()
    expect(dialog.get_by_role("button", name="Duyệt", exact=True)).to_be_enabled()
    confirm_in_dialog(page, "Duyệt")
    expect(button(page, "Duyệt")).to_have_count(0, timeout=CHO_MS)

    if path == "mot_buoc":
        assert status_of(api, seal["id"]) == 3  # Đã duyệt
        return
    #  Luồng hai chặng: ký xong chặng 1 thì phiếu vẫn Chờ duyệt, nhưng ĐÃ CÓ CHỮ KÝ —
    #  người yêu cầu hết sửa / hủy, còn người duyệt chặng 2 mới thấy ba nút.
    assert status_of(api, seal["id"]) == 2
    requester_page = open_as(REQUESTER, seal["id"])
    wait_detail(requester_page, seal)
    expect_requester_buttons(requester_page, False)
    #  Thẻ Tiến trình đi ĐỦ các chặng của luồng (phiếu DD869: thiếu chặng Pháp lý nên người
    #  thử tưởng Pháp lý là văn thư), và dòng văn thư ghi người sẽ đóng dấu.
    expect(requester_page.get_by_text("Trưởng bộ phận (chọn trên phiếu) — đã duyệt")).to_be_visible()
    expect(requester_page.get_by_text("Pháp lý kiểm tra — đang chờ")).to_be_visible()
    expect(requester_page.get_by_text("Sẽ đóng dấu", exact=False)).to_be_visible()
    step2_page = open_as(OTHER, seal["id"])
    wait_detail(step2_page, seal)
    expect_approver_buttons(step2_page, True)

    #  Ký nốt chặng 2 → luồng xong, phiếu Đã duyệt. Lịch sử phê duyệt KHÔNG được đọc ra
    #  "đã kết thúc luồng" như xong hẳn: phải nói còn chờ văn thư (phản hồi DD869).
    button(step2_page, "Duyệt").click()
    step2_page.get_by_role("dialog").get_by_text("Tôi xác nhận đã xem và hiểu nội dung").click()
    confirm_in_dialog(step2_page, "Duyệt")
    assert status_of(api, seal["id"]) == 3
    final_page = open_as(REQUESTER, seal["id"])
    wait_detail(final_page, seal)
    expect(final_page.get_by_text("Đang chờ Văn thư đóng dấu")).to_be_visible(timeout=CHO_MS)
    expect(final_page.get_by_text("đã chuyển phiếu sang Văn thư đóng dấu")).to_be_visible()
    expect(final_page.get_by_text("đã kết thúc luồng")).to_have_count(0)
    shoot(final_page, "1-da-duyet-cho-van-thu")

    #  Văn thư bấm Hoàn thành đóng dấu (local chưa phân công văn thư → admin, người có
    #  quyền ghi phạm vi tất cả, bấm thay). Mốc chờ phải đổi thành "đã đóng dấu".
    stamp_page = open_as(OTHER, seal["id"])
    wait_detail(stamp_page, seal)
    button(stamp_page, "Hoàn thành đóng dấu").click()
    expect(button(stamp_page, "Hoàn thành đóng dấu")).to_have_count(0, timeout=CHO_MS)
    assert status_of(api, seal["id"]) == 4  # Hoàn thành
    stamper = ok_data(api(REQUESTER).get(f"/api/seal-requests/{seal['id']}"))["completed_by_name"] or "Văn thư"
    done_page = open_as(REQUESTER, seal["id"])
    wait_detail(done_page, seal)
    expect(done_page.get_by_text(f"{stamper} đã đóng dấu")).to_be_visible(timeout=CHO_MS)
    expect(done_page.get_by_text("Đang chờ Văn thư đóng dấu")).to_have_count(0)
    expect(done_page.get_by_text("Văn thư đã đóng dấu", exact=True)).to_be_visible()  # thẻ Tiến trình
    shoot(done_page, "2-van-thu-da-dong-dau")


def test_designated_approver_returns_for_edit(open_as, seal, api):
    page = open_as(APPROVER, seal["id"])
    wait_detail(page, seal)
    button(page, "Yêu cầu chỉnh sửa").click()
    confirm_in_dialog(page, "Xác nhận", "E2E: thiếu chữ ký trang 2")
    expect(button(page, "Yêu cầu chỉnh sửa")).to_have_count(0, timeout=CHO_MS)
    assert status_of(api, seal["id"]) == 7  # Yêu cầu chỉnh sửa


def test_approver_not_assigned_sees_no_buttons(open_as, seal):
    """admin có quyền duyệt phạm vi tất cả nhưng không được giao phiếu này (ở luồng hai
    chặng admin là người chặng 2 — chưa tới lượt thì cũng không được thấy nút)."""
    page = open_as(OTHER, seal["id"])
    wait_detail(page, seal)
    expect_approver_buttons(page, False)
    expect_requester_buttons(page, False)


def test_approver_reject_needs_reason_of_10_chars(open_as, seal, api):
    """Case DEMOTP trên deverp: Từ chối mở hộp nhập lý do, bắt buộc, tối thiểu 10 ký tự,
    hai nút Quay lại · Xác nhận."""
    page = open_as(APPROVER, seal["id"])
    wait_detail(page, seal)
    button(page, "Từ chối").click()
    dialog = page.get_by_role("dialog")
    expect(dialog.get_by_placeholder("Nhập lý do từ chối (bắt buộc, tối thiểu 10 ký tự)")).to_be_visible()
    expect(dialog.get_by_role("button", name="Quay lại", exact=True)).to_be_visible()
    confirm = dialog.get_by_role("button", name="Xác nhận", exact=True)
    expect(confirm).to_be_disabled()
    dialog.get_by_role("textbox").fill("  Sai mẫu  ")  # 8 ký tự thật
    expect(confirm).to_be_disabled()
    confirm_in_dialog(page, "Xác nhận", "Sai mẫu dấu công ty")
    expect(button(page, "Từ chối")).to_have_count(0, timeout=CHO_MS)
    assert status_of(api, seal["id"]) == 5  # Từ chối


def test_sender_note_sits_under_attachments_in_left_column(open_as, seal):
    """Phản hồi deverp: khung Ghi chú người gửi dời từ cuối cột phải lên ngay dưới Chứng từ."""
    page = open_as(APPROVER, seal["id"])
    wait_detail(page, seal)
    attachments = page.get_by_text("Chứng từ & Tài liệu đính kèm", exact=True).bounding_box()
    note_title = page.get_by_text("Ghi chú người gửi", exact=True)
    expect(note_title).to_be_visible(timeout=CHO_MS)
    expect(page.get_by_text("E2E ghi chú người gửi")).to_be_visible()
    note = note_title.bounding_box()
    comments = page.get_by_text("Trao đổi", exact=True).first.bounding_box()
    assert attachments["y"] < note["y"] < comments["y"], "ghi chú phải nằm giữa Chứng từ và Trao đổi"
    assert abs(note["x"] - attachments["x"]) < 40, "ghi chú phải cùng cột trái với Chứng từ"
