# -*- coding: utf-8 -*-
"""Seed Trung tâm trợ giúp: hợp đồng và giấy phép nơi gia công — bao-CR-818 cụm 2 và cụm 3 (14/12/2026).

Dựng 1 thẻ phân hệ *Hướng dẫn sử dụng Hợp đồng và giấy phép nơi gia công* + 6 bài theo TÁC VỤ: bật nơi gia công và giao quyền,
hợp đồng gia công (tạo, đánh dấu, gia hạn), giấy phép (thêm, gia hạn, ngưng, chuyển tệp cũ), màn Hạn giấy tờ nơi gia công, nhập
Excel, lỗi thường gặp và dành cho quản trị. Theo kế hoạch `doc/erp/san-xuat/plans/261214-hop-dong-giay-phep-noi-gia-cong-bao-cr-818/`
phase-02 mục 10, kèm câu quyết 18 và câu M5 của lượt rà cụm 1 vòng 2.

Nhãn chép từ mã màn trên nhánh erp-v2 ngày 14/12/2026: `production/routes.tsx` (menu), `config/supplier-crud.tsx` (ô *Nơi gia công*,
tab *Hợp đồng*, *Giấy phép*), `components/processor-flag-button.tsx`, `components/supplier-contracts-table.tsx` (dòng nhắc
*Đánh dấu cả N*), `components/supplier-licenses-tab.tsx`, `components/license-form-dialog.tsx`, `components/license-detail-sheet.tsx`,
`config/contract-crud.tsx`, `components/processing-contract-field.tsx`, `components/contract-processing-actions.tsx`,
`pages/processor-documents-page.tsx`, `components/processor-import-button.tsx`; hộp nhập ở `system/components/import-upload-dialog.tsx`,
`system/pages/import-detail-page.tsx`. Tên vai trò lấy từ `app/seed.py` (`STD_ROLES`). Luật nhập Excel từ
`app/modules/processor_check/import_service.py`.

CHƯA chạy trên dev / prod: chờ Agent 1 xin chủ dự án và chờ hai lượt rà mã đạt (14/12/2026). Lệnh khi được phép:
    docker compose exec -T api python scripts/seed_help_hop_dong_giay_phep_gia_cong_cr818.py --dry-run
    docker compose exec -T api python scripts/seed_help_hop_dong_giay_phep_gia_cong_cr818.py
    docker compose exec -T api python scripts/reindex_help_rag.py --purge-orphans

Idempotent: xóa nguyên cây cùng tiêu đề gốc rồi dựng lại ở đúng vị trí cũ (`help_seed_common.rebuild_tree`).

Phải KHỚP với `doc/erp/san-xuat/chuc-nang/16-hop-dong-giay-phep-noi-gia-cong.md` (mục 1–6). Nội dung ở đây và ở tài liệu đó phải khớp nhau.
"""
import argparse

from help_seed_common import HelpArticle, SessionLocal, _descendants, rebuild_tree, ref, slugify

ROOT_TITLE = "Hướng dẫn sử dụng Hợp đồng và giấy phép nơi gia công"
SETUP_TITLE = "Giấy tờ nơi gia công — Bật nơi gia công, ai được làm gì và giao quyền"
CONTRACT_TITLE = "Giấy tờ nơi gia công — Tạo, đánh dấu và gia hạn hợp đồng gia công"
LICENSE_TITLE = "Giấy tờ nơi gia công — Thêm, gia hạn và ngưng giấy phép của nơi gia công"
DUE_TITLE = "Giấy tờ nơi gia công — Theo dõi hạn trên màn Hạn giấy tờ nơi gia công"
IMPORT_TITLE = "Giấy tờ nơi gia công — Nhập hợp đồng gia công và giấy phép từ Excel"
FAQ_TITLE = "Giấy tờ nơi gia công — Lỗi thường gặp và dành cho quản trị"

EXPECTED_ARTICLES = 7

#  Câu quyết 18: hạn hợp đồng gia công chỉ lấy từ màn Hợp đồng, không từ hồ sơ pháp lý sản phẩm.
DECISION_18 = (
    "<p><strong>Gia hạn hợp đồng gia công thì sửa ngày hết hạn ở màn Hợp đồng</strong> (nút <strong>Gia hạn hợp đồng</strong>). "
    "Giấy <em>Hợp đồng với nơi gia công</em> trong hồ sơ pháp lý sản phẩm là bản nộp cơ quan, không dùng để nhắc hạn.</p>"
)

#  Câu M5 (rà cụm 1 vòng 2): vai sửa hợp đồng mình lập phải đi kèm vai có quyền tạo.
ROLE_PAIR = (
    "<p>Vai <strong>Sản xuất — Sửa hợp đồng mình lập</strong> chỉ có tác dụng khi đi kèm một vai có quyền tạo hợp đồng "
    "(<strong>Kho sản xuất — Điều phối kho</strong> hoặc <strong>Kho sản xuất — Quản lý sản xuất</strong>). Gán riêng vai sửa thì "
    "không tạo được hợp đồng nào để sửa; gán riêng vai Kho thì tạo được mà không sửa được, kể cả hợp đồng mình vừa lập.</p>"
)

TREE = {
    "title": ROOT_TITLE,
    "icon": "file-check",
    "summary": "Hợp đồng gia công và giấy phép của nơi gia công: đánh dấu, gia hạn, nhắc hạn trước 90 ngày, màn hạn gộp, nhập Excel",
    "content": f"""<h2>Hợp đồng và giấy phép nơi gia công</h2>
<p>Phòng Sản xuất cần biết <strong>hợp đồng gia công</strong> và <strong>giấy phép</strong> (đăng ký kinh doanh, giấy chứng nhận đủ điều kiện, giấy phép môi trường...) của từng nơi gia công còn hạn tới bao giờ, để gia hạn kịp trước khi đặt đơn. Hệ thống nhắc trước <strong>90 ngày</strong> (quản trị đổi được số ngày này), đếm ngược số ngày còn lại và gom mọi giấy tờ cần chú ý vào một màn.</p>
<p>Mở ở đâu: phân hệ <strong>Sản xuất</strong>, hai màn đầu ở nhóm <strong>Nhà cung cấp</strong>, màn thứ ba ở nhóm <strong>Pháp lý</strong>:</p>
<ul>
<li><strong>Nhà cung cấp</strong>: bật ô <strong>Nơi gia công</strong>; mỗi nơi gia công có thêm tab <strong>Giấy phép</strong>, tab <strong>Hợp đồng</strong> nhắc các hợp đồng chưa đánh dấu.</li>
<li><strong>Hợp đồng</strong>: danh mục hợp đồng dùng chung với Thu mua; hợp đồng gia công có chip <em>Hợp đồng gia công</em> và nhắc theo ngưỡng riêng.</li>
<li><strong>Hạn giấy tờ nơi gia công</strong>: một bảng gộp hợp đồng gia công và giấy phép cần chú ý.</li>
</ul>
<p>Đọc theo việc cần làm:</p>
<ul>
<li>Lần đầu dùng, cần biết ai được làm gì: {ref(SETUP_TITLE, "Bật nơi gia công, ai được làm gì và giao quyền")}.</li>
<li>Ghi hợp đồng với nơi gia công, hoặc gia hạn hợp đồng: {ref(CONTRACT_TITLE, "Tạo, đánh dấu và gia hạn hợp đồng gia công")}.</li>
<li>Ghi giấy phép, gia hạn giấy, ngưng giấy: {ref(LICENSE_TITLE, "Thêm, gia hạn và ngưng giấy phép")}.</li>
<li>Xem giấy tờ nào sắp hết hạn: {ref(DUE_TITLE, "Theo dõi hạn")}.</li>
<li>Có sẵn danh sách trong Excel: {ref(IMPORT_TITLE, "Nhập từ Excel")}.</li>
<li>Bấm mà không thấy nút, hoặc báo lỗi: {ref(FAQ_TITLE, "Lỗi thường gặp và dành cho quản trị")}.</li>
</ul>
<p>Hệ thống chỉ <strong>cảnh báo</strong>, không chặn việc gì: giấy hết hạn vẫn lưu được đơn, người làm tự quyết.</p>""",
    "children": [
        {
            "title": SETUP_TITLE,
            "icon": "users",
            "summary": "Bật ô Nơi gia công ở nhà cung cấp, hai vai trò phòng Sản xuất cần có, Thu mua làm gì, quản trị gán quyền ra sao",
            "content": f"""<h2>1. Bật nơi gia công</h2>
<p>Mở <strong>Nhà cung cấp</strong>, chọn nơi gia công, bật ô <strong>Nơi gia công</strong> rồi lưu. Từ đó hợp đồng với nơi này được nhắc theo ngưỡng gia công, và nhà cung cấp có thêm tab <strong>Giấy phép</strong>.</p>
<ul>
<li>Người có quyền sửa nhà cung cấp (thường là Thu mua) bật hoặc tắt ô này trên biểu mẫu.</li>
<li>Người phòng Sản xuất không sửa được nhà cung cấp thì thấy nút <strong>Đánh dấu là nơi gia công</strong> ở chi tiết nhà cung cấp. Nút này chỉ bật, không tắt: muốn tắt cờ thì nhờ Thu mua.</li>
</ul>
<h2>2. Ai được làm gì</h2>
<table>
<tr><th>Việc</th><th>Cần vai trò</th></tr>
<tr><td>Xem, thêm, sửa, gia hạn giấy phép; đánh dấu hợp đồng gia công, đang gia hạn, gia hạn hợp đồng</td><td><strong>Kho sản xuất — Điều phối kho</strong> hoặc <strong>Kho sản xuất — Quản lý sản xuất</strong></td></tr>
<tr><td>Xóa hẳn giấy phép; hoàn tác lô nhập giấy phép</td><td><strong>Kho sản xuất — Quản lý sản xuất</strong></td></tr>
<tr><td>Tạo hợp đồng mới đứng tên công ty của mình</td><td>Một trong hai vai Kho ở trên</td></tr>
<tr><td>Sửa nội dung hợp đồng mình đã lập (tên, ngày, ghi chú...)</td><td>Vai Kho ở trên <strong>cộng thêm</strong> <strong>Sản xuất — Sửa hợp đồng mình lập</strong></td></tr>
</table>
{ROLE_PAIR}
<p>Hợp đồng do Thu mua lập thì phòng Sản xuất không sửa nội dung, nhưng vẫn dùng được ba nút riêng (đánh dấu gia công, đang gia hạn, gia hạn) vì ba nút đó chỉ đổi phần gia công.</p>
<p>Phòng Sản xuất nhập hợp đồng gia công trên màn <strong>Hợp đồng</strong> của phân hệ Sản xuất. Thu mua vẫn dùng màn Hợp đồng như cũ.</p>
<p>Thiếu quyền thì không thấy nút nào: nhờ quản trị gán vai trò ở <strong>Hệ thống</strong> &gt; <strong>Phân quyền tài khoản</strong>.</p>""",
        },
        {
            "title": CONTRACT_TITLE,
            "icon": "file-text",
            "summary": "Ô Hợp đồng gia công trên biểu mẫu, đánh dấu cả các hợp đồng cũ, đánh dấu đang gia hạn, nút Gia hạn hợp đồng",
            "content": f"""<h2>1. Tạo hợp đồng gia công</h2>
<ol>
<li>Mở nhà cung cấp, tab <strong>Hợp đồng</strong>, bấm <strong>Thêm hợp đồng</strong>: mã, tên đối tác, tên hợp đồng (<em>mã đối tác - loại hợp đồng</em>), ngày ký hôm nay điền sẵn; công ty ký và loại cũng điền sẵn nếu các hợp đồng cũ cùng một giá trị. Ô nào cũng sửa được. Hoặc mở <strong>Hợp đồng</strong>, bấm thêm mới, chọn bên ký là nhà cung cấp và gõ mã nơi gia công.</li>
<li>Bên ký là nơi gia công thì ô <strong>Hợp đồng gia công</strong> tự bật sẵn. Hợp đồng không phải gia công (ví dụ mua bao bì) thì tắt đi.</li>
<li>Điền ngày hết hạn để hệ thống đếm ngược. Hợp đồng không có ngày hết hạn sẽ hiện <em>Thiếu ngày hết hạn</em> trên màn hạn.</li>
<li>Bấm lưu.</li>
</ol>
<h2>2. Đánh dấu hợp đồng đã có</h2>
<ul>
<li>Ở chi tiết một hợp đồng: người sửa được hợp đồng thì bật công tắc <strong>Hợp đồng gia công</strong> rồi bấm <strong>Lưu</strong>. Người không sửa được (hợp đồng do Thu mua lập) thì bấm nút <strong>Đánh dấu hợp đồng gia công</strong> hoặc <strong>Bỏ đánh dấu hợp đồng gia công</strong> ở thẻ <strong>Thời hạn</strong>.</li>
<li>Nhiều hợp đồng cùng nơi: mở nhà cung cấp, tab <strong>Hợp đồng</strong>. Dòng vàng <em>Có N hợp đồng của nơi này chưa đánh dấu hợp đồng gia công</em> kèm nút <strong>Đánh dấu cả N</strong>; bấm, xem danh sách số hợp đồng trong hộp hỏi lại, rồi xác nhận.</li>
</ul>
<h2>3. Hết hạn mà đang làm thủ tục</h2>
<p>Hợp đồng gia công có ngày hết hạn thì có công tắc <strong>Đang gia hạn</strong> trên biểu mẫu; người không sửa được hợp đồng dùng nút <strong>Đánh dấu đang gia hạn</strong> ở thẻ <strong>Thời hạn</strong>. Ghi chú (ví dụ <em>đã gửi bản ký lại ngày 05/12</em>) rồi lưu: nhãn đỏ <em>Hết hạn</em> đổi thành nhãn vàng <em>Hết hạn, đang gia hạn</em>. Xong thủ tục thì tắt công tắc (hoặc bấm <strong>Bỏ đánh dấu đang gia hạn</strong>), hoặc gia hạn luôn.</p>
<p>Ô <strong>Đang gia hạn</strong> chỉ có ở hợp đồng gia công; hợp đồng thường không có ô này.</p>
<h2>4. Gia hạn hợp đồng</h2>
<ol>
<li>Ở chi tiết hợp đồng, bấm <strong>Gia hạn hợp đồng</strong>.</li>
<li>Chọn ngày hết hạn mới (bắt buộc), ghi chú nếu cần (ví dụ <em>ký phụ lục số 2</em>).</li>
<li>Bấm <strong>Lưu ngày mới</strong>. Hệ thống chỉ đổi ngày hết hạn và ghi chú, không đụng nội dung khác, và tự bỏ cờ đang gia hạn.</li>
</ol>
{DECISION_18}
<p>Đang sửa dở biểu mẫu thì các nút ở thẻ <strong>Thời hạn</strong> tạm tắt: bấm lưu hoặc bỏ phần đang sửa trước, kẻo phần đang gõ bị mất khi trang nạp lại.</p>
<h2>5. Lọc trên màn Hợp đồng</h2>
<p>Ba ô lọc nhanh: <strong>Tình trạng hạn</strong> (Còn hạn, Sắp hết hạn, Hết hạn, Đang gia hạn, Không có ngày hết hạn), <strong>Công ty ký</strong>, <strong>Hợp đồng gia công</strong>. Hợp đồng gia công tính <em>Sắp hết hạn</em> theo ngưỡng gia công (90 ngày); hợp đồng thường vẫn 30 ngày như cũ. Lọc <em>Hết hạn</em> ra cả hợp đồng gia công đang gia hạn.</p>""",
        },
        {
            "title": LICENSE_TITLE,
            "icon": "badge-check",
            "summary": "Tab Giấy phép của nơi gia công: thêm giấy, tệp quét, gia hạn bằng giấy mới, đang gia hạn, ngưng dùng, xóa, chuyển tệp ĐKKD cũ",
            "content": """<h2>1. Thêm giấy phép</h2>
<ol>
<li>Mở <strong>Nhà cung cấp</strong>, chọn nơi gia công, tab <strong>Giấy phép</strong>, bấm <strong>Thêm giấy phép</strong>.</li>
<li>Chọn <strong>Loại giấy</strong>, gõ <strong>Số giấy</strong>, <strong>Nơi cấp</strong>, <strong>Ngày cấp</strong>, <strong>Ngày hết hạn</strong>. Loại <em>Khác</em> thì gõ thêm <strong>Tên giấy</strong>. Giấy không có hạn (như đăng ký kinh doanh) thì tích <strong>Không thời hạn</strong>.</li>
<li>Lưu xong, bấm dòng giấy để mở khung <strong>Chi tiết giấy phép</strong> và đính kèm tệp quét.</li>
</ol>
<h2>2. Gia hạn giấy</h2>
<p>Mở chi tiết giấy, bấm <strong>Gia hạn</strong>, nhập số giấy và ngày của <em>giấy mới</em>. Lưu thì giấy cũ chuyển sang <em>đã thay</em> và không còn được nhắc; giấy mới nối với giấy cũ để xem lại lịch sử (tích <strong>Xem cả giấy đã thay</strong>).</p>
<p>Giấy quá hạn mà đang chờ cấp lại: bấm <strong>Đánh dấu đang gia hạn</strong>, ghi chú, lưu; nhãn đổi sang vàng <em>Hết hạn, đang gia hạn</em>.</p>
<h2>3. Sửa, ngưng dùng, xóa</h2>
<ul>
<li><strong>Sửa</strong>: sửa số, ngày khi gõ nhầm.</li>
<li><strong>Ngưng dùng</strong>: giấy bị thu hồi hoặc không còn dùng. Giấy ngưng không còn được nhắc và không tính khi kiểm nơi gia công; lý do ghi vào ghi chú của giấy.</li>
<li><strong>Xóa</strong>: xóa hẳn giấy và tệp đính kèm, không hoàn tác được. Muốn giữ lịch sử thì dùng Ngưng dùng.</li>
</ul>
<h2>4. Chuyển tệp ĐKKD, hồ sơ năng lực đang đính kèm chung</h2>
<p>Trước đây có người đính kèm đăng ký kinh doanh, hồ sơ năng lực vào phần tệp chung của nhà cung cấp. Tệp đó không có hạn nên không được nhắc. Cách chuyển:</p>
<ol>
<li>Ở phần tệp chung của nhà cung cấp, tải tệp về máy.</li>
<li>Tab <strong>Giấy phép</strong>, <strong>Thêm giấy phép</strong> đúng loại, điền số và ngày theo giấy.</li>
<li>Mở chi tiết giấy vừa thêm, đính kèm lại tệp vừa tải.</li>
<li>Kiểm tệp đã hiện ở giấy rồi mới xóa tệp ở phần chung (nếu muốn).</li>
</ol>""",
        },
        {
            "title": DUE_TITLE,
            "icon": "calendar-clock",
            "summary": "Màn hạn gộp hợp đồng gia công và giấy phép: ô đếm, bộ lọc Loại, Nơi gia công, Công ty ký, Mốc nhắc, chuông nhắc",
            "content": f"""<h2>Màn Hạn giấy tờ nơi gia công</h2>
<p>Mở <strong>Sản xuất</strong> &gt; <strong>Hạn giấy tờ nơi gia công</strong>. Mặc định bảng hiện các dòng <strong>Cần chú ý</strong>: đã hết hạn, sắp hết hạn, thiếu ngày hết hạn, đang gia hạn. Mỗi dòng là một hợp đồng gia công hoặc một giấy phép, có cột <strong>Còn lại</strong> đếm ngược và cột <strong>Tình trạng</strong>; loại giấy và công ty ký ghi nhỏ dưới số giấy. Ở điện thoại mỗi giấy là một thẻ, các ô lọc ngoài <strong>Tình trạng</strong> nằm sau nút <strong>Bộ lọc</strong>.</p>
<ul>
<li>Ở máy tính, bấm một số đếm đầu màn (<strong>Đã hết hạn</strong>, <strong>Sắp hết hạn</strong>, <strong>Thiếu ngày hết hạn</strong>, <strong>Đang gia hạn</strong>) để lọc nhanh; bấm lại để bỏ lọc. Ở điện thoại, số giấy ghi ngay trong ô chọn <strong>Tình trạng</strong>.</li>
<li>Ô <strong>Loại</strong>: hợp đồng gia công, mọi giấy phép, hoặc từng loại giấy. Chỉ có lựa chọn của phần bạn được xem.</li>
<li>Ô <strong>Nơi gia công</strong>, <strong>Công ty ký</strong>, ô tìm theo mã hợp đồng, số giấy, tên nơi gia công.</li>
<li>Ô <strong>Mốc nhắc</strong>: mặc định theo cấu hình (90 ngày, số đang dùng ghi ở số đếm <strong>Sắp hết hạn</strong>); chọn 30, 60, 90 hay 180 ngày để xem xa hơn hoặc gần hơn.</li>
<li>Bấm một dòng: hợp đồng hay giấy phép đều mở khung chi tiết ngay bên phải, không rời màn. Trong khung xem được tệp quét và gia hạn; cần sửa các ô khác của hợp đồng thì bấm <strong>Mở trang hợp đồng</strong>, bấm tên nơi gia công để sang trang nhà cung cấp. Quay lại thì bộ lọc và trang vẫn giữ nguyên.</li>
</ul>
<p>Người đọc được hồ sơ pháp lý sản phẩm thấy hai nút ở đầu màn: <strong>Giấy của nơi gia công</strong> và <strong>Giấy pháp lý sản phẩm</strong>, mỗi nút ghi số giấy cần chú ý. Bấm nút nào thì xem danh sách đó, cách dùng giống nhau; ô <strong>Nơi gia công</strong> và <strong>Mốc nhắc</strong> đang chọn được giữ khi chuyển qua lại. Danh sách giấy pháp lý lọc thêm được theo <strong>Loại giấy</strong> và <strong>Thương hiệu</strong>; bấm một dòng mở khung chi tiết, trong khung có nút <strong>Mở hồ sơ pháp lý</strong> để tới đúng giấy đó. Danh sách này không có giấy <em>Hợp đồng với nơi gia công</em> vì hạn hợp đồng đã ở danh sách kia.</p>
{DECISION_18}
<h2>Chuông nhắc</h2>
<p>Hợp đồng gia công và giấy phép sắp hết hạn, đã hết hạn hiện trên chuông cho người đọc được giấy tờ đó. Bấm vào chuông mở đúng hợp đồng hoặc giấy. Hợp đồng gia công đã hủy không nhắc.</p>""",
        },
        {
            "title": IMPORT_TITLE,
            "icon": "file-spreadsheet",
            "summary": "Nút Nhập Excel hợp đồng gia công và Nhập Excel giấy phép: tệp mẫu, chạy thử, ghi thật, hoàn tác và khi nào bị chặn",
            "content": f"""<h2>1. Mở chỗ nhập</h2>
<ul>
<li>Hợp đồng: màn <strong>Hợp đồng</strong>, nút <strong>Nhập Excel hợp đồng gia công</strong>.</li>
<li>Giấy phép: màn <strong>Hạn giấy tờ nơi gia công</strong>, nút <strong>Nhập Excel giấy phép</strong>.</li>
</ul>
<p>Không thấy nút là tài khoản thiếu quyền nhập dữ liệu hoặc quyền của phần đó (xem {ref(SETUP_TITLE, "giao quyền")}).</p>
<h2>2. Các bước</h2>
<ol>
<li>Bấm <strong>Tải file mẫu</strong>. Tệp có trang dữ liệu và trang <em>Huong dan</em>; tệp giấy phép có thêm trang <em>Loai giay</em> và ô chọn loại giấy. Cột có dấu * là bắt buộc.</li>
<li>Điền dữ liệu. Ngày gõ dạng 31/12/2026 hoặc 2026-12-31. Cột có (1/0) gõ 1 hoặc 0 (hoặc có / không).</li>
<li>Chọn tệp, để chế độ <strong>Chạy thử</strong>, bấm <strong>Bắt đầu import</strong>. Hệ thống kiểm từng dòng, báo dòng lỗi và cảnh báo, chưa ghi gì.</li>
<li>Xem kết quả, sửa tệp nếu cần, rồi bấm <strong>Ghi thật</strong>.</li>
</ol>
<h2>3. Luật nhập</h2>
<table>
<tr><th>Trường hợp</th><th>Hệ thống làm gì</th></tr>
<tr><td>Mã hợp đồng chưa có</td><td>Tạo hợp đồng mới, đánh dấu gia công. Cần quyền tạo hợp đồng và công ty ký nằm trong phạm vi của bạn.</td></tr>
<tr><td>Mã hợp đồng đã có</td><td>Chỉ đánh dấu gia công, đang gia hạn, ghi chú gia hạn và ngày hết hạn; không đổi nội dung hợp đồng. Mã nơi gia công trong tệp phải khớp bên ký.</td></tr>
<tr><td>Ghi ngày hết hạn mới, để trống ô Đang gia hạn</td><td>Hiểu là đã ký lại xong: hợp đồng thôi đang gia hạn, ghi chú gia hạn cũ bị xóa. Còn đang chờ ký thì ghi 1 ở ô Đang gia hạn.</td></tr>
<tr><td>Ngày hết hạn trước ngày bắt đầu, hoặc Đang gia hạn = 1 mà không có ngày hết hạn</td><td>Báo lỗi dòng, hợp đồng giữ nguyên. Cùng luật với nút Gia hạn hợp đồng trên màn.</td></tr>
<tr><td>Giấy cùng nơi, cùng loại, cùng số đã có</td><td>Cập nhật giấy đó.</td></tr>
<tr><td>Giấy mới mà nơi đó đã có giấy cùng loại</td><td>Tạo giấy mới và cảnh báo: gia hạn nên làm trên màn (nút Gia hạn) để nối giấy cũ.</td></tr>
<tr><td>Một mã hợp đồng lặp hai lần trong tệp</td><td>Báo lỗi dòng sau, nêu số dòng gặp trước.</td></tr>
</table>
<p>Mỗi hợp đồng nhập vào có một dòng lịch sử <em>Nhập Excel lô #...</em>. Không đặt mã hợp đồng dạng HD và 5 chữ số (ví dụ HD00002): kiểu mã này hệ thống tự sinh cho hợp đồng lập trên màn, dễ trùng.</p>
<h2>4. Hoàn tác</h2>
<p>Mở lô đã nhập ở <strong>Hệ thống</strong> &gt; <strong>Nhập dữ liệu</strong>, bấm <strong>Hoàn tác</strong>. Hợp đồng, giấy tạo mới bị gỡ; dòng cập nhật trả về giá trị trước khi nhập. Hệ thống không hoàn tác (và nêu lý do từng dòng) khi dòng đã sửa sau lô, hợp đồng đã đổi trạng thái ký, đã gắn tệp, hoặc giấy đã được gia hạn bằng giấy mới.</p>""",
        },
        {
            "title": FAQ_TITLE,
            "icon": "help-circle",
            "summary": "Không thấy nút, không sửa được hợp đồng mình lập, lỗi khi lưu, đổi số ngày nhắc, việc của quản trị",
            "content": """<h2>Lỗi thường gặp</h2>
<table>
<tr><th>Hiện tượng</th><th>Nghĩa là</th><th>Làm gì</th></tr>
<tr><td>Không thấy tab Giấy phép</td><td>Nhà cung cấp chưa bật Nơi gia công, hoặc bạn thiếu quyền xem giấy phép</td><td>Bật ô Nơi gia công (hoặc nhờ Thu mua); nhờ quản trị gán vai Kho sản xuất</td></tr>
<tr><td>Tạo được hợp đồng mà không sửa được, kể cả hợp đồng mình lập</td><td>Thiếu vai Sản xuất — Sửa hợp đồng mình lập</td><td>Nhờ quản trị gán thêm vai đó</td></tr>
<tr><td>Không thấy nút gia hạn ở chi tiết hợp đồng gia công</td><td>Thiếu quyền sửa giấy phép nơi gia công</td><td>Nhờ quản trị gán vai Kho sản xuất</td></tr>
<tr><td>Ba nút bị mờ</td><td>Biểu mẫu đang có phần sửa chưa lưu</td><td>Lưu hoặc bỏ phần đang sửa</td></tr>
<tr><td>Báo <em>Ngoài phạm vi được phép</em> khi lưu</td><td>Công ty ký nằm ngoài công ty bạn được làm</td><td>Chọn đúng công ty, hoặc nhờ người phụ trách công ty đó</td></tr>
<tr><td>Không thấy ô Công ty ký, Nơi gia công ở bộ lọc</td><td>Thiếu quyền đọc danh mục công ty hoặc nhà cung cấp</td><td>Nhờ quản trị nếu cần lọc</td></tr>
<tr><td>Muốn tắt cờ Nơi gia công</td><td>Phòng Sản xuất chỉ bật được</td><td>Nhờ Thu mua sửa nhà cung cấp</td></tr>
</table>
<h2>Dành cho quản trị</h2>
<ul>
<li>Gán vai: người phòng Sản xuất cần <strong>cả hai</strong> vai <strong>Kho sản xuất — Điều phối kho</strong> (hoặc <strong>Kho sản xuất — Quản lý sản xuất</strong>) và <strong>Sản xuất — Sửa hợp đồng mình lập</strong>.</li>
<li>Quản trị tạo hợp đồng mà không tích hay bỏ ô Hợp đồng gia công thì hệ thống tự đặt theo cờ nơi gia công của bên ký, như phòng Sản xuất.</li>
<li>Số ngày nhắc: ô <strong>Báo hợp đồng gia công và giấy phép nơi gia công sắp hết hạn trước (ngày)</strong> ở <strong>Hệ thống</strong> &gt; <strong>Cấu hình hệ thống</strong> (mặc định 90, từ 1 đến 3650; để trống là 90). Đổi số này thì nhãn, màu, chuông và bộ lọc của hợp đồng gia công, giấy phép đổi theo; hợp đồng thường vẫn 30 ngày.</li>
</ul>""",
        },
    ],
}


def iter_nodes():
    return [TREE, *TREE["children"]]


def check_unique_titles() -> None:
    """Slug trùng bài khác (ngoài cây này) là liên kết chéo nhảy nhầm trên portal — chặn trước khi ghi."""
    nodes = iter_nodes()
    titles = [n["title"] for n in nodes]
    assert len(titles) == EXPECTED_ARTICLES, titles
    too_long = [n["title"] for n in nodes if len(n.get("summary") or "") > 255]
    assert not too_long, f"Tóm tắt quá 255 ký tự: {too_long}"
    slugs = {slugify(t): t for t in titles}
    assert len(slugs) == len(titles), "Hai bài trong cây trùng slug"
    db = SessionLocal()
    try:
        own = (db.query(HelpArticle.id)
               .filter(HelpArticle.title == ROOT_TITLE, HelpArticle.parent_id.is_(None)).first())
        own_ids = {nid for nid, _ in _descendants(db, own[0])} if own else set()
        clash = [a.title for a in db.query(HelpArticle.id, HelpArticle.title).all()
                 if a.id not in own_ids and slugify(a.title) in slugs]
    finally:
        db.close()
    if clash:
        raise SystemExit(f"Tiêu đề đã có bài khác dùng, đổi tiêu đề trước: {clash}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Bài HDSD bao-CR-818: hợp đồng và giấy phép nơi gia công")
    parser.add_argument("--dry-run", action="store_true", help="chỉ kiểm tiêu đề và in cây, không ghi")
    args = parser.parse_args()
    check_unique_titles()
    if args.dry_run:
        for node in iter_nodes():
            print(f"  {'(gốc) ' if node is TREE else '  '}{node['title']} — /{slugify(node['title'])} "
                  f"({len(node['content'])} ký tự)")
        print(f"Thử xong: {EXPECTED_ARTICLES} bài, tiêu đề không trùng, chưa ghi gì.")
        return
    rebuild_tree(TREE)


if __name__ == "__main__":
    main()
