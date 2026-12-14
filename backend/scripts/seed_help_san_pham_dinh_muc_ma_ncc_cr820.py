# -*- coding: utf-8 -*-
"""Seed nội dung Trung tâm trợ giúp cho phần SẢN PHẨM của phân hệ Sản xuất (duoc-CR-820).

Dựng cây bài viết: 1 thẻ phân hệ (hiện ngoài trang chủ "Các Phân hệ") -> 9 bài chia theo TÁC VỤ: xem định mức của một mã /
cho bản định mức lên hiệu lực, đặt mặc định, hết hiệu lực / khai cặp mã nhà cung cấp và quy đổi đơn vị / duyệt, ngưng, mở
lại cặp mã / màn Duyệt mã nhà cung cấp / đọc lịch sử thay đổi / hệ thống ghi thời gian xem công thức (kèm mục dành cho quản
trị) / ai thấy gì theo quyền / lỗi thường gặp.

Màn nguồn (đợt giao diện sớm duoc-CR-817, đo thời lượng duoc-CR-818): frontend-v2/src/modules/production, tab Định mức,
Mã nhà cung cấp, Lịch sử thay đổi của trang chi tiết mã (Sản xuất ▸ Danh mục ▸ Sản phẩm & Vật tư) và màn Duyệt mã nhà cung cấp.
Nhãn nút in đậm trong bài lấy đúng từ mã giao diện, đối chiếu bằng grep; chưa soát bằng mắt trên dev (nhánh feature-product
chưa gộp lên dev tại thời điểm viết, 14/12/2026).

Chạy trong container api (chỉ LOCAL; seed lên dev theo đợt gộp erp-v2, prod theo đợt riêng của điều phối):
    docker compose exec -T api python scripts/seed_help_san_pham_dinh_muc_ma_ncc_cr820.py
    docker compose exec -T api python scripts/seed_help_san_pham_dinh_muc_ma_ncc_cr820.py --dry-run   (chỉ kiểm tiêu đề)

Idempotent: có thẻ gốc cũ thì xóa nguyên cây con (con trước, cha sau — FK tự tham chiếu không cascade) rồi dựng lại.

Lưu ý: Nội dung ở đây phải KHỚP với `doc/erp/san-xuat/chuc-nang/16-huong-dan-san-pham-dinh-muc-ma-nha-cung-cap.md`.
Hai nơi lệch nhau thì người dùng đọc một đằng, tài liệu nói một nẻo.

Lưu ý: Tiêu đề bài phải KHÁC mọi bài đang có trong Trung tâm trợ giúp: portal tra ngược slug -> id ngay trên client, hai bài trùng
tiêu đề là trùng slug và liên kết chéo sẽ nhảy nhầm bài. Hàm `check_unique_titles` chặn trước khi ghi.

Lưu ý: Phạm vi CHƯA CÓ (không hứa trong bài): màn tạo / sửa bản định mức (P9), tra ngược "mã này nằm trong định mức nào", so hai
bản, phiếu in định mức, đường cho người thường tự xem số đo thời lượng của mình.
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

ROOT_TITLE = "Hướng dẫn sử dụng Sản phẩm: định mức và mã nhà cung cấp"


def slugify(value: str) -> str:
    """Sinh slug y hệt `slugify()` của help-center (help-slug.tsx).

    Portal tra ngược slug -> id ngay trên client, lệch một ký tự là liên kết chết.
    """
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


XEM_DM = "Xem định mức của một mã hàng ở tab Định mức"
VONG_DOI = "Cho bản định mức lên hiệu lực, đặt mặc định và hết hiệu lực"
KHAI_MA = "Khai cặp mã nhà cung cấp và quy đổi đơn vị"
DUYET_TAB = "Duyệt, ngưng và mở lại cặp mã nhà cung cấp"
MAN_DUYET = "Màn Duyệt mã nhà cung cấp: duyệt cả lô cặp chờ duyệt"
LICH_SU = "Đọc lịch sử thay đổi của một mã hàng và của một bản định mức"
THOI_GIAN = "Hệ thống ghi thời gian bạn xem công thức định mức"
QUYEN = "Ai thấy gì ở định mức và mã nhà cung cấp theo quyền"
LOI = "Lỗi thường gặp ở định mức và mã nhà cung cấp"

CHUA_CO = """<h2>Những gì chưa có (đừng tìm)</h2>
<ul>
<li><strong>Màn tạo và sửa bản định mức</strong> (lập bản nháp, sửa đầu phiếu, sửa dòng, lập bản thay, xóa nháp): chưa có, dự kiến ở đợt sau. Hôm nay bản định mức do bên kỹ thuật nạp, bạn chỉ xem và cho lên hiệu lực.</li>
<li><strong>Tra ngược</strong> (một nguyên liệu nằm trong những định mức nào), <strong>so hai bản</strong>, <strong>phiếu in định mức</strong>: chưa có.</li>
<li><strong>Chỗ cho chính bạn xem số đo thời gian xem công thức của mình</strong>: chưa có trên màn; muốn xem thì liên hệ phòng Nhân sự.</li>
</ul>"""

TREE = {
    "title": ROOT_TITLE,
    "icon": "package",
    "summary": "Xem định mức của mã hàng, khai và duyệt mã nhà cung cấp, đọc lịch sử thay đổi",
    "content": f"""<h2>Phần này dùng để làm gì?</h2>
<p>Mỗi mã hàng ở <strong>Sản xuất ▸ Danh mục ▸ Sản phẩm &amp; Vật tư</strong> có thêm ba tab trong trang chi tiết: <strong>Định mức</strong> (công thức và vật tư của mã), <strong>Mã nhà cung cấp</strong> (mã hàng bên nhà cung cấp tương ứng với mã của mình) và <strong>Lịch sử thay đổi</strong>. Ngoài ra có một màn riêng <strong>Duyệt mã nhà cung cấp</strong> (cùng nhóm <strong>Danh mục</strong>) để duyệt hàng loạt.</p>

<h2>Ba tab và một màn</h2>
<table>
<thead><tr><th>Ở đâu</th><th>Dùng để</th><th>Ai thấy</th></tr></thead>
<tbody>
<tr><td>Tab <strong>Định mức</strong></td><td>Xem các bản định mức của mã, dòng thành phần, cảnh báo; bung lượng thử; xuất Excel; cho bản lên hiệu lực / đặt mặc định / hết hiệu lực.</td><td>Người có quyền xem định mức</td></tr>
<tr><td>Tab <strong>Mã nhà cung cấp</strong></td><td>Khai và quản các cặp mã: mã bên họ, quy đổi đơn vị, tình trạng hàng; duyệt, ngưng, mở lại.</td><td>Người có quyền xem định mức hoặc xem nhà cung cấp</td></tr>
<tr><td>Tab <strong>Lịch sử thay đổi</strong></td><td>Dòng thời gian ai đổi gì ở mã này.</td><td>Mọi người mở được trang chi tiết mã (ô nhạy cảm tự bị che theo quyền)</td></tr>
<tr><td>Màn <strong>Duyệt mã nhà cung cấp</strong></td><td>Cặp mã chờ duyệt của mọi mã, chọn nhiều rồi duyệt một lượt.</td><td>Người có quyền duyệt mã sản phẩm</td></tr>
</tbody>
</table>

<h2>Bốn điều phải nhớ</h2>
<ol>
<li><strong>Mở công thức là bị ghi lại.</strong> Hệ thống ghi bạn mở bản nào, lúc nào, trong bao lâu. Đọc kỹ {ref(THOI_GIAN, "bài này")} trước khi dùng tab Định mức.</li>
<li><strong>Tab Định mức hôm nay chỉ để xem</strong> (cộng ba nút duyệt vòng đời). Chưa có màn tạo hay sửa bản định mức.</li>
<li><strong>Cặp mã mới vào trạng thái Chờ duyệt</strong>, duyệt xong mới được dùng để đổi mã bên họ ra mã của mình.</li>
<li><strong>Mọi nút ở ba tab tự lưu ngay.</strong> Nút <strong>Lưu</strong> ở đầu trang chi tiết chỉ dành cho tab <strong>Thông tin</strong>, không liên quan tới các tab này.</li>
</ol>

<h2>Đọc theo việc bạn cần làm</h2>
<p><strong>Xem định mức:</strong> {ref(XEM_DM, "Xem định mức của một mã")} · {ref(VONG_DOI, "lên hiệu lực, đặt mặc định, hết hiệu lực")}.</p>
<p><strong>Mã nhà cung cấp:</strong> {ref(KHAI_MA, "khai cặp mã và quy đổi đơn vị")} · {ref(DUYET_TAB, "duyệt, ngưng, mở lại")} · {ref(MAN_DUYET, "màn Duyệt cả lô")}.</p>
<p><strong>Lịch sử và theo dõi:</strong> {ref(LICH_SU, "đọc lịch sử thay đổi")} · {ref(THOI_GIAN, "hệ thống ghi thời gian xem công thức")}.</p>
<p><strong>Quyền và lỗi:</strong> {ref(QUYEN, "ai thấy gì theo quyền")} · {ref(LOI, "lỗi thường gặp")}.</p>

{CHUA_CO}""",
    "children": [
        {
            "title": XEM_DM,
            "icon": "layers",
            "summary": "Đọc các bản của mã, dòng thành phần, cảnh báo; bung lượng thử; xuất Excel",
            "content": f"""<h2>Xem định mức của một mã hàng ở tab Định mức</h2>
<p>Định mức là bảng ghi một mã thành phẩm hay bán thành phẩm cần những gì: nguyên liệu, phụ gia, chai, nắp, nhãn, thùng, kèm lượng và bên nào lo từng thứ. Xem ở trang chi tiết của mã.</p>

<h2>1. Mở tab</h2>
<ol>
<li>Vào <strong>Sản xuất ▸ Danh mục ▸ Sản phẩm &amp; Vật tư</strong>, bấm vào mã cần xem.</li>
<li>Bấm tab <strong>Định mức</strong>. Không thấy tab này nghĩa là bạn chưa được cấp quyền xem định mức, xem {ref(QUYEN, "bài quyền")}.</li>
</ol>
<p>Tab mở sẵn <strong>bản đang hiệu lực và đang là mặc định</strong>; mã không có bản như vậy thì mở bản có số lớn nhất. Địa chỉ trên thanh địa chỉ của trình duyệt nhớ bản đang chọn, gửi cho đồng nghiệp thì họ mở đúng bản đó. Lưu ý: <strong>Mở tab là hệ thống ghi lại bạn xem công thức</strong> (nếu bản có nguyên liệu hoặc phụ gia): xem {ref(THOI_GIAN, "bài ghi thời gian xem")}.</p>

<h2>2. Bảng các bản của mã</h2>
<p>Phía trên là danh sách mọi bản của mã, bản mới nhất ở trên. Bấm vào một dòng để mở bản đó ở khung bên dưới.</p>
<table>
<thead><tr><th>Cột</th><th>Nghĩa là</th></tr></thead>
<tbody>
<tr><td><strong>Bản</strong>, <strong>Mã bản</strong></td><td>Số thứ tự bản và mã của bản. Bản đang mở có dấu ▸.</td></tr>
<tr><td><strong>Trạng thái</strong></td><td><strong>Nháp</strong> (đang soạn), <strong>Chờ duyệt</strong>, <strong>Hiệu lực</strong> (đang dùng được), <strong>Hết hiệu lực</strong> (chỉ để tra cứu).</td></tr>
<tr><td><strong>Mặc định</strong></td><td>Hiện <em>có</em> ở bản mà hệ thống chọn khi cần công thức của mã. Mỗi bộ (mã, nơi làm, mục đích, công ty) chỉ có một bản mặc định.</td></tr>
<tr><td><strong>Nơi làm</strong></td><td>Nơi gia công áp dụng bản này; <em>Dùng chung</em> là không gắn riêng nơi nào.</td></tr>
<tr><td><strong>Mục đích</strong></td><td><strong>Nội bộ</strong> hoặc <strong>Thuế</strong>.</td></tr>
<tr><td><strong>Thùng</strong>, <strong>Dòng</strong></td><td>Quy cách thùng và số dòng thành phần.</td></tr>
<tr><td><strong>Chưa mã</strong></td><td>Số dòng chưa gắn mã thành phần (còn là chữ tự do). Lớn hơn 0 thì hiện màu cam: cần người khai bổ sung mã.</td></tr>
<tr><td><strong>Hiệu lực</strong></td><td>Khoảng ngày áp dụng, nếu có.</td></tr>
</tbody>
</table>
<p>Mã chưa có bản nào thì bảng báo <em>Mã này chưa có bản định mức nào</em>.</p>

<h2>3. Đọc đầu phiếu và dòng thành phần</h2>
<p>Khung bên dưới có dòng tiêu đề dạng <em>mã · bản N</em> kèm nhãn trạng thái và nhãn <strong>Mặc định</strong>. Hàng thông tin: <strong>Nơi làm</strong>, <strong>Mục đích</strong>, <strong>Thùng</strong>, <strong>Hộp</strong>, <strong>Đơn vị gốc</strong>, <strong>Tỷ trọng</strong>, <strong>Từ ngày</strong>, <strong>Đến ngày</strong>. Ghi chú của bản (nếu có) nằm ngay dưới.</p>
<p>Bảng dòng thành phần có các cột:</p>
<table>
<thead><tr><th>Cột</th><th>Cách đọc</th></tr></thead>
<tbody>
<tr><td><strong>Vai</strong></td><td>Thành phần này là gì trong bản: Bao bì chứa, Nắp, Nhãn, Nhãn dán thùng, Thùng, Hộp, Vật tư khác, Ruột (bán thành phẩm), Nguyên liệu, Phụ gia, Phí phối, Phí đóng gói, Chi phí khác. Dòng có cảnh báo riêng có dấu tam giác vàng đứng trước.</td></tr>
<tr><td><strong>Mã thành phần</strong>, <strong>Tên</strong></td><td>Mã và tên của thành phần. Mã có mũi tên ↗ (thường là ruột) bấm vào để mở bản ruột của mã đó. Dòng chưa có mã hiện chữ nghiêng kèm <em>(chưa có mã)</em>.</td></tr>
<tr><td><strong>Lượng</strong></td><td>Số lượng kèm đơn vị.</td></tr>
<tr><td><strong>Cách tính</strong></td><td>Lượng tính <em>theo đơn vị đầu ra</em>, <em>theo một thùng</em> hay <em>theo một hộp</em>.</td></tr>
<tr><td><strong>Hao hụt %</strong></td><td>Tỷ lệ hao hụt cộng thêm.</td></tr>
<tr><td><strong>Bên lo</strong></td><td>Ai chuẩn bị thành phần này: <em>Bên mình</em>, <em>Khách</em>, <em>Nơi gia công</em>, hay <em>Chưa ghi</em>.</td></tr>
<tr><td><strong>Ghi chú</strong></td><td>Ghi chú của dòng.</td></tr>
</tbody>
</table>
<p>Ô không có dữ liệu hiện gạch ngang.</p>

<h2>4. Khung Cảnh báo</h2>
<p>Nếu bản có điểm đáng ngờ, khung <strong>Cảnh báo</strong> liệt kê từng câu, ví dụ: <em>Thành phẩm chưa có dòng bao bì chứa</em>, <em>Thiếu tỷ trọng để đổi giữa thể tích và khối lượng</em>, <em>Đơn vị của dòng khác nhóm đơn vị tồn của thành phần</em>, <em>Thành phần đã ngưng dùng</em>, <em>Bản ghim đã hết hiệu lực</em>. Cảnh báo chỉ để nhắc: <strong>không chặn việc nào</strong>, máy tính lại mỗi lần mở.</p>

<h2>5. Bung lượng thử</h2>
<p>Khung <strong>Bung lượng thử</strong> trả lời: <em>muốn làm bao nhiêu thành phẩm thì cần bao nhiêu từng thứ</em>.</p>
<ol>
<li>Nhập <strong>Số lượng cần làm</strong> (theo đơn vị ghi cạnh nhãn). Phải lớn hơn 0 và tối đa 1.000.000.000, nếu không ô đỏ báo ngay.</li>
<li>Chọn <strong>Một tầng</strong> (chỉ các thành phần trực tiếp) hoặc <strong>Mọi tầng</strong> (vào tận ruột và nguyên liệu bên trong).</li>
<li>Bấm <strong>Bung</strong>. Kết quả hiện bảng <strong>Tầng</strong>, <strong>Mã cha</strong>, <strong>Mã thành phần</strong>, <strong>Vai</strong>, <strong>Lượng</strong>, <strong>Bên lo</strong>, <strong>Cảnh báo</strong> (cột này chỉ là số cảnh báo của dòng; câu đầy đủ nằm ở khung <strong>Cảnh báo khi bung</strong> phía trên bảng).</li>
</ol>
<p>Bung chỉ để xem thử, <strong>không ghi gì vào định mức</strong>. Nhưng bấm <strong>Bung</strong> cũng được tính là xem công thức (mục ghi thời gian ở bài kia).</p>

<h2>6. Xuất Excel</h2>
<p>Nút <strong>Xuất Excel</strong> nằm cạnh tiêu đề của bản, tải về một tệp Excel của đúng bản đang mở. Chỉ hiện với người có quyền xuất định mức. Nếu bạn vừa bung <strong>Mọi tầng</strong> với một số lượng thì tệp xuất theo đúng kết quả bung đó; chưa bung thì xuất một tầng. Mỗi lần xuất được ghi vào nhật ký xuất.</p>

<h2>7. Hai khối ở cuối</h2>
<ul>
<li><strong>Ai đã xem bản này</strong>: chỉ người có quyền duyệt định mức thấy, xem {ref(THOI_GIAN, "bài ghi thời gian")}.</li>
<li><strong>Lịch sử thay đổi của bản</strong>: gập sẵn, bấm để mở, xem {ref(LICH_SU, "bài đọc lịch sử")}.</li>
</ul>
<p>Muốn đổi trạng thái bản: {ref(VONG_DOI, "bài Lên hiệu lực, đặt mặc định, hết hiệu lực")}.</p>""",
        },
        {
            "title": VONG_DOI,
            "icon": "badge-check",
            "summary": "Ba nút của người duyệt định mức, bản thay thế và điều gì xảy ra với bản mặc định",
            "content": f"""<h2>Cho bản định mức lên hiệu lực, đặt mặc định và hết hiệu lực</h2>
<p>Ba nút này nằm ở góc phải tiêu đề của bản trong tab <strong>Định mức</strong> và <strong>chỉ hiện với người có quyền duyệt định mức</strong>. Không thấy nút nào thì bạn chỉ có quyền xem: bình thường, không phải lỗi.</p>

<h2>Nút nào hiện khi nào</h2>
<table>
<thead><tr><th>Trạng thái bản</th><th>Nút hiện</th></tr></thead>
<tbody>
<tr><td><strong>Nháp</strong> hoặc <strong>Chờ duyệt</strong></td><td><strong>Lên hiệu lực</strong></td></tr>
<tr><td><strong>Hiệu lực</strong>, chưa là mặc định</td><td><strong>Đặt mặc định</strong> và <strong>Hết hiệu lực</strong></td></tr>
<tr><td><strong>Hiệu lực</strong>, đang là mặc định</td><td><strong>Hết hiệu lực</strong></td></tr>
<tr><td><strong>Hết hiệu lực</strong></td><td>Không có nút nào (chỉ xem)</td></tr>
</tbody>
</table>

<h2>Lên hiệu lực</h2>
<ol>
<li>Chọn bản <strong>Nháp</strong> hoặc <strong>Chờ duyệt</strong>, bấm <strong>Lên hiệu lực</strong>.</li>
<li>Hộp xác nhận hỏi <em>Cho bản N (mã) lên hiệu lực?</em>. Bấm <strong>Lên hiệu lực</strong> để đồng ý.</li>
<li>Báo <em>Đã lên hiệu lực</em>. Nếu bộ này (mã, nơi làm, mục đích, công ty) chưa có bản mặc định thì bản này tự thành mặc định; đã có rồi thì bản này hiệu lực nhưng <strong>chưa</strong> mặc định, muốn đổi thì bấm <strong>Đặt mặc định</strong>.</li>
</ol>

<h2>Bản thay thế</h2>
<p>Bản thay thế là bản soạn để thay một bản đang hiệu lực (bản cũ chép sang, sửa rồi trình lên). Hôm nay bản thay do bên kỹ thuật lập, chưa có nút lập bản thay trên màn. Khi bạn bấm <strong>Lên hiệu lực</strong> cho một bản thay, hộp xác nhận ghi rõ: <em>Bản N (mã) là bản thay: bản cũ sẽ hết hiệu lực và bản này nhận cờ mặc định</em>. Nghĩa là <strong>một lần bấm đổi cả hai bản</strong>: bản cũ sang <strong>Hết hiệu lực</strong>, bản thay lên <strong>Hiệu lực</strong> và nhận cờ mặc định của bản cũ. Đọc kỹ rồi mới bấm.</p>

<h2>Đặt mặc định</h2>
<p>Dùng khi bộ có nhiều bản hiệu lực và bạn muốn đổi bản mà hệ thống chọn khi cần công thức. Hộp xác nhận nhắc: <em>Bản mặc định cũ của cùng bộ sẽ thôi mặc định</em>. Báo <em>Đã đặt mặc định</em>.</p>

<h2>Hết hiệu lực</h2>
<ol>
<li>Bấm <strong>Hết hiệu lực</strong>. Hộp <strong>Cho bản hết hiệu lực</strong> hiện ra.</li>
<li>Nhập <strong>Lý do (bắt buộc)</strong>, tối đa 200 ký tự. Lý do được ghép vào đầu ghi chú của bản (ghi chú cũ quá dài sẽ bị cắt ở 500 ký tự).</li>
<li>Bấm <strong>Hết hiệu lực</strong> để xác nhận. Báo <em>Đã cho hết hiệu lực</em>.</li>
</ol>
<p>Lưu ý: <strong>Cho hết hiệu lực bản đang mặc định thì bộ đó không còn bản mặc định</strong> và hệ thống <strong>không tự đôn</strong> bản khác lên. Màn báo vàng <em>Mã không còn bản mặc định cho bộ này</em>: bấm <strong>Đặt mặc định</strong> cho bản hiệu lực khác nếu có. Bản đã hết hiệu lực không đưa lại thành hiệu lực được.</p>

<h2>Khi bấm mà báo lỗi</h2>
<ul>
<li><em>Đang có người sửa định mức, thử lại sau ít giây</em>: người khác đang ghi cùng lúc, chờ vài giây bấm lại.</li>
<li>Các câu khác là câu của hệ thống nói rõ lý do (bản không còn đúng trạng thái, định mức tạo vòng lặp...): tải lại trang xem trạng thái hiện tại.</li>
</ul>
<p>Mọi lần đổi trạng thái đều ghi vào {ref(LICH_SU, "lịch sử của bản")}. Vòng về bài xem: {ref(XEM_DM, "Xem định mức")}.</p>""",
        },
        {
            "title": KHAI_MA,
            "icon": "arrow-left-right",
            "summary": "Cặp mã là gì, thêm một cặp, điền quy đổi đơn vị 1 [đơn vị họ] = [số] [đơn vị mình], tình trạng hàng",
            "content": f"""<h2>Khai cặp mã nhà cung cấp và quy đổi đơn vị</h2>
<h2>Cặp mã là gì?</h2>
<p>Nhà cung cấp gọi hàng bằng mã riêng của họ, trên báo giá hay phiếu giao hàng. Cặp mã ghi sẵn: <strong>mã bên họ này chính là mã nào của mình</strong>, kèm họ tính theo đơn vị gì so với đơn vị mình. Có cặp rồi thì khi nhận hàng, hệ thống đổi được mã và số lượng của họ ra mã và số lượng của mình. Mỗi cặp gồm: nhà cung cấp, <strong>mã bên họ</strong>, tên bên họ, đơn vị bên họ, hệ số quy đổi, tình trạng hàng.</p>

<h2>Xem danh sách các cặp của một mã</h2>
<p>Vào mã ở <strong>Sản xuất ▸ Danh mục ▸ Sản phẩm &amp; Vật tư</strong>, bấm tab <strong>Mã nhà cung cấp</strong>. Tiêu đề ghi <em>Mã nhà cung cấp của mã …</em>. Các cột: <strong>Nhà cung cấp</strong>, <strong>Mã bên họ</strong>, <strong>Tên bên họ</strong>, <strong>Quy đổi</strong> (đọc thành câu, ví dụ <em>1 Bao = 25 Cái</em>), <strong>Tình trạng</strong>, <strong>Trạng thái</strong> (<strong>Chờ duyệt</strong>, <strong>Đã duyệt</strong>, <strong>Ngưng dùng</strong>), <strong>Mặc định</strong>, <strong>Người duyệt</strong>. Cột <strong>Ngày sửa</strong> ẩn sẵn, bật ở nút <strong>Cột</strong>. Bấm tiêu đề cột để xếp.</p>

<h2>Thêm một cặp</h2>
<p>Bấm <strong>Thêm cặp mã</strong> (nút chỉ hiện khi bạn có quyền sửa mã sản phẩm và xem được danh mục nhà cung cấp, đơn vị tính). Hộp <strong>Thêm cặp mã nhà cung cấp</strong> mở ra:</p>
<table>
<thead><tr><th>Ô</th><th>Điền gì</th></tr></thead>
<tbody>
<tr><td><strong>Nhà cung cấp</strong> (bắt buộc)</td><td>Chọn từ danh sách, gõ để tìm. Phải là nhà cung cấp đang dùng.</td></tr>
<tr><td><strong>Tình trạng hàng</strong></td><td>Loại hàng mà cặp này áp dụng: <strong>Dùng được</strong> (phần lớn), <strong>Lỗi</strong>, <strong>Thu hồi</strong>. Mỗi tình trạng có cặp riêng, cùng một mã bên họ có thể trỏ khác nhau theo tình trạng.</td></tr>
<tr><td><strong>Mã bên họ</strong></td><td>Mã nhà cung cấp ghi trên <strong>báo giá hoặc phiếu giao hàng của họ</strong>. Chép đúng từng ký tự; hệ thống so mã không phân biệt hoa thường, khoảng trắng và dấu.</td></tr>
<tr><td><strong>Tên bên họ</strong></td><td>Tên hàng họ ghi, để đối chiếu cho dễ.</td></tr>
<tr><td><strong>Quy đổi đơn vị</strong></td><td>Xem ngay dưới.</td></tr>
<tr><td><strong>Ghi chú</strong></td><td>Tối đa 500 ký tự.</td></tr>
</tbody>
</table>
<p>Bấm <strong>Lưu</strong>, báo <em>Đã thêm cặp mã, chờ duyệt</em>. Cặp mới ở <strong>Chờ duyệt</strong>: chưa dùng để đổi mã được, phải có người duyệt ({ref(DUYET_TAB, "bài Duyệt")}). Dòng đầu tiên chưa ngưng của một bộ (mã, nhà cung cấp, tình trạng) tự thành <strong>Mặc định</strong>.</p>

<h2>Điền ô Quy đổi đơn vị</h2>
<p>Ô này viết thành một câu: <strong>1 [đơn vị bên họ] = [số] [đơn vị tồn của mã mình]</strong>. Đơn vị tồn của mình hiện sẵn cuối câu (ví dụ <em>Cái</em>). Bạn chọn <strong>đơn vị bên họ</strong> ở ô chọn đầu câu rồi nhập <strong>số</strong> ở ô giữa.</p>
<ol>
<li>Mở <strong>báo giá hoặc phiếu giao hàng của nhà cung cấp</strong> và xem họ <strong>bán theo đơn vị nào</strong> (Bao, Thùng, Kg, Lít...). Đó là đơn vị bên họ.</li>
<li>Tự hỏi: <em>một đơn vị đó của họ bằng bao nhiêu đơn vị của mình?</em> Ví dụ họ bán theo Bao, mình tính theo Cái, một Bao có 25 Cái: chọn <strong>Bao</strong>, nhập <strong>25</strong>. Câu hiện ra: <em>1 Bao = 25 Cái</em>.</li>
<li><strong>Đọc lại câu đó thành lời.</strong> Câu đúng thì lưu. Câu ngược (ví dụ <em>1 Cái = 25 Bao</em>) là sai chiều: số lượng nhận hàng sẽ bị đổi sai.</li>
</ol>
<ul>
<li>Để trống ô số: nếu hai đơn vị cùng loại (ví dụ kg và g, lít và ml) hệ thống <strong>tự tính</strong>; không cùng loại thì lấy bằng 1. Với đơn vị khác loại như Bao, Thùng, <strong>hãy tự nhập số</strong>.</li>
<li>Số có tối đa 6 chữ số lẻ và phải lớn hơn 0.</li>
<li>Mã của mình chưa có đơn vị tồn thì hệ số chưa có nghĩa: màn báo vàng, nhờ người giữ danh mục mã bổ sung đơn vị tồn.</li>
</ul>

<h2>Sửa một cặp</h2>
<p>Bấm biểu tượng ba chấm ở cột <strong>Thao tác</strong> cuối dòng, chọn <strong>Sửa</strong>. Hộp <strong>Sửa cặp mã nhà cung cấp</strong> chỉ gửi những ô bạn đã đổi. <strong>Nhà cung cấp và tình trạng hàng không sửa được</strong>: sai thì xóa cặp rồi thêm lại.</p>
<ul>
<li>Cặp <strong>Đã duyệt</strong> mà bạn đổi <strong>mã bên họ, đơn vị bên họ hoặc số quy đổi</strong> thì hộp hỏi <em>Cặp sẽ về Chờ duyệt, phải duyệt lại. Lưu thay đổi?</em>. Đổi tên bên họ hay ghi chú thì không phải duyệt lại.</li>
<li>Đổi đơn vị mà để trống ô số thì hệ số được <strong>tính lại</strong> theo đơn vị mới (màn có dòng báo vàng <em>Hệ số sẽ được tính lại theo đơn vị mới</em>). Muốn số cụ thể thì nhập luôn.</li>
<li>Cặp <strong>Ngưng dùng</strong>: chỉ sửa được tên bên họ và ghi chú; mã bên họ, đơn vị, hệ số chỉ xem. Muốn sửa phải <strong>Mở lại</strong> trước.</li>
<li>Sau khi lưu, màn có thể báo vàng các cảnh báo, ví dụ <em>Hệ số khác với số tính từ hai đơn vị</em> hay <em>Nhà cung cấp đã ngưng dùng</em>. Chỉ nhắc, vẫn lưu.</li>
</ul>

<h2>Đặt mặc định, xóa</h2>
<ul>
<li><strong>Đặt mặc định</strong>: khi một bộ (mã, nhà cung cấp, tình trạng) có nhiều cặp, đây là cặp ưu tiên. Hộp hỏi xác nhận, cặp mặc định cũ thôi mặc định.</li>
<li><strong>Xóa</strong>: hộp <em>Xóa cặp mã</em> nhắc <em>Không hoàn tác được</em>. Cặp ngưng hay xóa đang là mặc định thì cặp chưa ngưng kế tiếp nhận cờ mặc định.</li>
</ul>
<p>Tiếp theo: {ref(DUYET_TAB, "duyệt, ngưng, mở lại")}. Lỗi khi lưu: {ref(LOI, "lỗi thường gặp")}.</p>""",
        },
        {
            "title": DUYET_TAB,
            "icon": "circle-check",
            "summary": "Ai nhập, ai duyệt, duyệt từng cặp hoặc cả lô ngay ở tab, ngưng và mở lại",
            "content": f"""<h2>Duyệt, ngưng và mở lại cặp mã nhà cung cấp</h2>
<h2>Ai làm gì</h2>
<table>
<thead><tr><th>Việc</th><th>Cần quyền</th><th>Ví dụ vai</th></tr></thead>
<tbody>
<tr><td>Thêm, sửa, đặt mặc định, ngưng, mở lại, xóa cặp</td><td>Sửa mã sản phẩm</td><td>Admin thu mua, Sản xuất — Lập định mức và khai mã, Quản lý sản xuất</td></tr>
<tr><td>Duyệt cặp</td><td>Duyệt mã sản phẩm</td><td>Quản lý thu mua, Sản xuất — Quản lý sản xuất</td></tr>
</tbody>
</table>
<p>Nghĩa là quyền nhập và quyền duyệt là <strong>hai quyền riêng</strong>, thường giao cho hai người khác nhau. Chi tiết vai: {ref(QUYEN, "bài quyền")}.</p>

<h2>Vòng đời một cặp</h2>
<pre>Thêm cặp ──► Chờ duyệt ──Duyệt──► Đã duyệt ──Ngưng──► Ngưng dùng
                 ▲                    │                    │
                 └── sửa mã / đơn vị / hệ số                │
                 └────────────── Mở lại ◄─────────────────┘</pre>
<p>Chỉ cặp <strong>Đã duyệt</strong> mới được dùng để đổi mã bên họ ra mã của mình. Cặp Chờ duyệt hay Ngưng dùng thì không.</p>

<h2>Duyệt ngay ở tab Mã nhà cung cấp</h2>
<ul>
<li><strong>Một cặp:</strong> bấm ba chấm ở cột <strong>Thao tác</strong>, chọn <strong>Duyệt</strong> (chỉ hiện ở cặp Chờ duyệt và với người có quyền duyệt). Báo <em>Đã duyệt 1 cặp</em>.</li>
<li><strong>Nhiều cặp:</strong> người có quyền duyệt thấy ô tick ở đầu dòng Chờ duyệt. Tick các cặp, bấm <strong>Duyệt N cặp đã chọn</strong>, hộp hỏi <em>Duyệt N cặp đã chọn?</em>, bấm <strong>Duyệt</strong>. Báo <em>Đã duyệt N cặp</em>, kèm <em>bỏ qua M cặp đã duyệt sẵn</em> nếu có. Một lần tối đa <strong>500 cặp</strong>.</li>
</ul>

<h2>Duyệt cả lô: được hết hoặc không gì cả</h2>
<p>Lô duyệt có <strong>một cặp sai thì cả lô không cặp nào được duyệt</strong>. Khi đó hộp <strong>Chưa duyệt được</strong> hiện câu lỗi, mỗi lỗi một dòng, và <em>các dòng đã chọn vẫn giữ nguyên</em>. Cách xử lý: đọc lỗi, <strong>gỡ tick dòng sai</strong> (hoặc sửa / ngưng cặp đó), rồi duyệt lại. Các lỗi hay gặp:</p>
<table>
<thead><tr><th>Câu lỗi</th><th>Nghĩa là</th><th>Làm gì</th></tr></thead>
<tbody>
<tr><td><em>Mã bên họ … đã trỏ mã … ; ngưng cặp đó trước</em></td><td>Mã bên họ này (cùng nhà cung cấp, cùng tình trạng) đã được duyệt cho một mã khác của mình. Một mã bên họ không được trỏ về hai mã.</td><td>Xem cặp cũ có đúng không. Nếu cặp cũ sai thì ngưng nó rồi duyệt lại; nếu cặp mới sai thì sửa hay xóa cặp mới.</td></tr>
<tr><td><em>Hai cặp trong lô cùng mã bên họ nhưng khác mã</em></td><td>Trong những cặp bạn tick có hai cặp cùng mã bên họ mà trỏ hai mã khác nhau.</td><td>Chỉ chọn một trong hai, hỏi người khai xem cặp nào đúng.</td></tr>
<tr><td><em>Cặp id … đã ngưng dùng, mở lại rồi mới duyệt</em></td><td>Có cặp Ngưng dùng lẫn trong lô.</td><td>Gỡ tick, hoặc <strong>Mở lại</strong> cặp đó trước.</td></tr>
<tr><td><em>Không có cặp mã id …</em></td><td>Cặp đã bị xóa, hoặc nằm ngoài phạm vi bạn được duyệt (hệ thống cố ý không nói rõ là cái nào).</td><td>Bấm tải lại danh sách; nếu cặp vẫn còn ở đó mà báo thế thì nhờ quản trị kiểm phạm vi quyền duyệt của bạn.</td></tr>
<tr><td><em>Mã bên họ vừa được duyệt cho mã khác, tải lại rồi thử lại</em></td><td>Người khác vừa duyệt xong cùng lúc.</td><td>Tải lại rồi duyệt lại.</td></tr>
<tr><td><em>Mỗi lần duyệt tối đa 500 cặp</em></td><td>Tick quá nhiều.</td><td>Chia làm nhiều lô.</td></tr>
</tbody>
</table>

<h2>Ngưng và mở lại</h2>
<ul>
<li><strong>Ngưng:</strong> ba chấm ▸ <strong>Ngưng</strong>. Hộp <strong>Ngưng cặp mã</strong>: ô <strong>Ghi chú ngưng (tùy chọn)</strong> tối đa 200 ký tự, được ghép vào đầu ghi chú của cặp dưới dạng <em>Ngưng: …</em>. Bấm <strong>Ngưng</strong> để xác nhận. Cặp ngưng không còn đổi được mã bên họ ra mã của mình. Dùng khi nhà cung cấp đổi mã hay thôi bán mặt hàng.</li>
<li><strong>Mở lại:</strong> ba chấm ▸ <strong>Mở lại</strong>, xác nhận. Cặp về <strong>Chờ duyệt</strong>, phải duyệt lại. Báo <em>Đã mở lại, chờ duyệt</em>.</li>
</ul>
<p>Không thích duyệt từng mã? Dùng {ref(MAN_DUYET, "màn Duyệt mã nhà cung cấp")} để duyệt cặp chờ duyệt của mọi mã một lượt.</p>""",
        },
        {
            "title": MAN_DUYET,
            "icon": "clipboard-check",
            "summary": "Danh sách mọi cặp chờ duyệt, tìm và lọc, tick nhiều dòng rồi duyệt một lượt",
            "content": f"""<h2>Màn Duyệt mã nhà cung cấp: duyệt cả lô cặp chờ duyệt</h2>
<p>Khi có nhiều mã cùng được khai cặp mã (ví dụ sau đợt nạp lớn), mở từng mã để duyệt thì rất lâu. Màn này gom <strong>mọi cặp đang Chờ duyệt của mọi mã</strong> vào một bảng.</p>

<h2>Vào đâu</h2>
<p>Menu <strong>Sản xuất ▸ Danh mục ▸ Duyệt mã nhà cung cấp</strong>. Mục này <strong>chỉ có với người có quyền duyệt mã sản phẩm</strong>; thiếu quyền thì không có mục menu, gõ thẳng địa chỉ cũng bị chặn. Ngoài ra bạn cần xem được định mức hoặc nhà cung cấp: thiếu cả hai thì màn báo <em>Bạn chưa được cấp quyền xem danh sách cặp mã nhà cung cấp</em>.</p>

<h2>Đọc bảng</h2>
<table>
<thead><tr><th>Cột</th><th>Nghĩa là</th></tr></thead>
<tbody>
<tr><td><strong>Nhà cung cấp</strong>, <strong>Mã bên họ</strong>, <strong>Tên bên họ</strong></td><td>Phía nhà cung cấp.</td></tr>
<tr><td><strong>Mã của mình</strong>, <strong>Tên mã của mình</strong></td><td>Mã bên mình mà cặp trỏ tới. Bấm mã để nhảy sang trang chi tiết mã đó.</td></tr>
<tr><td><strong>Quy đổi</strong></td><td>Câu quy đổi, ví dụ <em>1 Bao = 25 Cái</em>. <strong>Soát kỹ chiều câu này trước khi duyệt.</strong></td></tr>
<tr><td><strong>Tình trạng</strong></td><td>Dùng được / Lỗi / Thu hồi.</td></tr>
<tr><td><strong>Ngày sửa</strong></td><td>Lần sửa cuối.</td></tr>
</tbody>
</table>

<h2>Tìm và lọc</h2>
<ul>
<li>Ô <strong>Tìm mã hay tên của mình</strong>: gõ đầu mã hoặc tên mã bên mình (từ 2 ký tự).</li>
<li>Ô <strong>Mã bên họ</strong>: lọc theo mã nhà cung cấp ghi.</li>
<li>Ô <strong>Mọi nhà cung cấp</strong>: chọn một nhà cung cấp. Ô này chỉ hiện với người xem được danh mục nhà cung cấp.</li>
<li>Bộ lọc nằm trên thanh địa chỉ nên gửi đường dẫn cho đồng nghiệp là họ thấy đúng bộ lọc. Bảng phân trang tại máy chủ, bấm tiêu đề cột để xếp.</li>
</ul>

<h2>Duyệt</h2>
<ol>
<li>Tick các dòng cần duyệt (ô tick đầu bảng chọn hết dòng trong trang).</li>
<li>Bấm <strong>Duyệt N cặp đã chọn</strong> ở góc phải thanh công cụ. Nhiều hơn một cặp thì hộp hỏi lại <em>Duyệt N cặp đã chọn?</em>.</li>
<li>Duyệt được: báo <em>Đã duyệt N cặp</em>, các dòng rời khỏi bảng (vì hết chờ duyệt).</li>
</ol>
<p>Lưu ý: <strong>Cả lô hoặc không gì cả.</strong> Một cặp lỗi thì hộp <strong>Chưa duyệt được</strong> liệt kê lỗi, tick giữ nguyên để bạn gỡ dòng sai rồi duyệt lại. Bảng lỗi và cách xử lý: {ref(DUYET_TAB, "bài Duyệt, ngưng và mở lại")}. Mỗi lần tối đa 500 cặp.</p>
<p>Bảng trống ghi <em>Không có cặp mã nào chờ duyệt</em>: không còn gì để duyệt. Ở khổ điện thoại, mỗi cặp là một thẻ có ô tick.</p>
<p>Màn này <strong>chỉ để duyệt</strong>: sửa, ngưng, xóa làm ở tab <strong>Mã nhà cung cấp</strong> của từng mã.</p>""",
        },
        {
            "title": LICH_SU,
            "icon": "history",
            "summary": "Đọc dòng thời gian, vì sao có ô đã che hoặc không đủ quyền xem, công tắc hiện lượt xem công thức",
            "content": f"""<h2>Đọc lịch sử thay đổi của một mã hàng và của một bản định mức</h2>
<p>Lịch sử trả lời: <em>ai đổi gì, lúc nào</em>. Có hai nơi cùng dùng một cách đọc:</p>
<ul>
<li>Tab <strong>Lịch sử thay đổi</strong> của trang chi tiết mã: thay đổi của chính mã, trong đó có các cặp mã nhà cung cấp của mã.</li>
<li>Khối <strong>Lịch sử thay đổi của bản</strong> ở cuối tab <strong>Định mức</strong> (gập sẵn, bấm tên khối để mở): thay đổi của riêng bản đang xem.</li>
</ul>

<h2>Đọc dòng thời gian</h2>
<p>Mới nhất ở trên. Mỗi mục có: giờ, <strong>người làm</strong>, <strong>việc đã làm</strong> (ví dụ lên hiệu lực, thêm cặp mã), có thể kèm một câu tóm tắt. Mục có ô thay đổi thì có nút <strong>Xem N ô đổi</strong>; bấm ra từng ô: vị trí (ví dụ <em>Dòng định mức #45</em>), tên ô, giá trị <strong>cũ → mới</strong>. Dòng mới thêm hay vừa xóa hiện các cặp <em>tên ô giá trị</em>; nhiều ô thì có nút <strong>và N ô khác</strong>. Bấm <strong>Ẩn các ô đổi</strong> để gập lại. Còn nhiều mục thì có nút <strong>Xem thêm</strong>.</p>
<p>Giá trị trống hiện <em>(trống)</em>. Dòng đầu cảnh báo cho biết phạm vi: <em>chỉ có thay đổi làm trên màn hoặc qua API; nhập Excel danh mục, script nạp và việc nền không hiện ở đây</em>. Nếu có khung vàng <em>Còn thay đổi chưa hiện, xem ở Nhật ký hệ thống</em> thì lịch sử quá dài, người có quyền xem nhật ký bấm đường dẫn để xem tiếp.</p>

<h2>Vì sao có ô &quot;đã che&quot; hoặc &quot;Không đủ quyền xem&quot;</h2>
<p>Công thức và số lượng trong định mức là bí mật kinh doanh: <strong>chỉ người có quyền xem định mức thấy giá trị</strong>. Lịch sử là nơi ai cũng mở được nên hệ thống che theo quyền của <em>người đang xem</em>:</p>
<table>
<thead><tr><th>Bạn thấy</th><th>Nghĩa là</th></tr></thead>
<tbody>
<tr><td><em>Không đủ quyền xem</em> (đầu ô đổi)</td><td>Ô này thuộc công thức, bạn chưa có quyền xem định mức nên giá trị cũ / mới bị giấu. Chỉ có tên ô và việc đã làm.</td></tr>
<tr><td><em>đã che</em> (thay giá trị trong dòng thêm / xóa)</td><td>Cũng vì thiếu quyền: ô đó trong bản chụp dòng bị che.</td></tr>
<tr><td><em>Không lưu giá trị (ghi trước 12/2026)</em></td><td>Thay đổi này được ghi từ trước khi hệ thống lưu giá trị công thức nên <strong>không ai</strong> xem lại được, kể cả người có quyền.</td></tr>
</tbody>
</table>
<p>Cặp mã nhà cung cấp cũng vậy: người không xem được định mức và không xem được nhà cung cấp sẽ thấy câu chung. Muốn thấy đủ thì xin cấp quyền xem định mức ({ref(QUYEN, "bài quyền")}); đây không phải lỗi hiển thị.</p>

<h2>Công tắc &quot;Hiện lượt xem công thức&quot;</h2>
<p>Góc phải phía trên có công tắc <strong>Hiện lượt xem công thức</strong>. Mặc định <strong>tắt</strong> để dòng thời gian không bị ngập: mỗi lần ai đó mở công thức hệ thống ghi một dòng. Bật lên thì mỗi dòng <em>Xem công thức</em> hiện, và với <strong>người có quyền duyệt định mức</strong> ở khối lịch sử của bản có thêm một đoạn trong ngoặc kiểu <em>(trình duyệt khai: hiện 12 phút, chủ động 8 phút, 2 phiên)</em> hoặc <em>(không đo được: không có phiên đo)</em>. Ý nghĩa các con số ở {ref(THOI_GIAN, "bài ghi thời gian xem")}. Người không có quyền duyệt định mức vẫn thấy dòng <em>Xem công thức</em> nhưng không có đoạn thời lượng.</p>""",
        },
        {
            "title": THOI_GIAN,
            "icon": "clock",
            "summary": "Hệ thống ghi gì khi bạn mở công thức, để làm gì, ai xem được, giữ bao lâu, đọc số thế nào",
            "content": f"""<h2>Hệ thống ghi thời gian bạn xem công thức định mức</h2>
<p>Công thức là bí mật kinh doanh của công ty. Vì vậy khi bạn mở công thức của một bản định mức, hệ thống ghi lại. Bài này nói đúng những gì máy ghi, để bạn biết trước.</p>

<h2>Bạn nhìn thấy gì trên màn</h2>
<p>Khi bản có nguyên liệu hoặc phụ gia (có công thức) và tính năng đang bật, trong khung chi tiết bản có một dòng chữ nhỏ: <em>Hệ thống ghi lại bạn mở công thức bản này lúc nào và trong bao lâu, kèm phiên đăng nhập của bạn.</em> Bấm <strong>Chi tiết</strong> để đọc đầy đủ, bấm <strong>Thu gọn</strong> để gập. Bản chỉ có bao bì (không nguyên liệu, không phụ gia) thì không đo và không có dòng này.</p>

<h2>Hệ thống ghi gì</h2>
<ul>
<li><strong>Bản nào</strong>, <strong>lúc bạn mở</strong>, <strong>thời gian bản đó hiện trên màn hình</strong> và <strong>thời gian bạn đang thao tác</strong>.</li>
<li>Kèm <strong>phiên đăng nhập</strong> của bạn: qua đó biết <strong>thiết bị, trình duyệt và địa chỉ IP</strong> đã ghi khi bạn đăng nhập.</li>
<li>Hệ thống <strong>không</strong> ghi bạn xem dòng nào, <strong>không</strong> chụp màn hình, <strong>không</strong> ghi nội dung bạn gõ.</li>
<li>Ngoài ra mỗi lần mở bản, bung lượng thử, xuất Excel... hệ thống ghi một dòng <em>Xem công thức</em> (lúc nào, ai, bản nào), chống lặp trong 10 phút.</li>
</ul>

<h2>Để làm gì</h2>
<p><strong>Mục đích: bảo vệ bí mật công thức của công ty.</strong> Số liệu <strong>không</strong> dùng để đánh giá năng suất làm việc.</p>

<h2>Ai xem được số liệu</h2>
<p>Quản trị hệ thống và <strong>người có quyền duyệt định mức</strong> (người duyệt cũng bị ghi như mọi người, và thấy cả số của mình). Người khác không thấy.</p>

<h2>Giữ bao lâu</h2>
<p><strong>500 ngày</strong>, sau đó tự xóa hẳn. Muốn xem số liệu về mình, liên hệ phòng Nhân sự (hiện chưa có chỗ trên màn để tự xem).</p>

<h2>Số đo chỉ để tham khảo, không phải bằng chứng</h2>
<ul>
<li>Số đo là <strong>cận trên</strong> của thời gian hoạt động mà máy chủ chấp nhận, <strong>không phải</strong> bằng chứng bạn đã đọc bao lâu. Dùng để người duyệt <strong>hỏi lại</strong> khi cần, <strong>không dùng một mình để kết luận hay xử lý ai</strong>.</li>
<li><em>0 phút</em> không có nghĩa là không đọc: dữ liệu công thức đã nằm trong trình duyệt sau khi mở bản.</li>
<li>Máy không đo được: nhìn qua vai, chụp màn hình hay chụp bằng điện thoại, chép tay, mở hai cửa sổ cùng lúc, đóng tab đột ngột, mất mạng quá 10 phút.</li>
</ul>
<p>Bạn không cần làm gì: bình thường mở xem, đóng đi là xong. Cách đo chạy ngầm trong lúc tab đang hiện trên màn.</p>

<h2>Dành cho quản trị: bảng &quot;Ai đã xem bản này&quot;</h2>
<p>Người có quyền duyệt định mức thấy thêm khối <strong>Ai đã xem bản này</strong> (gập sẵn) ở tab <strong>Định mức</strong>, dưới khung bung lượng thử. Bấm tên khối để mở, chưa mở thì hệ thống chưa tải số liệu.</p>
<ol>
<li>Ô <strong>Trong</strong> chọn kỳ: <strong>30 ngày gần nhất</strong>, <strong>90 ngày gần nhất</strong> (mặc định) hoặc <strong>365 ngày gần nhất</strong>.</li>
<li>Bảng mỗi người một dòng, mặc định xếp theo <strong>Khoảng phiên</strong> giảm dần; bấm tiêu đề cột để xếp lại.</li>
</ol>
<table>
<thead><tr><th>Cột</th><th>Cách đọc</th></tr></thead>
<tbody>
<tr><td><strong>Người xem</strong>, <strong>Số phiên</strong></td><td>Ai, và mở bản này bao nhiêu phiên trong kỳ.</td></tr>
<tr><td><strong>Khoảng phiên</strong> (nhóm <em>Máy chủ thấy</em>)</td><td>Từ lúc mở tới lúc kết thúc, do <strong>máy chủ tự thấy</strong>. Đây là số duy nhất không do trình duyệt khai.</td></tr>
<tr><td><strong>Hiện trên màn</strong>, <strong>Chủ động</strong>, <strong>Phiên dài nhất</strong> (nhóm <em>Trình duyệt khai</em>)</td><td>Số do trình duyệt của người đó khai, máy chủ chỉ chặn số vô lý. <strong>Hiện trên màn</strong> lớn hơn <strong>Khoảng phiên</strong> nghĩa là có nhiều tab cùng hiện.</td></tr>
<tr><td><strong>Lần xem cuối</strong></td><td>Lần mở gần nhất.</td></tr>
<tr><td><strong>Không đo được</strong></td><td>Số lượt mở không có số đo: phiên rỗng (đóng ngay), mở qua in, xuất, bung, hoặc trình duyệt chặn đo. <strong>Là tín hiệu để hỏi lại</strong>, không phải kết luận.</td></tr>
</tbody>
</table>
<p>Dưới bảng luôn có câu nhắc: <em>Số tham khảo, không phải bằng chứng</em>. Bảng trống ghi <em>Chưa ai mở công thức của bản này trong kỳ</em>. Thấy <em>Bạn không có quyền xem số liệu của bản này</em> nghĩa là bản ngoài phạm vi duyệt của bạn.</p>
<p><strong>Công tắc tắt / bật:</strong> quản trị hệ thống vào <strong>Quản trị ▸ Cấu hình hệ thống</strong>, tab <strong>Chung</strong>, ô <strong>Ghi thời gian xem công thức định mức</strong>. Tắt thì không đo và không hiện dòng thông báo cho người xem; dòng <em>Xem công thức</em> trong lịch sử vẫn ghi. Hệ thống ghi lại mọi lần xem bảng số liệu này (ai đã xem số liệu).</p>
<p>Lưu ý: <strong>Cách dùng khuyến nghị:</strong> thấy con số bất thường thì <strong>hỏi lại người đó</strong>, đừng kết luận từ số.</p>""",
        },
        {
            "title": QUYEN,
            "icon": "key-round",
            "summary": "Bảng quyền bom.read, supplier.read, product.write, product.approve, bom.approve và các vai mẫu",
            "content": f"""<h2>Ai thấy gì ở định mức và mã nhà cung cấp theo quyền</h2>
<p>Các phần này gác bằng quyền của tài khoản. Bài này dành cho người cần giải thích vì sao <em>tôi thấy tab này mà bạn không thấy</em>, và cho quản trị khi gán vai.</p>

<h2>Bảng quyền</h2>
<table>
<thead><tr><th>Quyền</th><th>Mở được gì</th></tr></thead>
<tbody>
<tr><td>Xem định mức (<code>bom.read</code>)</td><td>Tab <strong>Định mức</strong>; bung lượng thử; xem giá trị công thức trong lịch sử (thiếu thì ô bị che). Cũng đủ để thấy tab <strong>Mã nhà cung cấp</strong>.</td></tr>
<tr><td>Xuất định mức (<code>bom.export</code>)</td><td>Nút <strong>Xuất Excel</strong> (cần cả xem).</td></tr>
<tr><td>Duyệt định mức (<code>bom.approve</code>)</td><td>Ba nút <strong>Lên hiệu lực</strong>, <strong>Đặt mặc định</strong>, <strong>Hết hiệu lực</strong>; khối <strong>Ai đã xem bản này</strong> và thời lượng trong lịch sử; chỉ với bản trong phạm vi duyệt của bạn.</td></tr>
<tr><td>Xem nhà cung cấp (<code>supplier.read</code>)</td><td>Tab <strong>Mã nhà cung cấp</strong> (một trong hai quyền xem định mức hoặc xem nhà cung cấp là đủ). Quyền này rất phổ biến: trưởng phòng, quản lý công ty, thu mua, kho đều có, nên họ xem được mọi cặp mã (không có giá, không có công thức).</td></tr>
<tr><td>Sửa mã sản phẩm (<code>product.write</code>)</td><td>Thêm, sửa, đặt mặc định, ngưng, mở lại, xóa cặp mã. Nút <strong>Thêm cặp mã</strong> cần thêm quyền xem nhà cung cấp và xem đơn vị tính (để nạp ô chọn).</td></tr>
<tr><td>Duyệt mã sản phẩm (<code>product.approve</code>)</td><td>Nút <strong>Duyệt</strong> ở tab; ô tick; mục menu và màn <strong>Duyệt mã nhà cung cấp</strong>.</td></tr>
<tr><td>Xem mã sản phẩm (<code>product.read</code>)</td><td>Mở được trang chi tiết mã và tab <strong>Lịch sử thay đổi</strong>.</td></tr>
</tbody>
</table>

<h2>Vai mẫu của phần Sản xuất</h2>
<p>Có bốn vai mẫu, <strong>tạo sẵn nhưng chưa gán cho ai</strong>; quản trị gán ở <strong>Phân quyền tài khoản</strong>. Hệ thật có thể đã chỉnh khác mẫu: nghi ngờ thì hỏi quản trị.</p>
<table>
<thead><tr><th>Vai</th><th>Định mức</th><th>Mã sản phẩm / cặp mã</th></tr></thead>
<tbody>
<tr><td><strong>Sản xuất — Quản lý sản xuất</strong></td><td>Xem, lập, sửa, duyệt, in, xuất</td><td>Xem, thêm, sửa, <strong>duyệt</strong></td></tr>
<tr><td><strong>Sản xuất — Lập định mức và khai mã</strong></td><td>Xem, lập, sửa, in, xuất; <strong>không duyệt</strong></td><td>Xem, thêm, sửa; không duyệt</td></tr>
<tr><td><strong>Sản xuất — Pháp lý</strong></td><td>Chỉ xem và in</td><td>Chỉ xem</td></tr>
<tr><td><strong>Sản xuất — Xem định mức</strong></td><td>Chỉ xem và in, <strong>không xuất</strong></td><td>Chỉ xem</td></tr>
</tbody>
</table>
<p>Hai vai thu mua có sẵn:</p>
<ul>
<li><strong>Admin thu mua</strong>: quản danh mục nên sửa được mã sản phẩm, nghĩa là thêm, sửa, ngưng, mở lại cặp mã; <strong>không duyệt</strong>. Không có quyền xem định mức nên không thấy tab <strong>Định mức</strong>, vẫn thấy tab <strong>Mã nhà cung cấp</strong>.</li>
<li><strong>Quản lý thu mua</strong>: có quyền duyệt mã sản phẩm nên <strong>duyệt được cặp mã</strong> và thấy màn Duyệt; không có quyền xem định mức nên không thấy tab <strong>Định mức</strong>.</li>
</ul>
<p>Định mức là quyền <strong>cố ý tách riêng</strong>: không vai thu mua nào có sẵn, chỉ quản trị hệ thống và bốn vai mẫu trên.</p>

<h2>Ai thấy tab nào</h2>
<table>
<thead><tr><th>Tab / màn</th><th>Điều kiện hiện</th></tr></thead>
<tbody>
<tr><td><strong>Định mức</strong></td><td>Xem định mức</td></tr>
<tr><td><strong>Mã nhà cung cấp</strong></td><td>Xem định mức <em>hoặc</em> xem nhà cung cấp</td></tr>
<tr><td><strong>Lịch sử thay đổi</strong></td><td>Mở được trang mã</td></tr>
<tr><td><strong>Duyệt mã nhà cung cấp</strong> (menu)</td><td>Duyệt mã sản phẩm, kèm xem định mức hoặc nhà cung cấp</td></tr>
</tbody>
</table>
<p>Muốn xin quyền: nhờ quản trị gán vai ở <strong>Phân quyền tài khoản</strong>. Sau khi gán, đăng nhập lại để chắc chắn giao diện nhận quyền mới. Quyền ghi thời gian xem công thức: xem {ref(THOI_GIAN, "bài này")}.</p>""",
        },
        {
            "title": LOI,
            "icon": "triangle-alert",
            "summary": "Bảng hiện tượng, nghĩa là gì và làm gì: không thấy tab, nút mờ, mã bên họ trùng, hệ số lạ, 403",
            "content": f"""<h2>Lỗi thường gặp ở định mức và mã nhà cung cấp</h2>
<p>Đọc hiện tượng ở cột đầu, làm theo cột cuối. Nếu vẫn không được, chụp màn hình kèm giờ và gửi cho quản trị / người phụ trách.</p>

<h2>Không thấy, không bấm được</h2>
<table>
<thead><tr><th>Hiện tượng</th><th>Nghĩa là</th><th>Làm gì</th></tr></thead>
<tbody>
<tr><td>Không thấy tab <strong>Định mức</strong></td><td>Tài khoản chưa có quyền xem định mức (thu mua thường không có).</td><td>Nhờ quản trị gán vai, xem {ref(QUYEN, "bài quyền")}.</td></tr>
<tr><td>Không thấy tab <strong>Mã nhà cung cấp</strong></td><td>Thiếu cả quyền xem định mức lẫn xem nhà cung cấp.</td><td>Như trên.</td></tr>
<tr><td>Tab báo <em>Bạn chưa được cấp quyền xem …</em></td><td>Quyền vừa bị rút hoặc chưa tải xong.</td><td>Đăng nhập lại; vẫn báo thì nhờ quản trị.</td></tr>
<tr><td>Không có nút <strong>Lên hiệu lực</strong> / <strong>Đặt mặc định</strong> / <strong>Hết hiệu lực</strong></td><td>Chưa có quyền duyệt định mức, hoặc bản ở trạng thái không hợp (ví dụ Hết hiệu lực không có nút nào).</td><td>Xem bảng ở {ref(VONG_DOI, "bài vòng đời bản")}.</td></tr>
<tr><td>Không có nút <strong>Xuất Excel</strong></td><td>Thiếu quyền xuất định mức.</td><td>Xin quyền xuất.</td></tr>
<tr><td>Không có nút <strong>Thêm cặp mã</strong></td><td>Thiếu quyền sửa mã sản phẩm, hoặc không xem được danh mục nhà cung cấp / đơn vị tính.</td><td>Xin quyền sửa mã sản phẩm; hỏi quản trị về hai danh mục kia.</td></tr>
<tr><td>Không có ô tick, không có nút <strong>Duyệt</strong>; không có mục <strong>Duyệt mã nhà cung cấp</strong></td><td>Thiếu quyền duyệt mã sản phẩm; hoặc cặp không còn Chờ duyệt (đã duyệt rồi).</td><td>Xin quyền duyệt; kiểm cột Trạng thái.</td></tr>
<tr><td>Ô số trong lịch sử là <em>Không đủ quyền xem</em> / <em>đã che</em></td><td>Bạn chưa có quyền xem định mức.</td><td>Xem {ref(LICH_SU, "bài lịch sử")}; không phải lỗi.</td></tr>
</tbody>
</table>

<h2>Lỗi khi lưu cặp mã</h2>
<table>
<thead><tr><th>Câu báo</th><th>Nghĩa là</th><th>Làm gì</th></tr></thead>
<tbody>
<tr><td><em>Cặp mã này đã có (id …): cùng mã bên họ, mã và tình trạng hàng</em></td><td>Đã có cặp y hệt. Hệ thống coi hai mã bên họ là một nếu chỉ khác hoa thường, khoảng trắng hay dấu.</td><td>Tìm cặp cũ trong bảng. Đang Ngưng thì <strong>Mở lại</strong> thay vì thêm mới.</td></tr>
<tr><td><em>Mã … đã ngưng dùng, không thêm cặp mã mới</em> hoặc <em>Nhà cung cấp … đã ngưng dùng</em></td><td>Mã hay nhà cung cấp đã bị ngưng trong danh mục.</td><td>Nhờ người giữ danh mục xem lại, hoặc chọn mã / nhà cung cấp khác.</td></tr>
<tr><td><em>Cặp đã ngưng dùng: mở lại rồi mới sửa mã bên họ, đơn vị hay hệ số</em></td><td>Cặp Ngưng dùng chỉ sửa được tên bên họ và ghi chú.</td><td>Bấm <strong>Mở lại</strong> rồi sửa.</td></tr>
<tr><td><em>Hệ số quy đổi phải là số lớn hơn 0</em>; <em>tối đa 6 số lẻ</em></td><td>Số quy đổi bằng 0, âm, hoặc quá nhiều chữ số lẻ.</td><td>Nhập số dương, tối đa 6 số lẻ.</td></tr>
<tr><td><em>Hai đơn vị chênh nhau quá lớn nên hệ số tự tính ra 0 …</em></td><td>Hệ thống tự tính từ hai đơn vị cùng loại nhưng kết quả quá nhỏ / quá lớn.</td><td>Chọn đơn vị gần hơn hoặc tự nhập số.</td></tr>
<tr><td><em>Ghi chú sau khi ghép dài quá 500 ký tự</em></td><td>Ghi chú ngưng ghép vào ghi chú cũ vượt trần.</td><td>Rút gọn ghi chú cũ hoặc ghi chú ngưng.</td></tr>
<tr><td><em>Đang có người sửa cặp mã này, thử lại sau ít giây</em> hoặc <em>Hệ thống đang bận ghi dữ liệu khác</em></td><td>Hai người ghi cùng lúc.</td><td>Chờ vài giây rồi bấm lại.</td></tr>
</tbody>
</table>

<h2>Hệ số lạ</h2>
<table>
<thead><tr><th>Hiện tượng</th><th>Nghĩa là</th><th>Làm gì</th></tr></thead>
<tbody>
<tr><td>Câu quy đổi đọc ngược, ví dụ <em>1 Cái = 25 Bao</em></td><td>Nhập nhầm chiều: số phải là <em>số đơn vị của mình trong một đơn vị của họ</em>.</td><td>Sửa lại, đọc thành lời cho đúng (xem {ref(KHAI_MA, "bài khai cặp mã")}). Nếu cặp đã duyệt thì sau khi sửa phải duyệt lại.</td></tr>
<tr><td>Hệ số là 1 trong khi hai đơn vị khác nhau</td><td>Để trống ô số mà hai đơn vị khác loại, hệ thống lấy bằng 1.</td><td>Sửa, nhập đúng số.</td></tr>
<tr><td>Cảnh báo vàng <em>Hệ số khác với số tính từ hai đơn vị</em></td><td>Số bạn nhập lệch số máy tính từ hai đơn vị cùng loại (ví dụ nhập 900 cho kg → g).</td><td>Đúng ý thì bỏ qua; nhầm thì sửa.</td></tr>
<tr><td>Cảnh báo <em>Mã chưa có đơn vị tồn nên hệ số chưa có nghĩa</em></td><td>Mã của mình chưa khai đơn vị tồn.</td><td>Nhờ người giữ danh mục mã khai đơn vị tồn.</td></tr>
</tbody>
</table>

<h2>Lỗi khi duyệt và khi xem</h2>
<table>
<thead><tr><th>Hiện tượng</th><th>Nghĩa là</th><th>Làm gì</th></tr></thead>
<tbody>
<tr><td>Hộp <strong>Chưa duyệt được</strong>, cả lô không cặp nào được duyệt</td><td>Một cặp trong lô sai; cả lô hoặc không gì.</td><td>Đọc từng dòng lỗi, gỡ tick dòng sai, duyệt lại. Bảng ở {ref(DUYET_TAB, "bài Duyệt")}.</td></tr>
<tr><td><em>Không có cặp mã id …</em> khi duyệt</td><td>Cặp đã xóa, hoặc ngoài phạm vi duyệt của bạn.</td><td>Tải lại danh sách; vẫn thế thì nhờ quản trị kiểm phạm vi.</td></tr>
<tr><td>Báo lỗi 403, <em>không có quyền</em></td><td>Việc bạn bấm cần quyền mà tài khoản chưa có (có thể quyền vừa bị rút).</td><td>Đăng nhập lại; nhờ quản trị gán quyền đúng việc.</td></tr>
<tr><td>Bấm vào bản báo <em>Không tải được bản định mức</em></td><td>Mạng chập chờn, hoặc bản ngoài phạm vi.</td><td>Bấm <strong>Thử lại</strong>.</td></tr>
<tr><td>Bấm <strong>Bung</strong> báo lỗi: định mức quá sâu hoặc có vòng lặp, kết quả quá lớn</td><td>Chuỗi bản ruột quá 10 tầng, hoặc hai bản trỏ vòng quanh nhau, hoặc bung ra quá 5.000 dòng.</td><td>Báo bên kỹ thuật kèm mã bản để sửa định mức.</td></tr>
<tr><td>Lịch sử báo <em>Bản ghi không còn, không có lịch sử để xem</em></td><td>Mã hay bản đã bị xóa hẳn.</td><td>Không có gì để xem; tra Nhật ký hệ thống nếu có quyền.</td></tr>
<tr><td>Ô <strong>Không đo được</strong> nhiều ở một người</td><td>Người đó mở qua in, xuất, bung hoặc lướt nhanh; hoặc trình duyệt chặn đo.</td><td>Chỉ là tín hiệu để hỏi lại, xem {ref(THOI_GIAN, "bài ghi thời gian")}.</td></tr>
</tbody>
</table>
<p>Quay lại {ref(ROOT_TITLE, "trang đầu phần Sản phẩm")}.</p>""",
        },
    ],
}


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


def iter_titles(node):
    yield node["title"]
    for child in node.get("children", []):
        yield from iter_titles(child)


def check_unique_titles(db):
    """Chặn trước khi ghi: tiêu đề (hay slug) của cây này không được trùng bài nào NGOÀI cây cũ của chính nó."""
    mine = list(iter_titles(TREE))
    slugs = [slugify(t) for t in mine]
    if len(set(slugs)) != len(slugs):
        raise SystemExit("Hai bài trong cây này trùng slug với nhau.")
    old = (
        db.query(HelpArticle.id)
        .filter(HelpArticle.title == ROOT_TITLE, HelpArticle.parent_id.is_(None))
        .first()
    )
    own_ids = {nid for nid, _ in collect_descendants(db, old[0])} if old else set()
    clash = []
    for art_id, title in db.query(HelpArticle.id, HelpArticle.title).all():
        if art_id not in own_ids and slugify(title) in set(slugs):
            clash.append(title)
    if clash:
        raise SystemExit("Trùng tiêu đề / slug với bài đang có: " + "; ".join(sorted(set(clash))))


def main():
    dry_run = "--dry-run" in sys.argv[1:]
    db = SessionLocal()
    try:
        check_unique_titles(db)
        if dry_run:
            print(f"--dry-run: tiêu đề không trùng, cây có {len(list(iter_titles(TREE)))} bài; KHÔNG ghi gì.")
            return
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
        print(f"Đã dựng cây Sản phẩm (định mức, mã nhà cung cấp): {total} bài (gốc id={root_id}, sort_order={next_order}).")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
