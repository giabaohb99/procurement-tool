# -*- coding: utf-8 -*-
"""Seed nội dung Trung tâm trợ giúp cho phân hệ DUYỆT DẤU (duoc-CR-806, 10/12/2026).

Trước bản này phân hệ Duyệt dấu chưa có bài hướng dẫn nào. Cây bài: 1 thẻ phân hệ (hiện ngoài trang chủ
"Các Phân hệ") -> 6 bài chia theo TÁC VỤ: lập phiếu & gửi duyệt / sửa & hủy phiếu chờ duyệt / duyệt phiếu /
văn thư đóng dấu / theo dõi tiến trình & lịch sử / quản trị (phân công văn thư, luồng duyệt).

Chạy trong container api:
    docker compose exec -T api python scripts/seed_help_duyet_dau.py

Idempotent: có thẻ gốc cũ thì xóa nguyên cây con (con trước, cha sau — FK tự tham chiếu không cascade) rồi dựng lại.

Nội dung ở đây và ở seed phải khớp nhau với `doc/erp/duyet-dau/chuc-nang/10-duyet-dau.md` và cẩm nang trợ lý
(`app/modules/ai_skill/seed_handbook/80-duyet-dau.md`). Ba nơi lệch nhau thì người dùng đọc một đằng, trợ lý trả
lời một nẻo.

Tiêu đề bài phải KHÁC mọi bài đang có trong Trung tâm trợ giúp: portal tra ngược slug -> id ngay trên client, hai
bài trùng tiêu đề là trùng slug và liên kết chéo nhảy nhầm bài. Vì vậy mọi tiêu đề ở đây đều mang chữ "đóng dấu",
và `check_unique_titles` chặn trước khi ghi.
"""
import re
import sys
import unicodedata

sys.path.insert(0, "/app")

from sqlalchemy import text  # noqa: E402

import app.core.all_models  # noqa: F401,E402 — nạp đủ mapper trước khi query
from app.core.database import SessionLocal  # noqa: E402
from app.modules.help_center.model import (  # noqa: E402
    HelpArticle,
    HelpHomeItem,
    HelpHomeSection,
)

ROOT_TITLE = "Hướng dẫn sử dụng Duyệt dấu"


def slugify(value: str) -> str:
    """Sinh slug y hệt `slugify()` của help-center (help-slug.tsx)."""
    value = value.replace("đ", "d").replace("Đ", "D")
    value = unicodedata.normalize("NFD", value)
    value = "".join(c for c in value if unicodedata.category(c) != "Mn")
    value = value.lower()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return re.sub(r"^-+|-+$", "", value)


def ref(target_title: str, label: str) -> str:
    return (
        f'<a href="/{slugify(target_title)}" '
        'style="color:var(--primary,#2563eb);font-weight:600;text-decoration:underline">'
        f"{label}</a>"
    )


LAP_PHIEU = "Lập phiếu yêu cầu đóng dấu và gửi duyệt"
SUA_HUY = "Sửa và hủy phiếu yêu cầu đóng dấu đang chờ duyệt"
DUYET = "Duyệt phiếu yêu cầu đóng dấu"
VAN_THU = "Văn thư hoàn thành đóng dấu"
THEO_DOI = "Theo dõi tiến trình và lịch sử phê duyệt phiếu đóng dấu"
QUAN_TRI = "Quản trị Duyệt dấu: phân công văn thư và luồng duyệt đóng dấu"

ALL_TITLES = (ROOT_TITLE, LAP_PHIEU, SUA_HUY, DUYET, VAN_THU, THEO_DOI, QUAN_TRI)

TREE = {
    "title": ROOT_TITLE,
    "icon": "shield-check",
    "summary": "Xin đóng dấu chứng từ: lập phiếu, gửi duyệt, sửa / hủy, duyệt, văn thư đóng dấu",
    "content": f"""<h2>Duyệt dấu là gì?</h2>
<p>Phân hệ để <strong>xin đóng dấu công ty</strong> lên chứng từ (hợp đồng, công văn, biên bản…): người cần dấu lập phiếu kèm chứng từ đã ký, phiếu đi qua người duyệt, cuối cùng <strong>Văn thư</strong> đóng dấu thật lên giấy và bấm hoàn thành trên hệ thống. Vào bằng menu <strong>Duyệt dấu</strong>, gồm <strong>Tổng quan</strong>, <strong>Yêu cầu đóng dấu</strong> và mục cài đặt <strong>Phân công văn thư</strong>.</p>

<h2>Bốn người trong một phiếu</h2>
<table>
<thead><tr><th>Ai</th><th>Làm gì</th><th>Đọc bài</th></tr></thead>
<tbody>
<tr><td><strong>Người yêu cầu</strong></td><td>Lập phiếu, đính chứng từ, gửi duyệt; sửa hoặc hủy khi chưa ai duyệt.</td><td>{ref(LAP_PHIEU, "Lập phiếu")} · {ref(SUA_HUY, "Sửa và hủy")}</td></tr>
<tr><td><strong>Người duyệt</strong> (Trưởng bộ phận, Pháp lý…)</td><td>Duyệt, yêu cầu chỉnh sửa hoặc từ chối chặng của mình.</td><td>{ref(DUYET, "Duyệt phiếu")}</td></tr>
<tr><td><strong>Văn thư</strong></td><td>Đóng dấu thật lên giấy rồi bấm <strong>Hoàn thành đóng dấu</strong>.</td><td>{ref(VAN_THU, "Văn thư đóng dấu")}</td></tr>
<tr><td><strong>Quản trị</strong></td><td>Gán văn thư cho từng công ty, cấu hình luồng duyệt.</td><td>{ref(QUAN_TRI, "Quản trị")}</td></tr>
</tbody>
</table>

<h2>Vòng đời một phiếu</h2>
<pre>          gửi duyệt                 ký hết các chặng             văn thư bấm Hoàn thành
Nháp  ─────────────►  Chờ duyệt  ────────────────►  Đã duyệt  ────────────────────►  Hoàn thành
                       │      │                       │
                       │      └──► Từ chối (khóa hẳn) └──► văn thư trả về / từ chối
                       └──► Yêu cầu chỉnh sửa (sửa rồi gửi lại)
Đã hủy  ◄── người yêu cầu tự hủy khi chưa ai duyệt</pre>

<h2>Điều hay nhầm nhất</h2>
<p><strong>Đã duyệt chưa phải là đã đóng dấu.</strong> Đã duyệt nghĩa là người duyệt đã ký hết các chặng; phiếu còn chờ <strong>Văn thư</strong> của công ty đó đóng dấu. Người ký chặng <em>Pháp lý kiểm tra</em> cũng <strong>không phải</strong> văn thư. Muốn biết đang chờ ai, xem thẻ <strong>Tiến trình duyệt &amp; Đóng dấu</strong> — {ref(THEO_DOI, "bài Theo dõi")}.</p>""",
    "children": [
        {
            "title": LAP_PHIEU,
            "icon": "file-text",
            "summary": "Tạo yêu cầu, chọn công ty và người duyệt, đính chứng từ đã ký, gửi duyệt",
            "content": f"""<h2>Lập phiếu</h2>
<ol>
<li>Vào <strong>Duyệt dấu ▸ Yêu cầu đóng dấu</strong>, bấm <strong>Tạo yêu cầu</strong>.</li>
<li><strong>Mục đích sử dụng</strong> (bắt buộc): ghi rõ đóng dấu giấy gì, dùng vào việc gì — ví dụ <em>Đóng dấu hợp đồng mua bán với NCC A</em>.</li>
<li><strong>Công ty cần đóng dấu</strong> (bắt buộc): chọn một hoặc nhiều pháp nhân. Phiếu một công ty do văn thư của công ty đó đóng; phiếu nhiều công ty do <strong>Văn thư tổng</strong> đóng.</li>
<li><strong>Trưởng bộ phận phê duyệt</strong> (bắt buộc): hệ thống chọn sẵn người duyệt mặc định của bạn, đổi được.</li>
<li><strong>Chứng từ đính kèm</strong>: tải bản chụp / PDF chứng từ <strong>đã có chữ ký sống</strong> — văn thư đối chiếu bản này trước khi đóng dấu.</li>
<li><strong>Ghi chú</strong> (không bắt buộc): lời dặn thêm cho người duyệt / văn thư.</li>
</ol>

<h2>Lưu nháp hay gửi duyệt</h2>
<ul>
<li><strong>Lưu nháp</strong>: giữ phiếu để làm tiếp, chưa ai thấy việc gì.</li>
<li><strong>Gửi duyệt</strong>: phiếu sang <strong>Chờ duyệt</strong>, người duyệt chặng đầu nhận thông báo. Gửi duyệt cần ít nhất <strong>một chứng từ đính kèm</strong>.</li>
</ul>

<h2>Câu báo khi gửi</h2>
<table>
<thead><tr><th>Câu báo</th><th>Làm gì</th></tr></thead>
<tbody>
<tr><td>Vui lòng nhập mục đích sử dụng.</td><td>Điền ô Mục đích sử dụng.</td></tr>
<tr><td>Vui lòng chọn ít nhất một công ty cần đóng dấu.</td><td>Chọn công ty ở ô Công ty cần đóng dấu.</td></tr>
<tr><td>Vui lòng chọn trưởng bộ phận phê duyệt.</td><td>Chọn người ở ô Trưởng bộ phận phê duyệt.</td></tr>
<tr><td>Cần đính kèm ít nhất 1 chứng từ có chữ ký sống để gửi duyệt</td><td>Tải chứng từ đã ký rồi gửi lại.</td></tr>
</tbody>
</table>
<p>Gửi xong mà thấy sai: xem {ref(SUA_HUY, "bài Sửa và hủy phiếu")}.</p>""",
        },
        {
            "title": SUA_HUY,
            "icon": "settings",
            "summary": "Chỉnh sửa phiếu đã gửi khi chưa ai duyệt, hủy yêu cầu kèm lý do",
            "content": f"""<h2>Sửa phiếu đã gửi</h2>
<p>Phiếu <strong>Chờ duyệt</strong> sửa được khi đủ hai điều kiện:</p>
<ul>
<li>Bạn là <strong>người yêu cầu</strong> của phiếu (người khác, kể cả người duyệt, không sửa được);</li>
<li><strong>Chưa ai bấm duyệt</strong> chặng nào. Đã có người ký thì không sửa được nữa — nhờ người duyệt bấm <strong>Yêu cầu chỉnh sửa</strong> để phiếu quay về tay bạn.</li>
</ul>
<ol>
<li>Mở phiếu, bấm <strong>Chỉnh sửa</strong> ở đầu trang.</li>
<li>Sửa nội dung, công ty, người duyệt, chứng từ… Đổi ý thì bấm <strong>Bỏ sửa</strong>.</li>
<li>Bấm <strong>Lưu và gửi duyệt lại</strong>.</li>
</ol>
<p>Lưu xong phiếu vẫn <strong>Chờ duyệt</strong> nhưng được <strong>trình lại từ chặng đầu</strong>: người duyệt nhận thông báo mới với nội dung mới.</p>

<h2>Hủy yêu cầu</h2>
<p>Không cần đóng dấu nữa, hoặc lập nhầm phiếu: bấm <strong>Hủy yêu cầu</strong>, nhập <strong>Lý do hủy</strong> rồi bấm <strong>Xác nhận</strong>. Phiếu sang <strong>Đã hủy</strong>, rút khỏi luồng duyệt — người duyệt không còn thấy việc chờ — và không mở lại được.</p>
<p>Hủy được khi phiếu <strong>Nháp</strong>, <strong>Yêu cầu chỉnh sửa</strong>, hoặc <strong>Chờ duyệt mà chưa ai duyệt</strong>. Đã có người ký thì nhờ người duyệt <strong>Từ chối</strong>.</p>

<h2>Bị trả về thì làm gì</h2>
<p>Phiếu <strong>Yêu cầu chỉnh sửa</strong> mở thẳng biểu mẫu: đọc lý do trong <strong>Lịch sử phê duyệt</strong> / <strong>Lịch sử thao tác</strong>, sửa rồi bấm <strong>Gửi duyệt</strong>.</p>""",
        },
        {
            "title": DUYET,
            "icon": "shield-check",
            "summary": "Duyệt có tick xác nhận, yêu cầu chỉnh sửa hoặc từ chối kèm lý do tối thiểu 10 ký tự",
            "content": f"""<h2>Ai thấy nút duyệt</h2>
<p>Chỉ người <strong>được giao duyệt đúng chặng đang chờ</strong> của phiếu đó mới thấy ba nút ở đầu trang chi tiết: <strong>Duyệt</strong> · <strong>Yêu cầu chỉnh sửa</strong> · <strong>Từ chối</strong>. Phiếu có nhiều chặng (ví dụ <em>Trưởng bộ phận rồi Pháp lý kiểm tra</em>) thì tới lượt chặng nào, người của chặng đó mới thấy nút. Thông báo dẫn thẳng tới phiếu; màn <strong>Tổng quan</strong> của Duyệt dấu có mục <strong>Chờ phê duyệt</strong>.</p>

<h2>Duyệt</h2>
<ol>
<li>Đọc nội dung, công ty, chứng từ đính kèm và ghi chú người gửi.</li>
<li>Bấm <strong>Duyệt</strong>. Hộp xác nhận mở ra, nút Duyệt trong hộp còn khóa.</li>
<li>Tick ô <em>Tôi xác nhận đã xem và hiểu nội dung của yêu cầu này, đồng ý thực hiện phê duyệt theo thẩm quyền của mình</em> rồi bấm <strong>Duyệt</strong>.</li>
</ol>
<p>Còn chặng sau thì phiếu chuyển cho người chặng sau; chặng cuối ký xong thì phiếu sang <strong>Đã duyệt</strong> và chờ văn thư đóng dấu.</p>

<h2>Yêu cầu chỉnh sửa hoặc Từ chối</h2>
<ul>
<li><strong>Yêu cầu chỉnh sửa</strong>: trả phiếu về người yêu cầu để sửa rồi gửi lại.</li>
<li><strong>Từ chối</strong>: phiếu khóa hẳn, muốn xin lại phải lập phiếu mới.</li>
</ul>
<p>Cả hai đều phải nhập lý do <strong>tối thiểu 10 ký tự</strong> (khoảng trắng hai đầu không tính); nút <strong>Xác nhận</strong> còn mờ tới khi đủ, dưới ô có dòng đếm. Bấm <strong>Quay lại</strong> để thôi.</p>""",
        },
        {
            "title": VAN_THU,
            "icon": "clipboard-list",
            "summary": "Văn thư đối chiếu chứng từ, đóng dấu thật rồi bấm Hoàn thành đóng dấu",
            "content": f"""<h2>Ai là văn thư của phiếu</h2>
<p>Theo màn <strong>Phân công văn thư</strong>, không theo luồng duyệt:</p>
<ul>
<li>Phiếu <strong>một công ty</strong>: văn thư đang hoạt động được gán cho công ty đó;</li>
<li>Phiếu <strong>nhiều công ty</strong>: <strong>Văn thư tổng</strong>.</li>
</ul>
<p>Trang chi tiết ghi sẵn tên ở dòng <strong>Chờ Văn thư đóng dấu</strong> (<em>Sẽ đóng dấu: …</em>). Thấy <em>Chưa phân công văn thư cho công ty này</em> thì phiếu sẽ đứng mãi ở Đã duyệt — báo quản trị gán văn thư ({ref(QUAN_TRI, "bài Quản trị")}).</p>

<h2>Đóng dấu</h2>
<ol>
<li>Mở phiếu <strong>Đã duyệt</strong>, đối chiếu chứng từ đính kèm với bản giấy có chữ ký sống.</li>
<li>Đóng dấu thật lên giấy.</li>
<li>Bấm <strong>Hoàn thành đóng dấu</strong>. Phiếu sang <strong>Hoàn thành</strong>, người yêu cầu nhận thông báo.</li>
</ol>
<p>Chứng từ chưa đạt (thiếu chữ ký, sai công ty…): bấm <strong>Yêu cầu chỉnh sửa</strong> hoặc <strong>Từ chối</strong>, lý do tối thiểu 10 ký tự như người duyệt.</p>""",
        },
        {
            "title": THEO_DOI,
            "icon": "workflow",
            "summary": "Đọc thẻ Tiến trình duyệt & Đóng dấu và Lịch sử phê duyệt: phiếu đang chờ ai",
            "content": f"""<h2>Thẻ Tiến trình duyệt &amp; Đóng dấu</h2>
<p>Ở cột phải trang chi tiết, mỗi dòng một bước: <strong>Lập phiếu</strong> → từng chặng của luồng duyệt (ví dụ <em>Trưởng bộ phận … — đã duyệt</em>, <em>Pháp lý kiểm tra — đang chờ</em>) kèm người ký và giờ → <strong>Chờ Văn thư đóng dấu</strong> kèm tên văn thư sẽ đóng. Dòng tròn xanh là đã xong, dòng nét đứt là chưa tới. Bị từ chối / trả về thì thẻ dừng đúng ở chặng đó, kèm lý do.</p>

<h2>Lịch sử phê duyệt</h2>
<p>Dòng thời gian mới nhất ở trên: ai trình, ai duyệt chặng nào, lúc nào. Ký hết các chặng thì mốc ghi <em>Hệ thống đã chuyển phiếu sang Văn thư đóng dấu</em>, và trên cùng có dòng <strong>Đang chờ Văn thư đóng dấu</strong> kèm tên văn thư; văn thư đóng xong thì dòng đó đổi thành <em>… đã đóng dấu</em>.</p>

<h2>Danh sách phiếu</h2>
<p>Màn <strong>Yêu cầu đóng dấu</strong> lọc theo công ty, bộ phận, trạng thái, ngày tạo; ô tìm theo mã, mục đích. Bảng trống với câu <em>Không có yêu cầu đóng dấu nào khớp bộ lọc</em> nghĩa là bộ lọc đang loại hết — bấm <strong>Xóa lọc</strong>. Câu <em>Chưa có yêu cầu đóng dấu nào</em> mới là chưa có phiếu.</p>
<p>Từ màn <strong>Tổng quan</strong>, nút <strong>Danh sách yêu cầu đóng dấu</strong> mở thẳng màn này.</p>

<h2>Xem trên điện thoại</h2>
<p>Trên điện thoại, danh sách phiếu (và danh sách <strong>Phân công văn thư</strong>) hiện dạng <strong>thẻ</strong> thay cho bảng: mỗi phiếu một thẻ ghi mục đích, trạng thái, mã phiếu, ngày tạo, công ty, số bản và người tạo; bấm vào thẻ để mở phiếu. Các ô lọc nằm sau nút hình phễu cạnh ô tìm.</p>
<p>Ở trang chi tiết, dải tên phiếu và các nút luôn nằm trên cùng khi cuộn. Mỗi thẻ (<strong>Chứng từ</strong>, <strong>Tiến trình duyệt &amp; Đóng dấu</strong>, <strong>Lịch sử phê duyệt</strong>, <strong>Trao đổi</strong>…) có mũi tên ở góc phải tiêu đề để <strong>thu gọn</strong> hoặc mở lại; hệ thống nhớ thẻ nào bạn đã thu gọn cho lần sau. Khi đang <strong>Chỉnh sửa</strong> phiếu thì mọi thẻ luôn mở để không sót ô phải điền.</p>""",
        },
        {
            "title": QUAN_TRI,
            "icon": "users",
            "summary": "Gán văn thư cho từng công ty, văn thư tổng, luồng duyệt nhiều chặng",
            "content": f"""<h2>Phân công văn thư</h2>
<p>Menu <strong>Duyệt dấu ▸ Phân công văn thư</strong>: gán mỗi công ty ít nhất một văn thư đang hoạt động, và một <strong>Văn thư tổng</strong> cho phiếu nhiều công ty. Công ty nào thiếu văn thư thì phiếu của công ty đó duyệt xong sẽ không ai đóng dấu được (trang chi tiết báo <em>Chưa phân công văn thư cho công ty này</em>). Văn thư tạm dừng không nhận phiếu.</p>

<p>Trang chi tiết một văn thư có bốn thẻ — <strong>Cấu hình phân công đóng dấu</strong>, <strong>Trao đổi</strong>, <strong>Thông tin nhân sự</strong>, <strong>Lịch sử thao tác</strong> — thẻ nào cũng thu gọn được bằng mũi tên ở góc phải tiêu đề. Thu gọn thẻ Cấu hình khi đang sửa dở thì thay đổi chưa lưu vẫn còn; bấm <strong>Lưu</strong> vẫn lưu đủ.</p>

<h2>Luồng duyệt</h2>
<p>Các chặng duyệt (Trưởng bộ phận, Pháp lý kiểm tra…) khai ở phân hệ <strong>Phê duyệt ▸ Luồng duyệt</strong> (bật bằng <strong>Bật bộ máy duyệt</strong> cho Duyệt dấu). Luồng chỉ gồm các chặng <strong>duyệt</strong>; bước văn thư đóng dấu luôn nằm sau luồng và theo bảng Phân công văn thư. Bỏ hay thêm chặng ở đó thì thẻ Tiến trình của phiếu mới tự đổi theo.</p>

<h2>Ai làm được gì</h2>
<table>
<thead><tr><th>Việc</th><th>Ai</th><th>Khi nào</th></tr></thead>
<tbody>
<tr><td>Chỉnh sửa / Hủy yêu cầu</td><td>Người yêu cầu</td><td>Chưa ai duyệt chặng nào</td></tr>
<tr><td>Duyệt / Yêu cầu chỉnh sửa / Từ chối</td><td>Người được giao chặng đang chờ</td><td>Chờ duyệt</td></tr>
<tr><td>Hoàn thành đóng dấu / trả / từ chối</td><td>Văn thư được phân công (hoặc quản trị)</td><td>Đã duyệt</td></tr>
<tr><td>Xóa phiếu</td><td>Người có quyền xóa Duyệt dấu</td><td>Menu <strong>Thao tác khác</strong> ▸ <strong>Xóa phiếu</strong></td></tr>
</tbody>
</table>""",
        },
    ],
}


def check_unique_titles(db) -> None:
    """Chặn trước khi ghi: tiêu đề bài trùng bài NGOÀI cây này là trùng slug, liên kết chéo nhảy nhầm."""
    root = (
        db.query(HelpArticle)
        .filter(HelpArticle.title == ROOT_TITLE, HelpArticle.parent_id.is_(None))
        .first()
    )
    own_ids = {nid for nid, _ in collect_descendants(db, root.id)} if root else set()
    wanted = {slugify(t): t for t in ALL_TITLES}
    clashes = [
        f"{row.title} (id={row.id})"
        for row in db.query(HelpArticle.id, HelpArticle.title).all()
        if row.id not in own_ids and slugify(row.title) in wanted
    ]
    if clashes:
        raise SystemExit("Tiêu đề trùng bài đang có, đổi tiêu đề trước khi chạy: " + "; ".join(clashes))


def collect_descendants(db, root_id):
    """Trả [(id, độ sâu)] của cả cây, gồm chính gốc."""
    found = [(root_id, 0)]
    frontier = [(root_id, 0)]
    while frontier:
        nid, depth = frontier.pop()
        for (cid,) in db.query(HelpArticle.id).filter(HelpArticle.parent_id == nid).all():
            found.append((cid, depth + 1))
            frontier.append((cid, depth + 1))
    return found


def delete_subtree(db, root_id):
    nodes = collect_descendants(db, root_id)
    #  Xóa RAW theo thứ tự sâu-trước: FK tự tham chiếu parent_id KHÔNG cascade.
    for nid, _ in sorted(nodes, key=lambda x: x[1], reverse=True):
        db.execute(text("DELETE FROM tab_help_home_item WHERE article_id = :id"), {"id": nid})
        db.execute(text("DELETE FROM tab_help_article WHERE id = :id"), {"id": nid})
    db.flush()
    return len(nodes)


def insert_node(db, node, parent_id, order):
    art = HelpArticle(
        parent_id=parent_id,
        title=node["title"],
        content=node.get("content", ""),
        summary=node.get("summary"),
        icon=node.get("icon"),
        sort_order=order,
    )
    db.add(art)
    db.flush()
    count = 1
    for i, child in enumerate(node.get("children", [])):
        child_count, _ = insert_node(db, child, art.id, i)
        count += child_count
    return count, art.id


def attach_home_card(db, article_id):
    """Gắn thẻ phân hệ vào khung "Các Phân hệ" trang chủ nếu chưa có."""
    section = db.query(HelpHomeSection).filter(HelpHomeSection.key == "categories").first()
    if section is None:
        print("Không thấy khung categories — bỏ qua gắn thẻ trang chủ.")
        return
    existing = (
        db.query(HelpHomeItem)
        .filter(HelpHomeItem.section_id == section.id, HelpHomeItem.article_id == article_id)
        .first()
    )
    if existing is not None:
        return
    max_order = (
        db.query(HelpHomeItem.sort_order)
        .filter(HelpHomeItem.section_id == section.id)
        .order_by(HelpHomeItem.sort_order.desc())
        .first()
    )
    next_order = (max_order[0] + 1) if max_order and max_order[0] is not None else 0
    db.add(HelpHomeItem(section_id=section.id, article_id=article_id, sort_order=next_order))
    print(f"Đã gắn thẻ phân hệ vào trang chủ (sort_order={next_order}).")


def main():
    db = SessionLocal()
    try:
        check_unique_titles(db)
        old = (
            db.query(HelpArticle)
            .filter(HelpArticle.title == ROOT_TITLE, HelpArticle.parent_id.is_(None))
            .first()
        )
        if old is not None:
            removed = delete_subtree(db, old.id)
            print(f"Đã xóa cây cũ: {removed} bài (gốc id={old.id}).")

        max_order = (
            db.query(HelpArticle.sort_order)
            .filter(HelpArticle.parent_id.is_(None))
            .order_by(HelpArticle.sort_order.desc())
            .first()
        )
        next_order = (max_order[0] + 1) if max_order and max_order[0] is not None else 0

        total, root_id = insert_node(db, TREE, None, next_order)
        attach_home_card(db, root_id)
        db.commit()
        print(f"Đã dựng cây Duyệt dấu: {total} bài (gốc id={root_id}, sort_order={next_order}).")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
