"""B-07 / N-14 — thiếu khai phạm vi thì CHẶN, không phải thấy tất.

Lỗ hổng gốc: `_role_scope_cond` trả `None` cho entity vắng mặt trong `SCOPE_FIELDS`,
mà `None` nghĩa là *không lọc gì*. Chỉ 12/39 entity được khai, nên 27 entity còn lại
bỏ qua sạch trục phạm vi — vai trò đặt `own` hay `dept` cũng vẫn đọc được toàn hệ.

Bài kiểm ở đây chốt ba thứ, theo thứ tự quan trọng:
  1. **Đủ 39** — thêm entity vào `ENTITIES` mà quên khai là test đỏ ngay, chứ không
     lặng lẽ mở toang. Đây là bài giữ cho lỗ hổng không quay lại.
  2. **Chặn khi không dựng nổi điều kiện** — bốn nhánh rơi tự do cũ.
  3. **`PUBLIC` vẫn thấy tất** — để việc siết lại không vô tình khóa danh mục dùng chung.

Phần DỰNG DỮ LIỆU viết lại trên `scope_factory` (cụm 00, 05/09/2026). Đổi đúng hai
thứ, mọi khẳng định giữ nguyên từng chữ:

  * hồ sơ quyền không còn là `dict` gõ tay mà do `get_perm_profile` dựng từ tài
    khoản thật — hồ sơ gõ tay thiếu `dept_ids`/`dept_names` (CR-167) nên nó kiểm
    một hình dạng dữ liệu KHÔNG còn tồn tại ở chạy thật;
  * `get_scoped` nhận grant thật (Role + Permission + UserRole) thay cho một
    `{"grants": [...]}` bịa ra, tức là đi qua đúng đường mà endpoint đi.
"""
import pytest

from app.core.permissions import ENTITIES
from app.core.scoping import (PUBLIC, SCOPE_FIELDS, _role_scope_cond, get_scoped,
                              scope_condition)


def count_rows(db, Model, cond):
    """Số dòng lọt qua điều kiện. `None` = không lọc gì (thấy tất)."""
    q = db.query(Model)
    return q.count() if cond is None else q.filter(cond).count()


def make_two_contracts(world):
    """Hai hợp đồng thuộc hai pháp nhân khác nhau.

    Có dữ liệu thật mới chứng minh được là đã lọc: đếm ra 0 trên bảng rỗng thì
    điều kiện nào cũng "đúng".
    """
    from app.modules.contract.model import Contract
    world.db.add_all([Contract(code="HD001", company_id=world.co["A"], title="Của mình"),
                      Contract(code="HD002", company_id=world.co["B"],
                               title="Của công ty khác")])
    world.db.flush()
    assert world.db.query(Contract).count() == 2
    return Contract


# ── 1. Đủ 39 ────────────────────────────────────────────────────────────────────

def test_moi_entity_deu_phai_duoc_khai_pham_vi():
    """Bài giữ của B-07 — đừng nới lỏng nó.

    Thêm entity mới vào `core/permissions.ENTITIES` thì phải khai luôn ở `SCOPE_FIELDS`:
    có chiều thật thì khai cột, cố ý không lọc thì khai `PUBLIC` kèm lý do. Không có
    lựa chọn thứ ba — bỏ trống là quay lại đúng lỗ N-14.
    """
    missing = [e for e in ENTITIES if e not in SCOPE_FIELDS]
    assert missing == [], (
        f"{len(missing)} entity chưa khai phạm vi: {missing}. "
        "Khai cột thật hoặc khai PUBLIC (kèm lý do) trong app/core/scoping.py."
    )


def test_khong_khai_thua_entity_khong_ton_tai():
    """Khai dư = khai cho một entity không ai dùng → tưởng đã che mà thật ra chưa."""
    excess = [e for e in SCOPE_FIELDS if e not in ENTITIES]
    assert excess == [], f"khai thừa, không có trong ENTITIES: {excess}"


def test_du_55_entity():
    """Chốt cứng con số để lần sau đọc test là biết ngay quy mô.

    39 → 42 ngày 25/08/2026 (CR-157): tách `doc_template`, `doc_numbering_rule`,
    `doc_link_rule` ra khỏi `doc_type` để phân quyền Văn thư đi theo MÀN HÌNH
    chứ không theo tên bảng.
    42 → 43: thêm entity `assistant` cho Trợ lý AI (gác `assistant.read`).
    43 → 44 ngày 26/08/2026: thêm `mailbox` — ai được KHAI hộp thư gửi và cấp
    cho người khác dùng (quyền *dùng* thì khai đích danh ở `tab_mailbox_member`).
    44 → 45 ngày 27/08/2026: thêm `forum_post` (Diễn đàn, F0) — PUBLIC vì ai
    thấy bài nào đi theo luật audience riêng của API feed, entity chỉ gác cổng
    kiểm duyệt của `forum_admin`.
    45 → 46 ngày 28/08/2026: thêm `work_task` (phân hệ Công việc, CR-216/W0).
    PUBLIC là CỐ Ý và có điều kiện kèm: phạm vi thật của phân hệ là "theo tư cách
    THÀNH VIÊN của list", không diễn đạt được bằng cột của `apply_scope` — đổi
    lại mọi query trong `app/modules/work/` phải tự lọc qua `visible_list_ids`
    (`doc/erp/cong-viec/tai-lieu-ky-thuat/04-phan-quyen.md` §2).
    46 → 47 ngày 03/09/2026: thêm `forum_board` (chuyên mục kiểu VOZ, F13a) —
    PUBLIC cùng lý do với `forum_post`: entity chỉ gác CRUD cấu trúc nhóm/box
    của `forum_admin`, ai thấy gì do luật audience của API diễn đàn.
    47 → 51 ngày 03/09/2026: phân hệ Nghỉ phép (CR-259) thêm bốn khóa —
    `leave_request` · `leave_balance` · `leave_type` · `holiday`. Bốn chứ không
    một: nộp đơn, cấp quỹ và sửa luật nghỉ là ba việc của ba nhóm người, gộp lại
    thì cho ai xem đơn của mình là cho họ tự tặng thêm ngày phép. Hai khóa đầu
    lọc thật; hai khóa danh mục khai PUBLIC kèm lý do ở `scoping.py`.
    51 → 53 ngày 04/09/2026: Đặt phòng họp (duoc-CR-279) thêm `room_booking` +
    `meeting_room`. Hai chứ không một: đặt phòng là việc của mọi người, khai
    danh mục phòng là việc quản trị — cho quyền sửa danh mục KHÁC cho quyền đặt.
    53 → 54 ngày 08/09/2026: hồ sơ nhân sự mở rộng (HRM Đợt 1) thêm
    `employee_sensitive` — nhóm trường CCCD / ngân hàng / địa chỉ nhà. Khóa
    riêng chứ không phải action của `employee`, vì `employee.read` là quyền gần
    như mọi vai trò đều có (cần để đổ ô chọn người trong form): nhét nhóm nhạy
    cảm vào đó là cả công ty đọc được số tài khoản ngân hàng của nhau.
    PUBLIC ở `SCOPE_FIELDS` vì đây là cổng `require()` thuần — hồ sơ NÀO thì
    khóa `employee` đã lọc, khóa này chỉ trả lời được xem NỘI DUNG hay không.

    ⚠️ Hai bảng con `tab_employee_contact` / `tab_employee_family` CỐ Ý không có
    khóa riêng, nên con số chỉ tăng 1 chứ không phải 3 (bản thiết kế
    `doc/erp/hrm/01-ho-so-nhan-su.md` K2 ghi 3 là chưa tính tới hai điều: chúng
    không có màn hình riêng — luật "một khóa = một màn hình" của CR-157 — và
    phạm vi của chúng KHÔNG diễn đạt được bằng khuôn một-cột của `apply_scope`
    vì bảng con chỉ có `employee_id`. Chốt của chúng là chốt của hồ sơ CHA).

    54 → 55 ngày 08/09/2026: danh mục CHỨC VỤ (`job_position`, duoc-CR-320) —
    nguồn của ô chọn "Vị trí / Chức vụ" trên hồ sơ. Khóa riêng theo luật "một
    khóa = một màn hình": MỌI vai trò cần `read` để đổ ô chọn đó, nhưng THÊM
    BỚT chức vụ là việc của Nhân sự. PUBLIC ở `SCOPE_FIELDS` — bảng có
    `department_id` nhưng `0` nghĩa là "dùng chung mọi phòng ban", nên lọc theo
    cột đó cắt mất đúng những dòng dùng chung (cùng bẫy của `meeting_room`).

    55 → 59 ngày 08/09/2026: phân hệ Điểm cà phê × POS365 thêm bốn khóa —
    `coffee_policy` · `coffee_member` · `coffee_ledger` · `pos_order`. Bốn chứ
    không một: ba quyền của PS12 (xem sổ người khác · điều chỉnh tay · chạy đồng
    bộ) phải tách được. Sổ và thành viên khai `self` theo `employee_id` — "nhân
    viên chỉ thấy sổ của mình" là một phép áp scope (`doc/erp/diem-ca-phe/04`).

    59 → 60 ngày 14/09/2026 (bao-CR-395, CR-312 P3b): `login_session` — màn
    Phiên đăng nhập. Khai `{"owner": "user_id"}`: bảng chỉ có tài khoản, không
    có công ty/phòng ban, nên chỉ `all` (admin/Nhân sự) và `own` có nghĩa. Tab
    "Thiết bị của tôi" KHÔNG đi qua khóa này (endpoint `/api/auth/sessions` chỉ
    đòi đăng nhập) — vai trò cũ trên hệ đang chạy không tự có khóa mới.

    60 → 62 ngày 15/09/2026 (bao-CR-407, CR-312 P5): `audit` + `change_log` —
    màn Nhật ký hệ thống. HAI khóa vì đó là hai mức nhạy cảm khác hẳn nhau: tra
    "ai làm gì" là một chuyện, đọc GIÁ TRỊ TRƯỚC/SAU của từng ô (có thể chứa tên
    nhà cung cấp) là chuyện khác. Cả hai khai `PUBLIC`: cắt nhật ký theo phạm vi
    của người tra thì đúng lượt gọi cần nhìn nhất — 403 của người ngoài phạm vi,
    script chạy dưới `user_id = 0` — biến mất; chốt nằm ở việc CẤP khóa.

    62 → 63 ngày 16/09/2026: danh mục LOẠI HỒ SƠ (`dossier_type`, phân hệ Hồ sơ)
    — nguồn của ô chọn "Loại hồ sơ" và chỗ khai hạn hiệu lực mặc định của từng
    loại giấy tờ. Khóa riêng theo luật "một khóa = một màn hình" (`/dossier/types`);
    đừng gộp với khóa `dossier` của bảng hồ sơ (CHƯA dựng) — đọc hồ sơ là việc
    hằng ngày của nhiều người, thêm bớt LOẠI là đổi luật phân loại cho cả công ty.
    PUBLIC ở `SCOPE_FIELDS`: một loại giấy tờ là một loại giấy tờ với cả công ty,
    không có chiều pháp nhân hay phòng ban nào để lọc.

    63 → 64 ngày 16/09/2026 (P0 đồng bộ app đặt xe): `sync_log` — Sổ đồng bộ với
    hệ ngoài. MỘT khóa cho MỌI nguồn (app đặt xe, POS365, đơn hàng...) vì chỉ có
    một màn; thêm nguồn là thêm một adapter ở `sync_log/registry.py`, không thêm
    khóa. Khai `PUBLIC` cùng lý do với nhật ký, còn dứt khoát hơn: dòng sổ nói về
    bản ghi CỦA BÊN KIA, lúc nó hỏng thì phía ERP thường chưa có bản ghi nào để
    xét công ty/phòng ban — cắt phạm vi là giấu đúng dòng lỗi nặng nhất.

    64 → 65 ngày 16/09/2026: bảng HỒ SƠ (`dossier`, `tab_dossier`) — bộ giấy tờ
    công ty đang giữ, kèm bộ trường tùy biến khai theo từng loại. Tách khỏi
    `dossier_type` theo luật "một khóa = một màn hình": lập hồ sơ là việc hằng
    ngày của hành chính mỗi phòng, còn thêm bớt LOẠI thì đổi luôn KHUÔN BIỂU MẪU
    cho cả công ty — gộp một khóa là ai lập được một tờ giấy phép cũng xóa được
    ô "Số giấy phép" khỏi mọi hồ sơ cùng loại.
    ⚠️ Khai **CỘT THẬT** ở `SCOPE_FIELDS` (`company_id` · `department_id` ·
    `created_by` · `owner_employee_id`), KHÔNG PUBLIC — hồ sơ thuộc về một pháp
    nhân, một phòng và một người. Bốn chiều kiểm ở `test_ho_so_pham_vi.py`.

    65 → 66 ngày 22/09/2026 (bao-CR-453): `purchase_cost_type` — Danh mục Loại chi
    phí thu mua (`tab_po_cost_type`), thay bộ mã cứng `ImportCostType`. Khóa riêng
    theo luật "một khóa = một màn hình" (`/api/po-cost-types`): khai chi phí trên
    đơn là việc hằng ngày của thu mua, còn thêm bớt LOẠI chi phí là đổi cột của
    báo cáo giá vốn cho cả công ty. PUBLIC ở `SCOPE_FIELDS`: một loại chi phí là
    một loại chi phí với mọi pháp nhân, không có chủ để lọc.

    66 → 67 ngày 23/09/2026 (duoc-CR-475): `doc_folder` — Cây thư mục văn bản
    (`tab_doc_folder`, phase 03). PUBLIC ở `SCOPE_FIELDS` vì bảng không có một
    cột `company_id` đơn giản để `apply_scope` lọc — mỗi thư mục con kế thừa
    pháp nhân từ thư mục gốc qua CÂY (`path`), và "thấy nhánh nào" + ACL từng
    thư mục là việc của `folder_tree_service._visible_folder_ids` (phase 04
    thay thân hàm đó), không phải của khuôn một-cột ở đây. Khóa này chỉ gác
    "có được đụng vào màn Quản lý cây thư mục không".
    69 → 70 ngày 25/09/2026 (gộp erp-v2 vào nhánh bot; đánh số lại): việc của bot Agent Hub (`agent_task`, ai-CR-036) — màn
    `/system/agent-tasks` chỉ đọc. PUBLIC vì việc của bot không thuộc người hay phòng nào;
    gác bằng khóa quyền, và nằm trong `_SYS_ENTITIES` nên Quản lý thu mua không tự có.
    70 → 71 ngày 29/09/2026: danh mục thuốc BVTV (`customs_pesticide`, duoc-CR-490) — khóa SỬA
    danh mục thuốc của Tra cứu thị trường; PUBLIC vì là dữ liệu tham khảo bên ngoài, và nằm
    trong `_SYS_ENTITIES` để Quản lý thu mua không tự có.
    71 → 72 ngày 05/10/2026: lịch làm việc (`work_schedule`) — mẫu lịch tuần + gán 4 cấp; PUBLIC
    vì đích gán đa hình (cấp + id), ai SỬA gác bằng khóa; nằm trong `_SYS_ENTITIES`.
    72 → 74 ngày 05/10/2026: hợp đồng lao động (`labor_contract`, có lương, scope company/dept/self)
    + mẫu hợp đồng (`labor_contract_template`, scope company); cả hai nằm trong `_SYS_ENTITIES`.
    74 → 75 ngày 08/10/2026 (ai-CR-123): quản lý nhóm chat của bot (`agent_group`) — PUBLIC vì nhóm chat không thuộc
    pháp nhân / phòng nào (người thường lọc theo thành viên ở `groups.can_read`); nằm trong `_SYS_ENTITIES`.
    75 → 76 cùng ngày (ai-CR-132): nhận tin vận hành của bot (`agent_ops`) — chỉ là cờ nhận bản sao tin, PUBLIC.
    76 → 77 ngày 17/10/2026 (bao-CR-621): Kho skill AI (`ai_skill`) — scope company / phòng chủ quản / người tạo trên
    `tab_ai_skill_set`; nằm trong `_SYS_ENTITIES`.
    77 → 78 cùng ngày (ai-CR-212): phát / thu hồi khóa AI hộ (`ai_mcp_key_admin`) — scope trên hồ sơ nhân sự của chủ
    khóa (pháp nhân / phòng / chính mình); nằm trong `_SYS_ENTITIES`.
    78 → 79 ngày 28/10/2026 (duoc-CR-689): kế hoạch nhân sự (`headcount_plan`) — scope company / dept_id trên
    `tab_headcount_plan`; nằm trong `_SYS_ENTITIES`.
    79 → 78 ngày 29/10/2026 (duoc-CR-692): BỎ "Kế hoạch nhân sự" — gỡ entity `headcount_plan`.
    78 → 79 ngày 02/11/2026 (duoc-CR-715 C): phiếu xin nghỉ bù (`leave_comp_request`) — owner + self như `leave_request`.
    79 → 80 ngày 03/11/2026 (duoc-CR-719): phiếu thanh toán nghỉ phép (`leave_encashment`) — owner + self như
    `leave_comp_request`; nằm trong `_SYS_ENTITIES`.
    80 → 81 ngày 13/11/2026 (duoc-CR-757 lượt 2): lịch làm việc riêng của nhân sự (`work_schedule_personal`) — đo trên
    HỒ SƠ NHÂN SỰ đích (company / dept_id / self như `employee`); nằm trong `_SYS_ENTITIES`, chỉ `dept_head` khai tay.
    81 → 82 ngày 20/11/2026 (duoc-CR-784): Giá bao bì (`packaging_cost`) — company đo trên SỔ GIÁ (`ProductPriceLedger`);
    KHÔNG nằm trong `_SYS_ENTITIES` nên `pur_manager` (Quản lý thu mua) tự có, vai trò khác tick tay.
    82 → 87 ngày 27/11/2026 (bao-CR-792, chủ dự án yêu cầu): TÁCH `packaging_cost` thành mỗi màn một khóa — gỡ 1, thêm 6:
    `packaging_impact` · `packaging_product_summary` · `packaging_price_list` · `packaging_last_price` · `packaging_history`
    (company đo trên sổ giá như cũ) + `packaging_bom` (PUBLIC: danh mục định mức dùng chung, không có cột pháp nhân). Quyền
    đang có chuyển sang khóa mới bằng migration `permsplit792`; vẫn KHÔNG nằm trong `_SYS_ENTITIES`.
    87 → 88 ngày 27/11/2026 (bao-CR-800, chủ dự án yêu cầu): giá nguyên liệu cấp quyền riêng (`packaging_material_price`) —
    company đo trên sổ giá như các khóa có giá của cụm; migration `matprice800` chép Xem / Xuất từ `packaging_price_list`.
    88 → 92 ngày 05/12/2026 (duoc-CR-805): phân hệ Kế toán, cụm Phân quyền kết nối — `vpn_access` · `vpn_server` ·
    `vpn_device` · `vpn_session`. PUBLIC tạm ở đợt vỏ (chưa có bảng), đổi sang cột thật ở P2; nằm trong `_SYS_ENTITIES`.
    Ngày 07/12/2026 (duoc-CR-805 P2, số không đổi): `vpn_access` / `vpn_device` / `vpn_session` lọc company + self +
    dept_via_employee trên bản gương VPN; `vpn_server` giữ PUBLIC có lý do (máy chủ dùng chung nhiều pháp nhân).
    92 → 95 ngày 11/12/2026 (bao-CR-810): Kho cho Sản xuất gia công — `stock_doc` (company + owner trên phiếu kho),
    `stock` và `stock_value` (company trên dòng tồn). KHÔNG nằm trong `_SYS_ENTITIES`; bốn vai trò mẫu `stock_*`.
    95 → 96 ngày 11/12/2026 (duoc-CR-812): Pháp lý sản phẩm — `legal_name` (PUBLIC: dữ liệu gốc dùng chung, giấu bằng quyền).
    NẰM trong `_SYS_ENTITIES` (Quản lý thu mua không tự nhận); chưa vai trò mẫu nào ngoài `admin`.
    96 → 97 ngày 12/12/2026 (duoc-CR-814): Định mức sản phẩm — `bom` (PUBLIC: công thức gốc dùng chung, giấu bằng quyền `bom.read`).
    NẰM trong `_SYS_ENTITIES`; chưa vai trò mẫu nào ngoài `admin` (vai trò mẫu Sản xuất là P6).
    97 → 98 ngày 14/12/2026 (bao-CR-818): Giấy phép nơi gia công — `supplier_license` (PUBLIC: danh mục giấy của nhà cung cấp
    dùng chung, giấu bằng quyền). NẰM trong `_SYS_ENTITIES`; vai trò mẫu `stock_coordinator` / `stock_manager` có sẵn.
    98 → 99 ngày 15/12/2026 (bao-CR-810 phase-02 mục 11.5): `stock_scrap` (company trên phiếu kho), chỉ `cancel` = hủy phiếu đã
    đưa hàng vào kho con Hủy. Khác ba khóa Kho cũ, NẰM trong `_SYS_ENTITIES` (bản rà lượt 2 N-d); vai trò mẫu `stock_manager`.
    109 → 110 ngày 30/12/2026 (duoc-CR-939): Nơi gia công được phép — `allowed_processor` (PUBLIC như `legal_name`), NẰM trong `_SYS_ENTITIES`.
    """
    assert len(ENTITIES) == 110
    assert len(SCOPE_FIELDS) == 110


# ── 2. Không dựng nổi điều kiện thì chặn ────────────────────────────────────────

def test_entity_la_thi_chan_het(db, world):
    """Entity chưa khai (hoặc gõ sai tên) → chặn sạch, không phải mở toang."""
    from app.modules.company.model import Company
    a1 = world.actor("a1")
    cond = _role_scope_cond(Company, "entity_khong_ton_tai", "company",
                            a1.user, a1.profile())
    assert cond is not None
    assert count_rows(db, Company, cond) == 0


def test_company_nhung_nguoi_dung_chua_gan_phap_nhan_thi_chan(db, world):
    """`company_id = 0` — đây là nhánh nguy hiểm nhất, và cũng đông người dính nhất.

    Trước B-07 nhánh này trả `None`: phạm vi ghi là "công ty" mà thực tế rộng bằng
    "tất cả". Nay chặn, cùng luật với nhánh `dept` (chưa gắn phòng → không thấy gì).
    Hệ quả vận hành: nhân sự chưa gắn pháp nhân sẽ thấy màn trắng — phải sửa DỮ LIỆU
    (gắn `company_id` cho nhân sự), đừng nới lại điều kiện.
    """
    Contract = make_two_contracts(world)
    chua_gan = world.actor("khongcty")           # hồ sơ nhân sự chưa gắn pháp nhân
    assert chua_gan.profile()["company_id"] == 0
    cond = _role_scope_cond(Contract, "contract", "company",
                            chua_gan.user, chua_gan.profile())
    assert cond is not None
    assert count_rows(db, Contract, cond) == 0

    # …và khi có gắn pháp nhân thì vẫn ra đúng phần của mình (không phải chặn mù).
    a1 = world.actor("a1")
    cond = _role_scope_cond(Contract, "contract", "company", a1.user, a1.profile())
    assert count_rows(db, Contract, cond) == 1


def test_company_nhung_entity_khong_co_cot_phap_nhan_thi_chan(db, world):
    """`survey` chỉ khai `owner`. Không có cột pháp nhân mà vẫn trả `None` thì
    "company" rộng đúng bằng "all" — chính là lỗ N-14."""
    from app.modules.survey.model import Survey
    db.add_all([Survey(code="KS-001", survey_type="product", status="approved"),
                Survey(code="KS-002", survey_type="product", status="approved")])
    db.flush()
    a1 = world.actor("a1")
    assert db.query(Survey).count() > 0        # có dữ liệu thật để chứng minh là đã lọc
    cond = _role_scope_cond(Survey, "survey", "company", a1.user, a1.profile())
    assert cond is not None
    assert count_rows(db, Survey, cond) == 0


def test_dept_nhung_entity_khong_co_chieu_nao_thi_chan(db, world):
    """`user` chỉ khai `self` — không phòng ban, không pháp nhân, không chủ sở hữu."""
    from app.modules.user.model import User
    a1 = world.actor("a1")
    assert db.query(User).count() > 0
    cond = _role_scope_cond(User, "user", "dept", a1.user, a1.profile())
    assert cond is not None
    assert count_rows(db, User, cond) == 0


def test_pham_vi_la_thi_chan(db, world):
    """Chuỗi phạm vi lạ (dữ liệu hỏng, gõ tay vào DB) → chặn, không rơi về thấy tất."""
    Contract = make_two_contracts(world)
    a1 = world.actor("a1")
    cond = _role_scope_cond(Contract, "contract", "nhap_nham", a1.user, a1.profile())
    assert cond is not None
    assert count_rows(db, Contract, cond) == 0


# ── 3. Khai PUBLIC thì vẫn thấy tất ─────────────────────────────────────────────

@pytest.mark.parametrize("entity", ["supplier", "product", "warehouse", "unit",
                                    "item_group", "brand", "role", "report"])
def test_entity_cong_khai_khong_bi_loc(world, entity):
    """Danh mục dùng chung phải KHÔNG đổi hành vi sau B-07.

    Đây là bài chứng minh việc siết mặc định là **no-op** với dữ liệu gốc: giấu nhà
    cung cấp thì tắt bằng QUYỀN `supplier.read`, không phải bằng phạm vi.
    """
    from app.modules.company.model import Company
    assert SCOPE_FIELDS[entity] is PUBLIC
    chua_gan = world.actor("khongcty")
    for scope in ("own", "dept", "company", "all"):
        assert _role_scope_cond(Company, entity, scope,
                                chua_gan.user, chua_gan.profile()) is None


# ── 4. Chiều thật của các entity mới khai ───────────────────────────────────────

def test_company_loc_theo_chinh_id_cua_no(db, world):
    """Bảng công ty lấy `id` làm chiều pháp nhân, không phải `company_id`."""
    from app.modules.company.model import Company
    assert db.query(Company).count() == 2

    a1 = world.actor("a1")
    cond = _role_scope_cond(Company, "company", "company", a1.user, a1.profile())
    remaining = db.query(Company).filter(cond).all()
    assert [c.id for c in remaining] == [world.co["A"]]


def test_department_loc_theo_phap_nhan_chu_quan(db, world):
    from app.modules.department.model import Department
    lac = Department(code="DEPT99", name="Phòng Cty Khác", company_id=999, is_active=True)
    db.add(lac)
    db.flush()

    a1 = world.actor("a1")
    cond = _role_scope_cond(Department, "department", "company", a1.user, a1.profile())
    remaining = db.query(Department).filter(cond).all()
    assert lac.id not in [d.id for d in remaining]
    assert world.dept["A.kt"] in [d.id for d in remaining]


def test_user_own_la_dung_tai_khoan_cua_minh(db, world):
    """`own` trên `user` = tài khoản gắn với hồ sơ nhân sự của chính mình."""
    from app.modules.user.model import User
    a1 = world.actor("a1")
    cond = _role_scope_cond(User, "user", "own", a1.user, a1.profile())
    remaining = db.query(User).filter(cond).all()
    assert [u.id for u in remaining] == [world.user_id("a1")]


# ── 5. Đường vòng theo id — `get_scoped` ────────────────────────────────────────

def test_get_scoped_chan_go_thang_id_vao_url(db, world):
    """Danh sách giấu đúng nhưng `db.get(Model, id)` thì đi thẳng khóa chính.

    Đây là đường vòng của mọi endpoint lấy/sửa/xóa một dòng — `get_scoped` sinh ra để
    bịt nó, nơi gọi trả 404 y như id không tồn tại.
    """
    from app.modules.company.model import Company
    a1 = world.grant("a1", "company", scope="company")
    profile = a1.profile()

    assert get_scoped(db, Company, "company", world.co["A"], a1.user, profile) is not None
    assert get_scoped(db, Company, "company", world.co["B"], a1.user, profile) is None


def test_khong_grant_nao_thi_khong_thay_gi(db, world):
    """Nhắc lại hợp đồng ba giá trị của `scope_condition`: không grant = `false()`,
    không phải `None`. Bài này giữ cho việc siết mặc định không đảo nhầm hai thứ đó."""
    from app.modules.company.model import Company
    a1 = world.actor("a1")
    assert a1.profile()["grants"] == []
    assert count_rows(db, Company, scope_condition(Company, "company",
                                                   a1.user, a1.profile())) == 0
