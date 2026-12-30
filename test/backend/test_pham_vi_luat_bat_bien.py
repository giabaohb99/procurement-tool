"""Cụm 00 — bốn luật BẤT BIẾN của trục phạm vi dữ liệu.

Khác mọi tệp còn lại của đợt này: đây không phải test nghiệp vụ. Nó không hỏi
"người X thấy phiếu Y không", nó hỏi "có ai vừa thêm một thứ mới mà quên khai
phạm vi cho nó không". Cùng loại với `test_pham_vi_khai_du_b07.py::test_du_53_entity`.

Lý do cần loại test này: mọi lỗ phạm vi tìm được cho tới nay đều KHÔNG phải do
ai viết sai điều kiện, mà do **thêm thứ mới rồi quên khai** — thêm entity quên
khai `SCOPE_FIELDS` (N-14), thêm module vào bộ máy duyệt quên khai reader, thêm
controller quên gọi `apply_scope`. Test nghiệp vụ không bắt được nhóm này: nó chỉ
kiểm những thứ đã có tên trong đầu người viết.

Bốn luật:
  BB-1  entity vào bộ máy duyệt phải có hàm kiểm quyền đọc  (`can_read` fail-open)
  BB-2  cột khai trong `SCOPE_FIELDS` phải CÓ THẬT trên model
  BB-3  entity khai `PUBLIC` phải có tên trong danh sách miễn trừ, kèm lý do
  BB-4  controller không lọc phạm vi phải có tên trong danh sách miễn trừ, kèm lý do
"""
from pathlib import Path

import pytest

from app.core.permissions import ENTITIES
from app.core.scoping import PUBLIC, SCOPE_FIELDS
from scope_factory import ENTITY_MODEL_PATHS, model_of

# ── BB-1 ────────────────────────────────────────────────────────────────────────


def test_bb1_moi_entity_vao_bo_may_duyet_deu_phai_khai_ham_kiem_quyen_doc():
    """`can_read` trả **True** khi entity không có hàm kiểm (`entity_hooks.py:123`).

    Fail-open, và fail-open ở đúng chỗ lộ nhiều nhất: phiên duyệt mang theo tên
    phiếu, tên luồng, tên người đang duyệt. Hôm nay bốn bridge đều khai đủ nên
    chưa thủng — module thứ năm quên khai thì lộ cho mọi người đăng nhập mà
    không có một dòng test nào đỏ.

    ⚠️ Không sửa bằng cách đổi mặc định thành `False`: làm thế thì module quên
    khai bị KHÓA im lặng, người dùng thật ăn 404 không giải thích được, và vẫn
    không ai biết vì sao. Thà đỏ ở đây.
    """
    import app.main  # noqa: F401 — nạp mọi module để các bridge tự đăng ký
    from app.modules.approval.entity_hooks import _HOOKS, _READERS

    assert _HOOKS, "chưa module nào đăng ký hook — kiểm lại việc nạp app.main"
    missing = sorted(set(_HOOKS) - set(_READERS))
    assert missing == [], (
        f"{len(missing)} loại chứng từ vào bộ máy duyệt mà không khai hàm kiểm quyền "
        f"đọc: {missing}. Gọi `entity_hooks.register_reader(<entity>, fn)` trong bridge "
        "của module đó — thiếu nó thì `can_read` cho qua tất."
    )


# ── BB-2 ────────────────────────────────────────────────────────────────────────

#  Cột khai nhưng KHÔNG có trên model — có lý do chính đáng, ghi ra đây.
#  Rỗng là đúng: hôm nay không có ngoại lệ nào. Thêm dòng vào đây phải kèm lý do
#  thật, đừng dùng nó làm chỗ đổ những khai báo gõ sai.
BB2_EXEMPT: dict[str, set[str]] = {}


@pytest.mark.parametrize("entity", sorted(ENTITY_MODEL_PATHS))
def test_bb2_cot_khai_trong_scope_fields_phai_co_that(entity):
    """Khai sai tên cột thì `getattr(model, col)` nổ `AttributeError` LÚC CHẠY.

    Nổ còn là may. Trường hợp xấu hơn: tên đó trúng một thuộc tính khác của model
    (quan hệ, `@property`, phương thức) — SQLAlchemy dựng ra một điều kiện vô
    nghĩa nhưng hợp lệ, và phạm vi lọc sai mà không báo gì.
    """
    fields = SCOPE_FIELDS[entity]
    assert fields is not PUBLIC, f"{entity} khai PUBLIC — bỏ khỏi ENTITY_MODEL_PATHS"
    model = model_of(entity)
    exempt = BB2_EXEMPT.get(entity, set())
    for dim, col in fields.items():
        if col in exempt:
            continue
        attr = getattr(model, col, None)
        assert attr is not None, (
            f"SCOPE_FIELDS['{entity}']['{dim}'] = '{col}' — {model.__name__} không có "
            "cột này. Sửa tên cột, đừng bỏ chiều đi."
        )
        assert hasattr(attr, "in_"), (
            f"SCOPE_FIELDS['{entity}']['{dim}'] = '{col}' trỏ vào {attr!r} — đây không "
            "phải cột. Điều kiện dựng từ nó sẽ chạy được nhưng lọc sai."
        )


def test_bb2_moi_entity_co_loc_that_deu_phai_co_model():
    """Chiều ngược lại: khai cột thật mà quên thêm vào map = không ai kiểm nó."""
    real = {e for e, f in SCOPE_FIELDS.items() if f is not PUBLIC}
    assert sorted(real - set(ENTITY_MODEL_PATHS)) == [], (
        "entity khai cột thật nhưng chưa có trong `scope_factory.ENTITY_MODEL_PATHS` "
        "→ BB-2 không kiểm tới nó."
    )


# ── BB-3 ────────────────────────────────────────────────────────────────────────

#  Khai `PUBLIC` là nói "entity này CỐ Ý không lọc theo dòng". Đó là cách nhanh
#  nhất để làm bài kiểm B-07 xanh mà không phải nghĩ — nên bắt phải ghi tên vào
#  đây kèm lý do người đọc hiểu được. Lý do đầy đủ nằm ở `core/scoping.py`.
BB3_PUBLIC_CO_LY_DO = {
    "warehouse": "danh mục kho dùng chung mọi pháp nhân",
    "unit": "danh mục đơn vị tính dùng chung",
    "item_group": "danh mục phân loại dùng chung",
    "brand": "danh mục thương hiệu dùng chung",
    "supplier": "danh mục NCC dùng chung — giấu NCC thì tắt bằng QUYỀN supplier.read",
    "product": "danh mục SP/vật tư dùng chung, hạt dữ liệu của cả hệ (D-025)",
    "bom_where_used": "khóa tab của trang sản phẩm (duoc-CR-927): tra ngược định mức, cùng bảng PUBLIC với `bom`",
    "product_purchase_history": "khóa tab của trang sản phẩm (duoc-CR-927): lịch sử mua theo mã, chỉ mở / đóng cả tab",
    "product_history": "khóa tab của trang sản phẩm (duoc-CR-927): nhật ký của mã, mã là PUBLIC",
    "product_supplier_code": "khóa tab của trang sản phẩm (duoc-CR-927): cặp mã nhà cung cấp, danh mục dùng chung mọi pháp nhân",
    "product_file": "khóa tab của trang sản phẩm (duoc-CR-927): tệp thiết kế, chứng nhận của mã, mã là PUBLIC",
    "supplier_license": "giấy phép nơi gia công: hồ sơ của nhà cung cấp (nhà cung cấp cũng PUBLIC), không có pháp nhân để lọc dòng; "
                        "giấu bằng quyền supplier_license.read (bao-CR-818)",
    "allowed_processor": "nơi gia công ghi trong hồ sơ pháp lý (cũng PUBLIC), giấu bằng quyền allowed_processor.read (duoc-CR-939)",
    "legal_name": "tên pháp lý gắn mã (mã là PUBLIC): dữ liệu gốc dùng chung mọi pháp nhân, giấu bằng quyền legal_name.read (duoc-CR-812)",
    "customs_price": "dữ liệu thị trường BÊN NGOÀI (tờ khai hải quan GTT02, bao-CR-470), "
                     "không thuộc pháp nhân/phòng ban nào — giấu thì tắt bằng QUYỀN customs_price.read",
    "customs_regulation": "danh mục hóa chất theo văn bản pháp lý (NĐ 24/2026, TT 75/2025, TT 01/2026), "
                          "dữ liệu pháp lý chung — sửa gác bằng customs_regulation.write",
    "customs_pesticide": "danh mục thuốc BVTV đăng ký tại VN (bản cào Cục BVTV, duoc-CR-490), dữ liệu "
                         "tham khảo bên ngoài không thuộc pháp nhân nào — khóa chỉ gác SỬA danh mục",
    "category_assignee": "bảng phân công NSTM theo phân loại, không thuộc pháp nhân nào",
    "agent_task": "sổ việc + chi phí model của bot Agent Hub (ai-CR-036): việc của QUẢN TRỊ HỆ THỐNG, "
                  "không thuộc pháp nhân/phòng ban nào — khóa nằm trong _SYS_ENTITIES của seed, "
                  "giấu thì tắt bằng QUYỀN agent_task.read",
    "agent_ops": "cờ nhận bản sao tin vận hành của bot (ai-CR-132) — không có dữ liệu thuộc pháp nhân/phòng nào để lọc",
    "agent_group": "nhóm chat bot đang ở (ai-CR-123): không thuộc pháp nhân/phòng ban nào — người thường chỉ thấy "
                   "nhóm mình là thành viên (groups.can_read), khóa agent_group.read mở mọi nhóm cho quản lý bot AI",
    "doc_type": "danh mục nền Văn thư, tách khóa là để phân quyền theo MÀN HÌNH (CR-157)",
    "doc_template": "cùng lý do CR-157",
    "doc_numbering_rule": "cùng lý do CR-157",
    "doc_link_rule": "cùng lý do CR-157",
    "doc_folder": ("cây thư mục kế thừa pháp nhân qua CÂY, không qua một cột lọc "
                   "một-tầng — lọc nhánh + ACL từng thư mục nằm ở "
                   "folder_tree_service._visible_folder_ids (phase 03/04, duoc-CR-475)"),
    "security_level": "thang mức mật dùng chung",
    "employee_sensitive": ("cổng require() thuần cho nhóm trường CCCD/ngân hàng/địa chỉ — "
                           "hồ sơ NÀO thì khóa `employee` đã lọc, khóa này chỉ trả lời "
                           "được xem NỘI DUNG hay không (modules/employee/sensitive.py)"),
    "external_party": "danh bạ đối tác ngoài dùng chung",
    "seal_type": "danh mục loại dấu dùng chung",
    "vehicle": "danh mục xe dùng chung",
    "driver": "danh mục tài xế dùng chung",
    "help_article": "bài hướng dẫn, ai cũng đọc được",
    "role": "danh mục vai trò — phạm vi của nó là quyền role.write",
    "setting": "cấu hình hệ thống, toàn hệ theo thiết kế",
    "mailbox": "cột company_id chỉ để LỌC HIỂN THỊ; ai gửi được nằm ở tab_mailbox_member",
    "report": "quyền HÀNH ĐỘNG, không có bảng để lọc",
    "backup": "quyền HÀNH ĐỘNG toàn hệ",
    "import": "quyền HÀNH ĐỘNG — ⚠️ nghĩa là nhập được cho MỌI pháp nhân, xem cụm 07 C3",
    "payment": "quyền HÀNH ĐỘNG, không có model nào",
    "assistant": "cổng require() thuần; dữ liệu bot đọc đã qua apply_scope của từng tool",
    "forum_post": "luật audience riêng viết thẳng trong WHERE của API feed (QĐ-D3)",
    "forum_board": "cùng lý do forum_post (QĐ-D7a)",
    "work_task": "phạm vi thật = tư cách THÀNH VIÊN list; NGHĨA VỤ tự lọc qua visible_list_ids",
    "leave_type": "danh mục luật nghỉ dùng chung; ai sửa gác bằng leave_type.write",
    "holiday": "company_id = 0 nghĩa là 'áp mọi pháp nhân'; lọc đúng ở workday_service",
    "work_schedule": "danh mục cấu hình lịch dùng chung; dòng gán trỏ đích ĐA HÌNH (cấp + id) "
                     "nên khuôn một-cột của apply_scope không diễn đạt được; ai SỬA gác bằng "
                     "work_schedule.write",
    "meeting_room": "company_id = 0 nghĩa là 'phòng dùng chung'; lọc đúng ở list_availability",
    "job_position": "danh mục chức vụ dùng chung — MỌI vai trò cần đọc để đổ ô chọn "
                    "trên hồ sơ; department_id = 0 nghĩa là 'dùng chung mọi phòng ban' "
                    "nên lọc theo cột đó cắt mất đúng những dòng ấy. Ai SỬA gác bằng "
                    "job_position.write",
    "dossier_type": "danh mục loại hồ sơ dùng chung — một loại giấy tờ là một loại "
                    "giấy tờ với cả công ty, bảng không có cột pháp nhân hay phòng "
                    "ban nào để lọc. MỌI vai trò cần đọc để đổ ô chọn \"Loại hồ sơ\"; "
                    "ai SỬA gác bằng dossier_type.write",
    "audit": "nhật ký hệ thống — cắt theo phạm vi của NGƯỜI TRA thì đúng lượt gọi "
             "cần soi nhất biến mất (403 của người ngoài phạm vi, script chạy dưới "
             "user_id = 0). Chốt nằm ở việc CẤP khóa, không ở việc lọc dòng",
    "change_log": "cùng lý do `audit`; tách khóa vì đọc GIÁ TRỊ TRƯỚC/SAU của từng "
                  "ô là mức nhạy cảm khác hẳn việc tra \"ai làm gì\"",
    "sync_log": "sổ đồng bộ với hệ ngoài — một dòng sổ nói về BẢN GHI CỦA BÊN KIA "
                "(`legacy_id`), lúc nó hỏng thì phía ERP thường CHƯA có bản ghi nào "
                "để xét công ty/phòng ban; lọc ở đây là giấu đúng dòng lỗi nặng nhất. "
                "Khóa chỉ cấp cho quản trị hệ thống",
    "packaging_bom": "định mức bao bì (bao-CR-792, tách từ `packaging_cost`) — danh mục dùng chung mọi pháp nhân, bảng "
                     "`tab_packaging_bom` không có cột pháp nhân và màn không hiện giá; giá của cụm đo trên sổ giá bằng "
                     "năm khóa màn còn lại. Ai XEM / SỬA gác bằng packaging_bom.*",
    "purchase_cost_type": "danh mục loại chi phí thu mua dùng chung (bao-CR-453) — bảng "
                          "`tab_po_cost_type` không có cột pháp nhân hay phòng ban, mã là "
                          "duy nhất toàn hệ vì cột `tab_po_cost.cost_type` của MỌI đơn trỏ "
                          "vào; ai SỬA gác bằng purchase_cost_type.write",
    #  duoc-CR-805 P2: ba khóa VPN còn lại (`vpn_access`, `vpn_device`, `vpn_session`) đã lọc theo cột thật.
    "vpn_server": "máy chủ kế toán (duoc-CR-805) — một máy chủ dùng chung nhiều pháp nhân / phòng ban qua "
                  "`tab_vpn_link`, bảng `tab_vpn_server` không có cột nào để lọc. Khóa chỉ cấp cho kế toán trưởng / "
                  "quản trị (nằm trong `_SYS_ENTITIES`); người chỉ có `vpn_access` thấy máy chủ qua ma trận quyền",
}


def test_bb3_khai_public_phai_co_ten_trong_danh_sach_kem_ly_do():
    """Thêm entity mới rồi khai `PUBLIC` cho nhanh → đỏ ở đây, buộc phải ghi lý do."""
    public = {e for e, f in SCOPE_FIELDS.items() if f is PUBLIC}
    undeclared = sorted(public - set(BB3_PUBLIC_CO_LY_DO))
    assert undeclared == [], (
        f"{len(undeclared)} entity khai PUBLIC mà chưa ghi lý do: {undeclared}. "
        "Thêm vào BB3_PUBLIC_CO_LY_DO kèm MỘT CÂU nói rõ vì sao entity này cố ý "
        "không lọc theo dòng — hoặc khai cột thật ở SCOPE_FIELDS."
    )
    stale = sorted(set(BB3_PUBLIC_CO_LY_DO) - public)
    assert stale == [], f"đã hết PUBLIC nhưng còn tên trong danh sách: {stale}"


def test_bb3_khong_entity_nao_vua_public_vua_co_cot():
    """Ba trạng thái phải rời nhau: PUBLIC · khai cột · chưa khai (B-07 chặn)."""
    for entity in ENTITIES:
        f = SCOPE_FIELDS.get(entity)
        assert f is not None, f"{entity} chưa khai — xem test_pham_vi_khai_du_b07"
        assert (f is PUBLIC) != bool(f), f"{entity} vừa là PUBLIC vừa có cột: {f!r}"


# ── BB-4 ────────────────────────────────────────────────────────────────────────

#  41/68 controller không gọi `apply_scope`/`get_scoped`/`scope_condition`.
#
#  ⚠️ PHẦN LỚN CÓ LÝ DO ĐÚNG. Đây là đếm CHUỖI, không phải kết luận: bốn module
#  gác bằng hàm tự viết trong thân hàm (`import_tool._guard`,
#  `export_log._guard_view`, `comment.resolve_doc`, `document.ensure_can`) nên
#  grep không thấy. Gọi bừa một dòng ở đây là lỗ thì tốn nửa ngày và làm mất tin
#  vào cả đợt — soi mã trước.
#
#  Giá trị của bài kiểm này KHÔNG nằm ở 40 dòng đang có, mà ở dòng thứ 41: ai
#  thêm controller mới buộc phải trả lời "màn này có phải lọc phạm vi không".
BB4_CONTROLLER_MIEN_TRU = {
    "bom/explode_controller.py": "duoc-CR-933: định mức lọc theo người lập ở `bom/content_access.py`: `get_visible_bom` gọi `get_scoped` (ngoài phạm vi là 404), "
                                   "rồi `prune_exploded` bỏ dòng thuộc loại không được xem.",
    "bom/lifecycle_controller.py": "duoc-CR-933: định mức lọc theo người lập ở `bom/content_access.py`: `get_visible_bom` gọi `get_scoped` (ngoài phạm vi là 404), "
                                   "rồi `ensure_nothing_hidden` chặn chép và lên hiệu lực bản còn phần đang giấu.",
    "bom/print_export_controller.py": "duoc-CR-933: định mức lọc theo người lập ở `bom/content_access.py`: `get_visible_bom` gọi `get_scoped` (ngoài phạm vi là 404), "
                                   "dòng đi qua `BomAccess`.",
    "bom/waste_controller.py": "duoc-CR-933: định mức lọc theo người lập ở `bom/content_access.py`: `get_visible_bom` gọi `get_scoped` (ngoài phạm vi là 404), "
                                   "kết quả tính vật tư đi qua `BomAccess`.",
    "bom/waste_set_controller.py": "duoc-CR-933: bộ hao hụt là danh mục dùng chung, gác bằng quyền `bom.*`; số định mức đang dùng đếm qua "
                                   "`resolve_access(...).filter_boms`, cùng điều kiện với danh sách định mức.",
    "production/progress_controller.py": "Agent 3, màn Tiến độ sản xuất (hop-dong-api 7.4): lọc phạm vi ở "
                                          "`progress_query.scope_filter` bằng `scope_condition` của `production_order` (phạm vi đơn) "
                                          "và `production_request` (Kinh doanh: dòng nối với yêu cầu trong phạm vi), hợp hai phần; "
                                          "không có khóa nào thì 403 ở controller.",
    "processor_check/license_controller.py": "bao-CR-818: giấy phép nơi gia công — `supplier_license` và `supplier` đều PUBLIC, gác bằng quyền "
                                              "`supplier_license.*`. Hai đường hợp đồng của phòng Sản xuất lọc phạm vi ĐỌC hợp đồng bằng "
                                              "`apply_scope` ở `contract_flag_service` (ngoài phạm vi là 404; *mark* lọc ngay trong câu UPDATE).",
    "processor_check/check_controller.py": "bao-CR-818: hàm kiểm nơi gia công và màn hạn gộp — lọc phạm vi ở service: `check_service` gọi `apply_scope` "
                                            "cho hợp đồng (che mã hợp đồng ngoài phạm vi) và mã sản phẩm; `due_service` gọi `apply_scope` cho phần "
                                            "hợp đồng; giấy phép PUBLIC, giấu bằng quyền `supplier_license.read`.",
    "allowed_processor/controller.py": "duoc-CR-816: ô chọn nơi gia công và ma trận B12 — nhà cung cấp (`supplier`) và tên pháp lý (`legal_name`) đều PUBLIC "
                                        "trong SCOPE_FIELDS, không cột nhân sự / phòng ban để lọc; cổng là `allowed_processor.read`, ô chọn thêm `bom.read`, `legal_name.create / write` "
                                        "(cố ý KHÔNG nhận `supplier.read`: ma trận có số hồ sơ, quan hệ, hạn). Thẻ từng mã gọi `get_scoped` ở `bom/card_controller.py`.",
    "product_attribute/section_controller.py": "duoc-CR-895: nhóm hiển thị của thuộc tính — danh mục dùng chung của cả hệ, gác bằng "
                                                "khóa `product` (PUBLIC trong SCOPE_FIELDS): xem `product.read`, sửa `product.approve`; "
                                                "bảng nhóm không có cột nhân sự / phòng ban để lọc.",
    "product/brand_controller.py": "duoc-CR-809: thương hiệu hàng hóa gác bằng khóa `product` (PUBLIC trong SCOPE_FIELDS) và "
                                    "đi qua `make_crud_router`, nơi `apply_scope` / `get_scoped` nằm trong bộ sinh chứ không "
                                    "trong tệp này.",
    "vpn/peer_controller.py": "duoc-CR-805: danh sách thiết bị NetBird là của CẢ công ty (không cột nhân sự để lọc); gác "
                              "`require(vpn_device, …)` và người chỉ có phạm vi của mình bị 403 ở `_forbidden_personal`.",
    "vpn_app/controller.py": "duoc-CR-805: đường app nhân viên VPN, đăng nhập bằng token app (`current_user` → "
                             "`VpnRemoteUser`), mọi đường chỉ đọc / ghi dữ liệu của CHÍNH tài khoản đó — không phải "
                             "người dùng ERP nên không có hồ sơ phạm vi.",
    "vpn_app/release_controller.py": "duoc-CR-805: đường hỏi bản cập nhật / tải bộ cài app VPN, không có dữ liệu nhân sự; "
                                     "GET công khai như webvpn, POST gác `X-Release-Token` của CI.",
    "vpn_app/session_controller.py": "duoc-CR-805: ghi danh máy và phiên nối của app nhân viên VPN, đi qua `current_user` "
                                     "(token app) và chỉ chạm phiên / thiết bị của chính tài khoản đó.",
    "work_schedule/shift_controller.py": "duoc-CR-761: phạm vi nằm ở hai hàm dùng chung — đường ĐỌC qua "
                                          "`roster_visibility.apply_visible_employees` (→ `scope_condition` theo bậc Nhân sự / "
                                          "Trưởng phòng / chỉ mình), đường GHI qua `shift_access.check_cells` (→ `apply_scope` "
                                          "trên hồ sơ nhân sự đích, từng ô); `/me` chỉ đọc hồ sơ CỦA CHÍNH người đăng nhập",
    "notification/email_log_controller.py": "bao-CR-721: nhật ký email CHỈ ĐỌC, gác `require('audit', 'read')` — khóa "
                                              "Nhật ký hệ thống là khóa toàn hệ, không có phạm vi phòng / người",
    "release_info/controller.py": "bao-CR-722: phiên bản + ghi chú phát hành đọc từ TỆP trong mã nguồn, không có dữ liệu "
                                  "theo người; chỉ đòi đăng nhập (`get_current_user`)",
    "catalog/keeper_controller.py": "bao-CR-810: gán thủ kho với kho là việc PHÂN QUYỀN, gác `require('role', read/write)` "
                                     "như màn vai trò; bảng gán không có cột nhân sự / phòng ban của người xem để lọc.",
    "goods_receipt/receiving_controller.py": "bao-CR-810: phạm vi nằm ở `receiving_service`: mọi đường nạp đơn qua "
                                             "`visible_po_query` (kho được gán HỢP `scope_condition(PurchaseOrder, "
                                             "'goods_receipt', ...)`), không thấy thì 404; ghi kiểm thêm `_in_scope` hành động "
                                             "write; bỏ qua phần chờ qua `scope_guard.is_company_in_scope` (stock_doc.approve).",
    "stock/po_lines_controller.py": "bao-CR-810: ô chọn *Theo ĐMH* lọc theo công ty của phiếu bằng "
                                    "`scope_guard.is_company_in_scope` (dựng từ `scope_condition` của `stock_doc`, hành "
                                    "động create); ngoài phạm vi thì danh sách rỗng, tạo *Lần nhận mới* 404.",
    "stock/unit_suggest_controller.py": "bao-CR-810 màn Mã chưa có đơn vị: danh mục mã (`product`) không có phạm vi dòng; "
                                       "xem cần `product.write` hoặc `stock.read`, ghi cần `product.write`. Số ĐMH chỉ hiện khi "
                                       "`user_has_permission(purchase_order, read)`, tên NCC khi `supplier.read` (`unit_suggest.viewer_of`).",
    "stock/serial_controller.py": "bao-CR-810 seri: `POST /serials/parse` chỉ tách chữ gửi lên, không trả bản ghi nào; trạng thái "
                                  "seri trả theo mã hàng, còn chỗ đứng (kho) chỉ điền khi người gọi có `stock.read` và dòng sổ "
                                  "seri qua `scope_condition(StockSerial, \"stock\", ...)` ở `serial_service._ledger_rows`. Hai đường tra "
                                  "sổ seri lọc bằng `apply_scope` ở `serial_lookup` (seri theo `stock`, phiếu theo `stock_doc`).",
    # -- gác bằng hàm tự viết trong thân hàm, grep không thấy --
    "import_tool/controller.py": "gác bằng `_guard` → user_has_permission(..., 'import')",
    "assistant/change_controller.py": "ai-CR-182: sổ thay đổi do bot ghi — danh sách lọc theo `user_id` của CHÍNH người "
                                      "đăng nhập (`change_service.list_for`), xem của mọi người chỉ khi có "
                                      "`agent_group.read` (quản lý bot AI, entity PUBLIC); hoàn tác kiểm lại quyền + "
                                      "phạm vi phiếu qua get_scoped trong `change_service._check_undo`",
    "survey_request/report_controller.py": "bao-CR-602: khối Báo cáo thực hiện dùng chung YCBG + ĐMH, "
                                           "entity nằm trên URL nên route gác bằng `_require_owner` → "
                                           "user_has_permission theo `_OWNER_RULES`; MỌI đường nạp chứng từ "
                                           "cha qua `rule.load` = `_in_scope` của controller YCBG / ĐMH "
                                           "(apply_scope … .first(), 404 ngoài phạm vi) trước khi đụng khối",
    "labor_contract/template_controller.py": "05/10/2026: mọi đường /{template_id} đi qua `_scoped` → "
                                             "`access.get_or_404_scoped` → get_scoped(LaborContractTemplate, "
                                             "'labor_contract_template', …); danh sách lọc ở "
                                             "`template_service.list_templates` bằng apply_scope; tải lên kiểm "
                                             "`access.can_create_for` / `ensure_created_in_scope`",
    "agent_hub/controller.py": "hai nhóm đường: sổ việc của bot (`agent_task` PUBLIC, require từng route) "
                               "và các đường CỦA CHÍNH NGƯỜI GỌI — mã nối chat, khóa Gemini, khóa MCP, "
                               "kết nối Google — đều lọc bằng `user.id` (chat_link.list_user_links, "
                               "user_keys, mcp_keys.list_for_user, google_link.get_link); quyền SỞ HỮU, "
                               "không phải phạm vi. ai-CR-123 thêm nhóm thứ ba: màn \"Nhóm chat\" — nhóm chat "
                               "không thuộc pháp nhân/phòng nào (`agent_group` PUBLIC); người thường lọc theo "
                               "thành viên (`groups.can_read`), quản lý bot AI có `agent_group.read`",
    #  duoc-CR-641 (khai ở bao-CR-650): thu sự kiện giao diện — đường duy nhất là POST lô sự kiện của CHÍNH người gọi
    #  (`post_ui_events`: gác đăng nhập `get_current_user`, `service.store_batch(db, payload, user.id, session_id)`,
    #  `user_id` / `session_id` lấy từ token + phiên, không bao giờ từ body); không đọc dữ liệu của ai nên không có gì
    #  để lọc phạm vi. Đường đọc hồ sơ nằm ở `usage_profile/controller.py` (gác require + require_report, apply_scope).
    "usage_profile/telemetry_controller.py": "duoc-CR-641: chỉ POST ghi sự kiện giao diện của chính người đăng nhập — "
                                             "`post_ui_events` dùng get_current_user, store_batch(..., user.id, session_id) "
                                             "từ token/phiên, không đọc bản ghi của ai; đường đọc ở controller.py đã gác kép",
    #  ai-CR-218: máy chủ cấp quyền OAuth của cổng MCP — đường công khai theo chuẩn (RFC 7591/6749/7009), gác bằng PKCE +
    #  mã một lần + bí mật ứng dụng; màn đồng ý chỉ cấp quyền cho CHÍNH người đăng nhập (`user.id`), không đọc dữ liệu ai.
    "agent_hub/oauth_controller.py": "máy chủ cấp quyền OAuth của cổng MCP: đường công khai theo chuẩn (đăng ký, "
                                     "authorize, token, revoke) gác bằng PKCE S256 + mã cấp quyền một lần + bí mật "
                                     "ứng dụng (oauth.authenticate_client); màn đồng ý chỉ tạo kết nối cho CHÍNH "
                                     "người đăng nhập (`user.id`) — quyền sở hữu, không đọc dữ liệu nghiệp vụ nào",
    "customs/controller.py": "customs_price là entity PUBLIC (dữ liệu thị trường bên ngoài, "
                             "bao-CR-470) — cổng là require('customs_price', …) từng route",
    "customs/pesticide_controller.py": "duoc-CR-487/490: danh mục thuốc BVTV — đọc gác customs_price.read "
                                       "(PUBLIC), sửa/nạp gác customs_pesticide (PUBLIC); không có dữ "
                                       "liệu thuộc người hay phòng ban nào để lọc",
    "customs/kind_controller.py": "bao-CR-494/495: hai danh mục cấu hình của chính màn tra cứu "
                                  "(từ khóa nhãn, từ đồng nghĩa) đi qua make_crud_router + retag/explain "
                                  "— cùng entity PUBLIC customs_price, cổng là require từng route",
    "customs/saved_filter_controller.py": "bao-CR-496: bộ lọc đã lưu gác bằng user_id = tài khoản đang "
                                          "gọi (saved_filter_service.get_own → 404 của người khác); nhật ký "
                                          "dòng của lô thuộc entity PUBLIC customs_price, require từng route",
    "export_log/controller.py": "gác bằng `_guard_view` (can_view_any hoặc setting.read)",
    "comment/controller.py": "gác bằng `service.resolve_doc` — làm CẢ require lẫn apply_scope",
    # -- báo cáo kiểu Haravan (duoc-CR-548): controller chỉ gác require, phạm vi lọc ở SERVICE.
    #    Thêm khi gom erp-v2 lên prod 02/10/2026 (bao-CR-561), đã soi từng tệp. --
    "approval/report_controller.py": "require('approval_flow', …); phạm vi `apply_scope` từng loại "
                                     "chứng từ trong `report_service` (loại thiếu quyền đọc bị LOẠI HẲN)",
    "employee/report_controller.py": "require('employee', …); `apply_scope(Employee, 'employee')` "
                                     "trong `report_headcount_events` cho mọi mốc đếm",
    "employee/work_history_controller.py": "duoc-CR-585: mọi đường `/{eid}/work-history*` gọi "
                                           "`work_history_access.employee_in_scope` → `get_scoped(Employee, "
                                           "'employee', …)` (404 khi ngoài phạm vi); `/me/work-history` "
                                           "chỉ đọc hồ sơ của chính người gọi qua `user.employee_id`",
    "employee/concurrent_controller.py": "duoc-CR-755: mọi đường `/{eid}/concurrents*` gọi "
                                         "`work_history_access.employee_in_scope` → `get_scoped(Employee, "
                                         "'employee', …)` (404 khi ngoài phạm vi), rồi ba chốt L1/L2/L3 "
                                         "ở `concurrent_service` (L2 đo theo cặp phòng + công ty)",
    "employee/concurrent_members_controller.py": "duoc-CR-755 (giai đoạn 05), duoc-CR-756: bảng Kiêm nhiệm theo phòng / "
                                                 "công ty gác require('employee', 'read'); phạm vi áp ở "
                                                 "`concurrent_members_service.list_visible_members` bằng "
                                                 "`concurrent_row_visible_condition` (phạm vi `employee.read` của người "
                                                 "xem áp lên chỗ ngồi của từng dòng: loại Phòng ban ở phòng của dòng, "
                                                 "loại Công ty ở các phòng của người đó tại công ty B) và "
                                                 "`apply_scope(..., include_concurrent=True)` cho cờ `can_open`",
    "employee/position_role_controller.py": "duoc-CR-653 (thêm 21/10/2026, bao-CR-651): vai trò mặc định theo "
                                            "chức vụ — cấu hình chung của hệ trên `job_position` (PUBLIC), "
                                            "không có dữ liệu thuộc công ty / phòng / người nào để lọc; cổng là "
                                            "require('role', 'read' | 'write') từng route",
    "feature_usage/controller.py": "duoc-CR-655 (thêm 21/10/2026, bao-CR-651): báo cáo mức dùng chức năng — "
                                   "số GOM theo chức năng, không phải chứng từ; gác KÉP require('setting', "
                                   "read|export) + require_report(ReportKey.FEATURE_USAGE) (mặc định chỉ quản trị)",
    "work/task_type_controller.py": "duoc-CR-656 (thêm 21/10/2026, bao-CR-651): danh mục Loại việc — chỉ tên "
                                    "loại, đọc gác work_task.read (PUBLIC), thêm/sửa/xóa gác "
                                    "require('setting', 'write'); không có dữ liệu thuộc người hay phòng để lọc",
    "leave/report_controller.py": "require('leave_request', …); `apply_scope(LeaveRequest, "
                                  "'leave_request')` trong `report_rows`",
    "leave/balance_report_controller.py": "require('leave_balance', …); `apply_scope(LeaveBalance, "
                                          "'leave_balance')` trong `balance_report_service`",
    "document/report_controller.py": "require('document', …); lọc `access_service.visible_condition` "
                                     "trong `report_service._base_query` — cùng luật với danh sách văn bản",
    "work/report_controller.py": "require('work_task', …) — `work_task` PUBLIC; chốt thật là "
                                 "`list_id IN visible_list_ids` trong `report_service.compute_work_summary`",
    #  `document/controller.py` rút khỏi danh sách (bao-CR-533): duoc-CR-485 thêm `apply_scope(..., "approve")`
    #  trong `_can_approve_doc`, tệp đã tự gọi hàm phạm vi.
    "document/link_controller.py": "cùng `ensure_can` — cụm 05",
    "document/clone_controller.py": "cùng `ensure_can` — cụm 05",
    "document/scope_controller.py": "cùng `ensure_can` — cụm 05",
    "document/signature_controller.py": "cùng `ensure_can` — cụm 05",
    "document/template_controller.py": "cùng `ensure_can` — cụm 05",
    "document/dashboard_controller.py": "số tổng, đi qua `ensure_can` — cụm 04 + 05",
    "document/files_controller.py": ("gác qua CHÍNH văn bản — nhập lại `doc_reader`/`_load` từ "
                                    "`document/controller.py` (cùng `ensure_can`); tệp tách riêng "
                                    "để controller.py dưới 200 dòng, phase 09 duoc-CR-478"),
    "document/search_controller.py": ("gác require('document','read') rồi TÁI DÙNG "
                                      "`document.controller._list_query` qua `search_service.search` "
                                      "— cùng đúng `visible_condition` + lọc thư mục mà "
                                      "document/controller.py dùng cho danh sách, không viết lại "
                                      "luật lọc lần hai — phase 07, duoc-CR-477"),
    "doc_catalog/folder_controller.py": ("gác 2 lớp: require('doc_folder', …) + "
                                        "`folder_access_service.ensure_level` (VIEW/CONTRIBUTE/"
                                        "MANAGE theo từng route, tính trên ĐÚNG thư mục qua cây + "
                                        "ACL) — phase 04, duoc-CR-475"),
    "doc_catalog/folder_access_controller.py": ("cùng 2 lớp với folder_controller.py — "
                                                "`ensure_level(..., MANAGE)` trên thư mục trước khi "
                                                "cấp/thu quyền — phase 04, duoc-CR-475"),
    "doc_catalog/folder_document_link_controller.py": ("gác `access_service.ensure_can` (sửa "
                                                        "văn bản) RỒI `folder_access_service."
                                                        "ensure_level(CONTRIBUTE)` trên từng thư "
                                                        "mục người dùng chọn — phase 04, "
                                                        "duoc-CR-475"),
    "approval/instance_controller.py": "gác bằng `entity_hooks.can_read` — cụm 07 A",
    "approval/delegation_controller.py": "gác bằng `has_global_scope` — cụm 07 A9",
    "work/controller.py": "work_task PUBLIC + NGHĨA VỤ tự lọc `visible_list_ids` — cụm 07 D1",
    "work/task_controller.py": "cùng `visible_list_ids` — cụm 07 D1",
    "forum/controller.py": "luật audience riêng trong WHERE của feed — cụm 07 D4",
    "job_run/controller.py": "bao-CR-703: sổ việc chạy ngầm của HỆ THỐNG (không có dòng của người dùng nào), "
                             "gác require('setting', 'read') — chỉ quản trị cấu hình",
    "system_log/controller.py": "gác bằng `_guard` → `_can_read_logs` / `_can_read_changes` "
                               "(hai mức nhạy cảm tách riêng); `audit`+`change_log` khai "
                               "PUBLIC vì lọc nhật ký theo phạm vi người tra là giấu đúng "
                               "lượt gọi cần soi nhất",
    #  duoc-CR-784 + bao-CR-792 (mỗi màn một khóa thay khóa chung `packaging_cost`): năm khóa có giá đo phạm vi trên SỔ GIÁ
    #  (`ProductPriceLedger.company_id`, xem `last_prices_controller.py` — có `scope_condition`). Ba bảng danh mục dưới đây (định mức bao bì / báo giá / ngưỡng giá) dùng chung mọi pháp nhân,
    #  KHÔNG có cột pháp nhân để lọc — dựng bằng `make_crud_router(scoped=False)` nên gác bằng quyền hành động từng route.
    "packaging_cost/bom_controller.py": "duoc-CR-784: định mức bao bì theo mã HH — danh mục dùng chung, không có cột pháp nhân; "
                                        "make_crud_router(scoped=False), cổng là require('packaging_bom', …) từng route "
                                        "(bao-CR-792; khóa khai PUBLIC, màn này không hiện giá)",
    "packaging_cost/history_controller.py": "duoc-CR-784: Lịch sử mua hàng CÓ lọc phạm vi — gọi `view_scope` (dùng chung "
                                            "với last_prices_controller.py), hàm đó gọi scope_condition(ProductPriceLedger, "
                                            "'packaging_history', …) và truyền scope_cond vào build_history; bài dò tên hàm "
                                            "trong tệp không thấy vì lời gọi nằm ở tệp kia",
    "packaging_cost/product_overview_controller.py": "duoc-CR-784: Tổng hợp theo sản phẩm CÓ lọc phạm vi — gọi `view_scope` (dùng "
                                                      "chung với last_prices_controller.py), hàm đó gọi scope_condition("
                                                      "ProductPriceLedger, 'packaging_product_summary', …) và truyền scope_cond vào "
                                                      "build_product_overview; bài dò tên hàm trong tệp không thấy vì lời "
                                                      "gọi nằm ở tệp kia",
    "packaging_cost/batch_purge_controller.py": "duoc-CR-784 phase 07: xóa dữ liệu theo LÔ NHẬP = đảo ngược đúng một lần "
                                                "nhập Excel, chỉ đụng dòng mang import_batch_id / source_id của lô đó; gác kép "
                                                "import.read + quyền delete trên khóa của màn giữ dữ liệu lô (bao-CR-792). Định mức và báo giá là "
                                                "danh mục dùng chung không có cột pháp nhân; dòng sổ Misa của lô mang pháp nhân "
                                                "người nhập chọn lúc nạp, không lọc thêm theo phạm vi xem",
    "product_price/quote_limit_controller.py": "duoc-CR-784: báo giá — danh mục dùng chung, không có cột "
                                               "pháp nhân; make_crud_router(scoped=False), cổng là require('packaging_price_list', …) "
                                               "từng route. Giá chỉ ĐI VÀO màn Tác động qua `get_price_states` (có scope_cond)",
    # -- không có dữ liệu theo dòng để lọc --
    "auth/controller.py": "đăng nhập/đổi mật khẩu — chưa có phiên quyền để lọc",
    "meta/controller.py": "hằng số + danh mục mã trạng thái, không đọc bảng nghiệp vụ",
    "backup/controller.py": "sao lưu toàn hệ, require('backup') là đúng cổng",
    "setting/controller.py": "cấu hình toàn hệ (PUBLIC)",
    "role/controller.py": "danh mục vai trò (PUBLIC) — cổng là quyền role.write",
    "report_access/controller.py": "cấu hình quyền XEM TỪNG báo cáo (ai được gán khóa nào), "
                                   "gác role.read/role.write — không phải dữ liệu nghiệp vụ của "
                                   "một phân hệ cụ thể để mà apply_scope, cùng lý do "
                                   "role/controller.py — phase 02, plan "
                                   "261002-0836-phan-quyen-tung-bao-cao",
    # -- thư/thông báo của CHÍNH MÌNH, lọc bằng user_id chứ không bằng phạm vi --
    "notification/controller.py": "chỉ đọc thư gửi cho mình, lọc theo user_id — cụm 07 B1",
    "push/controller.py": "đăng ký thiết bị của chính mình",
    "user_preference/controller.py": "tùy chọn cá nhân của chính mình",
    "notification/email_exclusion_controller.py": "cấu hình gửi thư toàn hệ",
    "notification/email_template_controller.py": "mẫu thư toàn hệ",
    "leave/inbox_controller.py": "hộp việc duyệt của CHÍNH MÌNH (TASK_PENDING) — cụm 06",
    "meeting_room/inbox_controller.py": "cùng lý do leave/inbox — cụm 06",
    # -- danh mục PUBLIC: cổng là QUYỀN, không phải phạm vi --
    "catalog/controller.py": "unit/item_group/brand — PUBLIC",
    "employee/position_controller.py": "job_position — PUBLIC; dựng bằng `make_crud_router` nên "
                                       "apply_scope/get_scoped nằm trong core/crud.py, grep tệp "
                                       "này không thấy. Chốt xóa đếm TOÀN công ty có chủ ý",
    # -- cửa máy gọi máy, không có người đăng nhập để lọc theo --
    "legacy_datxe/controller.py": "webhook app đặt xe cũ — không phiên, không vai trò; gác bằng "
                                  "chữ ký HMAC `verify_signature` (SYNC_SHARED_SECRET) + ghim "
                                  "nguồn SOURCE_DATXE, sai chữ ký thì 401 không ghi gì",
    "vpn/webhook_controller.py": "webhook webvpn (duoc-CR-805) — máy gọi máy, không phiên, không vai trò; gác "
                                 "bằng chữ ký HMAC `verify_signature` (sync_webvpn_secret) + ghim nguồn "
                                 "SOURCE_WEBVPN + cầu dao sync_webvpn_enabled, sai chữ ký thì 401 không ghi gì. "
                                 "Chỉ GHI bản gương, không trả dữ liệu ERP nào ra ngoài",
    #  ai-CR-169 (13/10): product/ supplier/ controller nay gọi get_scoped / apply_scope ở đường xóa — rút khỏi danh sách.
    "category_assignee/controller.py": "category_assignee — PUBLIC",
    "seal_clerk/controller.py": "phân công VĂN THƯ theo công ty — danh mục cấu hình admin "
                                "(quản bằng require(seal_type)); dữ liệu không thuộc pháp nhân "
                                "người xem nên cố ý không lọc phạm vi, giống category_assignee",
    "doc_catalog/controller.py": "doc_type/security_level/external_party — PUBLIC",
    "doc_catalog/issue_code_controller.py": "cấp số hiệu, ràng buộc ở sổ — cụm 05",
    "doc_catalog/link_rule_controller.py": "doc_link_rule — PUBLIC (CR-157)",
    "doc_catalog/numbering_rule_controller.py": "doc_numbering_rule — PUBLIC (CR-157)",
    "leave/catalog_controller.py": "leave_type + holiday — PUBLIC, xem lý do ở scoping.py",
    "leave/policy_controller.py": "duoc-CR-717: gói chính sách nghỉ phép gác bằng `leave_type` (PUBLIC) qua make_crud_router; dòng của gói chỉ đọc / ghi theo require(leave_type) — phân bổ cho TỪNG NGƯỜI nằm ở policy_assignment_controller (có apply_scope)",
    "vehicle_booking/catalog_controller.py": "vehicle + driver — PUBLIC",
    "seal_request/catalog_controller.py": "seal_type — PUBLIC (danh mục loại con dấu dùng chung)",
    "help_center/controller.py": "help_article — PUBLIC, bài hướng dẫn ai cũng đọc",
    "faq/controller.py": "câu hỏi thường gặp, nội dung công khai",
    "report/summary_controller.py": "Báo cáo mua hàng theo kỳ (duoc-CR-481): entity `report` PUBLIC ở "
                                    "SCOPE_FIELDS; dòng số liệu lọc bằng `report_service.report_dept_scope` "
                                    "trong `compute_procurement_summary` (cùng luật bảng `/matrix`), chiều "
                                    "NCC/NSPT gác bằng `_can_see_ncc`; công nợ toàn công ty chỉ trả cho "
                                    "người xem toàn công ty (bao-CR-533)",
    "stock/warehouse_controller.py": "bao-CR-810 phần A: controller chỉ chuyển tham số; phạm vi nằm ở tầng dựng bảng — tồn qua "
                                     "`stock_matrix._balance_rows` (`scope_condition(StockBalance, stock)`), sổ qua "
                                     "`item_detail._ledger_query`, phiếu đang vận chuyển qua `stock_matrix._transits` "
                                     "(`StockDoc`, stock), ĐMH đang về và ĐMH màn 7 qua `apply_scope(PurchaseOrder, purchase_order)`, "
                                     "YCTT qua `apply_scope(PaymentRequest, payment_request)`. Danh mục kho (cây, kho vật lý, kho "
                                     "con) PUBLIC như `/api/warehouses`",
}

_SCOPE_CALLS = ("apply_scope", "get_scoped", "scope_condition")


def _modules_dir() -> Path:
    """Thư mục `app/modules` — hỏi chính gói đã nạp.

    Không suy từ `__file__` của tệp test: trong container mã nguồn nằm ở `/app`
    còn test ở `/app/test/backend`, đường lùi hai cấp trỏ ra ngoài và bài kiểm
    lặng lẽ `skip` — tức là mất luôn cái nó canh, đúng lúc CI cần nó nhất.
    """
    import app.modules

    return Path(app.modules.__file__).parent


def _controllers_without_scope_call() -> dict[str, str]:
    """{đường dẫn tương đối: nội dung} cho controller không gọi hàm phạm vi nào."""
    root = _modules_dir()
    out = {}
    for path in sorted(root.rglob("*controller*.py")):
        text = path.read_text(encoding="utf-8")
        if not any(call in text for call in _SCOPE_CALLS):
            out[path.relative_to(root).as_posix()] = text
    return out


def test_bb4_controller_khong_loc_pham_vi_phai_co_ten_kem_ly_do():
    """Thêm controller mới → hoặc gọi phạm vi, hoặc ghi lý do vào danh sách này.

    Đây là bài kiểm DANH SÁCH TRẮNG, không phải bài kiểm đúng/sai: nó không biết
    controller nào thật sự cần lọc. Việc nó làm được là **không cho ai lặng lẽ
    thêm một màn không lọc phạm vi**.
    """
    found = set(_controllers_without_scope_call())
    undeclared = sorted(found - set(BB4_CONTROLLER_MIEN_TRU))
    assert undeclared == [], (
        f"{len(undeclared)} controller không gọi apply_scope/get_scoped/scope_condition "
        f"và chưa có lý do: {undeclared}.\n"
        "Hoặc gọi `apply_scope(...)` / `get_scoped(...)`, hoặc thêm vào "
        "BB4_CONTROLLER_MIEN_TRU kèm lý do THẬT (gác bằng hàm nào, hay entity PUBLIC "
        "vì sao). Đừng ghi lý do lấy lệ — soi mã trước."
    )
    stale = sorted(set(BB4_CONTROLLER_MIEN_TRU) - found)
    assert stale == [], (
        f"{len(stale)} tệp đã lọc phạm vi (hoặc đã xóa) nhưng còn tên trong danh sách "
        f"miễn trừ: {stale}. Rút tên ra — danh sách còn rác thì lần sau không ai tin nó."
    )


# ── Khung dựng dữ liệu chạy được ───────────────────────────────────────────────


def test_khung_dung_du_lieu_chay_duoc(db, world):
    """Bài tự kiểm của `scope_factory` — hỏng khung thì cả 8 cụm sau sai theo."""
    from app.modules.contract.model import Contract

    db.add_all([Contract(code="HD_A", company_id=world.co["A"], title="Của A"),
                Contract(code="HD_B", company_id=world.co["B"], title="Của B")])
    db.flush()
    ids = {c.code: c.id for c in db.query(Contract).all()}

    # Phạm vi `company` — chỉ thấy hợp đồng pháp nhân mình.
    a1 = world.grant("a1", "contract", scope="company")
    assert a1.sees(Contract) == {ids["HD_A"]}
    assert a1.can_get(Contract, ids["HD_A"]) is True
    assert a1.can_get(Contract, ids["HD_B"]) is False, "gõ id vào URL không được lọt"

    # Vai trò THỨ HAI hợp thêm phạm vi — `scope_condition` OR các grant.
    a1.grant("contract", scope="all")
    assert a1.sees(Contract) == set(ids.values()), "hai vai trò phải HỢP, không phải GIAO"

    # Nhân sự KHÔNG có tài khoản vẫn dựng được (ca hỏng số 1 của cụm 01).
    assert "khongtk" in world.emp
    assert "khongtk" not in world._actors

    # Hai phòng TRÙNG TÊN khác pháp nhân — nền của lỗ 09-A.
    assert world.dept["A.kt"] != world.dept["B.kt"]


def test_khung_khong_de_ro_ri_cache_quyen(db, world):
    """Cấp thêm quyền GIỮA chừng phải có hiệu lực NGAY, không đợi 60 giây."""
    from app.modules.company.model import Company

    a2 = world.actor("a2")
    assert a2.profile()["grants"] == []
    a2.grant("company", scope="company")
    assert a2.sees(Company, "company") == {world.co["A"]}
