# -*- coding: utf-8 -*-
"""Seed nội dung Trung tâm trợ giúp cho phần SẢN PHẨM của phân hệ Sản xuất (duoc-CR-820).

Dựng cây bài viết: 1 thẻ phân hệ (hiện ngoài trang chủ "Các Phân hệ") -> 9 bài chia theo TÁC VỤ: xem định mức của một mã /
cho bản định mức lên hiệu lực, đặt mặc định, hết hiệu lực / khai cặp mã nhà cung cấp và quy đổi đơn vị / duyệt, ngưng, mở
lại cặp mã / màn Mã nhà cung cấp (trước là màn Duyệt) / đọc lịch sử thay đổi / hệ thống ghi thời gian xem công thức (kèm mục dành cho quản
trị) / ai thấy gì theo quyền / lỗi thường gặp.

Màn nguồn (đợt giao diện sớm duoc-CR-817, đo thời lượng duoc-CR-818): frontend-v2/src/modules/production, tab Định mức,
Mã nhà cung cấp, Lịch sử thay đổi của trang chi tiết mã (Sản xuất ▸ Sản phẩm ▸ Sản phẩm & Vật tư) và màn Mã nhà cung cấp (CR-824 đợt 3b đổi tên từ Duyệt mã nhà cung cấp).
Nhãn nút in đậm trong bài lấy đúng từ mã giao diện, đối chiếu bằng grep; chưa soát bằng mắt trên dev (nhánh feature-product
chưa gộp lên dev tại thời điểm viết, 14/12/2026).

Chạy trong container api (chỉ LOCAL; seed lên dev theo đợt gộp erp-v2, prod theo đợt riêng của điều phối):
    docker compose exec -T api python scripts/seed_help_san_pham_dinh_muc_ma_ncc_cr820.py
    docker compose exec -T api python scripts/seed_help_san_pham_dinh_muc_ma_ncc_cr820.py --dry-run   (chỉ kiểm tiêu đề)

Idempotent: có thẻ gốc cũ thì xóa nguyên cây con (con trước, cha sau — FK tự tham chiếu không cascade) rồi dựng lại.

Lưu ý: Nội dung ở đây phải KHỚP với `doc/erp/san-xuat/chuc-nang/17-huong-dan-san-pham-dinh-muc-ma-nha-cung-cap.md` (đã cập nhật ở duoc-CR-841).
Hai nơi lệch nhau thì người dùng đọc một đằng, tài liệu nói một nẻo.

Lưu ý: Tiêu đề bài phải KHÁC mọi bài đang có trong Trung tâm trợ giúp: portal tra ngược slug -> id ngay trên client, hai bài trùng
tiêu đề là trùng slug và liên kết chéo sẽ nhảy nhầm bài. Hàm `check_unique_titles` chặn trước khi ghi.

Lưu ý: Phạm vi CHƯA CÓ (không hứa trong bài): đường cho người thường tự xem số đo thời lượng của mình. Màn lập / sửa bản
định mức, tra ngược, so hai bản, phiếu in nay đã có và nằm ở cây của duoc-CR-841 (`seed_help_san_pham_man_hinh_cr824.py`).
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
MAN_DUYET = "Màn Mã nhà cung cấp: xem cặp mã của mọi mã và duyệt cả lô"
LICH_SU = "Đọc lịch sử thay đổi của một mã hàng và của một bản định mức"
THOI_GIAN = "Hệ thống ghi thời gian bạn xem công thức định mức"
QUYEN = "Ai thấy gì ở định mức và mã nhà cung cấp theo quyền"
LOI = "Lỗi thường gặp ở định mức và mã nhà cung cấp"

CHUA_CO = """<h2>Những gì chưa có (đừng tìm)</h2>
<ul>
<li><strong>Màn nhật ký riêng của phần Sản phẩm</strong> (một chỗ xem mọi thay đổi định mức, pháp lý, mã nhà cung cấp): chưa có; xem lịch sử ở tab <strong>Lịch sử thay đổi</strong> của từng mã và từng bản.</li>
<li><strong>Chỗ cho chính bạn xem số đo thời gian xem công thức của mình</strong>: chưa có trên màn; muốn xem thì liên hệ phòng Nhân sự.</li>
</ul>"""

TREE = {
    "title": ROOT_TITLE,
    "icon": "package",
    "summary": "Xem định mức của mã hàng, khai mã nhà cung cấp, đọc lịch sử thay đổi",
    "content": f"""<h2>Phần này dùng để làm gì?</h2>
<p>Mỗi mã hàng ở <strong>Sản xuất ▸ Sản phẩm ▸ Sản phẩm &amp; Vật tư</strong> có ba phần này trong trang chi tiết: tab <strong>Định mức</strong> (công thức và vật tư của mã), thẻ <strong>Mã nhà cung cấp</strong> trong tab <strong>Thông tin</strong> (mã hàng bên nhà cung cấp tương ứng với mã của mình) và tab <strong>Lịch sử thay đổi</strong>. Ngoài ra có một màn riêng <strong>Mã nhà cung cấp</strong> (không nằm trên menu, mở bằng đường dẫn <code>/production/supplier-codes</code>) để duyệt hàng loạt.</p>

<h2>Ba phần và một màn</h2>
<table>
<thead><tr><th>Ở đâu</th><th>Dùng để</th><th>Ai thấy</th></tr></thead>
<tbody>
<tr><td>Tab <strong>Định mức</strong></td><td>Xem các bản định mức của mã, dòng thành phần, cảnh báo; tính vật tư cần dùng; xuất Excel; lập bản mới, sửa nháp; cho bản lên hiệu lực / đặt mặc định / hết hiệu lực.</td><td>Người có quyền xem định mức</td></tr>
<tr><td>Thẻ <strong>Mã nhà cung cấp</strong> ở tab <strong>Thông tin</strong></td><td>Khai và quản các cặp mã: mã bên họ, quy đổi đơn vị, tình trạng hàng; duyệt, ngưng, mở lại.</td><td>Người có quyền xem mã nhà cung cấp</td></tr>
<tr><td>Tab <strong>Lịch sử thay đổi</strong></td><td>Dòng thời gian ai đổi gì ở mã này.</td><td>Người có quyền xem lịch sử thay đổi (ô nhạy cảm tự bị che theo quyền)</td></tr>
<tr><td>Màn <strong>Mã nhà cung cấp</strong></td><td>Cặp mã của mọi mã; cặp cũ còn chờ duyệt thì người có quyền duyệt tick nhiều dòng rồi duyệt một lượt.</td><td>Xem: quyền xem mã nhà cung cấp; duyệt: quyền duyệt mã nhà cung cấp</td></tr>
</tbody>
</table>

<h2>Bốn điều phải nhớ</h2>
<ol>
<li><strong>Mở công thức là bị ghi lại.</strong> Hệ thống ghi bạn mở bản nào, lúc nào, trong bao lâu. Đọc kỹ {ref(THOI_GIAN, "bài này")} trước khi mở một bản định mức.</li>
<li><strong>Muốn lập hay sửa bản định mức</strong> thì đọc thẻ <strong>Hướng dẫn sử dụng Sản phẩm: lập định mức, tên pháp lý và tra cứu</strong>; bài này chỉ nói về xem định mức và vòng đời bản.</li>
<li><strong>Cặp mã lưu xong là có hiệu lực ngay</strong>, không phải duyệt.</li>
<li><strong>Mọi nút ở ba phần này tự lưu ngay.</strong> Nút <strong>Lưu</strong> ở đầu trang chi tiết chỉ dành cho hai thẻ <strong>Thông tin chung</strong> và <strong>Thuộc tính</strong>, không liên quan tới các phần này.</li>
</ol>

<h2>Đọc theo việc bạn cần làm</h2>
<p><strong>Xem định mức:</strong> {ref(XEM_DM, "Xem định mức của một mã")} · {ref(VONG_DOI, "lên hiệu lực, đặt mặc định, hết hiệu lực")}.</p>
<p><strong>Mã nhà cung cấp:</strong> {ref(KHAI_MA, "khai cặp mã và quy đổi đơn vị")} · {ref(DUYET_TAB, "duyệt, ngưng, mở lại")} · {ref(MAN_DUYET, "màn Mã nhà cung cấp")}.</p>
<p><strong>Lập định mức, tên pháp lý, tra cứu:</strong> thẻ <strong>Hướng dẫn sử dụng Sản phẩm: lập định mức, tên pháp lý và tra cứu</strong>.</p>
<p><strong>Lịch sử và theo dõi:</strong> {ref(LICH_SU, "đọc lịch sử thay đổi")} · {ref(THOI_GIAN, "hệ thống ghi thời gian xem công thức")}.</p>
<p><strong>Quyền và lỗi:</strong> {ref(QUYEN, "ai thấy gì theo quyền")} · {ref(LOI, "lỗi thường gặp")}.</p>

{CHUA_CO}""",
    "children": [
        {
            "title": XEM_DM,
            "icon": "layers",
            "summary": "Đọc các bản của mã, dòng thành phần, cảnh báo; tính vật tư cần dùng; xuất Excel",
            "content": f"""<h2>Xem định mức của một mã hàng ở tab Định mức</h2>
<p>Định mức là bảng ghi một mã thành phẩm hay bán thành phẩm cần những gì: nguyên liệu, phụ gia, chai, nắp, nhãn, thùng, kèm lượng và bên nào lo từng thứ. Xem ở trang chi tiết của mã; muốn xem mọi bản của mọi mã thì dùng màn <strong>Định mức</strong> trong menu (bài <em>Màn Định mức: tìm, lọc và xuất Excel danh sách bản</em>).</p>

<h2>1. Mở tab</h2>
<ol>
<li>Vào <strong>Sản xuất ▸ Sản phẩm ▸ Sản phẩm &amp; Vật tư</strong>, bấm vào mã cần xem.</li>
<li>Bấm tab <strong>Định mức</strong>. Không thấy tab này nghĩa là bạn chưa được cấp quyền xem định mức, xem {ref(QUYEN, "bài quyền")}.</li>
</ol>
<h2>2. Bảng các bản của mã</h2>
<p>Tab là một bảng, <strong>mỗi bản một dòng</strong>, bản mới nhất ở đầu; con số cạnh tên tab là số bản. <strong>Bấm một dòng để mở trang của bản đó.</strong> Mở tab chỉ là xem danh sách nên không bị ghi; <strong>mở trang của bản thì hệ thống ghi lại bạn xem công thức</strong> (nếu bản có bán thành phẩm, nguyên liệu hoặc phụ gia): xem {ref(THOI_GIAN, "bài ghi thời gian xem")}.</p>
<ul>
<li>Bảng có đủ cột như màn Định mức: <strong>Mã định mức</strong>, <strong>Phiên bản</strong>, <strong>Trạng thái</strong> (<strong>Nháp</strong>, <strong>Hiệu lực</strong>, <strong>Hết hiệu lực</strong>), <strong>Bản mặc định</strong>, <strong>Làm tại</strong>, <strong>Mục đích</strong>, <strong>Quy cách thùng</strong>, <strong>Số dòng</strong>, <strong>Dòng chưa có mã</strong>, <strong>Hiệu lực từ</strong>, <strong>Hiệu lực đến</strong>, <strong>Cập nhật lần cuối</strong>. Kéo ngang để xem hết; cột <strong>Thao tác</strong> luôn nằm ở mép phải. Mã và tên sản phẩm ẩn sẵn vì cả bảng là một mã, bật ở nút <strong>Cột</strong>.</li>
<li>Nhãn <strong>Mặc định</strong> ở cột <strong>Bản mặc định</strong> là bản hệ thống chọn khi cần công thức của mã. Mỗi bộ (mã, nơi làm, mục đích, công ty) chỉ có một bản mặc định.</li>
<li>Cột <strong>Dòng chưa có mã</strong> đếm số dòng chưa gắn mã thành phần.</li>
<li>Ô tìm nhận một phần mã định mức (ví dụ gõ <em>05</em>) hoặc tên nơi làm. Hàng dưới lọc theo trạng thái, <strong>Làm tại</strong>, <strong>Mục đích</strong>, <strong>Bản mặc định</strong>, <strong>Thời hạn</strong>, và nút <strong>Lọc thêm</strong> (có vật tư nào, quy cách thùng, bộ hao hụt, khoảng ngày hiệu lực…); bấm <strong>Xóa lọc</strong> để bỏ hết. Trên điện thoại các ô lọc nằm trong nút phễu.</li>
<li>Tích hai bản ở cột <strong>So</strong> để so sánh.</li>
</ul>
<p>Bên phải bảng có nút tải lại, nút <strong>Xuất Excel</strong> (cần quyền xuất định mức) và nút <strong>Lập bản mới</strong> (người có quyền lập định mức; cách lập ở thẻ hướng dẫn lập định mức). Mã chưa có bản nào thì báo <em>Mã này chưa có bản định mức nào</em>.</p>

<h2>3. Đọc đầu phiếu và dòng thành phần</h2>
<p>Trang của bản có tiêu đề <em>mã bản</em>, <em>Bản N</em>, nhãn trạng thái và nhãn <strong>Mặc định</strong>. Hàng thông tin: <strong>Làm tại</strong> (để trống là <em>Làm trong nhà</em>, không giao nơi gia công nào), <strong>Dùng cho</strong> (Nội bộ hay Thuế), <strong>Hiệu lực</strong>, <strong>Công thức cho</strong> (lượng gốc: cả bảng dòng làm ra bao nhiêu), <strong>Quy cách đóng gói</strong>, <strong>Tỷ trọng</strong>, và <strong>Thay cho</strong> khi là bản thay của bản khác. Nút <strong>Giải thích các mục</strong> mở lời giải thích từng mục. Ghi chú của bản nằm ngay dưới.</p>
<p>Khung <strong>Dòng thành phần</strong> mở ra ở kiểu <strong>Công thức</strong>: thành phẩm ở trên cùng, mỗi thành phần một nhánh với lượng cần; bấm dòng ruột để mở công thức bên trong. Bấm <strong>Bảng</strong> ở góc phải để xem dạng bảng, máy nhớ lựa chọn của bạn. Dạng bảng có các cột:</p>
<table>
<thead><tr><th>Cột</th><th>Cách đọc</th></tr></thead>
<tbody>
<tr><td><strong>Vai</strong></td><td>Thành phần này là gì trong bản: Bao bì chứa, Nắp, Nhãn, Nhãn dán thùng, Thùng, Hộp, Vật tư khác, Ruột (bán thành phẩm), Nguyên liệu, Phụ gia, Phí phối, Phí đóng gói, Chi phí khác. Dòng có cảnh báo riêng có dấu tam giác vàng đứng trước.</td></tr>
<tr><td><strong>Thành phần</strong></td><td>Mã, tên và bản định mức được ghim (nếu có). Mã nào cũng bấm mở được: dòng ghim bản mở đúng bản đó, dòng ruột mở tab <strong>Định mức</strong> của mã, còn lại mở trang của mã. Dòng chưa có mã hiện chữ nghiêng kèm <em>(chưa có mã)</em>.</td></tr>
<tr><td><strong>Lượng cần</strong></td><td>Số lượng, đơn vị và tính cho cái gì, ví dụ <em>1 Cái / Chai</em> hay <em>1 Cái / thùng</em>.</td></tr>
<tr><td><strong>Hao hụt %</strong></td><td>Tỷ lệ hao hụt cộng thêm.</td></tr>
<tr><td><strong>Bên lo</strong></td><td>Ai chuẩn bị thành phần này: <em>Bên mình</em>, <em>Khách</em>, <em>Nơi gia công</em>, hay <em>Chưa ghi</em>.</td></tr>
<tr><td><strong>Ghi chú</strong></td><td>Ghi chú của dòng.</td></tr>
</tbody>
</table>
<p>Ô không có dữ liệu hiện gạch ngang. Ở điện thoại mỗi dòng là một thẻ; chỉ hiện chip khi giá trị khác thông thường (cách tính khác <em>theo đơn vị đầu ra</em>, bên lo không phải bên mình, có hao hụt, có ghim bản).</p>

<h2>4. Khung Cảnh báo</h2>
<p>Nếu bản có điểm đáng ngờ, khung <strong>Cảnh báo</strong> liệt kê từng câu, ví dụ: <em>Thành phẩm chưa có dòng bao bì chứa</em>, <em>Thiếu tỷ trọng để đổi giữa thể tích và khối lượng</em>, <em>Đơn vị của dòng khác nhóm đơn vị tồn của thành phần</em>, <em>Thành phần đã ngưng dùng</em>, <em>Bản ghim đã hết hiệu lực</em>. Cảnh báo chỉ để nhắc: <strong>không chặn việc nào</strong>, máy tính lại mỗi lần mở.</p>

<h2>5. Tính vật tư</h2>
<p>Phần <strong>Tính vật tư</strong> trả lời: <em>muốn làm bao nhiêu thành phẩm thì cần chuẩn bị bao nhiêu từng thứ</em>. Gõ <strong>Số lượng sản xuất</strong>, kết quả tự đổi. Từng bước và cách đọc kết quả ở bài <em>Tính vật tư cần dùng cho một bản định mức</em> trong thẻ hướng dẫn lập định mức. Việc tính <strong>không ghi gì vào định mức</strong>, nhưng được tính là xem công thức (mục ghi thời gian ở bài kia).</p>

<h2>6. Xuất Excel</h2>
<p>Mục <strong>Xuất Excel</strong> nằm trong nút <strong>Thao tác khác</strong> (ba chấm) cạnh tên bản, tải một tệp Excel của đúng bản đang mở. Chỉ hiện với người có quyền xuất định mức. Tệp theo đúng <strong>Số lượng sản xuất</strong> đang gõ ở phần Tính vật tư, cùng số với màn hình, gồm cả phần làm thêm của khối <strong>Hao hụt thành phẩm</strong>; tick <strong>Mở nguyên liệu trong ruột</strong> thì tệp có cả các tầng trong. Mỗi lần xuất được ghi vào nhật ký xuất.</p>

<h2>7. Hai khối ở cuối trang</h2>
<ul>
<li><strong>Ai đã xem bản này</strong>: gập sẵn, chỉ người có quyền duyệt định mức thấy, xem {ref(THOI_GIAN, "bài ghi thời gian")}.</li>
<li><strong>Lịch sử thay đổi</strong> của bản: gập sẵn, bấm để mở, xem {ref(LICH_SU, "bài đọc lịch sử")}.</li>
</ul>
<p>Muốn đổi trạng thái bản: {ref(VONG_DOI, "bài Lên hiệu lực, đặt mặc định, hết hiệu lực")}.</p>""",
        },
        {
            "title": VONG_DOI,
            "icon": "badge-check",
            "summary": "Đổi trạng thái, đặt mặc định, hết hiệu lực; bản thay thế và cách đổi bản mặc định",
            "content": f"""<h2>Cho bản định mức lên hiệu lực, đặt mặc định và hết hiệu lực</h2>
<p>Các nút này nằm ở hàng thao tác trên trang của bản. <strong>Chỉ người có quyền duyệt định mức đổi được trạng thái</strong>, qua nút <strong>Đổi trạng thái</strong>. Quyền này là ô <strong>Duyệt</strong> ở dòng <strong>Sản phẩm › Định mức: vật tư bao bì</strong> trong màn Phân quyền tài khoản; người đó còn phải xem được đủ các phần của bản mới cho lên hiệu lực được. Người lập định mức không thấy nút này: bình thường, không phải lỗi.</p>

<h2>Nút nào hiện khi nào</h2>
<table>
<thead><tr><th>Trạng thái bản</th><th>Nút hiện</th></tr></thead>
<tbody>
<tr><td><strong>Nháp</strong></td><td><strong>Đổi trạng thái</strong> ▸ <strong>Hiệu lực</strong></td></tr>
<tr><td><strong>Hiệu lực</strong>, chưa là mặc định</td><td><strong>Đặt mặc định</strong> và <strong>Đổi trạng thái</strong> ▸ <strong>Hết hiệu lực</strong></td></tr>
<tr><td><strong>Hiệu lực</strong>, đang là mặc định</td><td><strong>Đổi trạng thái</strong> ▸ <strong>Hết hiệu lực</strong></td></tr>
<tr><td><strong>Hết hiệu lực</strong></td><td>Không có nút nào (chỉ xem)</td></tr>
</tbody>
</table>

<h2>Cho bản nháp lên hiệu lực</h2>
<ol>
<li>Mở bản <strong>Nháp</strong>, bấm <strong>Đổi trạng thái</strong>, chọn <strong>Hiệu lực</strong>. Hộp xác nhận nhắc bản này sẽ có hiệu lực và không sửa được nữa. Bấm <strong>Đổi trạng thái</strong> để đồng ý.</li>
<li>Người lập và người sửa cuối nhận chuông báo định mức đã có hiệu lực.</li>
<li>Câu báo cho biết bản này có là bản mặc định hay không. Nếu bộ này (mã, nơi làm, mục đích, công ty) chưa có bản mặc định thì bản này tự thành mặc định; đã có rồi thì bản này hiệu lực nhưng <strong>chưa</strong> mặc định, muốn đổi thì bấm <strong>Đặt mặc định</strong>.</li>
</ol>

<h2>Bản thay thế</h2>
<p>Bản thay thế là bản soạn để thay một bản đang hiệu lực (bản cũ chép sang rồi sửa). Bản thay lập bằng nút <strong>Lập bản sửa</strong> ở bản đang hiệu lực (bài <em>Lập bản sửa từ bản đang hiệu lực và xóa bản nháp</em>). Khi bản thay lên hiệu lực, <strong>bản cũ vẫn còn hiệu lực</strong> và vẫn là bản mặc định nếu đang là mặc định. Muốn dùng bản mới làm mặc định thì bấm <strong>Đặt mặc định</strong> ở bản mới. Không dùng bản cũ nữa thì đổi trạng thái bản cũ sang <strong>Hết hiệu lực</strong>.</p>
<p>Có một trường hợp khác: bản cũ <strong>sai hoặc thiếu nhãn</strong> so với các bản khác của mã. Khi đó bản sửa lên hiệu lực thì bản cũ tự chuyển <strong>Hết hiệu lực</strong> và nhường luôn vai mặc định.</p>

<h2>Bản đang hiệu lực mà sai nhãn</h2>
<p>Các định mức của một mã phải có dòng <strong>Nhãn</strong> cùng tên. Bản nào thiếu hoặc khác tên thì dòng đó được tô màu kèm ghi chú. Cách sửa tùy bản đã dùng để sản xuất chưa:</p>
<ul>
<li><strong>Chưa có đơn hàng sản xuất nào dùng</strong>: mở nút ba chấm, bấm <strong>Sửa nhãn</strong>. Mã đúng đã điền sẵn, xem lại rồi bấm <strong>Lưu</strong>. Cần cả quyền sửa và quyền duyệt định mức.</li>
<li><strong>Đã có đơn dùng</strong>: bấm <strong>Lập bản sửa</strong>, đổi nhãn trong bản nháp, rồi nhờ người có quyền duyệt đổi bản nháp sang <strong>Hiệu lực</strong>.</li>
</ul>

<h2>Đặt mặc định</h2>
<p>Dùng khi bộ có nhiều bản hiệu lực và bạn muốn đổi bản mà hệ thống chọn khi cần công thức. Hộp xác nhận nhắc: <em>Bản mặc định cũ của cùng bộ sẽ thôi mặc định</em>. Báo <em>Đã đặt mặc định</em>.</p>

<h2>Hết hiệu lực</h2>
<ol>
<li>Bấm <strong>Đổi trạng thái</strong>, chọn <strong>Hết hiệu lực</strong>. Hộp <strong>Cho bản hết hiệu lực</strong> hiện ra.</li>
<li>Nhập <strong>Lý do (bắt buộc)</strong>, tối đa 200 ký tự. Lý do được ghép vào đầu ghi chú của bản (ghi chú cũ quá dài sẽ bị cắt ở 500 ký tự).</li>
<li>Bấm <strong>Hết hiệu lực</strong> để xác nhận. Báo <em>Đã đổi sang Hết hiệu lực</em>.</li>
</ol>
<p>Lưu ý: <strong>Cho hết hiệu lực bản đang mặc định thì bộ đó không còn bản mặc định</strong> và hệ thống <strong>không tự đôn</strong> bản khác lên. Màn báo vàng <em>Mã không còn bản mặc định cho bộ này</em>: bấm <strong>Đặt mặc định</strong> cho bản hiệu lực khác nếu có. Bản đã hết hiệu lực không đưa lại thành hiệu lực được.</p>
<h3>Nhiều bản theo thời hạn</h3>
<p>Một mã có thể có nhiều bản định mức, mỗi bản một thời hạn. Khai <strong>Hiệu lực từ</strong> và <strong>Hiệu lực đến</strong> ngay lúc lập bản; để trống là không giới hạn.</p>
<ul>
<li>Qua ngày <strong>Hiệu lực đến</strong> của bản mặc định, máy tự chuyển mặc định sang bản kế tiếp còn hạn cùng nơi làm, mục đích và công ty. Bản cũ sang <strong>Hết hiệu lực</strong>.</li>
<li>Chưa có bản kế tiếp thì bản cũ vẫn được dùng và có nhãn <strong>Quá hạn</strong>. Hãy lập bản mới rồi cho lên hiệu lực.</li>
<li>Bản đã lên hiệu lực mà chưa tới ngày bắt đầu có nhãn <strong>Chưa tới ngày</strong>, tới ngày mới được chọn.</li>
<li>Muốn bản cũ tự nhường cho bản mới từ một ngày: khai <strong>Hiệu lực đến</strong> của bản cũ là hôm trước ngày đó.</li>
</ul>

<h2>Khi bấm mà báo lỗi</h2>
<ul>
<li><em>Đang có người sửa định mức, thử lại sau ít giây</em>: người khác đang ghi cùng lúc, chờ vài giây bấm lại.</li>
<li>Các câu khác là câu của hệ thống nói rõ lý do (bản không còn đúng trạng thái, định mức tạo vòng lặp...): tải lại trang xem trạng thái hiện tại.</li>
</ul>
<p>Muốn bỏ hẳn một bản nháp thì dùng <strong>Thao tác khác ▸ Xóa nháp</strong>. Mọi lần đổi trạng thái đều ghi vào {ref(LICH_SU, "lịch sử của bản")}. Vòng về bài xem: {ref(XEM_DM, "Xem định mức")}.</p>""",
        },
        {
            "title": KHAI_MA,
            "icon": "arrow-left-right",
            "summary": "Cặp mã là gì, thêm một cặp, điền quy đổi đơn vị 1 [đơn vị họ] = [số] [đơn vị mình], tình trạng hàng",
            "content": f"""<h2>Khai cặp mã nhà cung cấp và quy đổi đơn vị</h2>
<h2>Cặp mã là gì?</h2>
<p>Nhà cung cấp gọi hàng bằng mã riêng của họ, trên báo giá hay phiếu giao hàng. Cặp mã ghi sẵn: <strong>mã bên họ này chính là mã nào của mình</strong>, kèm họ tính theo đơn vị gì so với đơn vị mình. Có cặp rồi thì khi nhận hàng, hệ thống đổi được mã và số lượng của họ ra mã và số lượng của mình. Mỗi cặp gồm: nhà cung cấp, <strong>mã bên họ</strong>, tên bên họ, đơn vị bên họ, hệ số quy đổi, tình trạng hàng.</p>

<h2>Xem danh sách các cặp của một mã</h2>
<p>Vào mã ở <strong>Sản xuất ▸ Sản phẩm ▸ Sản phẩm &amp; Vật tư</strong>, ở tab <strong>Thông tin</strong> kéo xuống, bấm thẻ <strong>Mã nhà cung cấp</strong> để mở (góc phải thẻ ghi số cặp đang có). Ô tìm lọc theo mã, tên nhà cung cấp và mã, tên bên họ. Bên dưới là các ô lọc <strong>Trạng thái</strong>, <strong>Nhà cung cấp</strong>, <strong>Tình trạng</strong>, <strong>Mặc định</strong>; nút <strong>Lọc thêm</strong> có <strong>Đơn vị bên họ</strong>, <strong>Người duyệt</strong>, <strong>Ngày sửa</strong>. Trên điện thoại các ô này nằm trong nút bộ lọc cạnh ô tìm. Các cột: <strong>Nhà cung cấp</strong>, <strong>Mã bên họ</strong>, <strong>Tên bên họ</strong>, <strong>Quy đổi</strong> (đọc thành câu, ví dụ <em>1 Bao = 25 Cái</em>), <strong>Tình trạng</strong>, <strong>Trạng thái</strong> (<strong>Hiệu lực</strong>, <strong>Ngưng dùng</strong>; cặp khai trước 28/12/2026 có thể còn <strong>Chờ duyệt</strong>), <strong>Mặc định</strong>, <strong>Người duyệt</strong>. Cột <strong>Ngày sửa</strong> ẩn sẵn, bật ở nút <strong>Cột</strong>. Bấm tiêu đề cột để xếp.</p>

<h2>Thêm một cặp</h2>
<p>Bấm <strong>Thêm cặp mã</strong> (nút chỉ hiện khi bạn có quyền sửa mã sản phẩm và xem được danh mục nhà cung cấp, đơn vị tính). Hộp <strong>Thêm cặp mã nhà cung cấp</strong> mở ra:</p>
<table>
<thead><tr><th>Ô</th><th>Điền gì</th></tr></thead>
<tbody>
<tr><td><strong>Nhà cung cấp</strong> (bắt buộc)</td><td>Chọn từ danh sách, gõ để tìm. Phải là nhà cung cấp đang dùng.</td></tr>
<tr><td><strong>Tình trạng hàng</strong></td><td>Loại hàng mà cặp này áp dụng: <strong>Dùng được</strong> (phần lớn), <strong>Lỗi</strong>, <strong>Thu hồi</strong>. Mỗi tình trạng có cặp riêng, cùng một mã bên họ có thể trỏ khác nhau theo tình trạng.</td></tr>
<tr><td><strong>Mã bên họ</strong> (bắt buộc)</td><td>Mã nhà cung cấp ghi trên <strong>báo giá hoặc phiếu giao hàng của họ</strong>. Chép đúng từng ký tự; hệ thống so mã không phân biệt hoa thường, khoảng trắng và dấu.</td></tr>
<tr><td><strong>Tên bên họ</strong></td><td>Tên hàng họ ghi, để đối chiếu cho dễ.</td></tr>
<tr><td><strong>Quy đổi đơn vị</strong></td><td>Xem ngay dưới.</td></tr>
<tr><td><strong>Ghi chú</strong></td><td>Tối đa 500 ký tự.</td></tr>
</tbody>
</table>
<p>Bấm <strong>Lưu</strong>, báo <em>Đã thêm cặp mã</em>. Cặp <strong>Hiệu lực</strong> ngay, dùng được liền để đổi mã bên họ ra mã của mình, không phải duyệt. Mã bên họ đang dùng cho một mã khác của mình (cùng nhà cung cấp, cùng tình trạng) thì không lưu được, phải ngưng cặp kia trước. Dòng đầu tiên chưa ngưng của một bộ (mã, nhà cung cấp, tình trạng) tự thành <strong>Mặc định</strong>.</p>

<h2>Điền khối Quy đổi đơn vị</h2>
<p>Khối này là một <strong>phương trình hai vế nối dấu bằng</strong>: <strong>1 [đơn vị bên họ] = [số] [đơn vị tồn của mã mình]</strong>. Bên trái, khối <strong>Bên họ bán</strong>: số 1 và ô chọn <strong>đơn vị bên họ</strong>. Bên phải, khối <strong>Kho của mình</strong>: ô <strong>Hệ số quy đổi</strong> (số bạn nhập) kèm tên đơn vị tồn của mã mình (ví dụ <em>Cái</em>). Trên điện thoại hai khối xếp dọc, dấu bằng nằm giữa.</p>
<ol>
<li>Mở <strong>báo giá hoặc phiếu giao hàng của nhà cung cấp</strong> và xem họ <strong>bán theo đơn vị nào</strong> (Bao, Thùng, Kg, Lít...). Đó là đơn vị bên họ: chọn ở khối <strong>Bên họ bán</strong>.</li>
<li>Tự hỏi: <em>một đơn vị đó của họ bằng bao nhiêu đơn vị của mình?</em> Ví dụ họ bán theo Bao, mình tính theo Cái, một Bao có 25 Cái: chọn <strong>Bao</strong>, nhập <strong>25</strong> ở khối <strong>Kho của mình</strong>.</li>
<li><strong>Đọc dòng kết quả to dưới khung.</strong> Hệ thống viết lại thành câu <em>1 Bao = 25 Cái</em> kèm ví dụ kiểm nhanh <em>Mua 10 Bao, nhập kho 250 Cái</em> (chưa đủ dữ liệu thì ẩn ví dụ). Câu và ví dụ đúng thì lưu. Câu ngược (ví dụ <em>1 Cái = 25 Bao</em>) là sai chiều: số lượng nhận hàng sẽ bị đổi sai.</li>
</ol>
<ul>
<li>Nút dấu hỏi cạnh nhãn <strong>Quy đổi đơn vị</strong> mở ví dụ dài hơn.</li>
<li>Để trống ô hệ số: ô ghi <em>Để trống = tự tính</em> (khi thêm mới) hay <em>Để trống = giữ nguyên</em> (khi sửa). Hai đơn vị cùng loại (kg và g, lít và ml) thì hệ thống <strong>tự tính</strong>; không cùng loại thì lấy bằng 1. Với đơn vị khác loại như Bao, Thùng, <strong>hãy tự nhập số</strong>.</li>
<li>Số có tối đa 6 chữ số lẻ và phải lớn hơn 0.</li>
<li>Mã của mình chưa có đơn vị tồn thì hệ số chưa có nghĩa: màn báo vàng, nhờ người giữ danh mục mã bổ sung đơn vị tồn.</li>
<li>Cặp đã <strong>Ngưng dùng</strong> hiện cùng khung nhưng chỉ xem.</li>
</ul>
<p>Ở bảng, cột <strong>Quy đổi</strong> hiện chữ đậm và xuống dòng được; cặp chưa khai hệ số hiện nhẹ <em>Chưa khai quy đổi</em>.</p>

<h2>Sửa một cặp</h2>
<p>Bấm biểu tượng ba chấm ở cột <strong>Thao tác</strong> cuối dòng, chọn <strong>Sửa</strong>. Hộp <strong>Sửa cặp mã nhà cung cấp</strong> chỉ gửi những ô bạn đã đổi. <strong>Nhà cung cấp và tình trạng hàng không sửa được</strong>: sai thì xóa cặp rồi thêm lại.</p>
<ul>
<li>Sửa cặp đang <strong>Hiệu lực</strong> thì cặp vẫn hiệu lực, không phải duyệt lại.</li>
<li>Đổi đơn vị mà để trống ô số thì hệ số được <strong>tính lại</strong> theo đơn vị mới (khung có dải vàng <em>Hệ số sẽ được tính lại theo đơn vị mới</em>). Muốn số cụ thể thì nhập luôn.</li>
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
            "summary": "Cặp mới có hiệu lực ngay; ngưng và mở lại; duyệt cặp cũ còn chờ",
            "content": f"""<h2>Duyệt, ngưng và mở lại cặp mã nhà cung cấp</h2>
<h2>Ai làm gì</h2>
<table>
<thead><tr><th>Việc</th><th>Cần quyền</th><th>Ví dụ vai</th></tr></thead>
<tbody>
<tr><td>Thêm, sửa, đặt mặc định, ngưng, mở lại, xóa cặp</td><td>Sửa mã sản phẩm</td><td>Admin thu mua, Sản xuất — Lập định mức và khai mã, Quản lý sản xuất</td></tr>
<tr><td>Duyệt cặp cũ còn Chờ duyệt</td><td>Duyệt mã sản phẩm</td><td>Quản lý thu mua, Sản xuất — Quản lý sản xuất</td></tr>
</tbody>
</table>
<p>Chi tiết vai: {ref(QUYEN, "bài quyền")}.</p>

<h2>Vòng đời một cặp</h2>
<pre>Thêm cặp ──► Hiệu lực ──Ngưng──► Ngưng dùng
                 ▲                    │
                 └────── Mở lại ◄─────┘</pre>
<p>Cặp thêm mới <strong>có hiệu lực ngay</strong>, sửa cũng không phải duyệt lại. Chỉ cặp <strong>Hiệu lực</strong> mới được dùng để đổi mã bên họ ra mã của mình. Cặp khai trước 28/12/2026 còn <strong>Chờ duyệt</strong> thì vẫn phải duyệt một lần như dưới đây.</p>

<h2>Duyệt ngay ở thẻ Mã nhà cung cấp</h2>
<ul>
<li><strong>Một cặp:</strong> bấm ba chấm ở cột <strong>Thao tác</strong>, chọn <strong>Duyệt</strong> (chỉ hiện ở cặp cũ còn Chờ duyệt và với người có quyền duyệt). Báo <em>Đã duyệt 1 cặp</em>.</li>
<li><strong>Nhiều cặp:</strong> người có quyền duyệt thấy ô tick ở đầu dòng Chờ duyệt. Tick các cặp, bấm <strong>Duyệt N cặp đã chọn</strong>, hộp hỏi <em>Duyệt N cặp đã chọn?</em>, bấm <strong>Duyệt</strong>. Báo <em>Đã duyệt N cặp</em>, kèm <em>bỏ qua M cặp đang hiệu lực</em> nếu có. Một lần tối đa <strong>500 cặp</strong>.</li>
</ul>

<h2>Duyệt cả lô: được hết hoặc không gì cả</h2>
<p>Lô duyệt có <strong>một cặp sai thì cả lô không cặp nào được duyệt</strong>. Khi đó hộp <strong>Chưa duyệt được</strong> hiện câu lỗi, mỗi lỗi một dòng, và <em>các dòng đã chọn vẫn giữ nguyên</em>. Cách xử lý: đọc lỗi, <strong>gỡ tick dòng sai</strong> (hoặc sửa / ngưng cặp đó), rồi duyệt lại. Các lỗi hay gặp:</p>
<table>
<thead><tr><th>Câu lỗi</th><th>Nghĩa là</th><th>Làm gì</th></tr></thead>
<tbody>
<tr><td><em>Mã bên họ … đã trỏ mã … ; ngưng cặp đó trước</em></td><td>Mã bên họ này (cùng nhà cung cấp, cùng tình trạng) đang dùng cho một mã khác của mình. Một mã bên họ không được trỏ về hai mã.</td><td>Xem cặp cũ có đúng không. Nếu cặp cũ sai thì ngưng nó rồi duyệt lại; nếu cặp mới sai thì sửa hay xóa cặp mới.</td></tr>
<tr><td><em>Mã bên họ … đang dùng cho mã …, ngưng cặp đó trước</em></td><td>Gặp khi thêm, sửa hoặc mở lại cặp: mã bên họ này đang dùng cho một mã khác của mình.</td><td>Ngưng cặp cũ nếu nó sai, rồi lưu lại.</td></tr>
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
<li><strong>Mở lại:</strong> ba chấm ▸ <strong>Mở lại</strong>, xác nhận. Cặp <strong>Hiệu lực</strong> lại ngay. Báo <em>Đã mở lại</em>.</li>
</ul>
<p>Không thích duyệt từng mã? Dùng {ref(MAN_DUYET, "màn Mã nhà cung cấp")} để duyệt cặp chờ duyệt của mọi mã một lượt.</p>""",
        },
        {
            "title": MAN_DUYET,
            "icon": "clipboard-check",
            "summary": "Danh sách cặp mã của mọi mã, tìm và lọc, duyệt một lượt các cặp cũ còn chờ",
            "content": f"""<h2>Màn Mã nhà cung cấp: xem cặp mã của mọi mã và duyệt cả lô</h2>
<p>Màn này (trước đây tên <em>Duyệt mã nhà cung cấp</em>) gom <strong>cặp mã nhà cung cấp của mọi mã</strong> vào một bảng. Mở ra là thấy mọi trạng thái. Cặp cũ còn <strong>Chờ duyệt</strong> thì lọc theo trạng thái đó, tick nhiều dòng rồi duyệt một lượt.</p>

<h2>Vào đâu</h2>
<p>Màn này <strong>không nằm trên menu</strong>: mở bằng đường dẫn <code>/production/supplier-codes</code>. Duyệt cặp của một mã thì làm ngay ở thẻ <strong>Mã nhà cung cấp</strong> trên trang mã đó. Người xem được định mức hoặc nhà cung cấp thì mở được; thiếu cả hai thì màn báo <em>Bạn chưa được cấp quyền xem danh sách cặp mã nhà cung cấp</em>. <strong>Nút duyệt</strong> chỉ hiện với người có quyền duyệt mã sản phẩm. Đường cũ của màn Duyệt vẫn mở được: tự chuyển về màn này với lọc Chờ duyệt.</p>

<h2>Đọc bảng</h2>
<table>
<thead><tr><th>Cột</th><th>Nghĩa là</th></tr></thead>
<tbody>
<tr><td><strong>Nhà cung cấp</strong>, <strong>Mã bên họ</strong>, <strong>Tên bên họ</strong></td><td>Phía nhà cung cấp.</td></tr>
<tr><td><strong>Mã của mình</strong>, <strong>Tên mã của mình</strong></td><td>Mã bên mình mà cặp trỏ tới. Bấm mã để nhảy sang trang chi tiết mã đó.</td></tr>
<tr><td><strong>Quy đổi</strong></td><td>Câu quy đổi, ví dụ <em>1 Bao = 25 Cái</em>. <strong>Soát kỹ chiều câu này trước khi duyệt.</strong></td></tr>
<tr><td><strong>Tình trạng</strong>, <strong>Trạng thái</strong></td><td>Tình trạng hàng (Dùng được / Lỗi / Thu hồi) và trạng thái cặp (Chờ duyệt / Hiệu lực / Ngưng dùng).</td></tr>
<tr><td><strong>Ngày sửa</strong></td><td>Lần sửa cuối.</td></tr>
</tbody>
</table>

<h2>Tìm và lọc</h2>
<ul>
<li>Hai ô chọn <strong>Lọc theo trạng thái</strong> (<strong>Mọi trạng thái</strong>) và <strong>Lọc theo tình trạng hàng</strong> (<strong>Mọi tình trạng hàng</strong>): mở sẵn ở tất cả.</li>
<li>Ô <strong>Tìm mã hay tên của mình</strong>: gõ một phần mã hoặc tên bên mình, không cần dấu (từ 2 ký tự).</li>
<li>Ô <strong>Mã bên họ</strong>: lọc theo mã nhà cung cấp ghi.</li>
<li>Ô <strong>Mọi nhà cung cấp</strong>: chọn một nhà cung cấp. Ô này chỉ hiện với người xem được danh mục nhà cung cấp.</li>
<li>Bộ lọc nằm trên thanh địa chỉ nên gửi đường dẫn cho đồng nghiệp là họ thấy đúng bộ lọc. Bảng phân trang tại máy chủ, bấm tiêu đề cột để xếp.</li>
</ul>

<h2>Duyệt</h2>
<ol>
<li>Lọc trạng thái <strong>Chờ duyệt</strong>, tick các dòng cần duyệt (ô tick đầu bảng chọn hết dòng trong trang).</li>
<li>Bấm <strong>Duyệt N cặp đã chọn</strong> ở góc phải thanh công cụ. Nhiều hơn một cặp thì hộp hỏi lại <em>Duyệt N cặp đã chọn?</em>.</li>
<li>Duyệt được: báo <em>Đã duyệt N cặp</em>, các dòng chuyển sang <strong>Hiệu lực</strong>.</li>
</ol>
<p>Lưu ý: <strong>Cả lô hoặc không gì cả.</strong> Một cặp lỗi thì hộp <strong>Chưa duyệt được</strong> liệt kê lỗi, tick giữ nguyên để bạn gỡ dòng sai rồi duyệt lại. Bảng lỗi và cách xử lý: {ref(DUYET_TAB, "bài Duyệt, ngưng và mở lại")}. Mỗi lần tối đa 500 cặp.</p>
<p>Bảng trống ghi <em>Chưa có cặp mã nhà cung cấp nào</em>. Ở khổ điện thoại, mỗi cặp là một thẻ có ô tick.</p>
<p>Màn này <strong>chỉ để xem và duyệt</strong>: sửa, ngưng, xóa làm ở thẻ <strong>Mã nhà cung cấp</strong> của từng mã. Nút <strong>Xuất Excel</strong> (người có quyền xuất) tải đúng bộ lọc và thứ tự đang xem, tối đa 5.000 dòng.</p>""",
        },
        {
            "title": LICH_SU,
            "icon": "history",
            "summary": "Đọc dòng thời gian, vì sao có ô đã che hoặc không đủ quyền xem, công tắc hiện lượt xem công thức",
            "content": f"""<h2>Đọc lịch sử thay đổi của một mã hàng và của một bản định mức</h2>
<p>Lịch sử trả lời: <em>ai đổi gì, lúc nào</em>. Có hai nơi cùng dùng một cách đọc:</p>
<ul>
<li>Tab <strong>Lịch sử thay đổi</strong> của trang chi tiết mã: thay đổi của chính mã, trong đó có các cặp mã nhà cung cấp của mã.</li>
<li>Khối <strong>Lịch sử thay đổi của bản</strong> ở cuối trang của một bản định mức (gập sẵn, bấm tên khối để mở): thay đổi của riêng bản đang xem.</li>
</ul>

<h2>Đọc dòng thời gian</h2>
<p>Mới nhất ở trên. Mỗi mục có: giờ, <strong>người làm</strong>, <strong>việc đã làm</strong> (ví dụ lên hiệu lực, thêm cặp mã), có thể kèm một câu tóm tắt. Mục có ô thay đổi thì có nút <strong>Xem N ô đổi</strong>; bấm ra từng ô: vị trí (ví dụ <em>Dòng định mức #45</em>), tên ô, giá trị <strong>cũ → mới</strong>. Dòng mới thêm hay vừa xóa hiện các cặp <em>tên ô giá trị</em>; nhiều ô thì có nút <strong>và N ô khác</strong>. Bấm <strong>Ẩn các ô đổi</strong> để gập lại. Còn nhiều mục thì có nút <strong>Xem thêm</strong>.</p>
<p>Giá trị trống hiện <em>(trống)</em>. Dòng đầu cảnh báo cho biết phạm vi: <em>chỉ có thay đổi làm trên màn hoặc qua API; nhập Excel danh mục, script nạp và việc nền không hiện ở đây</em>. Nếu có khung vàng <em>Còn thay đổi chưa hiện, xem ở Nhật ký hệ thống</em> thì lịch sử quá dài, người có quyền xem nhật ký bấm đường dẫn để xem tiếp.</p>

<h2>Vì sao có ô &quot;đã che&quot; hoặc &quot;Không đủ quyền xem&quot;</h2>
<p>Công thức và số lượng trong định mức là bí mật kinh doanh: <strong>chỉ người xem được mọi phần của định mức mới thấy giá trị</strong>. Nhiều người mở được lịch sử nên hệ thống che theo quyền của <em>người đang xem</em>:</p>
<table>
<thead><tr><th>Bạn thấy</th><th>Nghĩa là</th></tr></thead>
<tbody>
<tr><td><em>Không đủ quyền xem</em> (đầu ô đổi)</td><td>Ô này thuộc công thức, bạn chưa xem được đủ các phần của định mức nên giá trị cũ / mới bị giấu. Chỉ có tên ô và việc đã làm.</td></tr>
<tr><td><em>đã che</em> (thay giá trị trong dòng thêm / xóa)</td><td>Cũng vì thiếu quyền: ô đó trong bản chụp dòng bị che.</td></tr>
<tr><td><em>Không lưu giá trị (ghi trước 12/2026)</em></td><td>Thay đổi này được ghi từ trước khi hệ thống lưu giá trị công thức nên <strong>không ai</strong> xem lại được, kể cả người có quyền.</td></tr>
</tbody>
</table>
<p>Cặp mã nhà cung cấp cũng vậy: người không có quyền xem mã nhà cung cấp sẽ thấy câu chung. Muốn thấy đủ thì xin cấp quyền đó ({ref(QUYEN, "bài quyền")}); đây không phải lỗi hiển thị.</p>

<h2>Công tắc &quot;Hiện lượt xem công thức&quot;</h2>
<p>Góc phải phía trên có công tắc <strong>Hiện lượt xem công thức</strong>. Mặc định <strong>tắt</strong> để dòng thời gian không bị ngập: mỗi lần ai đó mở công thức hệ thống ghi một dòng. Bật lên thì mỗi dòng <em>Xem công thức</em> hiện, và với <strong>người có quyền duyệt định mức</strong> ở khối lịch sử của bản có thêm một đoạn trong ngoặc kiểu <em>(trình duyệt khai: hiện 12 phút, chủ động 8 phút, 2 phiên)</em> hoặc <em>(không đo được: không có phiên đo)</em>. Ý nghĩa các con số ở {ref(THOI_GIAN, "bài ghi thời gian xem")}. Người không có quyền duyệt định mức vẫn thấy dòng <em>Xem công thức</em> nhưng không có đoạn thời lượng.</p>""",
        },
        {
            "title": THOI_GIAN,
            "icon": "clock",
            "summary": "Hệ thống ghi gì khi bạn mở công thức, để làm gì, ai xem được, giữ bao lâu, đọc số thế nào",
            "content": """<h2>Hệ thống ghi thời gian bạn xem công thức định mức</h2>
<p>Công thức là bí mật kinh doanh của công ty. Vì vậy khi bạn mở công thức của một bản định mức, hệ thống ghi lại. Bài này nói đúng những gì máy ghi, để bạn biết trước.</p>

<h2>Bạn nhìn thấy gì trên màn</h2>
<p>Khi bản có bán thành phẩm, nguyên liệu hoặc phụ gia (có công thức) và tính năng đang bật, trong khung chi tiết bản có một dòng chữ nhỏ: <em>Hệ thống ghi lại bạn mở công thức bản này lúc nào và trong bao lâu, kèm phiên đăng nhập của bạn.</em> Bấm <strong>Chi tiết</strong> để đọc đầy đủ, bấm <strong>Thu gọn</strong> để gập. Bản chỉ có bao bì thì không đo và không có dòng này.</p>

<h2>Hệ thống ghi gì</h2>
<ul>
<li><strong>Bản nào</strong>, <strong>lúc bạn mở</strong>, <strong>thời gian bản đó hiện trên màn hình</strong> và <strong>thời gian bạn đang thao tác</strong>.</li>
<li>Kèm <strong>phiên đăng nhập</strong> của bạn: qua đó biết <strong>thiết bị, trình duyệt và địa chỉ IP</strong> đã ghi khi bạn đăng nhập.</li>
<li>Hệ thống <strong>không</strong> ghi bạn xem dòng nào, <strong>không</strong> chụp màn hình, <strong>không</strong> ghi nội dung bạn gõ.</li>
<li>Ngoài ra mỗi lần mở bản, tính vật tư, xuất Excel... hệ thống ghi một dòng <em>Xem công thức</em> (lúc nào, ai, bản nào), chống lặp trong 10 phút.</li>
<li>Nếu dữ liệu định mức lọt tới người không có quyền xem, hệ thống ghi dòng <strong>Xem khi không có quyền</strong> và báo chuông cho quản trị ngay.</li>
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
<p>Người có quyền duyệt định mức thấy thêm khối gập <strong>Ai đã xem bản này</strong> ở trang bản, dưới khối tính vật tư. Bấm tên khối để mở, chưa mở thì hệ thống chưa tải số liệu.</p>
<ol>
<li>Ô <strong>Kỳ thống kê</strong> chọn kỳ: <strong>30 ngày gần nhất</strong>, <strong>90 ngày gần nhất</strong> hoặc <strong>365 ngày gần nhất</strong>; có nút tải lại.</li>
<li>Bốn ô tóm tắt: <strong>Số lượt xem</strong>, <strong>Số người xem</strong>, <strong>Tổng thời gian xem (ước tính)</strong>, <strong>Lần xem gần nhất</strong>. Dưới là danh sách mỗi người một dòng (số lượt, khoảng thời gian, lần xem cuối, <em>N lượt không đo được</em> nếu có).</li>
<li>Bấm <strong>Chi tiết đo</strong> ở một người để xem bốn số kỹ thuật: <strong>Máy chủ ghi nhận</strong> (từ lúc mở tới nhịp cuối, do máy chủ tự thấy; <strong>số duy nhất không do trình duyệt khai</strong>), <strong>Đang mở màn</strong> (lớn hơn số máy chủ nghĩa là nhiều tab cùng hiện), <strong>Thao tác thật</strong> (có cuộn, bấm, gõ), <strong>Phiên dài nhất</strong>. Ba số sau do trình duyệt khai.</li>
</ol>
<p><strong>Là tín hiệu để hỏi lại</strong>, không phải kết luận: lượt <em>không đo được</em> là phiên rỗng (đóng ngay), mở qua in, xuất, tính vật tư, hoặc trình duyệt chặn đo.</p>
<p>Dưới bảng luôn có câu nhắc: <em>Số liệu tham khảo, không phải bằng chứng</em>. Bảng trống ghi <em>Chưa có ai xem bản này trong N ngày gần nhất</em>. Thấy <em>Bạn không có quyền xem số liệu của bản này</em> nghĩa là bản ngoài phạm vi duyệt của bạn.</p>
<p><strong>Công tắc tắt / bật:</strong> quản trị hệ thống vào <strong>Quản trị ▸ Cấu hình hệ thống</strong>, tab <strong>Chung</strong>, ô <strong>Ghi thời gian xem công thức định mức</strong>. Tắt thì không đo và không hiện dòng thông báo cho người xem; dòng <em>Xem công thức</em> trong lịch sử vẫn ghi. Hệ thống ghi lại mọi lần xem bảng số liệu này (ai đã xem số liệu).</p>
<p>Lưu ý: <strong>Cách dùng khuyến nghị:</strong> thấy con số bất thường thì <strong>hỏi lại người đó</strong>, đừng kết luận từ số.</p>""",
        },
        {
            "title": QUYEN,
            "icon": "key-round",
            "summary": "Cách cấp quyền xem sản phẩm cho một người, bảng quyền từng tab, ai đổi được trạng thái định mức và các vai trò có sẵn",
            "content": f"""<h2>Ai thấy gì ở định mức và mã nhà cung cấp theo quyền</h2>
<p>Mỗi tab của trang sản phẩm có một quyền riêng, tick ở <strong>Phân quyền tài khoản</strong>, nhóm <strong>Sản phẩm</strong>. Thiếu quyền của tab nào thì tab đó không hiện. Bài này dành cho người cần giải thích vì sao <em>tôi thấy tab này mà bạn không thấy</em>, và cho quản trị khi gán vai.</p>

<h2>Cấp quyền cho một người: sáu vai trò có sẵn</h2>
<p>Quyền gán theo <strong>vai trò dùng chung</strong>, không phải tạo riêng cho từng người. Một người mang được nhiều vai trò, quyền của các vai trò <strong>cộng lại</strong>.</p>
<table>
<thead><tr><th>Vai trò</th><th>Người đó xem được</th></tr></thead>
<tbody>
<tr><td><strong>Sản phẩm — Xem thông tin chung</strong></td><td>Chỉ tab <strong>Thông tin</strong> của sản phẩm: thông tin chung, thuộc tính, mã nhà cung cấp, pháp lý, tệp đính kèm. Không thấy định mức, giá mua, lịch sử, tên nơi gia công.</td></tr>
<tr><td><strong>Sản phẩm — Xem thông tin thành phẩm</strong></td><td>Như <strong>Xem thông tin chung</strong> nhưng chỉ thấy mã loại thành phẩm. Gán <strong>thay cho</strong> Xem thông tin chung; gán cả hai, hoặc còn vai trò khác xem được sản phẩm, thì người đó vẫn thấy mọi loại.</td></tr>
<tr><td><strong>Sản phẩm — Xem lịch sử mua hàng</strong></td><td>Thêm tab <strong>Lịch sử mua hàng</strong>, có đơn giá. Gán kèm một vai trò xem được sản phẩm.</td></tr>
<tr><td><strong>Sản phẩm — Xem nơi gia công được phép</strong></td><td>Thêm trang <strong>Nơi gia công được phép</strong> và tên nơi gia công trong Pháp lý. Không mở định mức.</td></tr>
<tr><td><strong>Sản phẩm — Xem định mức thành phẩm</strong></td><td>Xem định mức của thành phẩm, chỉ phần vật tư bao bì. Dòng nguyên liệu và bán thành phẩm bị che, định mức của bán thành phẩm không mở được. Không sửa, in, xuất. Gán kèm một vai trò xem được sản phẩm.</td></tr>
<tr><td><strong>Sản phẩm — Xem định mức bán thành phẩm</strong></td><td>Xem định mức đủ ba phần: vật tư bao bì, nguyên liệu và phụ gia, bán thành phẩm; mở được cả định mức của bán thành phẩm (đã gồm vai thành phẩm ở trên, không cần gán cả hai). Không sửa, in, xuất. Đây là <strong>công thức</strong>, chỉ gán cho người được biết. Gán kèm một vai trò xem được sản phẩm.</td></tr>
</tbody>
</table>
<ol>
<li>Vào <strong>Quản trị ▸ Phân quyền tài khoản</strong>, tab <strong>Người dùng</strong>, mở tài khoản cần cấp.</li>
<li>Tick vai trò muốn cho, bấm <strong>Lưu vai trò</strong>.</li>
<li>Người được cấp đợi khoảng một phút rồi tải lại trang.</li>
</ol>
<p>Ví dụ: nhân viên thiết kế chỉ cần xem mã thì gán <strong>Sản phẩm — Xem thông tin chung</strong>. Sau này cần xem giá đã mua thì tick thêm <strong>Sản phẩm — Xem lịch sử mua hàng</strong>.</p>
<p>Lưu ý: vì quyền cộng lại, người đó vẫn thấy một tab dù bạn không định cho thì kiểm các vai trò khác họ đang mang. Muốn đổi quyền của cả một vai trò thì vào tab <strong>Vai trò &amp; quyền</strong>, nhóm <strong>Sản phẩm</strong>; đổi ở đây là đổi cho mọi người mang vai trò đó.</p>

<h2>Bảng quyền</h2>
<table>
<thead><tr><th>Quyền</th><th>Mở được gì</th></tr></thead>
<tbody>
<tr><td><strong>Định mức: vật tư bao bì</strong> (<code>bom</code>)</td><td>Quyền nền để vào phần định mức. <strong>Xem</strong>: tab <strong>Định mức</strong> với phần vật tư bao bì và chi phí, tính vật tư cần dùng, trang <strong>Bộ hao hụt</strong>. <strong>Sửa</strong>: đầu phiếu và các dòng đó. Tạo, xóa, duyệt, in, xuất định mức cũng tick ở dòng này.</td></tr>
<tr><td><strong>Định mức: nguyên liệu, phụ gia</strong> (<code>bom_material</code>)</td><td>Thêm các dòng nguyên liệu, phụ gia và định mức của chính mã nguyên liệu. Chỉ hai cột <strong>Xem</strong>, <strong>Sửa</strong> có tác dụng; phải đi kèm quyền nền.</td></tr>
<tr><td><strong>Định mức: bán thành phẩm</strong> (<code>bom_formula</code>)</td><td>Thêm các dòng bán thành phẩm, ô tỷ trọng và định mức của chính mã bán thành phẩm. Chỉ hai cột <strong>Xem</strong>, <strong>Sửa</strong> có tác dụng; phải đi kèm quyền nền.</td></tr>
<tr><td>Dùng trong sản phẩm (<code>bom_where_used.read</code>)</td><td>Tab <strong>Dùng trong sản phẩm</strong>.</td></tr>
<tr><td>Xuất định mức (<code>bom.export</code>)</td><td>Nút <strong>Xuất Excel</strong> (cần cả xem).</td></tr>
<tr><td>Duyệt định mức (<code>bom.approve</code>), ô <strong>Duyệt</strong> ở dòng <strong>Định mức: vật tư bao bì</strong></td><td><strong>Quyền đổi trạng thái định mức</strong>: các nút <strong>Đổi trạng thái</strong>, <strong>Đặt mặc định</strong>; nút <strong>Sửa nhãn</strong> (cần thêm quyền sửa); khối <strong>Ai đã xem bản này</strong> và thời lượng trong lịch sử; chỉ với bản trong phạm vi duyệt của bạn.</td></tr>
<tr><td>Mã nhà cung cấp (<code>product_supplier_code</code>)</td><td><strong>Xem</strong>: thẻ và màn <strong>Mã nhà cung cấp</strong>. <strong>Sửa</strong>: thêm, sửa, đặt mặc định, ngưng, mở lại, xóa cặp mã; nút <strong>Thêm cặp mã</strong> cần thêm quyền xem nhà cung cấp và xem đơn vị tính (để nạp ô chọn). <strong>Duyệt</strong>: ô tick và nút <strong>Duyệt</strong>. <strong>Xuất</strong>: nút Xuất Excel.</td></tr>
<tr><td>Lịch sử mua hàng (<code>product_purchase_history.read</code>)</td><td>Tab <strong>Lịch sử mua hàng</strong> và nút xem giá đã mua ở phiếu mua hàng.</td></tr>
<tr><td>Lịch sử thay đổi (<code>product_history.read</code>)</td><td>Tab <strong>Lịch sử thay đổi</strong> và trang <strong>Nhật ký sản phẩm</strong>.</td></tr>
<tr><td>Pháp lý (<code>legal_name</code>)</td><td>Thẻ <strong>Pháp lý</strong>. Chưa có quyền ở dòng dưới thì không thấy tên nơi gia công.</td></tr>
<tr><td>Nơi gia công được phép (<code>allowed_processor.read</code>)</td><td>Trang <strong>Nơi gia công được phép</strong> và tên nơi gia công trong hồ sơ pháp lý, kể cả tệp Excel. Người sửa được pháp lý thì vẫn thấy tên trong hồ sơ.</td></tr>
<tr><td>Tệp đính kèm (<code>product_file</code>)</td><td><strong>Xem</strong>: thẻ <strong>Tệp đính kèm</strong>. <strong>Tạo</strong> hoặc <strong>Sửa</strong>: tải lên, gỡ tệp.</td></tr>
<tr><td>Tồn kho (<code>stock.read</code>)</td><td>Tab <strong>Tồn kho</strong>; quyền này nằm ở nhóm <strong>Kho sản xuất</strong>.</td></tr>
<tr><td>Xem mã sản phẩm (<code>product.read</code>)</td><td>Mở được trang chi tiết mã với phần thông tin chung. Các tab còn lại cần quyền riêng của tab đó.</td></tr>
</tbody>
</table>

<h2>Định mức: thấy của ai, thấy phần nào</h2>
<p>Ba dòng <strong>Định mức</strong> ở trên có cột <strong>Phạm vi</strong> riêng, nên một người có thể xem vật tư bao bì của mọi bản nhưng chỉ xem bán thành phẩm ở bản mình lập.</p>
<table>
<thead><tr><th>Muốn cho xem</th><th>Đặt thế nào</th></tr></thead>
<tbody>
<tr><td>Chỉ bản do chính người đó lập</td><td>Cột <strong>Phạm vi</strong> chọn <em>Của mình</em></td></tr>
<tr><td>Bản do một số người được chọn lập</td><td>Cột <strong>Phạm vi</strong> chọn <em>Tất cả</em>, rồi vào tab <strong>Người dùng</strong>, mở phạm vi của tài khoản, mục <strong>Ngoại lệ</strong>, ô <strong>Chỉ xem chứng từ do nhân sự tạo</strong> và chọn người. Muốn người đó thấy cả bản của mình thì chọn thêm chính người đó.</td></tr>
<tr><td>Bản của mọi người</td><td>Cột <strong>Phạm vi</strong> chọn <em>Tất cả</em></td></tr>
</tbody>
</table>
<p>Danh sách người ở mục Ngoại lệ áp cho mọi chứng từ của vai trò đó. Nếu chỉ muốn giới hạn định mức thì tạo một vai trò riêng cho định mức.</p>
<ul>
<li>Phần không được xem thì không hiện ở đâu cả: màn hình, tính vật tư, bản in, tệp Excel, lịch sử, Trợ lý. Trang của bản ghi rõ còn thiếu phần nào, ví dụ <em>Bản này còn phần bán thành phẩm, bạn chưa được cấp quyền xem</em>.</li>
<li>Dòng được xem mà không được sửa thì khi sửa bản chỉ hiện chữ kèm hình ổ khóa.</li>
<li>Ai chưa xem được đủ các phần của một bản thì không <strong>Nhân bản</strong>, <strong>Lập bản sửa</strong> hay đổi bản đó sang <strong>Hiệu lực</strong> được.</li>
</ul>

<p>Vai trò <strong>Nhân sự</strong> không kèm lịch sử mua hàng và lịch sử thay đổi của sản phẩm. Ai cần thì được cấp riêng.</p>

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
<li><strong>Admin thu mua</strong>: có quyền sửa mã nhà cung cấp, nghĩa là thêm, sửa, ngưng, mở lại cặp mã; <strong>không duyệt</strong>. Không có quyền xem định mức nên không thấy tab <strong>Định mức</strong>, vẫn thấy thẻ <strong>Mã nhà cung cấp</strong>.</li>
<li><strong>Quản lý thu mua</strong>: có quyền duyệt mã nhà cung cấp nên <strong>duyệt được cặp mã</strong> và thấy màn Duyệt; không có quyền xem định mức nên không thấy tab <strong>Định mức</strong>.</li>
</ul>
<p>Định mức là quyền <strong>cố ý tách riêng</strong>: không vai thu mua nào có sẵn, chỉ quản trị hệ thống, bốn vai mẫu trên và hai vai <strong>Sản phẩm — Xem định mức thành phẩm</strong>, <strong>Sản phẩm — Xem định mức bán thành phẩm</strong>. Phần nguyên liệu, phụ gia và phần bán thành phẩm chỉ có sẵn ở <strong>Sản xuất — Quản lý sản xuất</strong>, <strong>Sản xuất — Lập định mức và khai mã</strong> và <strong>Sản phẩm — Xem định mức bán thành phẩm</strong> (chỉ xem); hai vai <strong>Pháp lý</strong> và <strong>Xem định mức</strong> chỉ thấy vật tư bao bì. Muốn đổi thì quản trị tick hoặc bỏ tick <strong>Định mức: nguyên liệu, phụ gia</strong> và <strong>Định mức: bán thành phẩm</strong>.</p>

<h2>Ai thấy tab nào</h2>
<table>
<thead><tr><th>Tab / màn</th><th>Điều kiện hiện</th></tr></thead>
<tbody>
<tr><td><strong>Định mức</strong></td><td>Xem định mức; mã nguyên liệu cần thêm quyền phần nguyên liệu, mã bán thành phẩm cần thêm quyền phần bán thành phẩm</td></tr>
<tr><td><strong>Mã nhà cung cấp</strong> (thẻ ở tab Thông tin)</td><td>Xem mã nhà cung cấp</td></tr>
<tr><td><strong>Lịch sử mua hàng</strong></td><td>Xem lịch sử mua hàng</td></tr>
<tr><td><strong>Lịch sử thay đổi</strong>, trang <strong>Nhật ký sản phẩm</strong></td><td>Xem lịch sử thay đổi</td></tr>
<tr><td>Trang <strong>Nơi gia công được phép</strong></td><td>Xem nơi gia công được phép</td></tr>
<tr><td>Màn <strong>Mã nhà cung cấp</strong> (mở bằng đường dẫn)</td><td>Xem mã nhà cung cấp; nút duyệt cần thêm quyền duyệt mã nhà cung cấp</td></tr>
</tbody>
</table>
<p>Muốn xin quyền: nhờ quản trị gán vai ở <strong>Phân quyền tài khoản</strong>. Sau khi gán, đợi khoảng một phút rồi tải lại trang. Trợ lý và ứng dụng AI nối vào ERP cũng theo đúng các quyền này. Quyền ghi thời gian xem công thức: xem {ref(THOI_GIAN, "bài này")}.</p>""",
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
<tr><td>Thấy tab <strong>Định mức</strong> nhưng không mở được định mức của bán thành phẩm, hoặc bản báo còn phần chưa được xem</td><td>Chỉ có quyền phần vật tư bao bì.</td><td>Nhờ quản trị gán vai trò <strong>Sản phẩm — Xem định mức bán thành phẩm</strong>.</td></tr>
<tr><td>Không thấy thẻ <strong>Mã nhà cung cấp</strong></td><td>Thiếu quyền xem mã nhà cung cấp.</td><td>Như trên.</td></tr>
<tr><td>Không thấy tab <strong>Lịch sử mua hàng</strong></td><td>Chưa có quyền xem lịch sử mua hàng.</td><td>Nhờ quản trị gán vai trò <strong>Sản phẩm — Xem lịch sử mua hàng</strong>.</td></tr>
<tr><td>Không thấy tab <strong>Lịch sử thay đổi</strong> hoặc trang <strong>Nhật ký sản phẩm</strong></td><td>Chưa có quyền xem lịch sử thay đổi.</td><td>Nhờ quản trị tick <strong>Xem</strong> ở dòng <strong>Lịch sử thay đổi</strong>, nhóm Sản phẩm.</td></tr>
<tr><td>Không vào được <strong>Nơi gia công được phép</strong>, hoặc Pháp lý không ghi tên nơi gia công</td><td>Chưa có quyền xem nơi gia công được phép.</td><td>Nhờ quản trị gán vai trò <strong>Sản phẩm — Xem nơi gia công được phép</strong>.</td></tr>
<tr><td>Quản trị vừa gán mà vẫn chưa thấy</td><td>Quyền mới cần khoảng một phút mới áp dụng.</td><td>Đợi rồi tải lại trang.</td></tr>
<tr><td>Tab báo <em>Bạn chưa được cấp quyền xem …</em></td><td>Quyền vừa bị rút hoặc chưa tải xong.</td><td>Đăng nhập lại; vẫn báo thì nhờ quản trị.</td></tr>
<tr><td>Không có nút <strong>Đổi trạng thái</strong> / <strong>Đặt mặc định</strong></td><td>Chưa có quyền duyệt định mức; bản còn phần bạn chưa được xem; hoặc bản ở trạng thái không hợp (ví dụ Hết hiệu lực không có nút nào).</td><td>Xem bảng ở {ref(VONG_DOI, "bài vòng đời bản")}.</td></tr>
<tr><td>Không có nút <strong>Xuất Excel</strong></td><td>Thiếu quyền xuất định mức.</td><td>Xin quyền xuất.</td></tr>
<tr><td>Không có nút <strong>Thêm cặp mã</strong></td><td>Thiếu quyền sửa mã sản phẩm, hoặc không xem được danh mục nhà cung cấp / đơn vị tính.</td><td>Xin quyền sửa mã sản phẩm; hỏi quản trị về hai danh mục kia.</td></tr>
<tr><td>Không có ô tick, không có nút <strong>Duyệt</strong>; không có nút <strong>Duyệt N cặp đã chọn</strong> ở màn <strong>Mã nhà cung cấp</strong></td><td>Thiếu quyền duyệt mã sản phẩm; hoặc không có cặp nào Chờ duyệt (cặp mới có hiệu lực ngay nên không cần duyệt).</td><td>Xin quyền duyệt; kiểm cột Trạng thái.</td></tr>
<tr><td>Ô số trong lịch sử là <em>Không đủ quyền xem</em> / <em>đã che</em></td><td>Bạn chưa xem được đủ các phần của định mức.</td><td>Xem {ref(LICH_SU, "bài lịch sử")}; không phải lỗi.</td></tr>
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
<tr><td>Câu quy đổi đọc ngược, ví dụ <em>1 Cái = 25 Bao</em></td><td>Nhập nhầm chiều: số phải là <em>số đơn vị của mình trong một đơn vị của họ</em>.</td><td>Sửa lại, đọc thành lời cho đúng (xem {ref(KHAI_MA, "bài khai cặp mã")}).</td></tr>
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
<tr><td>Bấm <strong>Tính</strong> báo lỗi: định mức quá sâu hoặc có vòng lặp, kết quả quá lớn</td><td>Chuỗi bản ruột quá 10 tầng, hoặc hai bản trỏ vòng quanh nhau, hoặc kết quả quá 5.000 dòng.</td><td>Báo bên kỹ thuật kèm mã bản để sửa định mức.</td></tr>
<tr><td>Lịch sử báo <em>Bản ghi không còn, không có lịch sử để xem</em></td><td>Mã hay bản đã bị xóa hẳn.</td><td>Không có gì để xem; tra Nhật ký hệ thống nếu có quyền.</td></tr>
<tr><td>Ô <strong>Không đo được</strong> nhiều ở một người</td><td>Người đó mở qua in, xuất, tính vật tư hoặc lướt nhanh; hoặc trình duyệt chặn đo.</td><td>Chỉ là tín hiệu để hỏi lại, xem {ref(THOI_GIAN, "bài ghi thời gian")}.</td></tr>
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
