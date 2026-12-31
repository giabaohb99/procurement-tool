# -*- coding: utf-8 -*-
"""Seed nội dung Trung tâm trợ giúp cho các màn P9 của phần SẢN PHẨM, phân hệ Sản xuất (duoc-CR-841, theo màn của duoc-CR-824).

Dựng cây bài viết: 1 thẻ phân hệ (hiện ngoài trang chủ "Các Phân hệ") -> các bài chia theo TÁC VỤ: lập và sửa bản định mức /
gõ số kiểu Việt / lập bản sửa và xóa nháp / màn Định mức (tìm, lọc, xuất Excel) / tab Dùng trong sản phẩm / so hai bản / in phiếu /
tính vật tư cần dùng / ai đã xem bản này / tên pháp lý (hồ sơ, giấy tờ, gia hạn) / giấy sắp hết hạn / tab Pháp lý và tab Tệp
thiết kế, chứng nhận / nơi được phép / danh sách Sản phẩm và Vật tư (lọc, thẻ điện thoại, Xuất Excel, trang Thêm sản phẩm) /
ảnh sản phẩm (tải lên, sắp xếp, ảnh đại diện; duoc-CR-852) / trang chi tiết nhà cung cấp (duoc-CR-858) /
đơn vị tính và phân loại hàng (duoc-CR-867 đến 869) / lỗi thường gặp.

Bổ sung cho cây của duoc-CR-820 (`seed_help_san_pham_dinh_muc_ma_ncc_cr820.py`: tab Định mức, mã nhà cung cấp, lịch sử); hai cây
nối nhau bằng liên kết chéo, tiêu đề KHÔNG trùng. Bài về màn Mã nhà cung cấp và khối Quy đổi đơn vị nằm ở cây của CR-820 (đã sửa).

Màn nguồn: frontend-v2/src/modules/production (trạng thái commit nhánh feature-product ngày 16/12/2026; CR-839 về nút 44px và thanh
phân đoạn trang bản đang chạy nên bài không tả kích thước, chỉ tả tên nhãn và việc làm). Nhãn nút in đậm lấy từ mã giao diện,
chưa soát bằng mắt trên dev (nhánh chưa gộp lên dev).

Chạy trong container api (chỉ LOCAL; KHÔNG seed lên dev khi chưa được cho phép; prod theo đợt riêng của điều phối):
    docker compose exec -T api python scripts/seed_help_san_pham_man_hinh_cr824.py
    docker compose exec -T api python scripts/seed_help_san_pham_man_hinh_cr824.py --dry-run   (chỉ kiểm tiêu đề, KHÔNG ghi)

Idempotent: có thẻ gốc cũ thì xóa nguyên cây con (con trước, cha sau, FK tự tham chiếu không cascade) rồi dựng lại.

Lưu ý: Nội dung ở đây phải KHỚP với `doc/erp/san-xuat/chuc-nang/19-huong-dan-san-pham-man-hinh-p9.md`.
Hai nơi lệch nhau thì người dùng đọc một đằng, tài liệu nói một nẻo.

Lưu ý: Tiêu đề bài phải KHÁC mọi bài đang có: portal tra ngược slug -> id ngay trên client, trùng tiêu đề là liên kết chéo nhảy
nhầm. Hàm `check_unique_titles` chặn trước khi ghi.

Lưu ý: Phạm vi CHƯA CÓ (không hứa trong bài): màn nhật ký Sản phẩm riêng, lọc danh sách tên pháp lý theo bên hoặc phạm vi,
tra ngược nhiều tầng một lượt, chỗ cho người thường tự xem số đo thời gian xem công thức của mình.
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

ROOT_TITLE = "Hướng dẫn sử dụng Sản phẩm: lập định mức, tên pháp lý và tra cứu"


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


# Bài của cây duoc-CR-820 (nối chéo; phải khớp đúng tiêu đề bên đó).
CR820_XEM_DM = "Xem định mức của một mã hàng ở tab Định mức"
CR820_VONG_DOI = "Cho bản định mức lên hiệu lực, đặt mặc định và hết hiệu lực"
CR820_MA_NCC = "Màn Mã nhà cung cấp: xem cặp mã của mọi mã và duyệt cả lô"
CR820_THOI_GIAN = "Hệ thống ghi thời gian bạn xem công thức định mức"
CR820_QUYEN = "Ai thấy gì ở định mức và mã nhà cung cấp theo quyền"
CR820_LICH_SU = "Đọc lịch sử thay đổi của một mã hàng và của một bản định mức"

LAP_BAN = "Lập bản định mức mới và sửa bản nháp"
GO_SO = "Gõ số trong bảng định mức: dấu chấm và dấu phẩy"
BAN_SUA = "Lập bản sửa từ bản đang hiệu lực và xóa bản nháp"
DS_DM = "Màn Định mức: tìm, lọc và xuất Excel danh sách bản"
DUNG_O_DAU = "Tab Dùng trong sản phẩm: mã này nằm trong những định mức nào"
SO_BAN = "So hai bản định mức trước khi duyệt"
IN_PHIEU = "In phiếu định mức"
TINH_VT = "Tính vật tư cần dùng cho một bản định mức"
AI_XEM = "Ai đã xem bản định mức này và dòng ghi nhận lượt xem công thức"
PL_TEN = "Tên pháp lý: hồ sơ, giấy tờ và gia hạn"
PL_HET_HAN = "Giấy pháp lý sắp hết hạn"
PL_TAB = "Tab Pháp lý và tab Tệp đính kèm trên trang mã"
NOI_PHEP = "Nơi gia công được phép: nơi nào làm tên pháp lý nào"
DS_SP = "Danh sách Sản phẩm và Vật tư: lọc, thẻ trên điện thoại, Xuất Excel và Thêm sản phẩm"
ANH_SP = "Ảnh sản phẩm: tải lên, sắp xếp và chọn ảnh đại diện"
TRANG_NCC = "Trang chi tiết nhà cung cấp: hợp đồng, công nợ, đánh giá và khảo sát"
DON_VI_PL = "Đơn vị tính, Phân loại hàng và Thương hiệu: xem, sửa và quy đổi"
THUOC_TINH = "Thuộc tính sản phẩm: khai lựa chọn, gắn phân loại và nhập cho từng mã"
TRA_TT = "Tra theo thuộc tính: tìm mã theo cổ chai, dung tích, chất liệu"
NHAT_KY_SP = "Nhật ký sản phẩm: ai đã đổi gì ở mã, định mức và danh mục"
BAO_CAO = "Báo cáo sản phẩm: mã chưa đủ điều kiện, dữ liệu chưa sạch, các mã cùng ruột"
LOI = "Lỗi thường gặp khi lập định mức và khai pháp lý"

TREE = {
    "title": ROOT_TITLE,
    "icon": "package",
    "summary": "Lập và sửa định mức, tên pháp lý và giấy tờ, tra cứu định mức, danh sách mã và xuất Excel",
    "content": f"""<h2>Phần này dùng để làm gì?</h2>
<p>Hướng dẫn các màn của phần <strong>Sản phẩm</strong> trong phân hệ <strong>Sản xuất</strong>: nhập định mức (công thức làm ra một sản phẩm), nhập tên pháp lý kèm hồ sơ và giấy tờ, tra cứu định mức, và xuất danh sách ra Excel. Xem định mức của một mã, khai và duyệt mã nhà cung cấp, đọc lịch sử thay đổi nằm ở thẻ <strong>Hướng dẫn sử dụng Sản phẩm: định mức và mã nhà cung cấp</strong>.</p>

<h2>Các màn và đường vào</h2>
<table>
<thead><tr><th>Màn</th><th>Đường vào</th><th>Ai vào được</th></tr></thead>
<tbody>
<tr><td><strong>Định mức</strong></td><td>Sản xuất ▸ Sản phẩm ▸ Định mức</td><td>Có quyền xem định mức</td></tr>
<tr><td><strong>Tên pháp lý</strong></td><td>Sản xuất ▸ Pháp lý ▸ Tên pháp lý</td><td>Có quyền xem tên pháp lý</td></tr>
<tr><td><strong>Nơi gia công được phép</strong></td><td>Sản xuất ▸ Pháp lý ▸ Nơi gia công được phép</td><td>Có quyền xem nơi gia công được phép</td></tr>
<tr><td><strong>Thuộc tính sản phẩm</strong></td><td>Sản xuất ▸ Danh mục ▸ Thuộc tính sản phẩm</td><td>Có quyền xem sản phẩm</td></tr>
<tr><td><strong>Sản phẩm &amp; Vật tư</strong></td><td>Sản xuất ▸ Sản phẩm ▸ Sản phẩm &amp; Vật tư, bấm một mã để mở các tab <strong>Định mức</strong>, <strong>Dùng trong sản phẩm</strong>, <strong>Pháp lý</strong>, <strong>Tệp đính kèm</strong></td><td>Mỗi tab theo quyền riêng, xem {ref(CR820_QUYEN, "bài quyền")}</td></tr>
<tr><td><strong>Tra theo thuộc tính</strong></td><td>Sản xuất ▸ Sản phẩm ▸ Tra theo thuộc tính</td><td>Có quyền xem sản phẩm và xem phân loại hàng</td></tr>
<tr><td><strong>Đơn vị tính</strong>, <strong>Phân loại hàng</strong></td><td>Sản xuất ▸ Danh mục</td><td>Có quyền xem đơn vị tính, xem phân loại hàng</td></tr>
<tr><td><strong>Thương hiệu hàng hóa</strong></td><td>Sản xuất ▸ Danh mục ▸ Thương hiệu hàng hóa</td><td>Có quyền xem sản phẩm</td></tr>
<tr><td><strong>Bộ hao hụt</strong></td><td>Sản xuất ▸ Danh mục ▸ Bộ hao hụt</td><td>Có quyền xem định mức</td></tr>
<tr><td><strong>Báo cáo sản phẩm</strong></td><td>Sản xuất ▸ Báo cáo sản phẩm</td><td>Có quyền xem sản phẩm (hai tab đầu) hoặc xem định mức bán thành phẩm (tab <strong>Các mã cùng ruột</strong>)</td></tr>
<tr><td><strong>Nhật ký sản phẩm</strong></td><td>Sản xuất ▸ Sản phẩm ▸ Nhật ký sản phẩm</td><td>Có quyền xem lịch sử thay đổi của sản phẩm</td></tr>
</tbody>
</table>

<h2>Bốn điều phải nhớ</h2>
<ol>
<li><strong>Mở công thức là bị ghi lại.</strong> Trang bản định mức, trang so hai bản và phiếu in đều ghi lượt xem công thức. Đọc {ref(AI_XEM, "bài này")} và {ref(CR820_THOI_GIAN, "bài ghi thời gian xem")}.</li>
<li><strong>Chỉ bản Nháp sửa được.</strong> Bản đang <strong>Hiệu lực</strong> khóa hẳn, muốn đổi thì lập bản sửa, xem {ref(BAN_SUA, "bài lập bản sửa")}.</li>
<li><strong>Ô lượng hiểu <code>1.000</code> là một nghìn</strong>, số lẻ gõ dấu phẩy (<code>1,5</code>), xem {ref(GO_SO, "bài gõ số")}.</li>
<li><strong>Nhãn pháp lý của mã do máy tính từ giấy tờ</strong>, tự đổi khi giấy hết hạn hay được gia hạn. Xem {ref(PL_TAB, "bài tab Pháp lý")}.</li>
</ol>

<h2>Đọc theo việc bạn cần làm</h2>
<p><strong>Lập định mức:</strong> {ref(LAP_BAN, "lập bản mới và sửa nháp")} · {ref(GO_SO, "gõ số")} · {ref(BAN_SUA, "lập bản sửa, xóa nháp")}.</p>
<p><strong>Tra cứu định mức:</strong> {ref(DS_DM, "màn Định mức")} · {ref(DUNG_O_DAU, "tab Dùng trong sản phẩm")} · {ref(SO_BAN, "so hai bản")} · {ref(IN_PHIEU, "in phiếu")} · {ref(TINH_VT, "tính vật tư cần dùng")} · {ref(AI_XEM, "ai đã xem bản")}.</p>
<p><strong>Pháp lý:</strong> {ref(PL_TEN, "tên pháp lý, hồ sơ, giấy tờ")} · {ref(PL_HET_HAN, "giấy sắp hết hạn")} · {ref(PL_TAB, "tab Pháp lý và tab Tệp trên mã")} · {ref(NOI_PHEP, "nơi được phép")}.</p>
<p><strong>Danh sách mã:</strong> {ref(DS_SP, "lọc, thẻ điện thoại, Xuất Excel, Thêm sản phẩm, tồn kho và lô")} · {ref(ANH_SP, "ảnh sản phẩm")} · {ref(THUOC_TINH, "thuộc tính sản phẩm")} · {ref(TRA_TT, "tra theo thuộc tính")} · {ref(DON_VI_PL, "đơn vị tính, phân loại hàng, thương hiệu")} · {ref(LOI, "lỗi thường gặp")}.</p>
<p><strong>Soát mã còn thiếu gì:</strong> {ref(BAO_CAO, "báo cáo sản phẩm")}.</p>
<p><strong>Ai đã đổi gì:</strong> {ref(NHAT_KY_SP, "nhật ký sản phẩm")}.</p>
<p><strong>Nhà cung cấp:</strong> {ref(TRANG_NCC, "trang chi tiết nhà cung cấp")}.</p>""",
    "children": [
        {
            "title": LAP_BAN,
            "icon": "file-pen-line",
            "summary": "Lập bản nháp ở tab Định mức, sửa đầu phiếu và dòng thành phần, lưu, hai người cùng sửa",
            "content": f"""<h2>Lập bản định mức mới và sửa bản nháp</h2>
<p>Một bản định mức gồm <strong>đầu phiếu</strong> (làm ở đâu, cho mục đích gì, quy cách đóng gói, lượng gốc) và các <strong>dòng thành phần</strong>. Bản mới luôn bắt đầu ở trạng thái <strong>Nháp</strong>; chỉ khi người có quyền đổi trạng thái sang <strong>Hiệu lực</strong> ({ref(CR820_VONG_DOI, "bài vòng đời")}) thì bản mới được dùng.</p>

<h2>1. Lập bản mới</h2>
<ol>
<li>Vào <strong>Sản xuất ▸ Sản phẩm ▸ Sản phẩm &amp; Vật tư</strong>, bấm vào mã cần lập, mở tab <strong>Định mức</strong>.</li>
<li>Bấm <strong>Lập bản mới</strong> (nút chỉ có với người có quyền lập định mức). Hộp <strong>Lập bản mới</strong> hiện tên mã. Cũng lập được ngay ở màn <strong>Sản xuất ▸ Sản phẩm ▸ Định mức</strong>: bấm <strong>Lập bản mới</strong> rồi chọn <strong>Sản phẩm</strong> trong hộp.</li>
<li>Điền: <strong>Làm tại</strong> (để trống là <em>Làm trong nhà</em>, chọn một nơi gia công nếu giao cho họ), <strong>Mục đích</strong> (<strong>Nội bộ</strong> hoặc <strong>Thuế</strong>), <strong>Công ty</strong> (hiện khi chọn Thuế, bắt buộc: thiếu thì báo <em>Bản thuế phải chọn công ty</em>), <strong>Quy cách thùng</strong> (một thùng xếp mấy đơn vị thành phẩm, ví dụ <em>40 Chai / thùng</em>; chưa biết thì để trống; mã đã có bản khác thì bấm dòng <em>Dùng 40 như bản …</em> để lấy lại số cũ), <strong>Mã bản</strong> (trống thì hệ thống tự sinh).</li>
<li>Bấm <strong>Lập bản</strong>. Báo <em>Đã lập bản định mức nháp</em> và mở luôn trang của bản ở chế độ sửa.</li>
</ol>

<h2>2. Sửa đầu phiếu</h2>
<p>Ở trang bản <strong>Nháp</strong>, bấm <strong>Sửa</strong> nếu chưa ở chế độ sửa. Các ô đầu phiếu: <strong>Làm tại</strong>, <strong>Mục đích</strong>, <strong>Công ty</strong>, <strong>Quy cách thùng</strong>, <strong>Quy cách hộp</strong>, <strong>Lượng gốc</strong>, <strong>Đơn vị gốc</strong>, <strong>Tỷ trọng</strong>, <strong>Hiệu lực từ</strong>, <strong>Hiệu lực đến</strong>, <strong>Ghi chú</strong>. <strong>Lượng gốc</strong> là lượng thành phẩm mà cả bảng dòng bên dưới làm ra (ví dụ làm ra 1 Cái hay 100 Kg), phải lớn hơn 0.</p>
<p>Với bản là <strong>bản thay</strong> của một bản khác, ba ô <strong>Làm tại</strong>, <strong>Mục đích</strong>, <strong>Công ty</strong> bị khóa (bản thay phải cùng bộ với bản cũ).</p>

<h2>3. Thêm và sửa dòng thành phần</h2>
<p>Khung <strong>Dòng thành phần</strong> (ghi số dòng đang có trên tối đa 200) có nút <strong>Thêm dòng</strong>. Bản mới rỗng được điền sẵn năm dòng trống ứng với năm vai đầu; dòng nào để trống hết thì bị bỏ khi lưu.</p>
<table>
<thead><tr><th>Ô của dòng</th><th>Điền gì</th></tr></thead>
<tbody>
<tr><td><strong>Vai</strong></td><td>Thành phần này là gì: Bao bì chứa, Nắp, Nhãn, Thùng, Ruột, Nguyên liệu, Phụ gia, Phí... Chọn đúng vai để cảnh báo và tính giá hoạt động đúng.</td></tr>
<tr><td><strong>Mã thành phần</strong></td><td>Ô chọn có tìm kiếm: gõ mã hoặc tên rồi chọn trong danh sách; tìm tại máy chủ trên mọi loại mã.</td></tr>
<tr><td><strong>Mô tả (khi chưa có mã)</strong></td><td>Dòng chưa có mã thì ghi chữ mô tả. Mỗi dòng phải có mã thành phần <em>hoặc</em> mô tả.</td></tr>
<tr><td><strong>Ghim bản</strong>, <strong>Mã cùng ruột</strong></td><td>Ghim đúng một bản định mức của bán thành phẩm; hoặc báo dòng này cùng ruột với mã khác.</td></tr>
<tr><td><strong>Lượng cần</strong>, <strong>Đơn vị</strong>, <strong>Cách tính</strong></td><td>Lượng cần là số lượng thành phần này để làm ra một đơn vị thành phẩm. Dưới ô có ghi rõ tính cho cái gì: 1 với dòng chữ <em>Cái / Chai</em> nghĩa là mỗi chai cần 1 cái; <em>Cái / thùng</em> nghĩa là cả thùng mới cần 1 cái. Lượng gốc của bản khác 1 thì ghi kèm, ví dụ <em>Kg / 100 Kg</em>. Lượng cần phải lớn hơn 0 (riêng dòng không mã do nơi gia công lo thì được để trống). Cách tính: theo đơn vị đầu ra, theo một thùng hay theo một hộp.</td></tr>
<tr><td><strong>Hao hụt %</strong>, <strong>Tỷ trọng</strong></td><td>Hao hụt tối đa 100%. Tỷ trọng lớn hơn 0, dùng để đổi giữa thể tích và khối lượng.</td></tr>
<tr><td><strong>Bên lo</strong>, <strong>Ghi chú</strong></td><td>Ai chuẩn bị thành phần này; ghi chú của dòng.</td></tr>
</tbody>
</table>
<p>Mỗi dòng có nút <strong>Đưa dòng lên</strong>, <strong>Đưa dòng xuống</strong>, <strong>Mở chi tiết dòng</strong> (hộp <strong>Dòng N</strong> sửa mọi ô, có nút <strong>Xóa dòng</strong>) và <strong>Xóa dòng</strong>. Dòng có lỗi có dấu tam giác đỏ. Ở điện thoại mỗi dòng là một thẻ, chạm thẻ để mở hộp chi tiết dòng.</p>
<p>Cách gõ số (dấu chấm, dấu phẩy): {ref(GO_SO, "bài gõ số")}.</p>

<h2>4. Lưu</h2>
<p>Thanh lưu cho biết <em>Có thay đổi chưa lưu</em> hay <em>Chưa có thay đổi</em>. Các nút: <strong>Lưu</strong>, <strong>Hủy thay đổi</strong> (bỏ mọi thay đổi chưa lưu), <strong>Thoát chế độ sửa</strong>.</p>
<ul>
<li>Còn ô nhập sai thì thanh báo <em>Còn N ô nhập sai</em>, nút <strong>Lưu</strong> tắt, bấm <strong>Đến ô sai</strong> để nhảy tới ô cần sửa.</li>
<li>Lưu thành công báo <em>Đã lưu</em>. Không đổi gì thì không có gì để lưu.</li>
<li>Hệ thống lưu <strong>hai lượt</strong>: đầu phiếu rồi tới các dòng. Lượt hai lỗi thì báo <em>Đã lưu đầu phiếu, dòng chưa lưu</em> kèm hộp <strong>Chưa lưu được</strong> liệt kê từng lỗi; các dòng bạn đang gõ vẫn còn nguyên trên màn, sửa rồi bấm <strong>Lưu</strong> lại. Lỗi có số dòng (ví dụ <em>Dòng 3: lượng phải lớn hơn 0</em>) thì dòng đó được đánh dấu.</li>
<li>Chưa lưu mà rời trang, đóng tab, bấm quay lại thì hộp <strong>Rời trang khi chưa lưu</strong> hỏi lại: <strong>Ở lại</strong> hay <strong>Rời trang</strong>. Bấm <strong>Thoát chế độ sửa</strong> khi còn thay đổi chưa lưu cũng hỏi tương tự.</li>
</ul>

<h2>Nhãn phải cùng tên giữa các định mức</h2>
<p>Một mã có nhiều định mức thì dòng <strong>Nhãn</strong> của mọi bản phải cùng một tên. Bản nào thiếu nhãn hoặc ghi khác tên thì tab <strong>Định mức</strong> và trang bản hiện khung cảnh báo: mã bản, số dòng, tên đang ghi và tên đúng. Bấm <strong>Sửa</strong> ngay tại đó để vào sửa. Bản đã hết hiệu lực không tính.</p>
<h2>5. Hai người cùng sửa một nháp</h2>
<p>Người lưu sau sẽ <strong>không</strong> ghi đè lặng lẽ lên dòng của người trước. Hộp <strong>Nháp đã bị sửa</strong> hiện, nêu tên người sửa và giờ, kèm lời nhắn: dòng bạn đang gõ chưa được lưu và vẫn còn trên màn hình. Chọn:</p>
<ul>
<li><strong>Mở lại bản mới</strong>: tải bản vừa được người kia lưu (dòng bạn gõ dở sẽ mất, chép ra trước nếu cần).</li>
<li><strong>Giữ bản đang gõ</strong>: ở lại màn sửa với những gì bạn đang gõ để đối chiếu, chép sang bản mới.</li>
</ul>
<p>Bản chưa có chữ ký dòng (màn báo <em>Bản chưa có chữ ký dòng, hãy tải lại trang rồi sửa tiếp</em>) thì tải lại trang rồi sửa tiếp.</p>

<h2>6. Bản đã hiệu lực</h2>
<p>Bản <strong>Hiệu lực</strong> khóa hẳn. Bản <strong>Hết hiệu lực</strong> chỉ sửa được ghi chú qua nút <strong>Thao tác khác</strong> (ba chấm) ▸ <strong>Sửa ghi chú</strong>.</p>
<p>Lập bản sửa và xóa nháp: {ref(BAN_SUA, "bài tiếp theo")}. Lỗi khi lưu: {ref(LOI, "lỗi thường gặp")}.</p>""",
        },
        {
            "title": GO_SO,
            "icon": "hash",
            "summary": "Ô số nhận cả dấu phẩy lẫn dấu chấm; 2,5 và 2.5 đều là hai rưỡi, ô lượng hiểu 1.000 là một nghìn",
            "content": f"""<h2>Gõ số trong bảng định mức: dấu chấm và dấu phẩy</h2>
<p>Các ô số của định mức (<strong>Lượng cần</strong>, <strong>Tỷ trọng</strong>, <strong>Hao hụt %</strong>, <strong>Lượng gốc</strong>) hay cần số lẻ như 0,25 Kg nên nhận cả dấu phẩy lẫn dấu chấm.</p>
<table>
<thead><tr><th>Bạn gõ</th><th>Hệ thống hiểu</th></tr></thead>
<tbody>
<tr><td><code>2,5</code> hoặc <code>2.5</code></td><td>Hai phẩy năm.</td></tr>
<tr><td><code>1000</code></td><td>Một nghìn.</td></tr>
<tr><td><code>0.125</code></td><td>Không phẩy một hai lăm (bắt đầu bằng số 0 thì luôn là số lẻ).</td></tr>
<tr><td><code>1.000</code></td><td>Ô <strong>Lượng cần</strong>, <strong>Lượng gốc</strong>: <strong>một nghìn</strong>, dưới ô hiện dòng nhắc <em>Hiểu là 1000. Muốn số lẻ thì gõ 1,000</em>. Ô <strong>Tỷ trọng</strong>: dấu chấm luôn là số lẻ, <code>1.085</code> là một phẩy không tám lăm.</td></tr>
<tr><td>Để trống</td><td>Chưa có giá trị. <strong>Trống khác số 0</strong>: gõ <code>0</code> là số không thật.</td></tr>
</tbody>
</table>

<h2>Cách tránh nhầm</h2>
<ul>
<li>Số lẻ thì gõ <strong>dấu phẩy</strong>: <code>1,234</code>.</li>
<li>Đọc dòng nhắc vàng dưới ô khi gõ kiểu <code>1.000</code>: nó ghi rõ hệ thống đang hiểu là bao nhiêu.</li>
<li>Số lẻ có trần theo cột: <strong>Lượng cần</strong> tối đa 6 chữ số lẻ, <strong>Tỷ trọng</strong> và <strong>Lượng gốc</strong> 4, <strong>Hao hụt %</strong> 2. Gõ quá thì ô báo đỏ và nút <strong>Lưu</strong> tắt, bấm <strong>Đến ô sai</strong> trên thanh lưu để nhảy tới.</li>
</ul>
<p>Số ở bảng, thẻ và lịch sử hiển thị kiểu Việt Nam (dấu phẩy thập phân). Bài lập bản: {ref(LAP_BAN, "Lập bản định mức mới và sửa bản nháp")}.</p>""",
        },
        {
            "title": BAN_SUA,
            "icon": "files",
            "summary": "Đổi một bản đang hiệu lực bằng bản sửa; xóa bản nháp; xử lý khi đã có bản sửa",
            "content": f"""<h2>Lập bản sửa từ bản đang hiệu lực và xóa bản nháp</h2>
<p>Bản đang <strong>Hiệu lực</strong> không sửa được, kể cả ghi chú và ngày, ai cũng vậy. Muốn đổi thì <strong>lập bản sửa</strong> (bản sao để sửa), sửa xong thì người có quyền đổi trạng thái bản đó sang <strong>Hiệu lực</strong>.</p>

<h2>Lập bản sửa</h2>
<ol>
<li>Mở bản đang <strong>Hiệu lực</strong> cần đổi (tab <strong>Định mức</strong> của mã, hoặc từ màn <strong>Định mức</strong>).</li>
<li>Bấm <strong>Lập bản sửa</strong> (cần quyền lập định mức). Hệ thống chép bản này thành một bản mới trạng thái <strong>Nháp</strong> và mở ở chế độ sửa.</li>
<li>Sửa đầu phiếu và dòng như {ref(LAP_BAN, "bài lập bản")}. Ba ô <strong>Làm tại</strong>, <strong>Mục đích</strong>, <strong>Công ty</strong> bị khóa vì bản sửa phải cùng bộ với bản cũ.</li>
<li>Lưu xong, nhờ người có quyền bấm <strong>Đổi trạng thái</strong> ▸ <strong>Hiệu lực</strong>. Bạn không có quyền này thì không thấy nút.</li>
<li>Bản mới có hiệu lực thì bạn nhận chuông; bản cũ vẫn còn hiệu lực. Muốn dùng bản mới làm mặc định thì bấm tiếp <strong>Đặt mặc định</strong>. Xem {ref(CR820_VONG_DOI, "bài vòng đời")}.</li>
</ol>
<p>Đã có sẵn một bản sửa chưa lên hiệu lực thì bấm <strong>Lập bản sửa</strong> lần nữa <strong>mở lại bản sửa đó</strong>, không lập thêm; thông báo nêu người sửa lần cuối và giờ. Bản sửa đã lên hiệu lực rồi thì bấm lại ở bản cũ sẽ ra một bản nháp mới, không ghi <strong>Thay cho</strong> bản nào. Trước khi đổi trạng thái có thể bấm <strong>So với bản trước</strong> để soát từng dòng đổi gì, xem {ref(SO_BAN, "bài so hai bản")}.</p>

<h2>Nhân bản một định mức</h2>
<p>Muốn lập một định mức mới gần giống bản đã có thì bấm <strong>Nhân bản</strong> (cần quyền lập định mức) trên trang của bản, hoặc trong menu ba chấm ở cột <strong>Thao tác</strong>. Hệ thống chép đầu phiếu, các dòng và khoản hao hụt thành một bản <strong>Nháp</strong> mới rồi mở để bạn sửa. Nhân bản được từ bản ở mọi trạng thái.</p>
<p>Khác với <strong>Lập bản sửa</strong>: bản nhân bản không thay cho bản nào, nên đổi được <strong>Làm tại</strong>, <strong>Mục đích</strong>, <strong>Công ty</strong>. Bản gốc đã quá hạn thì bản mới để trống ngày hiệu lực.</p>

<h2>Xóa bản nháp</h2>
<ol>
<li>Ở tab <strong>Định mức</strong> của trang mã, bấm nút ba chấm ở cột <strong>Thao tác</strong> của bản đang <strong>Nháp</strong> ▸ <strong>Xóa nháp</strong> (cần quyền xóa định mức). Menu này còn có <strong>Sửa</strong>, <strong>Lập bản sửa</strong>, <strong>Nhân bản</strong>, <strong>Đổi sang Hiệu lực</strong>, <strong>Đặt mặc định</strong>, <strong>In phiếu</strong>, <strong>Xuất Excel</strong>, <strong>Đổi sang Hết hiệu lực</strong>, tùy trạng thái bản và quyền của bạn. Hoặc mở bản đó, bấm <strong>Thao tác khác</strong> (ba chấm) ▸ <strong>Xóa nháp</strong>.</li>
<li>Hộp <strong>Xóa bản nháp</strong> nhắc <em>Mọi dòng của bản này bị xóa theo</em>. Bấm <strong>Xóa</strong>.</li>
<li>Báo <em>Đã xóa bản nháp</em> và về tab <strong>Định mức</strong> của mã.</li>
</ol>
<p>Chỉ bản Nháp xóa được; bản Hiệu lực, Hết hiệu lực thì không. Bản không còn dùng nữa thì cho <strong>Hết hiệu lực</strong> thay vì xóa.</p>""",
        },
        {
            "title": DS_DM,
            "icon": "list-filter",
            "summary": "Danh sách mọi bản định mức: tìm theo mã, lọc trạng thái, làm tại, mục đích, bộ lọc nâng cao; xuất Excel",
            "content": f"""<h2>Màn Định mức: tìm, lọc và xuất Excel danh sách bản</h2>
<p>Màn <strong>Sản xuất ▸ Sản phẩm ▸ Định mức</strong> liệt kê <strong>mọi bản định mức của mọi mã</strong>, thay cho việc lọc tay trên sheet. Cần quyền xem định mức. Bấm một dòng để mở trang của bản.</p>

<h2>Đọc bảng</h2>
<p>Các cột: <strong>Mã định mức</strong>, <strong>Mã sản phẩm</strong>, <strong>Tên sản phẩm</strong>, <strong>Phiên bản</strong>, <strong>Trạng thái</strong>, <strong>Bản mặc định</strong>, <strong>Làm tại</strong>, <strong>Mục đích</strong>, <strong>Quy cách thùng</strong>, <strong>Số dòng</strong>, <strong>Dòng chưa có mã</strong>, <strong>Hiệu lực từ</strong>, <strong>Hiệu lực đến</strong>. Bấm tiêu đề cột để xếp (xếp tại máy chủ, cả nhiều trang). Nút <strong>Cột</strong> bật tắt cột, <strong>Làm mới</strong> tải lại.</p>

<h2>Tìm và lọc</h2>
<ul>
<li>Ô tìm <strong>Tìm mã định mức, mã sản phẩm…</strong>: gõ một phần mã.</li>
<li>Dải <strong>Trạng thái</strong>: ba nút <strong>Nháp</strong>, <strong>Hiệu lực</strong>, <strong>Hết hiệu lực</strong>, chọn được nhiều.</li>
<li>Bốn ô chọn: <strong>Làm tại</strong> (có <em>Làm trong nhà</em>; gõ để tìm nơi gia công), <strong>Mục đích</strong>, <strong>Bản mặc định</strong>, <strong>Thời hạn</strong> (đang trong hạn, còn tối đa 30 ngày, quá hạn, chưa tới ngày, không thời hạn). Ô Thời hạn chỉ xét ngày hiệu lực, không xét trạng thái; muốn chỉ bản đang hiệu lực thì bấm thêm nút <strong>Hiệu lực</strong>.</li>
<li>Nút <strong>Lọc thêm</strong> (kèm số bộ lọc đang bật) mở các bộ lọc nâng cao: <strong>Loại mã của sản phẩm</strong>, <strong>Có vật tư</strong> (bản có dùng mã vật tư đó; ở màn này cần quyền xem <em>Dùng trong sản phẩm</em>), <strong>Quy cách thùng</strong> (gõ đúng số mỗi thùng), <strong>Bộ hao hụt</strong>, <strong>Mã của các dòng</strong> (còn thiếu / đã đủ), <strong>Loại bản</strong> (bản thay cho bản khác / bản gốc), <strong>Hiệu lực trong khoảng</strong> (bản dùng được ít nhất một ngày trong khoảng), <strong>Cập nhật trong khoảng</strong>. Chân hộp ghi số bản khớp; mỗi bộ lọc đang bật hiện thành một thẻ cạnh nút, bấm thẻ là bỏ lọc đó. Trên điện thoại mọi ô lọc nằm trong nút phễu, thẻ của các bộ lọc đang bật xếp thành một dải vuốt ngang dưới hàng nút.</li>
<li>Bộ lọc nào đang bật thì đổi màu. Nút <strong>Xóa lọc</strong> bỏ hết. Bộ lọc nằm trên thanh địa chỉ nên gửi đường dẫn cho đồng nghiệp là họ thấy đúng bộ lọc.</li>
</ul>
<p>Ví dụ: muốn biết bản nào còn dòng chưa gắn mã, chọn <strong>Lọc thêm ▸ Mã của các dòng ▸ Còn thiếu</strong> rồi xếp theo cột <strong>Dòng chưa có mã</strong>.</p>

<h2>Xuất Excel</h2>
<p>Nút <strong>Xuất Excel</strong> ở thanh công cụ tải tệp đúng <strong>bộ lọc và thứ tự đang xem</strong>, tối đa 30.000 dòng (nhiều hơn thì hệ thống báo, hãy lọc hẹp lại). Nút chỉ hiện với người có quyền xem và xuất định mức; bấm đúp chỉ tải một lần; mỗi lần xuất ghi vào nhật ký xuất.</p>

<h2>Chọn hai bản để so</h2>
<p>Ở màn rộng, tick hai bản rồi bấm <strong>So hai bản</strong> trên thanh nổi: xem {ref(SO_BAN, "bài so hai bản")}.</p>

<h2>Trên điện thoại</h2>
<p>Danh sách hiện dạng <strong>thẻ</strong>: mã bản kèm huy hiệu <strong>Mặc định</strong> và trạng thái, tên và mã sản phẩm, rồi các nhãn nhỏ (số bản, số dòng, làm tại); bản có dòng chưa mã có nhãn vàng cảnh báo. Chạm thẻ để mở bản. Thanh công cụ gọn hơn (ô tìm, nút bộ lọc, nút sắp xếp), thẻ không có ô tick nên so hai bản làm bằng nút <strong>So với bản trước</strong> ở trang bản.</p>""",
        },
        {
            "title": DUNG_O_DAU,
            "icon": "route",
            "summary": "Tra một vật tư đang nằm trong những bản định mức nào; Tra tiếp lên mã cha; lọc và xem trên điện thoại",
            "content": f"""<h2>Tab Dùng trong sản phẩm: mã này nằm trong những định mức nào</h2>
<p>Muốn đổi mẫu nhãn, ngưng một vật tư, hay đổi nhà cung cấp một nguyên liệu, trước hết cần biết <strong>mã hàng nào đang dùng nó</strong>. Tab <strong>Dùng trong sản phẩm</strong> (trước ngày 19/12/2026 tên là <em>Thuộc định mức</em>) trả lời đúng câu đó.</p>
<p>Ví dụ: mở mã chai PET 500ml, tab liệt kê mọi thành phẩm đóng bằng chai này (Pro-tin 450ml, Kamycin 450ml...). Tab <strong>Định mức</strong> thì ngược lại: để làm ra mã này cần những gì.</p>

<h2>Mở tab</h2>
<ol>
<li>Vào <strong>Sản xuất ▸ Sản phẩm ▸ Sản phẩm &amp; Vật tư</strong>, bấm vào mã vật tư (nhãn, chai, nguyên liệu...).</li>
<li>Bấm tab <strong>Dùng trong sản phẩm</strong> (cần quyền xem định mức). Câu đầu tab ghi <em>Mã ... đang nằm trong các bản định mức đang hiệu lực</em>.</li>
</ol>
<p>Chưa có sản phẩm nào dùng mã (thường gặp ở thành phẩm) thì tab ghi <em>Chưa có sản phẩm nào đang dùng mã ...</em>, kèm nút <strong>Mở tab Định mức</strong> và nút <strong>Tìm cả bản nháp, bản cũ</strong>.</p>
<p>Tab <strong>không tải trước</strong>: chỉ khi bạn mở tab mới tra, vì mỗi lượt tra được tính là xem công thức ({ref(AI_XEM, "bài ghi lượt xem")}).</p>

<h2>Đọc bảng</h2>
<p>Mỗi dòng là một bản định mức có chứa mã: <strong>Mã sản phẩm</strong> và <strong>Tên sản phẩm</strong> (mã thành phẩm hay bán thành phẩm dùng vật tư này), <strong>Mã định mức</strong> (bấm để mở bản), <strong>Trạng thái</strong>, <strong>Vai trong định mức</strong>, <strong>Lượng cần</strong>, <strong>Đơn vị</strong>, <strong>Làm tại</strong>. Nút <strong>Cột</strong> bật thêm <strong>Phiên bản</strong>, <strong>Bản mặc định</strong>, <strong>Tính lượng theo</strong>, <strong>Bên cấp vật tư</strong>.</p>
<ul>
<li>Mặc định chỉ hiện <strong>bản đang hiệu lực</strong>: bỏ tick <strong>Chỉ bản đang hiệu lực</strong> để thấy cả bản nháp và bản cũ.</li>
<li>Tick <strong>Chỉ bản mặc định</strong> để chỉ giữ bản mà hệ thống chọn khi cần công thức; ô <strong>Làm tại: tất cả</strong> lọc theo nơi làm.</li>
</ul>

<h2>Tra tiếp lên mã cha</h2>
<p>Vật tư nằm trong một <strong>bán thành phẩm</strong> (ruột), mà ruột lại nằm trong thành phẩm. Bấm <strong>Tra tiếp</strong> ở cuối dòng để tra <em>mã sản phẩm của dòng đó</em> lại nằm trong những định mức nào, đi lên một tầng. Đường đã tra hiện ở dòng <strong>Đã tra:</strong> (bấm từng chặng để quay lại), tối đa 10 tầng, và nằm trên thanh địa chỉ nên gửi cho đồng nghiệp được. Mã đã có trong đường tra thì nút <strong>Tra tiếp</strong> tắt, tránh đi vòng.</p>

<h2>Trên điện thoại</h2>
<p>Mỗi bản là một thẻ, chân thẻ có mã định mức (bấm để mở) và nút <strong>Tra tiếp</strong>.</p>""",
        },
    ],
}

TREE["children"].extend([
        {
            "title": SO_BAN,
            "icon": "git-compare",
            "summary": "Chọn hai bản, xem dòng thêm, bỏ, đổi; đổi chiều; ẩn dòng giống; so với bản trước",
            "content": f"""<h2>So hai bản định mức trước khi duyệt</h2>
<p>Trước khi cho một bản lên hiệu lực, người duyệt cần thấy <strong>dòng nào thêm, dòng nào bỏ, ô nào đổi</strong> so với bản cũ. Trang so làm việc đó, thay cho việc đặt hai sheet cạnh nhau.</p>

<h2>Cách mở</h2>
<ul>
<li><strong>Từ màn Định mức</strong> (máy tính): tick đúng hai bản ở cột đầu của bảng, thanh nổi hiện <em>So ... (cũ) với ... (mới)</em> và nút <strong>So hai bản</strong>. Tick một bản thì thanh nhắc chọn thêm một bản; nút <strong>Bỏ chọn</strong> xóa lựa chọn.</li>
<li><strong>Từ trang một bản</strong>: bấm <strong>So với bản trước</strong> (chỉ hiện ở bản là bản thay của bản khác). Cách này dùng được cả trên điện thoại.</li>
</ul>
<p>Cần quyền xem định mức. Mở trang so cũng là xem công thức của <strong>cả hai bản</strong> nên được ghi lượt xem ({ref(AI_XEM, "bài ghi lượt xem")}).</p>

<h2>Đọc trang so</h2>
<ol>
<li>Đầu trang ghi rõ <strong>Bản cũ</strong> và <strong>Bản mới</strong> (mã, số bản, trạng thái, mã và tên sản phẩm). Hai bản phải khác nhau. Hai bản của hai mã sản phẩm khác nhau thì ghi <strong>Bản thứ nhất</strong>, <strong>Bản thứ hai</strong> kèm câu nhắc.</li>
<li>Khung tóm tắt, ví dụ <em>2 dòng thêm, 1 dòng bỏ, 3 dòng đổi, 10 dòng giữ nguyên</em>, kèm dòng <em>Ô đã đổi: lượng (2), hao hụt % (1)</em>. Hai bản giống hệt thì ghi <em>Hai bản giống hệt nhau, không có dòng nào khác</em>.</li>
<li>Nếu <strong>đầu phiếu</strong> khác nhau (nơi làm, thùng, tỷ trọng, ghi chú...) thì liệt kê ngay dưới tóm tắt.</li>
<li>Bảng dòng có cột <strong>Thay đổi</strong> với bốn nhãn: <strong>Thêm</strong> (dòng chỉ có ở bản mới, tô xanh), <strong>Bỏ</strong> (chỉ có ở bản cũ, tô đỏ), <strong>Đổi</strong> (có ở cả hai nhưng khác ô nào đó, tô vàng; ô đổi hiện giá trị cũ gạch ngang rồi giá trị mới) và <strong>Giống</strong>.</li>
</ol>
<p>Hai nút phía trên bảng: <strong>Đổi chiều</strong> (hoán đổi bản cũ và bản mới) và ô tick <strong>Ẩn dòng giống</strong> để chỉ còn những dòng có thay đổi.</p>
<p>Số được so theo giá trị, nên <code>1</code> và <code>1,000000</code> là một (không báo đổi). Ghi chú chỉ khác hoa hay thường vẫn được báo là đổi.</p>

<h2>Trên điện thoại</h2>
<p>Mỗi dòng là một thẻ, ô đổi hiện giá trị cũ rồi mới. Phía trên có khung tóm tắt như trên máy tính.</p>
<p>Duyệt xong thì sang {ref(CR820_VONG_DOI, "bài Lên hiệu lực")}.</p>""",
        },
        {
            "title": IN_PHIEU,
            "icon": "printer",
            "summary": "In phiếu định mức gửi nơi gia công: chọn tiêu đề, một tầng hay mọi tầng, cột hao hụt",
            "content": f"""<h2>In phiếu định mức</h2>
<p>Phiếu định mức là bản giấy gửi nơi gia công hay đưa xuống xưởng: liệt kê vai, mã, tên, lượng, đơn vị, hao hụt, bên lo và ghi chú của từng dòng. <strong>Phiếu không có giá.</strong></p>

<h2>Cách in</h2>
<ol>
<li>Mở trang của bản cần in. Bấm nút <strong>In</strong> (biểu tượng máy in; cần quyền in định mức).</li>
<li>Hộp <strong>In bản ...</strong> hiện ra. Điền:
<ul>
<li><strong>Tiêu đề phiếu</strong>: chữ in ở đầu phiếu.</li>
<li><strong>Phạm vi phiếu</strong>: <strong>Một tầng</strong> (chỉ các dòng của bản này) hoặc <strong>Mọi tầng</strong> (mở cả bán thành phẩm bên trong, tính theo số lượng cần làm; khi chọn thì hiện thêm ô <strong>Số lượng cần làm</strong>).</li>
<li>Ô tick <strong>In cột hao hụt</strong>.</li>
</ul></li>
<li>Bấm <strong>Mở bản in</strong>. Phiếu mở ở <strong>tab mới</strong>, không nằm trong khung ứng dụng; dùng chức năng in của trình duyệt để in hay lưu PDF.</li>
</ol>

<h2>Điều cần biết</h2>
<ul>
<li>Khổ A4 dọc; chọn <strong>Mọi tầng</strong> thì phiếu in ngang cho vừa bảng. Tiêu đề bảng lặp lại khi sang trang. Không dòng nào có ghi chú thì phiếu bỏ cột <strong>Ghi chú</strong>.</li>
<li>Câu nhắc cuối phiếu, ví dụ thiếu đơn vị tồn, ghi rõ mã thành phần nào khi in mọi tầng.</li>
<li>Dòng tên pháp lý trên phiếu chỉ hiện nếu người in có quyền xem tên pháp lý; không có thì dòng đó được ẩn.</li>
<li>Mở phiếu in cũng là xem công thức nên được ghi lượt xem, nhưng trên giấy không có dòng thông báo ({ref(AI_XEM, "bài ghi lượt xem")}).</li>
<li>Nút <strong>In</strong> không hiện nghĩa là tài khoản chưa có quyền in định mức, xem {ref(CR820_QUYEN, "bài quyền")}.</li>
</ul>""",
        },
        {
            "title": TINH_VT,
            "icon": "calculator",
            "summary": "Nhập số lượng sản xuất, xem lượng từng vật tư cần chuẩn bị; khai hao hụt thành phẩm và bộ hao hụt",
            "content": f"""<h2>Tính vật tư cần dùng cho một bản định mức</h2>
<p>Phần <strong>Tính vật tư</strong> ở trang một bản trả lời: <em>muốn làm bao nhiêu thành phẩm thì cần chuẩn bị bao nhiêu từng thứ</em>.</p>

<h2>Các bước</h2>
<ol>
<li>Mở bản định mức, bấm <strong>Tính vật tư</strong> ở thanh phân đoạn (chỉ có khi bản có dòng thành phần).</li>
<li>Mở ra là đã tính sẵn cho 500. Gõ <strong>Số lượng sản xuất</strong> khác hoặc bấm số chọn nhanh (100, 500, 1.000, 5.000), kết quả tự đổi.</li>
<li>Xem bảng <strong>Vật tư</strong>, cột <strong>Phải cấp</strong> là số phải lấy.</li>
</ol>

<h2>Đọc bảng Vật tư</h2>
<p>Bảng hiện mỗi loại hàng một dòng. <strong>Phải cấp</strong> tính cho số lượng sản xuất cộng số phải làm bù ở khối <strong>Hao hụt thành phẩm</strong>, rồi cộng phần hao theo <strong>Hao hụt %</strong> của từng dòng.</p>
<p>Ví dụ làm 500 chai, vỏ chai hao 2%, đóng thùng 20 chai. Có hai khoản: 20 cố định mỗi đợt và 1 mỗi thùng. Phải làm bù 45 chai (20 và 25 thùng) nên tính vật tư cho 545 chai. Vỏ chai cần 545, hao 2% nữa, phải cấp 556.</p>
<ul>
<li>Bấm vào dòng để xem từng vật tư bên trong, dưới số lượng ghi rõ phần hao, ví dụ <em>hao 11</em>.</li>
<li>Tick <strong>Mở nguyên liệu trong ruột</strong> để xem cả nguyên liệu của ruột.</li>
<li>Việc tính <strong>không ghi gì</strong> vào định mức, nhưng được tính là xem công thức ({ref(AI_XEM, "bài ghi lượt xem")}).</li>
<li>Tệp <strong>Xuất Excel</strong> cùng số với màn hình. Đơn hàng sản xuất và kho không gồm phần làm bù.</li>
</ul>

<h2>Khai hao hụt thành phẩm</h2>
<p>Mỗi khoản là số sản phẩm làm xong bị hư, phải làm bù. Hư riêng một vật tư (ví dụ nhãn bị rách) thì nhập ở cột <strong>Hao hụt %</strong> của dòng đó, không khai ở đây.</p>
<ol>
<li>Bấm <strong>Chọn bộ hao hụt</strong> rồi chọn một bộ, mọi khoản trong bộ được thêm vào định mức. Khoản đã có tên ở đây thì bỏ qua và có báo. Chọn nhầm thì bấm <strong>Hoàn tác</strong>.</li>
<li>Khoản chỉ định mức này có thì bấm <strong>Thêm khoản</strong>, gõ tên, gõ số lượng, chọn cách tính rồi Enter.</li>
<li>Cần đổi thì sửa thẳng trong bảng, rời ô là lưu và tính lại. Nút ba chấm cuối dòng có <strong>Nhân bản</strong> và <strong>Xóa</strong>, xóa nhầm thì bấm <strong>Hoàn tác</strong>.</li>
</ol>
<table>
<thead><tr><th>Cách tính</th><th>Số phải làm bù</th></tr></thead>
<tbody>
<tr><td><strong>Cố định mỗi đợt</strong></td><td>Đúng số lượng đó, làm 500 hay 5.000 cũng vậy</td></tr>
<tr><td><strong>% số lượng sản xuất</strong></td><td>Phần trăm của số thành phẩm cần làm, từ 0 đến 100. Ví dụ 2% của 500 chai là 10 chai</td></tr>
<tr><td><strong>Mỗi Chai</strong> (theo đơn vị của định mức)</td><td>Số lượng nhân số thành phẩm cần làm</td></tr>
<tr><td><strong>Mỗi hộp</strong>, <strong>Mỗi thùng</strong></td><td>Số lượng nhân số hộp hoặc số thùng, lẻ thì tính tròn thêm một. Chỉ có khi định mức đã khai quy cách đóng gói</td></tr>
</tbody>
</table>
<ul>
<li>Dưới bảng có dòng tổng, ví dụ <em>Làm thêm 45 Chai, tính vật tư cho 545 Chai</em>.</li>
<li>Mọi cách tính đều dựa trên số lượng sản xuất đã gõ, không tính chồng lên phần làm bù. Tổng lẻ thì làm tròn lên một lần.</li>
<li>Khoản chỉ thuộc về định mức đang mở. Mỗi định mức không có hai khoản trùng tên.</li>
<li><strong>Chép từ định mức khác</strong> thêm những khoản ở đây chưa có. Lập bản sửa thì các khoản đi theo sang bản mới.</li>
<li>Dòng báo <em>Chưa khai quy cách nên chưa tính</em> thì khai quy cách thùng, hộp ở định mức hoặc đổi cách tính.</li>
<li>Khoản khai ở định mức của ruột không cộng sang. Khoản hao hụt chỉ dùng để tính vật tư nên bản <strong>Nháp</strong> và bản đang <strong>Hiệu lực</strong> đều thêm, sửa, xóa được; bản <strong>Hết hiệu lực</strong> thì chỉ xem.</li>
</ul>

<h2>Trang Bộ hao hụt</h2>
<p>Mở ở <strong>Sản xuất ▸ Danh mục ▸ Bộ hao hụt</strong>. Mỗi bộ chứa các khoản hay đi cùng nhau, ví dụ bộ <em>Đóng chai</em> gồm hư khi chiết, hư khi xếp thùng. Có sẵn bộ trống <em>Hao hụt thành phẩm</em> để điền, không dùng thì xóa.</p>
<ol>
<li>Bấm <strong>Thêm bộ</strong>, đặt tên, trang của bộ mở ra.</li>
<li>Ở tab <strong>Khoản hao hụt</strong> bấm <strong>Thêm khoản</strong>, điền như trong định mức. Sửa thẳng trong bảng, rời ô là lưu.</li>
<li>Bấm ngôi sao cạnh tên thì bộ đứng đầu khi chọn, cả công ty cùng thấy.</li>
</ol>
<ul>
<li>Cột <strong>Định mức đang dùng</strong> cho biết bao nhiêu định mức còn khoản lấy từ bộ. Bấm vào số để xem danh sách.</li>
<li>Nút ba chấm có <strong>Sửa tên</strong>, <strong>Nhân bản</strong>, <strong>Xóa</strong>.</li>
<li>Sửa hay xóa bộ không đổi các định mức đã có.</li>
</ul>""",
        },
        {
            "title": AI_XEM,
            "icon": "eye",
            "summary": "Dòng thông báo khi mở công thức; khối Ai đã xem bản này dành cho người có quyền duyệt; cách đọc số đo",
            "content": f"""<h2>Ai đã xem bản định mức này và dòng ghi nhận lượt xem công thức</h2>
<p>Công thức định mức là bí mật của công ty, nên hệ thống ghi lại ai mở công thức. Bài này nói hai chỗ bạn sẽ thấy trên màn. Nội dung đầy đủ về cách ghi, thời gian giữ, công tắc tắt bật nằm ở {ref(CR820_THOI_GIAN, "bài Hệ thống ghi thời gian bạn xem công thức định mức")}.</p>

<h2>1. Dòng ghi nhận lượt xem (ai cũng thấy)</h2>
<p>Khi bạn mở một bản có bán thành phẩm, nguyên liệu hoặc phụ gia, dưới đầu phiếu hiện dòng <em>Lượt xem công thức của bạn được ghi lại (giờ mở, thời gian xem)</em>. Bấm <strong>Chi tiết</strong> để đọc lời giải thích đầy đủ, <strong>Thu gọn</strong> để đóng. Dòng này hiện ở trang bản và ở tab <strong>Định mức</strong> của mã. Không có dòng này nghĩa là bản không có công thức nhạy cảm hoặc công tắc ghi đang tắt.</p>
<p>Hệ thống không ghi bạn xem dòng nào, không chụp màn hình, không ghi nội dung bạn gõ. Số liệu không dùng để chấm năng suất.</p>

<h2>2. Khối Ai đã xem bản này (chỉ người có quyền duyệt định mức)</h2>
<p>Ở trang bản, người có quyền duyệt định mức thấy thêm khối gập <strong>Ai đã xem bản này</strong> (trên thanh phân đoạn là <strong>Ai đã xem</strong>). Bấm tên khối để mở; chưa mở thì hệ thống chưa tải số liệu.</p>
<ul>
<li>Ô <strong>Kỳ thống kê</strong>: <strong>30 ngày gần nhất</strong>, <strong>90 ngày gần nhất</strong> hoặc <strong>365 ngày gần nhất</strong>; nút tải lại bên cạnh.</li>
<li>Bốn ô tóm tắt: <strong>Số lượt xem</strong>, <strong>Số người xem</strong>, <strong>Tổng thời gian xem (ước tính)</strong>, <strong>Lần xem gần nhất</strong>.</li>
<li>Danh sách theo người: số lượt, khoảng thời gian, lần xem cuối, và <em>N lượt không đo được</em> nếu có. Bấm <strong>Chi tiết đo</strong> để xem bốn số kỹ thuật: <strong>Máy chủ ghi nhận</strong> (số duy nhất do máy chủ tự thấy), <strong>Đang mở màn</strong>, <strong>Thao tác thật</strong>, <strong>Phiên dài nhất</strong> (ba số này do trình duyệt khai).</li>
<li>Chưa ai xem thì ghi <em>Chưa có ai xem bản này trong N ngày gần nhất</em>. Thấy <em>Bạn không có quyền xem số liệu của bản này</em> nghĩa là bản ngoài phạm vi duyệt của bạn.</li>
</ul>
<p><strong>Số liệu tham khảo, không phải bằng chứng.</strong> Số đo là cận trên của thời gian hoạt động, 0 phút không có nghĩa là không đọc, và lượt không đo được thường do nhìn qua vai, chụp màn hình hay chép tay. Dùng để hỏi lại người xem, không dùng một mình để kết luận hay xử lý ai.</p>

<h2>3. Trong lịch sử thay đổi</h2>
<p>Mỗi lần mở công thức còn để lại một dòng <em>Xem công thức</em> trong tab <strong>Lịch sử thay đổi</strong>, ẩn sẵn: bật công tắc <strong>Hiện lượt xem công thức</strong> để thấy. Xem {ref(CR820_LICH_SU, "bài lịch sử")}. Màn Giá nguyên vật liệu đọc định mức chung nhưng <strong>không</strong> ghi lượt xem công thức.</p>""",
        },
        {
            "title": PL_TEN,
            "icon": "scale",
            "summary": "Màn Tên pháp lý: thêm tên, hồ sơ, bên, phạm vi, giấy tờ, bản quét, gia hạn, ngưng và xóa",
            "content": f"""<h2>Tên pháp lý: hồ sơ, giấy tờ và gia hạn</h2>
<p>Mỗi mã sản phẩm gắn với một <strong>tên pháp lý</strong> (tên theo hồ sơ công bố). Mỗi tên có một hay nhiều <strong>hồ sơ</strong>; mỗi hồ sơ có <strong>các bên</strong>, <strong>phạm vi áp dụng</strong> và <strong>giấy tờ</strong> (có hạn). Màn này thay cho sheet pháp lý sản phẩm.</p>

<h2>1. Danh sách tên</h2>
<p>Vào <strong>Sản xuất ▸ Pháp lý ▸ Tên pháp lý</strong> (cần quyền xem tên pháp lý). Tab <strong>Tên pháp lý</strong> có các cột <strong>Tên pháp lý</strong> (mã ở dòng nhỏ bên dưới), <strong>Loại</strong>, <strong>Hoạt chất</strong>, <strong>Hồ sơ</strong>, <strong>Mã đang gắn</strong>, <strong>Trạng thái</strong>. Tìm bằng ô <strong>Tìm mã, tên, hoạt chất…</strong>; lọc <strong>Loại tên</strong> và <strong>Đang dùng</strong>; bấm tiêu đề cột để xếp. Nút <strong>Xuất Excel</strong> tải đúng bộ lọc đang xem. Bấm một dòng để mở trang của tên. Trên điện thoại, danh sách hiện dạng <strong>thẻ</strong>; các ô lọc nằm sau nút hình phễu, <strong>Xuất Excel</strong> là nút mũi tên tải xuống cạnh nút tải lại.</p>
<p>Thêm tên: bấm <strong>Thêm tên</strong> (cần quyền tạo). Hộp <strong>Thêm tên pháp lý</strong>: <strong>Tên pháp lý</strong> (bắt buộc), <strong>Mã</strong> (trống thì tự sinh), <strong>Loại</strong>, <strong>Hoạt chất</strong>, <strong>Ghi chú</strong>, rồi <strong>Tạo tên</strong>. Hồ sơ và giấy tờ thêm ở trang của tên sau khi tạo.</p>
<p><strong>Mỗi pháp lý chỉ có một hồ sơ.</strong> Cùng một tên mà nhiều công ty được dùng thì mỗi công ty là một pháp lý riêng: tên giống nhau, mã khác nhau, phân biệt bằng cột <strong>Bên được dùng tên</strong>. Tên trùng chỉ thêm được khi pháp lý cùng tên đã có hồ sơ.</p>

<h3>Tìm theo hồ sơ</h3>
<p>Ở ô chọn cách xem đầu danh sách, chọn <strong>Theo hồ sơ</strong> để hiện mỗi hồ sơ một dòng, dùng khi cần tìm theo tình trạng giấy, theo bên cho dùng tên hay theo công ty nhận hóa đơn. Bấm một dòng để mở trang của tên, cuộn sẵn tới đúng hồ sơ.</p>
<ul>
<li>Ba ô luôn hiện: <strong>Tình trạng hạn</strong>, <strong>Loại</strong>, <strong>Hiện trạng</strong>. Bấm <strong>Thêm bộ lọc</strong> để có thêm <strong>Hình thức sở hữu</strong>, <strong>Nguồn hàng</strong>, <strong>Vai của bên</strong>, <strong>Tên bên</strong>, <strong>Thương hiệu</strong>, <strong>Công ty trong phạm vi</strong>, <strong>Nơi gia công</strong>, <strong>Công ty nhận hóa đơn</strong>.</li>
<li>Lọc theo thương hiệu, công ty hay nơi gia công chỉ ra hồ sơ <strong>ghi đích danh</strong> thương hiệu, công ty, nơi đó. Hồ sơ áp cho mọi mã không hiện, dù vẫn dùng được cho nơi đó.</li>
<li>Các cột <strong>Hoạt chất</strong>, <strong>Hình thức sở hữu</strong>, <strong>Nguồn hàng</strong>, <strong>Công ty nhận hóa đơn</strong> ẩn sẵn, bật ở nút <strong>Cột</strong>.</li>
<li>Nút <strong>Xuất Excel</strong> xuất theo tab đang xem, tối đa 5.000 dòng.</li>
<li>Không có quyền xem sản phẩm hoặc công ty thì ô lọc thương hiệu hoặc công ty không hiện.</li>
</ul>

<h2>2. Trang một tên</h2>
<p>Đầu trang: nút <strong>Sửa</strong>, <strong>Ngưng</strong> / <strong>Dùng lại</strong>, <strong>Xóa</strong> (mỗi nút theo quyền sửa hoặc xóa). Trên điện thoại ba nút này nằm trong menu ba chấm cạnh tên. Đổi tên sẽ đổi luôn chữ tên pháp lý của mọi mã đang gắn. Ngưng thì tên không còn xuất hiện trong ô chọn tên mới nhưng mã đang gắn vẫn giữ. Xóa kéo theo mọi hồ sơ và giấy tờ (kèm bản quét), không hoàn tác được; tên còn mã đang gắn thì hệ thống không cho xóa.</p>
<p>Ba tab: <strong>Hồ sơ</strong>, <strong>Mã đang gắn</strong> (bảng mã, nút <strong>Gắn thêm mã</strong>: gõ từ 2 ký tự để tìm, chọn nhiều mã rồi bấm <strong>Gắn N mã</strong>; mã đang có pháp lý khác thì giữ nguyên, chỉ thêm pháp lý này), <strong>Lịch sử</strong>.</p>

<h2>3. Hồ sơ, bên, phạm vi</h2>
<ol>
<li>Tab <strong>Hồ sơ</strong>, bấm <strong>Thêm hồ sơ</strong> (cần quyền tạo; nút chỉ hiện khi pháp lý chưa có hồ sơ). Hộp có: <strong>Tình trạng kinh doanh</strong>, <strong>Hình thức sở hữu</strong>, <strong>Nguồn hàng</strong> (<em>Tự cấu thành</em>: mình lập định mức, đưa vật tư cho nơi gia công làm; <em>Mua thành phẩm</em>: mua trọn gói), <strong>Công ty nhận hóa đơn</strong>, <strong>Thư mục hồ sơ gốc</strong> (phải bắt đầu bằng http:// hoặc https://).</li>
<li>Thẻ hồ sơ có nút <strong>Sửa hồ sơ</strong> (trên điện thoại nằm ở phần <strong>Nguồn hàng, hóa đơn</strong>) và ba phần, mỗi phần một nội dung:
<ul>
<li><strong>Quyền dùng tên pháp lý</strong>: hình thức sở hữu, bên được dùng tên, bên cho dùng tên, bên đứng tên đăng ký (cho dùng tên và đứng tên là một công ty thì gộp một dòng). Bấm <strong>Sửa</strong> để ghi. Mỗi bên chọn vai rồi điền một ô <strong>Công ty, đơn vị</strong>: chọn công ty của mình, chọn nơi gia công, hoặc gõ tên rồi bấm <strong>Ghi tên</strong> khi không có trong danh sách. Bỏ một dòng là xóa bên đó.</li>
<li><strong>Phạm vi sử dụng</strong>: chưa ghi gì thì hiện <em>Mọi mã mang tên này</em>. Bấm <strong>Sửa</strong> để chỉ cho dùng với những thương hiệu, công ty, nơi gia công hoặc mã được ghi. Người chưa có quyền xem nơi gia công được phép thì thấy câu <em>Có giới hạn nơi gia công, bạn không có quyền xem</em> thay cho tên các nơi.</li>
<li><strong>Nguồn hàng, hóa đơn</strong>: nguồn hàng, công ty nhận hóa đơn, thư mục hồ sơ gốc. Mục còn trống gom ở dòng <em>Chưa ghi</em>.</li>
</ul>
Bên dưới là bảng <strong>Giấy tờ</strong>. Nhãn <em>Giấy tờ: hết hạn</em> ở đầu thẻ nói về giấy, nhãn <em>Đang kinh doanh</em> nói về việc còn bán tên này hay không.</li>
</ol>

<h2>4. Giấy tờ và bản quét</h2>
<p>Trong khối <strong>Giấy tờ</strong> bấm <strong>Thêm giấy</strong>. Các ô: <strong>Loại giấy</strong>, <strong>Số giấy</strong>, <strong>Ngày cấp</strong>, <strong>Hiệu lực từ</strong>, <strong>Hiệu lực đến</strong> (không được trước ngày cấp hay ngày bắt đầu), <strong>Vô hạn</strong> (giấy không có ngày hết hạn), <strong>Đang gia hạn</strong> (hết hạn nhưng đã nộp hồ sơ gia hạn) kèm <strong>Ghi chú gia hạn</strong>, <strong>Nơi gia công liên quan</strong>, <strong>Ghi chú</strong>. Giấy vừa thêm tự mở ngăn <strong>Bản quét</strong> để tải ảnh hay PDF lên; bản quét tải qua đường riêng tư, không lộ địa chỉ kho.</p>
<p>Menu ba chấm ở cuối dòng giấy: <strong>Bản quét</strong>, <strong>Sửa</strong>, <strong>Gia hạn</strong>, ngưng hoặc dùng lại, xóa. Khi hồ sơ có giấy đã ngưng sẽ có ô <strong>Hiện giấy đã ngưng</strong>, bật để thấy cả những giấy đó. Giấy ngưng thì không còn tính vào tình trạng hạn và không được nhắc hạn (bản quét vẫn giữ).</p>

<h2>5. Gia hạn giấy (hai bước)</h2>
<ol>
<li>Ở dòng giấy cũ, chọn <strong>Gia hạn</strong>. Hộp <strong>Gia hạn giấy</strong> hiện thông tin giấy cũ; điền thông tin <strong>giấy mới</strong> (số giấy, ngày hiệu lực mới...).</li>
<li>Bấm <strong>Lưu giấy mới, ngưng giấy cũ</strong>. Cùng một lúc giấy mới được tạo và giấy cũ chuyển sang <strong>Ngưng</strong>. Báo <em>Đã gia hạn: giấy mới đã lưu, giấy cũ đã ngưng</em>.</li>
<li>Hộp <strong>Bản quét của giấy mới</strong> hiện ra: tải bản quét ngay, hoặc để sau ở nút <strong>Bản quét</strong> trên dòng giấy. Bản quét của giấy cũ vẫn ở giấy cũ.</li>
</ol>
<p>Gia hạn cần cả quyền tạo lẫn quyền sửa (vì giấy cũ bị ngưng); thiếu quyền sửa thì menu ghi <em>Gia hạn (cần thêm quyền sửa vì giấy cũ sẽ ngưng)</em>.</p>
<p>Theo dõi giấy sắp hết hạn: {ref(PL_HET_HAN, "bài tiếp theo")}. Xem pháp lý ngay trên trang mã: {ref(PL_TAB, "bài tab Pháp lý")}.</p>""",
        },
        {
            "title": PL_HET_HAN,
            "icon": "hourglass",
            "summary": "Cách xem Giấy sắp hết hạn: lọc theo số ngày, tình trạng, loại giấy, nơi gia công, thương hiệu; bấm dòng mở hồ sơ",
            "content": f"""<h2>Giấy pháp lý sắp hết hạn</h2>
<p>Cách xem <strong>Giấy sắp hết hạn</strong> của màn <strong>Tên pháp lý</strong> liệt kê mọi giấy tờ cần chú ý, thay cho cột cảnh báo bằng công thức của sheet cũ. Hạn do máy tính, bạn không phải tự tính.</p>

<h2>Cách dùng</h2>
<ol>
<li>Vào <strong>Sản xuất ▸ Pháp lý ▸ Tên pháp lý</strong>, ở ô chọn cách xem đầu danh sách chọn <strong>Giấy sắp hết hạn</strong>.</li>
<li>Chọn <strong>Trong số ngày</strong>: <strong>Theo cấu hình hệ thống</strong> (mặc định) hay <strong>Trong N ngày</strong>.</li>
<li>Chọn <strong>Loại giấy</strong> (hoặc <strong>Mọi loại giấy</strong>). Bật <strong>Chỉ hồ sơ đang kinh doanh</strong> để bỏ hồ sơ không còn kinh doanh.</li>
<li>Dải <strong>Tình trạng</strong> chọn nhiều: <strong>Sắp hết hạn</strong>, <strong>Hết hạn</strong>, <strong>Đang gia hạn</strong>, <strong>Thiếu ngày</strong>. Không chọn nhãn nào thì mặc định hiện sắp hết hạn, đang gia hạn và hết hạn.</li>
<li>Thu hẹp thêm bằng ô tìm (tên pháp lý, hoạt chất, số giấy), ô <strong>Nơi gia công</strong> và ô <strong>Thương hiệu</strong>. Hai ô này chỉ ra giấy của hồ sơ ghi đích danh nơi hoặc thương hiệu đó; ô <strong>Nơi gia công</strong> còn ra giấy ghi nơi đó ngay trên giấy.</li>
</ol>
<p>Các cột: <strong>Tên pháp lý / hồ sơ</strong>, <strong>Loại giấy</strong>, <strong>Số giấy</strong>, <strong>Ngày hết hạn</strong> (dòng dưới là số ngày còn lại hoặc đã quá), <strong>Tình trạng</strong> (dòng dưới là ghi chú gia hạn nếu có), <strong>Mã bị ảnh hưởng</strong> (số mã đang dùng tên này). <strong>Bấm một dòng</strong> để mở đúng hồ sơ trong trang của tên, giấy đó được tô nổi. Bảng phân trang tại máy chủ.</p>
<p>Màn <strong>Hạn giấy tờ nơi gia công</strong> trong cùng menu là màn khác (giấy phép của nơi gia công), không bị đổi.</p>
<p>Cách ghi gia hạn: {ref(PL_TEN, "bài Tên pháp lý")}.</p>""",
        },
        {
            "title": PL_TAB,
            "icon": "shield-check",
            "summary": "Gắn một hay nhiều pháp lý cho mã, xem tình trạng từng pháp lý; tab Tệp đính kèm",
            "content": f"""<h2>Tab Pháp lý và tab Tệp đính kèm trên trang mã</h2>
<p>Ở trang chi tiết một mã (<strong>Sản xuất ▸ Sản phẩm ▸ Sản phẩm &amp; Vật tư</strong>, bấm vào mã) có hai phần liên quan đến giấy tờ, là hai thẻ trong tab <strong>Thông tin</strong>. Thẻ gập sẵn, bấm tên thẻ để mở.</p>

<h2>1. Thẻ Pháp lý</h2>
<p>Cần quyền xem tên pháp lý. Thẻ là bảng các pháp lý đang gắn, mỗi cái một dòng với tình trạng riêng. Thẻ chỉ nhắc, không chặn việc nào.</p>
<table>
<thead><tr><th>Loại hàng</th><th>Thẻ hiện gì</th></tr></thead>
<tbody>
<tr><td>Thành phẩm</td><td>Bảng pháp lý. Chưa gắn thì nhắc <em>Chưa gắn tên pháp lý, cần bổ sung</em></td></tr>
<tr><td>Nhãn, hộp, tem, túi, bao, NDT</td><td>Bảng pháp lý của tên in trên đó. Không in tên nào thì bỏ qua</td></tr>
<tr><td>Bán thành phẩm (ruột)</td><td>Bảng pháp lý của tên mà ruột làm theo</td></tr>
<tr><td>Nắp, chai, thùng, can… không in tên; nguyên liệu; phí, dịch vụ</td><td>Không cần tên pháp lý nên <strong>thẻ được ẩn</strong>. Mã đã lỡ gắn tên thì thẻ vẫn hiện để xem và gỡ</td></tr>
<tr><td>Chưa phân loại</td><td>Thẻ hiện như thường</td></tr>
</tbody>
</table>
<ul>
<li><strong>Pháp lý đang gắn</strong>: một mã gắn được <strong>nhiều pháp lý</strong>, con số trong ngoặc là số pháp lý. Bấm <strong>Thêm pháp lý</strong> (cần quyền sửa tên pháp lý), chọn một hay nhiều cái rồi bấm <strong>Thêm</strong>. Gõ tên chưa có thì bấm <strong>Tạo nhanh</strong> ngay dưới ô chọn (cần quyền tạo tên pháp lý): hệ thống tạo pháp lý, gắn vào mã rồi mở trang pháp lý đó để nhập hồ sơ, giấy tờ. Trong ô chọn, dòng nhỏ dưới tên ghi bên được dùng tên. Nút ba chấm ở cột <strong>Thao tác</strong> ▸ <strong>Bỏ khỏi mã</strong> hỏi lại rồi gỡ riêng pháp lý đó. Bỏ cái cuối cùng thì chữ tên pháp lý cũ vẫn giữ trên mã.</li>
<li><strong>Bảng pháp lý</strong>: mỗi pháp lý một dòng, gồm <strong>Tên pháp lý</strong>, <strong>Bên được dùng tên</strong>, <strong>Giấy tờ</strong> (loại, số, ngày hết hạn của từng giấy), <strong>Tình trạng</strong>. Bấm dòng để mở trang của pháp lý. Trên bảng có ô tìm (tên, bên được dùng tên, số giấy) và ba ô lọc <strong>Tình trạng</strong>, <strong>Loại giấy</strong>, <strong>Bên được dùng tên</strong>. Pháp lý có giấy tờ tốt nhất đứng đầu.</li>
<li>Cột <strong>Giấy tờ</strong> chỉ hiện giấy cần để ý nhất (hết hạn hoặc sắp hết hạn trước). Pháp lý có nhiều giấy thì bấm <strong>Xem cả N giấy</strong> để xem đủ. Hơn 10 pháp lý thì bảng chia trang; bảng <strong>Giấy tờ</strong> ở trang pháp lý cũng vậy, chọn được số dòng mỗi trang.</li>
<li>Dòng ghi <em>Không dùng cho mã này</em>: cột <strong>Giấy tờ</strong> nói pháp lý đó dành cho ai, ví dụ <em>Chỉ dùng cho mã A</em>. Giấy dùng chung được thì mở pháp lý, thêm mã vào phần <strong>Phạm vi sử dụng</strong>; không thì bấm <strong>Thêm pháp lý</strong> khác.</li>
<li>Dòng ghi <em>Chưa có hồ sơ</em>: bấm nút ba chấm trên dòng ▸ <strong>Thêm hồ sơ</strong>. <em>Hồ sơ đang ngưng</em>: mở pháp lý để dùng lại.</li>
</ul>

<h2>2. Nhãn Pháp lý ở danh sách mã</h2>
<p>Cột <strong>Pháp lý</strong> ở danh sách mã do máy tính từ giấy tờ, tự đổi khi giấy hết hạn hoặc được gia hạn. Mã gắn nhiều pháp lý thì máy lấy cái có giấy tờ tốt nhất: chỉ cần một cái còn hạn là mã báo còn hạn. Muốn biết cái nào hết hạn thì mở thẻ <strong>Pháp lý</strong> của mã.</p>
<p>Bộ lọc <strong>Trạng thái pháp lý (người phụ trách đặt)</strong> lọc theo dấu đặt tay từ trước 29/12/2026. Ô đặt dấu tay đã bỏ khỏi trang mã nên dấu này không đổi nữa.</p>

<h2>3. Thẻ Tệp đính kèm</h2>
<p>Có hai phần: <strong>Tệp thiết kế (file in, bản duyệt mẫu)</strong> và <strong>Tệp chứng nhận</strong>. Ai xem được mã thì xem và tải được tệp; tải lên và xóa tệp cần quyền sửa sản phẩm. Tệp được lưu theo mã, không lẫn sang mã khác. Khi tải lên, loại <strong>Tệp thiết kế</strong> hoặc <strong>Tệp chứng nhận</strong> đã chọn sẵn theo từng phần; cần loại khác thì đổi ở ô chọn loại.</p>
<p>Quản lý tên pháp lý ở màn riêng: {ref(PL_TEN, "bài Tên pháp lý")}. Ai thấy phần nào: {ref(CR820_QUYEN, "bài quyền")}.</p>""",
        },
        {
            "title": NOI_PHEP,
            "icon": "factory",
            "summary": "Tra nơi gia công nào được làm tên pháp lý nào, xem theo nơi hoặc theo tên",
            "content": f"""<h2>Nơi gia công được phép: nơi nào làm tên pháp lý nào</h2>
<p>Màn <strong>Sản xuất ▸ Pháp lý ▸ Nơi gia công được phép</strong> trả lời hai câu: <em>nơi gia công này được làm những tên pháp lý nào</em> và <em>tên pháp lý này giao cho những nơi gia công nào</em>, theo các hồ sơ đang dùng. <strong>Màn này để nhắc, không chặn việc nào.</strong> Vào được khi có quyền riêng <strong>Nơi gia công được phép</strong>; xem được định mức hay tên pháp lý thôi thì chưa đủ. Chưa có thì nhờ quản trị gán vai trò <strong>Sản phẩm — Xem nơi gia công được phép</strong>.</p>

<h2>Cách dùng</h2>
<ol>
<li>Chọn cách xem: tab <strong>Nơi gia công</strong> (nhóm theo nơi) hoặc tab <strong>Tên pháp lý</strong> (nhóm theo tên; chỉ có với người xem được tên pháp lý).</li>
<li>Tìm nhanh: gõ một phần tên hoặc mã nơi gia công, tên pháp lý, hay chữ trong ghi chú vào ô <strong>Tìm nơi gia công, tên pháp lý, ghi chú…</strong>.</li>
<li>Lọc: ô <strong>Nơi gia công</strong> (gõ mã hoặc tên), ô <strong>Tên pháp lý</strong>, <strong>Quan hệ</strong>, <strong>Loại tên</strong>, <strong>Hiện trạng hồ sơ</strong>. Nút <strong>Xóa lọc</strong> bỏ hết. Trên điện thoại ô tìm và hai ô <strong>Nơi gia công</strong>, <strong>Tên pháp lý</strong> luôn hiện, ba ô còn lại nằm sau nút hình phễu, danh sách gom theo nhóm và chạm một dòng là mở hồ sơ.</li>
<li>Đọc bảng: <strong>Nơi gia công</strong>, <strong>Tên pháp lý</strong>, <strong>Bên được dùng tên</strong> (để phân biệt các pháp lý trùng tên), <strong>Quan hệ</strong>, <strong>Giấy tờ</strong> (còn hạn, sắp hết hạn, hết hạn; lấy theo giấy có tình trạng xấu nhất trong hồ sơ; hồ sơ đã ngưng thì có thêm nhãn <em>Ngưng kinh doanh</em> hoặc <em>Ngưng sử dụng</em>), <strong>Ghi chú</strong>.</li>
</ol>
<p>Ví dụ: dòng của nơi gia công A ghi tên <em>Thuốc X 20SL</em>, <strong>Giấy tờ</strong> là <em>Còn hạn</em> nghĩa là giao A làm được. Nếu là <em>Hết hạn</em> thì nên gia hạn giấy trước khi giao.</p>
<p>Khi lọc theo một tên mà hồ sơ của nó <strong>không giới hạn nơi làm</strong> thì màn hiện khối <em>Pháp lý này không giới hạn nơi làm</em>: hồ sơ chưa ghi nơi gia công nào nên nơi nào cũng làm được; bấm <strong>Mở hồ sơ</strong> để xem.</p>
<h2>Xem chi tiết và thêm nơi gia công</h2>
<ul>
<li><strong>Xem chi tiết:</strong> bấm một dòng, khung bên phải mở đúng hồ sơ cho phép nơi đó làm tên đó: các bên, phạm vi, giấy tờ. Có quyền sửa tên pháp lý thì sửa ngay tại đây. Trên điện thoại chạm một dòng là sang trang của tên.</li>
<li><strong>Thêm:</strong> bấm nút <strong>Thêm</strong> ở góc phải trên cùng (điện thoại: cạnh ô tìm), chọn <strong>Tên pháp lý</strong>, <strong>Nơi gia công</strong>, <strong>Quan hệ</strong> rồi bấm <strong>Thêm</strong>. Tên chưa có hồ sơ thì bấm <strong>Thêm hồ sơ</strong> ngay trong hộp. Nút chỉ hiện với người được sửa tên pháp lý.</li>
<li><strong>Bỏ một nơi:</strong> bấm dòng đó, ở phần <strong>Phạm vi sử dụng</strong> bấm <strong>Sửa</strong> rồi bỏ dòng của nơi gia công.</li>
</ul>
<p>Lưu ý: hồ sơ đang <em>không giới hạn nơi làm</em> mà thêm một nơi thì từ đó chỉ những nơi được ghi mới làm được theo hồ sơ này. Dữ liệu dùng chung với phần <strong>Phạm vi sử dụng</strong> ở {ref(PL_TEN, "trang Tên pháp lý")}, sửa bên nào cũng được.</p>""",
        },
        {
            "title": DS_SP,
            "icon": "table",
            "summary": "Lọc theo loại mã, định mức; cột Ảnh, Định mức và Pháp lý; thẻ trên điện thoại; Xuất Excel; tích chọn nhiều mã để in tem, đổi trạng thái, xóa; trang Thêm sản phẩm: chọn Loại mã, luật đặt mã, báo mã trùng; tồn kho, lô và hạn dùng trên trang mã",
            "content": f"""<h2>Danh sách Sản phẩm và Vật tư: lọc, thẻ trên điện thoại, Xuất Excel và Thêm sản phẩm</h2>
<p>Màn <strong>Sản xuất ▸ Sản phẩm ▸ Sản phẩm &amp; Vật tư</strong> hiện đủ <strong>sáu loại mã</strong>, kể cả thành phẩm và bán thành phẩm (trước đây bị giấu). Bấm một dòng để mở trang chi tiết của mã.</p>

<h2>1. Tìm và lọc</h2>
<ul>
<li>Ô tìm <strong>Tìm mã, tên…</strong> (tìm cả theo mã HH). Gõ nhiều từ thì ra mã có <strong>đủ các từ đó</strong>, không cần đứng liền nhau: <em>nhãn decal</em> ra cả <em>Nhãn chai decal</em>.</li>
<li>Các bộ lọc nhanh: <strong>Loại mã</strong>, <strong>Trạng thái</strong>, <strong>Định mức</strong> (<em>Đã có định mức</em> hoặc <em>Chưa có định mức</em>: mã có ít nhất một bản định mức đang hiệu lực), <strong>Thương hiệu</strong>, <strong>Phân loại hàng</strong>, kèm bộ lọc nâng cao. Mục menu cũ <em>Phân loại VTBB</em> nay tên là <strong>Phân loại hàng</strong>.</li>
<li>Cột <strong>Ảnh</strong> đầu bảng hiện ảnh đại diện của mã (mã chưa có ảnh thì hiện biểu tượng ảnh mờ); bấm ảnh để mở trang chi tiết. Xem {ref(ANH_SP, "bài ảnh sản phẩm")}.</li>
<li>Cột <strong>Định mức</strong> (dấu tích là mã đã có bản đang hiệu lực) và <strong>Pháp lý</strong> (nhãn tình trạng giấy tờ máy tính; để trống nếu bạn không có quyền xem tên pháp lý). Hai cột này không bật xếp. Nhãn pháp lý máy tính khác nhãn do người phụ trách đặt, xem {ref(PL_TAB, "bài tab Pháp lý")}.</li>
<li>Phân loại hàng ghi ngay dưới loại mã. Bốn cột <strong>Phân loại hàng</strong>, <strong>Mã HH</strong>, <strong>Tên SP (HH)</strong> và <strong>Ngày cập nhật</strong> ẩn sẵn cho bảng vừa màn laptop; cần xem thì bật ở nút <strong>Cột</strong>.</li>
</ul>

<h2>2. Xuất Excel</h2>
<p>Nút <strong>Xuất Excel</strong> (cần quyền xuất sản phẩm) tải tệp đúng <strong>bộ lọc và thứ tự đang xem</strong>, tối đa 30.000 dòng, đủ loại mã; cột <strong>Pháp lý</strong> trong tệp chỉ có khi bạn xem được tên pháp lý. Cùng kiểu nút này có ở màn <strong>Định mức</strong> ({ref(DS_DM, "bài màn Định mức")}) và màn <strong>Mã nhà cung cấp</strong> ({ref(CR820_MA_NCC, "bài màn Mã nhà cung cấp")}): đó là ba nút Xuất Excel của phần Sản phẩm (danh sách mã, danh sách bản định mức, danh sách cặp mã nhà cung cấp); màn <strong>Tên pháp lý</strong> có nút Xuất Excel riêng. Quá 5.000 dòng thì hệ thống báo nguyên câu, hãy lọc hẹp lại. Điện thoại: nút gọn thành biểu tượng.</p>
<p><strong>Chỉ lấy vài mã:</strong> tích ô ở đầu dòng (hoặc ô ở tiêu đề để chọn cả trang). Thanh <strong>Đã chọn … sản phẩm</strong> hiện dưới bảng, có <strong>Xuất Excel</strong> và <strong>In tem</strong> cho đúng các mã đã tích, cùng nút <strong>Bỏ chọn</strong>. Sang trang khác hay đổi bộ lọc thì các mã đã tích vẫn giữ, nên gom được mã ở nhiều trang. In tem tối đa 30 mã một lần. Ô tích chỉ có trên máy tính và máy tính bảng.</p>
<p>Thanh này còn có hai nút, mỗi lần tối đa 500 mã:</p>
<ul>
<li><strong>Đổi trạng thái</strong> (cần quyền sửa sản phẩm): chọn <em>Đang dùng</em>, <em>Tạm ngưng</em> hoặc <em>Ngưng</em> cho mọi mã đã tích. Hai trạng thái sau phải ghi <strong>Lý do</strong>, lý do ghi vào lịch sử từng mã.</li>
<li><strong>Xóa</strong> (cần quyền xóa sản phẩm): hệ thống kiểm trước rồi hỏi lại, nêu rõ mã nào xóa được và mã nào phải giữ vì đang có chứng từ. Ví dụ tích 20 mã, 3 mã đã có đơn mua hàng thì chỉ xóa 17. Ba mã giữ lại vẫn được tích để bạn chuyển sang <em>Ngưng</em>. Xóa rồi không lấy lại được.</li>
</ul>

<h2>3. Thêm sản phẩm</h2>
<p>Bấm <strong>Thêm sản phẩm</strong> (trên điện thoại là nút <strong>Thêm</strong>, cần quyền tạo sản phẩm). Hệ thống mở <strong>trang riêng</strong> tên <strong>Thêm sản phẩm</strong> (không còn là hộp nổi), nên có chỗ cho ảnh và các ô chia theo nhóm. Trên cùng là khối <strong>Ảnh sản phẩm</strong>, bên dưới là các ô theo thứ tự: <strong>Loại mã</strong> (bắt buộc), <strong>Phân loại hàng</strong>, <strong>Mã hàng</strong> (định danh duy nhất, không sửa được sau khi tạo), <strong>Tên hàng</strong>, <strong>Thương hiệu</strong>, <strong>Đơn vị tính</strong> (bắt buộc), <strong>Mã vạch</strong>, <strong>Thông số kỹ thuật</strong>. Dưới cùng là thẻ riêng <strong>Thuộc tính</strong>, mỗi nhóm ô (ví dụ <strong>Đặc điểm</strong>, <strong>Kích thước</strong>) là một khung nhỏ, đầu khung ghi số ô đã điền. Các ô ít dùng nằm trong nhóm <strong>Thông tin thêm</strong>, bấm vào tiêu đề để mở: <strong>Tên thương mại</strong>, <strong>Tên trên hóa đơn</strong>, <strong>Tên pháp lý</strong>, <strong>Số ngày hạn dùng</strong> (để trống nếu hàng không có hạn; khi ghi lần nhận, máy tự tính hạn dùng của lô = ngày sản xuất + số ngày này), <strong>Dùng cho thành phẩm (mã)</strong> và <strong>(tên)</strong>. Mã mới tự ở trạng thái <strong>Đang dùng</strong>.</p>

<h3>Tạo nhanh từ mã có sẵn</h3>
<ol>
<li>Mở mã gần giống nhất, bấm <strong>Nhân bản</strong> ở góc trên.</li>
<li>Trang Thêm mở ra đã có sẵn thông tin và thuộc tính của mã cũ. Ảnh, định mức và trạng thái không chép theo.</li>
<li>Đặt <strong>Mã hàng</strong> mới, sửa chỗ khác nhau, xem lại <strong>Tên hàng</strong> rồi bấm <strong>Tạo sản phẩm</strong>.</li>
</ol>
<p>Khai nhiều mã liền nhau thì bấm <strong>Tạo và thêm tiếp</strong>: mã vừa khai được tạo, biểu mẫu mới mở ra và giữ lại Loại mã, Phân loại hàng, Đơn vị tính.</p>

<h3>Nhờ Trợ lý AI tạo mã</h3>
<ol>
<li>Mở <strong>Trợ lý AI</strong>, nhắn như nói với người: <em>tạo giúp mã nắp HDPE cổ 43 màu trắng</em>.</li>
<li>Thiếu gì Trợ lý hỏi lại. Đủ rồi thì hiện thẻ <strong>Đề xuất tạo mã</strong>: xem mã, tên, phân loại, thuộc tính và cảnh báo trùng.</li>
<li>Muốn đổi thì nhắn tiếp. Đúng rồi thì bấm <strong>Tạo mã</strong>, xong bấm <strong>Mở mã</strong> để thêm ảnh, tên pháp lý.</li>
</ol>
<p>Chưa bấm <strong>Tạo mã</strong> thì chưa có gì được tạo. Cần quyền tạo sản phẩm; có khai thuộc tính thì cần thêm quyền sửa.</p>
<p><strong>Tạo nhiều mã từ một file:</strong> gửi kèm file Excel, PDF hoặc ảnh danh sách (bấm kẹp giấy), nhắn <em>tạo giúp các sản phẩm trong file này</em>. Trợ lý hiện một bảng: tick mã cần rồi bấm <strong>Tạo</strong>.</p>
<ul>
<li>Dòng thiếu thông tin nằm lại trong bảng kèm câu hỏi, các dòng khác vẫn tạo được.</li>
<li>Dòng có cảnh báo (trùng tên, trùng thuộc tính...) không được tick sẵn, xem lại rồi tự tick.</li>
<li>Đối chiếu bảng với file trước khi bấm: ảnh mờ có thể đọc nhầm chữ, mà mã hàng thì không đổi được.</li>
<li>Gửi được file <strong>Excel</strong> (.xlsx). Muốn điền cho nhanh thì bấm <strong>tải file Excel mẫu</strong> ngay dưới ô chat (trên máy tính): mỗi hàng một sản phẩm, các cột có ô chọn sẵn. File .xls cũ thì lưu lại thành .xlsx.</li>
<li>Dòng nào Trợ lý chép khác với file thì có cảnh báo <strong>File ghi…</strong> và không tick sẵn: xem lại rồi mới tick.</li>
<li>Mỗi lượt tối đa 50 mã. Chưa đọc được file Word: xuất ra PDF rồi gửi. Nhắn tin sau mà cần file cũ thì gửi kèm lại.</li>
</ul>
<p>Các việc sau cũng nhờ được, cùng cách xem thẻ rồi bấm nút:</p>
<ul>
<li>Sửa mã đã có: <em>mã NAP0012 đổi màu sang trắng</em>, <em>gắn tên pháp lý X cho mã HH001</em>. Thẻ ghi rõ giá trị cũ và mới, bấm <strong>Lưu thay đổi</strong> mới lưu.</li>
<li>Thêm nhà cung cấp, tên pháp lý, đơn vị tính, phân loại hàng: <em>thêm nhà cung cấp Bao Bì Việt, mã số thuế ...</em>. Tài khoản ngân hàng thì tự nhập ở trang nhà cung cấp.</li>
</ul>
<p>Định mức, giấy tờ pháp lý và hợp đồng chưa nhờ được, vẫn làm ở màn của từng phần.</p>

<h3>Chọn mẫu để điền nhanh</h3>
<p>Ở khối <strong>Thuộc tính</strong> của trang Thêm sản phẩm, hoặc của mã chưa khai thuộc tính nào, chọn một mẫu ở ô <strong>Mẫu có sẵn</strong>, ví dụ <em>Chai HDPE tròn 500ml</em>. Khi đã có dãy ô bên dưới thì đầu khối ghi dãy ô đó theo đâu (theo mẫu, theo phân loại, hay các ô hay dùng) và ô chọn thành nút <strong>Đổi mẫu</strong> ở bên phải, cạnh nút <strong>Lưu thành mẫu</strong>. Loại mã, Phân loại hàng và các ô thuộc tính được điền sẵn, thay cho những gì đang có trong khối. Mã đã có thì giữ nguyên loại mã và phân loại đang lưu. Chọn nhầm thì bấm <strong>Hoàn tác</strong> trên thông báo.</p>
<p>Tạo mẫu mới:</p>
<ol>
<li>Điền các ô thuộc tính ở trang Thêm, hoặc mở một mã đã khai đủ.</li>
<li>Bấm <strong>Lưu thành mẫu</strong>, đặt tên, bỏ tích ô hay thay đổi, ví dụ <em>Màu sắc</em>.</li>
<li>Bấm <strong>Lưu mẫu</strong>.</li>
</ol>
<p>Mẫu dùng chung cho mọi người. Đặt trùng tên mẫu của mình là thay mẫu cũ. Chỉ người tạo mẫu hoặc người duyệt sản phẩm mới thay, xóa được mẫu. Mã đã tạo không đổi theo mẫu.</p>

<h3>Quản lý mẫu</h3>
<ol>
<li>Mở <strong>Sản xuất ▸ Danh mục ▸ Thuộc tính sản phẩm</strong>, chọn cách xem <strong>Mẫu có sẵn</strong>. Mở nhanh hơn: bấm <strong>Quản lý mẫu</strong> ở cuối ô <strong>Mẫu có sẵn</strong>.</li>
<li>Bấm <strong>Thêm mẫu</strong>, hoặc bấm một mẫu để sửa. Mỗi mẫu mở ở trang riêng.</li>
<li>Đặt tên, chọn phân loại hàng, điền các ô cần có sẵn rồi bấm <strong>Lưu mẫu</strong>.</li>
</ol>
<p>Cần mẫu gần giống thì mở mẫu cũ, bấm <strong>Nhân bản</strong>. Mẫu của người khác mở ra là một bản sao để bạn lưu thành mẫu riêng.</p>

<h3>Quét mã để mở sản phẩm</h3>
<ol>
<li>Ở danh sách sản phẩm, bấm <strong>Quét mã</strong>.</li>
<li>Trên điện thoại, đưa mã QR hoặc mã vạch vào giữa khung camera. Trên máy tính, bấm cò máy quét cầm tay, gõ mã rồi bấm <strong>Tìm</strong>, hoặc bấm <strong>Quét bằng camera</strong>.</li>
<li>Hệ thống mở đúng sản phẩm. Mã chưa có thì bấm <strong>Tạo sản phẩm với mã vạch này</strong>.</li>
</ol>
<p>Lần đầu mở camera, trình duyệt hỏi quyền dùng camera, bạn chọn cho phép.</p>
<p>Ô <strong>Mã vạch</strong> trên trang sản phẩm giữ mã in sẵn của nhà sản xuất, ví dụ <em>8936012345678</em>. Mỗi mã vạch chỉ thuộc một mã hàng. Hàng không có mã vạch thì để trống và in tem.</p>

<h3>In tem sản phẩm</h3>
<ol>
<li>Mở sản phẩm, bấm <strong>In tem</strong>.</li>
<li>Chọn <strong>Mã QR</strong> hoặc <strong>Mã vạch</strong>, chọn khổ tem: cuộn 50 x 30 mm hoặc giấy A4 24 tem.</li>
<li>Nhập số tem rồi bấm nút in.</li>
</ol>
<p>Tem in mã hàng và tên hàng. Mã hàng dài trên 16 ký tự hoặc có dấu thì hệ thống tự dùng mã QR.</p>

<h3>Ô thuộc tính bắt buộc</h3>
<p>Đầu khối <strong>Thuộc tính</strong> ghi <em>Đã điền 3/8 ô</em>. Ô có dấu sao là bắt buộc: chưa nhập thì không tạo được mã mới. Mã đã có từ trước thì chỉ nhắc, vẫn lưu được.</p>
<p>Người duyệt sản phẩm chọn ô bắt buộc ở <strong>Sản xuất ▸ Danh mục ▸ Phân loại hàng</strong>: mở phân loại, tích <strong>Bắt buộc</strong> ở thẻ <strong>Ô thuộc tính</strong>.</p>

<h3>Tên hàng tự ghép và cảnh báo trùng</h3>
<p>Với chai, nắp và thùng, <strong>Tên hàng</strong> tự ghép từ các thuộc tính vừa nhập, ví dụ <em>Chai HDPE tròn cổ 43 500ml (72g) trắng</em>. Bạn vẫn gõ tên khác được; khi đó hệ thống chỉ hiện <em>Gợi ý</em>, bấm <strong>Dùng tên này</strong> nếu muốn lấy.</p>
<p>Nhập từ ba thuộc tính trở lên mà đã có mã cùng phân loại giống hệt, hệ thống hiện mã đó để bạn mở ra xem. Đây là lời nhắc, vẫn tạo được.</p>

<h3>Chọn Loại mã trước</h3>
<p>Ô <strong>Loại mã</strong> đứng đầu biểu mẫu và <strong>bắt buộc</strong>: chọn một trong <em>Vật tư bao bì</em>, <em>Nguyên liệu</em>, <em>Bán thành phẩm</em>, <em>Thành phẩm</em>, <em>Phí dịch vụ</em>. Mã mới không được để <em>Chưa phân loại</em>. Chọn loại mã xong thì ô <strong>Phân loại hàng</strong> chỉ còn các nhóm hợp với loại đó (ví dụ chọn <em>Nguyên liệu</em> thì chỉ còn các nhóm NL); hai mục <em>Hàng sẵn kho ncc</em> và <em>Hàng ko sẵn kho ncc</em> không còn trong danh sách khi tạo mã. Chọn <em>Thành phẩm</em> thì hai ô <strong>Dùng cho thành phẩm</strong> tự ẩn, vì chính mã đó là thành phẩm. Mã cũ đang <em>Chưa phân loại</em> vẫn mở và lưu bình thường; muốn phân loại thì mở mã, đổi ô <strong>Loại mã</strong> ở phần <strong>Thông tin</strong> rồi bấm <strong>Lưu</strong>.</p>

<h3>Luật đặt mã hàng</h3>
<ul>
<li>Mã tự viết HOA và tự bỏ mọi khoảng trắng (đầu, cuối, giữa) ngay khi gõ hay dán: gõ <em>nap 0191</em> thành <strong>NAP0191</strong>. Máy chủ chuẩn hóa thêm một lần nữa khi lưu.</li>
<li>Tối đa 50 ký tự, chỉ gồm chữ không dấu, số và các dấu <code>.</code> <code>-</code> <code>_</code> <code>/</code>. Gõ ký tự khác (chữ có dấu, dấu nháy, biểu tượng) thì báo ngay dưới ô. Mã cũ không bị ảnh hưởng.</li>
<li>Khi đã chọn Loại mã hoặc Phân loại hàng mà các mã cùng nhóm có chung một tiền tố (ví dụ NAP0001, NAP0002...), dưới ô hiện <em>Gợi ý mã kế tiếp</em>; bấm <strong>Dùng mã này</strong> để điền. Nhóm không có tiền tố chung thì không có gợi ý, tự đặt mã.</li>
<li>Bấm <strong>Tạo sản phẩm</strong> thì hệ thống hỏi lại <em>Mã hàng không sửa được sau khi tạo. Tạo mã ...?</em>. Bấm <strong>Tạo mã</strong> để tạo, <strong>Xem lại</strong> để quay lại sửa.</li>
</ul>

<h3>Các câu báo lỗi khi tạo mã</h3>
<ul>
<li><em>Mã ... đã có: tên hàng</em> (hiện ngay dưới ô Mã hàng khi rời ô hoặc khi bấm tạo): mã này đã có trong hệ thống. Bấm <strong>Mở mã này</strong> để mở mã cũ (thẻ mới) và dùng lại, hoặc đặt mã khác.</li>
<li><em>Ô "Loại mã" bắt buộc nhập</em> hoặc <em>Ô "Mã hàng" tối đa 50 ký tự</em>: chưa chọn Loại mã, hoặc mã quá dài; sửa đúng ô đó rồi bấm lại.</li>
<li><em>Đơn vị tính là bắt buộc</em>: chọn đơn vị rồi bấm lại. Mã cũ chưa có đơn vị vẫn sửa được các ô khác.</li>
</ul>
<p>Nếu hiện <em>Máy chủ đang bận hoặc đang khởi động lại, chờ ít giây rồi bấm lại</em> thì máy chủ đang khởi động lại; chữ đã gõ vẫn còn trên màn, chờ ít giây rồi bấm lại.</p>
<ol>
<li>Điền các ô. Muốn kèm ảnh thì bấm <strong>Tải ảnh lên</strong> trong khối <strong>Ảnh sản phẩm</strong> và chọn ảnh (JPG, PNG hoặc WebP, mỗi ảnh tối đa 5 MB, mỗi lượt tối đa 20 ảnh). Ảnh chỉ <strong>xếp hàng chờ</strong>, dòng chữ ghi <em>Ảnh sẽ được tải lên khi tạo sản phẩm</em>; kéo để đổi thứ tự hoặc gỡ ảnh chọn nhầm ngay tại đây.</li>
<li>Bấm <strong>Tạo sản phẩm</strong>. Hệ thống tạo mã, tải các ảnh đang chờ theo đúng thứ tự, rồi chuyển thẳng sang trang chi tiết của mã vừa tạo.</li>
<li>Nếu báo <em>Đã tạo sản phẩm. Hãy kiểm tra và tải lại các ảnh còn thiếu trong phần Thông tin</em> thì mã đã tạo xong nhưng ảnh chưa lên đủ: tải lại ảnh ở trang chi tiết. Báo <em>chưa lưu được thứ tự</em> thì ảnh đã lên, chỉ cần kéo xếp lại.</li>
</ol>
<ul>
<li>Các ô chọn như <strong>Phân loại hàng</strong> và <strong>Đơn vị tính</strong> có <strong>ô tìm kiếm</strong>: gõ để lọc (gõ không dấu cũng khớp), có nút xóa lựa chọn, rỗng thì ghi <em>Không có kết quả</em>.</li>
<li><strong>Dùng cho thành phẩm (mã)</strong> và <strong>(tên)</strong> (tên cũ: Mã HH, Tên Sản phẩm HH) ghi vật tư hay nguyên liệu này dùng cho thành phẩm nào; không bắt buộc, gõ tay, không liên kết tự động với mã nào; chúng đi theo dòng hàng khi chọn mã trong Đơn mua hàng. Đầu trang chi tiết hiện nhãn <strong>Dùng cho: ...</strong>.</li>
<li>Mã đã gắn tên pháp lý thì đổi ở thẻ <strong>Pháp lý</strong>, ô <strong>Tên pháp lý</strong> trên biểu mẫu chỉ là chữ.</li>
<li>Mã mới tạo ở trạng thái <strong>Đang dùng</strong>. Muốn đổi, mở trang chi tiết, bấm <strong>Đổi trạng thái</strong> cạnh nhãn trạng thái ở đầu trang (cần quyền sửa sản phẩm). Có ba trạng thái: <strong>Đang dùng</strong>; <strong>Tạm ngưng</strong> (vẫn chọn được khi tạo đơn, có cảnh báo khi nhập kho và ở định mức); <strong>Ngưng</strong> (ẩn khỏi ô chọn khi tạo đơn, dữ liệu cũ giữ nguyên). Chuyển sang Tạm ngưng hoặc Ngưng phải ghi lý do; lý do nằm trong lịch sử của mã.</li>
<li>Cạnh đó là nhãn <strong>Thiết kế: ...</strong> cho biết mẫu in của mã đang ở bước nào. Bấm <strong>Đổi thiết kế</strong> (mã chưa có thì bấm <strong>Đặt trạng thái thiết kế</strong>), chọn trạng thái rồi bấm <strong>Đổi trạng thái</strong>. Chuyển sang <strong>Cần in lại</strong> hoặc <strong>Bỏ</strong> phải ghi lý do. Nguyên liệu, bán thành phẩm và phí dịch vụ không có mẫu in nên không hiện mục này. Trạng thái thiết kế chỉ để theo dõi, không chặn tạo đơn.</li>
<li><strong>Có quản tồn kho</strong> (nhóm <strong>Thông tin thêm</strong>) mặc định bật. Tắt nếu mã không cần nhập, xuất kho. Mã còn tồn thì phải xuất hoặc điều chỉnh hết tồn trước mới tắt được. Mã loại phí, dịch vụ không có ô này.</li>
<li>Thêm nhà cung cấp và thêm hợp đồng trong phân hệ Sản xuất cũng mở trang riêng theo cùng kiểu: điền xong bấm <strong>Tạo nhà cung cấp</strong> hoặc <strong>Tạo hợp đồng</strong>.</li>
</ul>
<p>Thêm, sắp xếp, gỡ ảnh sau khi đã tạo mã: {ref(ANH_SP, "bài ảnh sản phẩm")}.</p>

<h2>4. Tồn kho, lô và hạn dùng ngay trên trang mã</h2>
<p>Mã có khai <strong>Số ngày hạn dùng</strong> thì đầu trang chi tiết có nhãn <strong>Hạn dùng: N ngày</strong>; ai xem được mã đều thấy nhãn này.</p>
<p>Các chỗ dưới đây đọc số từ phần <strong>Kho</strong> và cần quyền xem tồn kho. Số tồn chỉ gồm các kho <strong>bạn được giao xem</strong>, nên hai người khác phạm vi có thể thấy hai số khác nhau.</p>
<ul>
<li><strong>Nhãn tồn ở đầu trang</strong>: <strong>Tồn dùng được: N</strong> chỉ tính hàng dùng được, không tính hàng chờ kiểm, lỗi, giữ hộ, đang vận chuyển, ở kho cảng; rê chuột để xem tổng tồn. Có tồn mà chưa phần nào dùng được (ví dụ tất cả đang chờ kiểm) thì nhãn ghi <strong>Tồn dùng được: 0</strong>. Không kho nào bạn được xem còn mã này thì nhãn ghi <strong>Hết hàng</strong>. Mã phí, dịch vụ và mã đã tắt <strong>Có quản tồn kho</strong> không theo dõi tồn nên không ghi Hết hàng. Bạn chưa được giao kho nào thì không có nhãn; mở tab <strong>Tồn kho</strong> sẽ thấy câu <em>Chưa được giao kho nào</em>. Số có dấu <strong>+</strong> (ví dụ <em>10+ chai</em>) nghĩa là mã nằm ở quá nhiều dòng tồn, nhãn mới cộng phần đầu; xem đủ ở nút <strong>Xem chi tiết ở Kho</strong>.</li>
<li><strong>Nhãn hạn lô</strong>: có lô dùng được còn 30 ngày trở xuống thì có nhãn cam <strong>Có lô sắp hết hạn</strong>; có lô dùng được đã quá hạn thì nhãn đỏ <strong>Có lô đã hết hạn</strong>. Lô đã chuyển sang ngăn lỗi, hủy thì không nhắc nữa. Bấm nhãn tồn hay nhãn hạn lô để mở tab <strong>Tồn kho</strong>.</li>
<li><strong>Tab Tồn kho</strong>: mỗi dòng là một kho, thương hiệu, tình trạng, lô. Khi có dòng có lô, bảng có thêm hai cột <strong>Lô</strong> và <strong>Hạn dùng</strong> (dòng không lô ghi <em>—</em>). Ô Hạn dùng: lô còn xa hạn chỉ ghi ngày; lô còn 30 ngày trở xuống ghi thêm <em>(còn N ngày)</em> chữ cam; lô hết hạn đúng hôm nay ghi <em>(hết hạn hôm nay)</em> chữ cam, vẫn tính là còn hạn và vẫn xuất được trong ngày; lô quá hạn ghi <em>(đã hết hạn)</em> chữ đỏ.</li>
<li><strong>Đang về</strong>, cạnh tổng tồn: số còn chờ nhận ở các đơn mua hàng đang mở, đã đổi ra đơn vị tồn và chưa nằm trong tổng tồn. Đặt theo đơn vị mà mã chưa từng nhận (ví dụ đặt theo Thùng nhưng chưa biết một thùng mấy chai) thì ghi riêng <em>10 Thùng chưa quy đổi</em>. Không có gì đang về thì không ghi; cần thêm quyền xem đơn mua hàng.</li>
<li>Nút <strong>Xem chi tiết ở Kho</strong> mở trang <strong>Chi tiết một mã</strong> của phần Kho cho đúng mã đang xem: số theo từng kho con, nhập xuất và tiền trong kỳ, đơn mua hàng liên quan, biểu đồ hàng vào ra.</li>
</ul>

<h2>5. Trên điện thoại</h2>
<p>Danh sách hiện <strong>thẻ</strong> thay bảng nhiều cột: ảnh đại diện bên trái, mã in đậm kèm trạng thái, tên, các nhãn loại mã, phân loại, thương hiệu, hai nhãn nhỏ định mức và pháp lý; mục nào trống thì bỏ. Chạm thẻ để mở trang chi tiết. Thanh công cụ có ô tìm, nút <strong>Thêm</strong>, nút <strong>Bộ lọc</strong> (kèm số bộ lọc đang bật), nút sắp xếp và đổi chiều; các bộ lọc đang bật hiện thành dải nhãn, bỏ từng nhãn hoặc bấm <strong>Xóa lọc</strong>. Các bảng ở trang chi tiết (Lịch sử mua hàng, Tồn kho, Mã nhà cung cấp, Định mức, Pháp lý) cũng hiện dạng thẻ.</p>""",
        },
        {
            "title": ANH_SP,
            "icon": "image",
            "summary": "Khối Ảnh sản phẩm ở trang mã: tải ảnh, kéo sắp xếp, đặt ảnh đại diện, gỡ ảnh, xem ảnh gốc",
            "content": f"""<h2>Ảnh sản phẩm: tải lên, sắp xếp và chọn ảnh đại diện</h2>
<p>Mỗi mã có một bộ ảnh. <strong>Ảnh đứng đầu là ảnh đại diện</strong>: ảnh này hiện ở cột <strong>Ảnh</strong> của danh sách Sản phẩm &amp; Vật tư và ở thẻ trên điện thoại. Ảnh sản phẩm khác với tệp ở tab <strong>Tệp đính kèm</strong> (tệp thiết kế, tệp chứng nhận), xem {ref(PL_TAB, "bài tab Tệp đính kèm")}.</p>

<h2>1. Ở đâu</h2>
<p>Mở trang chi tiết một mã (<strong>Sản xuất ▸ Sản phẩm ▸ Sản phẩm &amp; Vật tư</strong>, bấm vào mã). Khối <strong>Ảnh sản phẩm</strong> nằm trên cùng phần <strong>Thông tin</strong>. Ai xem được mã thì xem được ảnh; tải lên, sắp xếp và gỡ ảnh cần quyền sửa hoặc quyền tạo sản phẩm. Khi lập mã mới thì chọn ảnh ngay trên trang Thêm sản phẩm, xem {ref(DS_SP, "bài danh sách, mục Thêm sản phẩm")}.</p>

<h2>2. Các thao tác</h2>
<table>
<thead><tr><th>Muốn</th><th>Làm</th></tr></thead>
<tbody>
<tr><td>Thêm ảnh</td><td>Bấm <strong>Tải ảnh lên</strong>, chọn một hay nhiều ảnh. Nhận JPG, PNG, WebP; mỗi ảnh tối đa 5 MB; mỗi lượt tối đa 20 ảnh. Ảnh sai loại hay quá cỡ thì hệ thống báo tên ảnh đó và không tải lượt này.</td></tr>
<tr><td>Đổi thứ tự</td><td>Giữ nút kéo ở góc trên bên trái ảnh rồi kéo sang vị trí mới. Thả ra là lưu ngay.</td></tr>
<tr><td>Đổi ảnh đại diện</td><td>Bấm <strong>Đặt làm đại diện</strong> dưới ảnh muốn chọn: ảnh đó lên đầu. Ảnh đang đứng đầu mang nhãn <strong>Ảnh đại diện</strong>.</td></tr>
<tr><td>Gỡ ảnh</td><td>Bấm biểu tượng thùng rác ở góc trên bên phải ảnh, đồng ý ở hộp hỏi lại. Gỡ ảnh đại diện thì ảnh kế tiếp thành ảnh đại diện.</td></tr>
<tr><td>Xem ảnh gốc</td><td>Bấm vào ảnh: ảnh cỡ gốc mở ở thẻ trình duyệt mới.</td></tr>
</tbody>
</table>
<p>Mọi thay đổi <strong>tự lưu</strong>, không có nút Lưu riêng cho ảnh. Danh sách mã cập nhật ảnh đại diện mới sau khi bạn quay lại.</p>

<h2>3. Khi có trục trặc</h2>
<ul>
<li>Báo <em>Không thể cập nhật ảnh sản phẩm</em>: lần đổi vừa rồi không lưu được, ảnh trở về thứ tự cũ; thử lại.</li>
<li>Khối hiện <em>Không tải được ảnh. Thử lại</em>: bấm nút đó để nạp lại.</li>
<li>Không thấy nút <strong>Tải ảnh lên</strong>, nút kéo hay thùng rác: bạn chỉ có quyền xem sản phẩm, nhờ quản trị cấp quyền sửa.</li>
</ul>""",
        },
        {
            "title": DON_VI_PL,
            "icon": "layers",
            "summary": "Nhóm và quy đổi của đơn vị tính; số ngày quy định của phân loại hàng; thương hiệu hàng hóa",
            "content": f"""<h2>Đơn vị tính, Phân loại hàng và Thương hiệu</h2>
<p>Ba danh mục này nằm ở <strong>Sản xuất ▸ Danh mục</strong>, dùng cho ô chọn trên trang mã hàng và chứng từ. Trên điện thoại danh sách hiện dạng <strong>thẻ</strong>, ô lọc chính luôn hiện, bộ lọc khác nằm sau nút hình phễu.</p>

<h2>1. Đơn vị tính</h2>
<ul>
<li>Danh sách có <strong>Mã ĐVT</strong>, <strong>Tên ĐVT</strong>, <strong>Nhóm</strong>, <strong>Quy đổi</strong>, <strong>Trạng thái</strong>. Tìm theo tên; lọc theo <strong>Nhóm</strong> và <strong>Trạng thái</strong>.</li>
<li>Bấm một dòng để mở trang chi tiết: sửa tên, nhóm, quy đổi và <strong>Trạng thái hoạt động</strong>. <strong>Mã ĐVT</strong> không sửa được sau khi tạo.</li>
<li>Nhóm có quy đổi (ví dụ khối lượng) thì có khối <strong>Quy đổi cùng nhóm</strong>, bấm một dòng để sang đơn vị đó.</li>
<li>Khai quy đổi: chọn <strong>Nhóm</strong> trước. Với nhóm Khối lượng, Thể tích, Chiều dài, Diện tích, nhập <strong>Hệ số quy đổi</strong> là một đơn vị này bằng bao nhiêu đơn vị gốc của nhóm. Ví dụ Kg nhập <code>1.000</code>, dưới ô hiện <em>1 Kg = 1.000 Gram</em> để đối chiếu. Số lẻ gõ dấu phẩy.</li>
<li>Mỗi nhóm chỉ có một đơn vị bật <strong>Là đơn vị gốc</strong>. Bật <strong>Chỉ nhập số nguyên</strong> cho thứ đếm nguyên cái như cái, chai, thùng.</li>
<li>Đơn vị đã được dùng thì không đổi được nhóm, hệ số đã khai hay bỏ đơn vị gốc, vì số trên chứng từ cũ sẽ sai theo.</li>
</ul>

<h2>2. Phân loại hàng</h2>
<ul>
<li><strong>Số ngày quy định khi có sẵn hàng</strong> và <strong>khi không sẵn</strong>: từ lúc đặt tới lúc nhận, dùng để tính hạn giao và báo đơn gấp.</li>
<li><strong>Ngày áp dụng</strong> chọn trên lịch; <strong>Ghi chú</strong> gõ được nhiều dòng. <strong>Mã</strong> và <strong>Tên phân loại</strong> không sửa được sau khi tạo, vì sản phẩm đang gắn theo tên này.</li>
<li>Người xem được sản phẩm thấy khối <strong>Sản phẩm thuộc phân loại</strong>; bấm <strong>Xem tất cả</strong> để mở danh sách mã đã lọc sẵn theo phân loại, xem {ref(DS_SP, "bài danh sách Sản phẩm")}.</li>
</ul>

<h2>3. Thương hiệu hàng hóa</h2>
<p>Mở <strong>Sản xuất ▸ Danh mục ▸ Thương hiệu hàng hóa</strong>. Đây là nhãn hàng của sản phẩm, khác danh mục Bộ phận đặt hàng của Thu mua. Cần quyền xem sản phẩm.</p>
<ul>
<li>Khi thêm: <strong>Mã thương hiệu</strong> (chữ không dấu và số, viết liền, không sửa được sau khi tạo), <strong>Tên thương hiệu</strong>, <strong>Bộ phận đặt hàng</strong> (bộ phận bên Thu mua đặt hàng cho thương hiệu này) và <strong>Công ty mặc định</strong>; hai ô sau không bắt buộc.</li>
<li><strong>Công ty mặc định</strong>: khi nạp tồn ban đầu, hàng của thương hiệu này được ghi cho công ty đã chọn. Người không có quyền xem Công ty chỉ thấy tên, không đổi được.</li>
<li>Trang chi tiết có khối <strong>Sản phẩm mang thương hiệu này</strong>.</li>
<li>Thương hiệu đang gắn ở sản phẩm, phiếu kho hoặc hồ sơ pháp lý thì không xóa được, chỉ tắt <strong>Trạng thái hoạt động</strong>.</li>
</ul>

<h2>4. Ngừng dùng</h2>
<p>Tắt <strong>Trạng thái hoạt động</strong> rồi bấm <strong>Lưu</strong>: đơn vị, phân loại đó ẩn khỏi ô chọn; thương hiệu thì được đánh dấu ngừng dùng. Dữ liệu cũ giữ nguyên. Nên tắt thay vì xóa.</p>""",
        },
        {
            "title": TRANG_NCC,
            "icon": "building-2",
            "summary": "Các tab của trang nhà cung cấp: hợp đồng, công nợ và đánh giá giao hàng, lịch sử mua hàng, khảo sát, tệp; quyền cần có và cách xem trên điện thoại",
            "content": f"""<h2>Trang chi tiết nhà cung cấp</h2>
<p>Mở <strong>Sản xuất ▸ Nhà cung cấp ▸ Nhà cung cấp</strong> rồi bấm vào một nhà cung cấp. Trang gom mọi thứ liên quan tới nhà cung cấp đó thành các tab.</p>

<h2>1. Tab nào để làm gì, cần quyền nào</h2>
<table>
<thead><tr><th>Tab</th><th>Xem được gì</th><th>Quyền cần có</th></tr></thead>
<tbody>
<tr><td><strong>Hợp đồng</strong></td><td>Hợp đồng đã ký với nhà cung cấp: số, ngày ký, ngày hết hạn, còn lại bao nhiêu ngày. Bấm một dòng để mở hợp đồng.</td><td>Xem hợp đồng</td></tr>
<tr><td><strong>Giấy phép</strong></td><td>Giấy chứng nhận, giấy phép của nơi gia công. Chỉ có ở nhà cung cấp bật <strong>Nơi gia công</strong>.</td><td>Xem giấy phép</td></tr>
<tr><td><strong>Công nợ &amp; Đánh giá</strong></td><td>Còn phải trả, quá hạn, đã trả; tỷ lệ giao trễ; từng khoản nợ.</td><td>Xem công nợ (phần công nợ), xem báo cáo (phần đánh giá)</td></tr>
<tr><td><strong>Lịch sử mua hàng</strong></td><td>Từng mua mặt hàng nào của nhà cung cấp này, giá bao nhiêu. Cột Mã PO ghi <em>Nhập từ Excel</em> là lần mua trước khi dùng hệ thống, không có đơn để mở. Lọc được theo ngày đặt, số lượng đặt hoặc số lượng nhận (từ, đến), sản phẩm, công ty, nguồn; cột <strong>Mã MISA</strong> là mã MISA của đơn mua hàng, lần mua nhập từ Excel thì trống; bấm tiêu đề cột <em>Đơn giá</em> để xếp rẻ trước hoặc đắt trước. <strong>Thành tiền</strong> của đơn trên hệ thống tính theo cột <strong>SL nhận</strong>, không theo SL đặt; dòng nhập từ Excel không có SL nhận.</td><td>Xem nhà cung cấp</td></tr>
<tr><td><strong>Khảo sát của NCC</strong></td><td>Nhà cung cấp từng có trong phiếu khảo sát nào, đã báo giá mã hàng nào.</td><td>Xem phiếu khảo sát</td></tr>
<tr><td><strong>Tệp đính kèm</strong></td><td>Tệp lưu theo nhà cung cấp.</td><td>Xem nhà cung cấp</td></tr>
</tbody>
</table>

<p>Ở phần Thông tin, bật <strong>Nhà máy nội bộ</strong> nếu đây là nhà máy của công ty mình: nhà cung cấp này sẽ không hiện trong ô chọn khi lập Đơn mua hàng và Yêu cầu thanh toán.</p>

<h2>2. Đọc tab Công nợ &amp; Đánh giá</h2>
<ul>
<li><strong>Còn phải trả</strong> là số chính. Có khoản quá hạn thì dòng <strong>Quá hạn</strong> hiện chữ đỏ ngay dưới. Thanh bên dưới cho biết đã trả bao nhiêu trên tổng nợ. Các số này tính trên <strong>cả sổ nợ</strong> bạn được xem của nhà cung cấp, không theo trang đang mở.</li>
<li><strong>Đánh giá giao hàng (toàn bộ lịch sử)</strong>: số lần giao dịch, số lần giao trễ kèm tỷ lệ, số hợp đồng. Giao trễ trên 30% thì có cảnh báo <em>Tỷ lệ giao trễ cao (trên 30%)</em>.</li>
<li>Chưa có khoản nợ nào thì ghi <em>Chưa phát sinh công nợ</em> và không hiện bảng. Ghi <em>Không tải được số công nợ</em> là lỗi tải, không phải hết nợ: tải lại trang.</li>
<li>Bảng bên dưới liệt kê từng khoản nợ theo đơn mua hàng; bấm một khoản để mở đơn (cần quyền xem đơn mua hàng).</li>
</ul>

<h2>3. Đọc tab Khảo sát của NCC</h2>
<ol>
<li>Chọn nhóm <strong>Nhà cung cấp</strong> (các lần liên hệ khảo sát) hoặc <strong>Sản phẩm</strong> (báo giá từng mã hàng). Số trong ngoặc là số dòng đang khớp bộ lọc.</li>
<li>Gõ vào ô tìm (mã phiếu, tên, mã hàng) hoặc chọn trạng thái duyệt. Đổi nhóm thì bộ lọc vẫn giữ.</li>
<li>Bấm một dòng để mở phiếu khảo sát.</li>
</ol>
<p>Giá ở nhóm Sản phẩm là <strong>giá chào lúc khảo sát</strong>, chưa chắc là giá đã mua. Giá đã mua xem ở tab <strong>Lịch sử mua hàng</strong>. Chưa có phiếu nào thì tab chỉ ghi <em>Nhà cung cấp này chưa xuất hiện trong phiếu khảo sát nào.</em></p>

<h2>4. Trên điện thoại</h2>
<p>Ba tab Hợp đồng, Công nợ &amp; Đánh giá và Khảo sát của NCC hiện <strong>thẻ</strong> thay bảng nhiều cột; chạm thẻ để mở. Thẻ hợp đồng chỉ gắn nhãn khi <strong>Chưa ký</strong>, không có nhãn này là đã ký. Ở tab Khảo sát, ô tìm, trạng thái và nút tải lại nằm cùng một hàng.</p>

<h2>5. Hỏi Trợ lý AI</h2>
<p>Trợ lý tra được các số này trong đúng phạm vi quyền của bạn. Ví dụ: <em>nhà cung cấp X còn nợ bao nhiêu</em>, <em>hợp đồng nào của X sắp hết hạn</em>, <em>X từng báo giá những mã nào</em>.</p>

<h2>6. Không thấy dữ liệu</h2>
<p>Tab ghi <em>Tài khoản của bạn chưa được cấp quyền đọc...</em> là thiếu quyền ở bảng trên: nhờ quản trị gán. Có quyền mà vẫn thiếu phiếu thì phiếu đó nằm ngoài phạm vi dữ liệu của bạn.</p>""",
        },
        {
            "title": THUOC_TINH,
            "icon": "sliders-horizontal",
            "summary": "Khai cổ chai, dung tích, màu sắc; chọn phân loại dùng nó; nhập giá trị ở từng mã; gộp lựa chọn trùng",
            "content": f"""<h2>Thuộc tính nối với sản phẩm thế nào?</h2>
<p>Thuộc tính là các ô mô tả sản phẩm như <strong>Chất liệu</strong>, <strong>Cổ chai</strong>, <strong>Dung tích</strong>. Mỗi thuộc tính được gắn vào một số <strong>phân loại hàng</strong>. Mã thuộc phân loại nào thì trang của mã đó có sẵn các ô của phân loại đó.</p>
<p>Ví dụ: phân loại Chai Pet có ô Cổ chai. Mở một mã thuộc Chai Pet là thấy ô Cổ chai để nhập.</p>

<h2>Nhập thuộc tính cho một mã</h2>
<ol>
<li>Mở <strong>Sản xuất ▸ Sản phẩm ▸ Sản phẩm &amp; Vật tư</strong>, bấm một mã, hoặc bấm <strong>Thêm sản phẩm</strong>.</li>
<li>Ở khối <strong>Thuộc tính</strong>, bấm thẻ loại hàng, ví dụ <em>Nắp</em>. Ô <strong>Phân loại hàng</strong> được điền theo và các ô cần khai hiện ra. Hàng không thuộc loại nào thì bấm <strong>Không thuộc loại nào, tự điền</strong>. Hàng không có bộ ô riêng, ví dụ thành phẩm, thì hiện sẵn các ô hay dùng để điền thẳng.</li>
<li>Ô có ít lựa chọn thì bấm vào thẻ; bấm lại thẻ đang chọn để bỏ chọn. Ô có nhiều lựa chọn thì gõ để tìm. Ô số thì gõ số rồi chọn đơn vị.</li>
<li>Chưa có lựa chọn cần dùng thì bấm dấu cộng cạnh ô, gõ tên mới rồi bấm <strong>Thêm</strong>; lựa chọn đó được chọn luôn cho mã. Trong danh sách đang mở cũng có nút <strong>Thêm lựa chọn mới</strong> ở cuối.</li>
<li>Bấm <strong>Lưu</strong>.</li>
</ol>
<p>Cần ô nằm ngoài phân loại thì bấm thẻ tên thuộc tính ở dòng <strong>Thêm ô</strong>, hoặc gõ tên ở <strong>Tìm thuộc tính khác</strong>. Ô nào không cần, kể cả ô do mẫu điền, thì bấm biểu tượng thùng rác đỏ cuối hàng để bỏ; ô đó về dòng <strong>Thêm ô</strong>, bấm vào là lấy lại. Bỏ ô đang có giá trị đã lưu thì bấm <strong>Lưu</strong> mới xóa thật. Ô bắt buộc không bỏ được. Bỏ ô ở một mã không làm đổi mẫu hay phân loại.</p>
<p>Đổi một giá trị đã có thì hệ thống nhắc: mã ghi sai thì cứ sửa rồi <strong>Lưu</strong>; nếu là hàng khác thì bấm <strong>Nhân bản thành mã mới</strong>, giá trị vừa đổi đi theo sang mã mới và mã cũ giữ nguyên.</p>

<h2>Thêm một thuộc tính mới</h2>
<ol>
<li>Mở <strong>Sản xuất ▸ Danh mục ▸ Thuộc tính sản phẩm</strong>, bấm <strong>Thêm thuộc tính</strong>.</li>
<li>Gõ tên, ví dụ <em>Màu sắc</em>, rồi chọn <strong>Cách nhập</strong>: chọn có sẵn, gõ số, gõ chữ hoặc Có / Không.</li>
<li>Cách <strong>Chọn có sẵn</strong>: gõ từng giá trị rồi nhấn Enter. Dán một cột từ Excel thì mỗi dòng thành một giá trị.</li>
<li>Ở <strong>Áp dụng cho phân loại</strong>, chọn các phân loại dùng thuộc tính này. Gõ chữ <em>chai</em> rồi bấm <strong>Chọn tất cả</strong> để lấy nhanh mọi loại chai.</li>
<li>Xem khung <strong>Ở trang sản phẩm sẽ hiện</strong> để biết người nhập sẽ thấy gì.</li>
<li>Bấm <strong>Thêm</strong>.</li>
</ol>

<h2>Sửa, gộp, ngưng một lựa chọn</h2>
<p>Bấm vào thuộc tính, ở tab <strong>Lựa chọn</strong> bấm vào thẻ cần sửa. Số trên thẻ là số mã đang dùng.</p>
<ul>
<li><strong>Xem mã đang dùng</strong>: mở danh sách các mã có lựa chọn đó.</li>
<li><strong>Đổi tên</strong>: mọi mã đang dùng hiện theo tên mới.</li>
<li><strong>Gộp vào lựa chọn khác</strong>: dùng khi một thứ bị ghi hai cách, ví dụ PET và Nhựa PET. Các mã chuyển sang lựa chọn được giữ lại, lựa chọn thừa bị xóa. Không hoàn tác được.</li>
<li><strong>Ngưng dùng</strong>: không chọn mới được nữa, mã cũ vẫn giữ giá trị.</li>
<li><strong>Xóa</strong>: chỉ có khi chưa mã nào dùng.</li>
</ul>

<h2>Đổi phân loại dùng thuộc tính</h2>
<p>Mở thuộc tính, sang tab <strong>Phân loại</strong>, bấm <strong>Chọn phân loại</strong>, tích hoặc bỏ tích rồi <strong>Lưu</strong>. Bỏ tích thì giá trị đã nhập ở các mã vẫn giữ. Muốn xem mỗi phân loại đang có những ô nào thì ở màn danh sách bấm <strong>Theo phân loại</strong>.</p>

<h2>Chia nhóm thuộc tính</h2>
<p>Mỗi nhóm là một thẻ ô nhập ở trang sản phẩm, ví dụ nhóm <strong>Kích thước</strong> gồm Dài, Rộng, Cao.</p>
<ol>
<li>Ở màn <strong>Thuộc tính sản phẩm</strong>, bấm cách xem <strong>Nhóm</strong>.</li>
<li>Bấm <strong>Thêm nhóm</strong>, đặt tên, chọn các thuộc tính rồi bấm <strong>Lưu</strong>. Nhóm có sẵn thì bấm biểu tượng bút chì để sửa.</li>
<li>Bấm mũi tên lên, xuống để đổi thứ tự. Nhóm đứng trên hiện trước ở trang sản phẩm.</li>
</ol>
<p>Mỗi thuộc tính nằm trong một nhóm; muốn chuyển nhanh thì mở thuộc tính đó, đổi ô <strong>Nhóm</strong>. Thuộc tính chưa xếp nhóm nằm ở thẻ <strong>Khác</strong>, hiện sau cùng. Xóa nhóm thì thuộc tính bên trong chuyển về <strong>Khác</strong>, giá trị đã nhập ở các mã giữ nguyên.</p>

<h2>Ai làm được gì</h2>
<table>
<thead><tr><th>Việc</th><th>Quyền cần có</th></tr></thead>
<tbody>
<tr><td>Xem</td><td>Xem sản phẩm</td></tr>
<tr><td>Nhập giá trị cho mã, thêm lựa chọn, thêm mẫu</td><td>Sửa sản phẩm</td></tr>
<tr><td>Sửa, xóa mẫu</td><td>Người tạo mẫu, hoặc Duyệt sản phẩm</td></tr>
<tr><td>Thêm, đổi tên, ngưng, xóa thuộc tính; gộp lựa chọn; chọn phân loại; quản lý nhóm</td><td>Duyệt sản phẩm</td></tr>
</tbody>
</table>""",
        },
        {
            "title": TRA_TT,
            "icon": "search",
            "summary": "Gõ đặc điểm (nắp cổ 28 đỏ) là ra mã, hoặc chọn phân loại rồi lọc từng thuộc tính: nhiều lựa chọn, khoảng số kèm đơn vị, có hoặc không",
            "content": f"""<h2>Tra theo thuộc tính</h2>
<p>Dùng khi biết hàng cần có đặc điểm gì mà không nhớ mã, ví dụ tìm chai cổ 45, dung tích từ 450 đến 500 ML. Màn chỉ để tra cứu. Thuộc tính của từng mã nhập ở trang mã, xem {ref(THUOC_TINH, "bài thuộc tính sản phẩm")}.</p>

<h2>Cách tra</h2>
<ol>
<li>Mở <strong>Sản xuất ▸ Sản phẩm ▸ Tra theo thuộc tính</strong>. Cách nhanh nhất: gõ thẳng đặc điểm vào ô trên cùng, ví dụ <strong>nắp cổ 28 đỏ</strong>, <strong>nhãn 0,5 lít</strong>, <strong>thùng 48x40</strong>. Máy tìm trong thuộc tính đã khai, phân loại hàng, mã và tên; mã phải khớp mọi chữ, mã khớp thuộc tính đứng trước.</li>
<li>Muốn lọc kỹ từng thuộc tính thì bấm vào thẻ của phân loại cần tra. Mỗi thẻ ghi số mã, các thuộc tính lọc được và số mã đã khai thuộc tính. Muốn đổi thì bấm <strong>Tất cả phân loại</strong> hoặc chọn thẳng ở ô phân loại.</li>
<li>Điền các ô lọc theo bảng dưới. Phân loại có nhiều thuộc tính thì bấm <strong>Thêm ... ô lọc</strong> để hiện hết. Trên điện thoại, bấm <strong>Lọc theo thuộc tính</strong> để mở các ô này.</li>
<li>Thu hẹp thêm bằng ô <strong>Tìm mã hoặc tên</strong>, <strong>Mọi thương hiệu</strong>, <strong>Mọi trạng thái</strong>.</li>
<li>Bấm một dòng để mở trang của mã.</li>
</ol>
<table>
<thead><tr><th>Loại ô</th><th>Cách lọc</th></tr></thead>
<tbody>
<tr><td>Ô chọn</td><td>Chọn được nhiều giá trị, mã có một trong các giá trị đó là khớp.</td></tr>
<tr><td>Ô số</td><td>Gõ <strong>Từ</strong>, <strong>Đến</strong> và chọn đơn vị. Máy tự quy đổi: 0,5 Lít tính như 500 ML.</td></tr>
<tr><td>Ô có hoặc không</td><td><strong>Tất cả</strong>, <strong>Có</strong>, <strong>Không</strong>, <strong>Chưa ghi</strong>. Chọn <strong>Chưa ghi</strong> để tìm mã còn thiếu thông tin.</td></tr>
</tbody>
</table>

<h2>Điều cần biết</h2>
<ul>
<li>Mã phải khớp <strong>mọi</strong> ô đang lọc.</li>
<li>Thuộc tính kiểu chữ chỉ hiện thành cột, không có ô lọc.</li>
<li>Cột số chỉ xếp được khi đang lọc theo chính thuộc tính đó.</li>
<li>Đổi phân loại thì các ô lọc thuộc tính bị xóa.</li>
<li>Gửi địa chỉ trang cho người khác thì họ thấy đúng bộ lọc đó, trong phạm vi quyền của họ.</li>
<li>Màn báo <em>Bạn cần quyền xem Phân loại hàng để tra theo thuộc tính.</em> thì nhờ quản trị cấp quyền đó.</li>
</ul>""",
        },
        {
            "title": NHAT_KY_SP,
            "icon": "history",
            "summary": "Tra ai đã tạo, sửa, đổi trạng thái, xem công thức ở sản phẩm, định mức, tên pháp lý và các danh mục",
            "content": f"""<h2>Nhật ký sản phẩm</h2>
<p>Mở <strong>Sản xuất ▸ Sản phẩm ▸ Nhật ký sản phẩm</strong>. Màn gom mọi lượt thay đổi ở sản phẩm, định mức, tên pháp lý, thương hiệu, thuộc tính, phân loại hàng và đơn vị tính, mới nhất đứng trên. Muốn xem lịch sử của riêng một mã thì mở tab <strong>Lịch sử thay đổi</strong> trên trang mã đó.</p>

<h2>Tìm một thay đổi</h2>
<ol>
<li>Gõ vào ô <strong>Tìm trong nội dung</strong>, ví dụ mã hàng.</li>
<li>Thu hẹp bằng ô <strong>Mọi đối tượng</strong>, ô <strong>Mọi hành động</strong> và khoảng ngày.</li>
<li>Bấm một dòng để xem đủ nội dung. Có nút <strong>Mở trang ...</strong> để sang đúng bản ghi; dòng xóa thì không có nút này.</li>
</ol>

<h2>Điều cần biết</h2>
<ul>
<li>Trang này cần quyền <strong>Lịch sử thay đổi</strong> của sản phẩm, xem được sản phẩm thôi thì chưa đủ.</li>
<li>Vào được rồi, bạn chỉ thấy dòng của những đối tượng mình có quyền xem. Ví dụ không có quyền xem định mức thì không có dòng định mức nào.</li>
<li>Lượt <strong>Xem công thức</strong> không hiện sẵn; chọn đúng hành động đó mới thấy.</li>
<li>Dòng đỏ <strong>Xem khi không có quyền</strong>: dữ liệu định mức đã lọt tới người không được cấp quyền. Quản trị cũng nhận chuông. Gặp dòng này thì báo bộ phận kỹ thuật ngay. Người được cấp quyền nhầm thì vẫn là có quyền nên không hiện ở đây.</li>
<li>Hồ sơ và giấy tờ pháp lý nằm ở đối tượng <strong>Tên pháp lý</strong>; cặp mã nhà cung cấp nằm ở <strong>Sản phẩm &amp; Vật tư</strong>.</li>
<li>Trên điện thoại, mỗi lượt là một thẻ.</li>
</ul>""",
        },
        {
            "title": BAO_CAO,
            "icon": "clipboard-list",
            "summary": "Xem mã nào còn thiếu gì trước khi lên đơn, dữ liệu nào khai sai, những mã nào dùng chung một ruột",
            "content": f"""<h2>Báo cáo sản phẩm</h2>
<p>Mở <strong>Sản xuất ▸ Báo cáo sản phẩm</strong>. Mục này nằm ngay dưới <strong>Tổng quan</strong>. Ô <strong>Đang xem</strong> trên cùng chọn một trong ba báo cáo, báo cáo nào bạn chưa có quyền thì không hiện.</p>
<p>Mỗi báo cáo xem từ trên xuống: <strong>dải ô số</strong> (bao nhiêu mã đã đủ, còn thiếu), <strong>biểu đồ</strong>, rồi <strong>danh sách</strong>. Biểu đồ cho biết thiếu gì nhiều nhất, bộ phận nào xử lý, mỗi mã vướng mấy điều. <strong>Bấm một cột</strong> thì danh sách chỉ còn các mã đó, bấm lại để bỏ. Một mã thiếu nhiều điều được đếm ở nhiều cột, nên cộng các cột lại sẽ lớn hơn số mã.</p>
<p>Đường <strong>Số mã còn thiếu theo ngày</strong> (hoặc <strong>Số mã cần sửa theo ngày</strong>) cho biết việc bổ sung dữ liệu có tiến triển không, kèm câu như <em>Giảm 120 mã so với ngày 26/12</em>. Máy ghi số lúc 5 giờ sáng mỗi ngày, giữ đường 90 ngày gần nhất; phải có từ hai ngày mới hiện đường. Đường đổi theo ô <strong>Loại mã</strong>, không theo ô tìm và ô <strong>Thương hiệu</strong>. Người chưa có quyền xem định mức hoặc tên pháp lý thì không thấy đường này.</p>
<table>
<thead><tr><th>Báo cáo</th><th>Trả lời câu hỏi</th><th>Quyền cần có</th></tr></thead>
<tbody>
<tr><td><strong>Chưa đủ điều kiện lên đơn</strong></td><td>Mã đang dùng còn thiếu gì trước khi lên đơn sản xuất?</td><td>Xem sản phẩm</td></tr>
<tr><td><strong>Dữ liệu chưa sạch</strong></td><td>Mã đang dùng khai thiếu hoặc khai lệch chỗ nào?</td><td>Xem sản phẩm</td></tr>
<tr><td><strong>Các mã cùng ruột</strong></td><td>Những mã nào dùng chung một ruột, để gom đơn phối một mẻ?</td><td>Xem định mức</td></tr>
</tbody>
</table>

<h2>Tìm và sửa mã còn thiếu</h2>
<p>Hai báo cáo đầu dùng giống nhau.</p>
<ol>
<li>Biểu đồ <strong>Còn thiếu gì</strong> (hoặc <strong>Cần sửa gì</strong>) ghi số mã của từng điều. Bấm một cột để lọc; bấm nhiều cột thì hiện mã dính <strong>một trong</strong> các điều đó. Điều không có mã nào thì không hiện. Bấm một cột ở <strong>Bộ phận xử lý</strong> để lọc mọi điều của bộ phận đó.</li>
<li>Thu hẹp bằng ô tìm mã, tên, ô <strong>Loại mã</strong> và ô <strong>Thương hiệu</strong>; ô số và biểu đồ đổi theo. Báo cáo <strong>Chưa đủ điều kiện lên đơn</strong> mở sẵn ở thành phẩm, đổi sang bán thành phẩm được.</li>
<li>Ở cột <strong>Cần sửa</strong>, bấm từng điều để mở chỗ sửa: bản định mức, tên pháp lý, đơn vị tính hoặc trang mã. Cột <strong>Bộ phận xử lý</strong> ghi việc thuộc về ai.</li>
<li>Bấm <strong>Xuất Excel</strong> để lấy danh sách đang lọc. Tệp có thêm mỗi điều một cột đánh dấu.</li>
</ol>

<h2>Các điều của báo cáo Chưa đủ điều kiện lên đơn</h2>
<table>
<thead><tr><th>Bộ phận</th><th>Điều</th></tr></thead>
<tbody>
<tr><td>Quản lý dữ liệu</td><td>Chưa có định mức · Định mức có dòng chưa có mã · Dòng thể tích thiếu tỷ trọng · Ghim bản định mức đã hết hiệu lực · Đang tạm ngưng · Chưa có đơn vị tồn</td></tr>
<tr><td>Pháp lý</td><td>Chưa gắn tên pháp lý · Chưa có hồ sơ pháp lý áp dụng · Giấy tờ hết hạn hoặc thiếu</td></tr>
<tr><td>Thiết kế</td><td>Thiết kế chưa duyệt hoặc cần in lại</td></tr>
</tbody>
</table>
<p>Dòng định mức do nơi gia công lo thì được phép không có mã, không tính là thiếu. Tên pháp lý, giấy tờ và thiết kế chỉ xét thành phẩm. Mã đã ngừng không nằm trong báo cáo này.</p>

<h2>Các điều của báo cáo Dữ liệu chưa sạch</h2>
<ul>
<li><strong>Chưa có loại mã</strong>, <strong>Chưa có phân loại hàng</strong>, <strong>Chưa có đơn vị tồn</strong>. Thành phẩm không cần phân loại hàng; phí, dịch vụ không cần phân loại hàng và đơn vị tồn.</li>
<li><strong>Đơn vị chưa có nhóm</strong>: sửa ở trang đơn vị, xem {ref(DON_VI_PL, "bài đơn vị tính")}.</li>
<li><strong>Chưa điền thuộc tính nào</strong>: phân loại hàng của mã có ô thuộc tính mà mã còn trống hết, xem {ref(THUOC_TINH, "bài thuộc tính sản phẩm")}.</li>
<li><strong>Chai và nắp lệch cổ</strong>, <strong>Số chai một thùng lệch định mức</strong>: so thuộc tính của chai, nắp, thùng với bản định mức đang hiệu lực. Bên nào chưa khai thuộc tính thì không so.</li>
<li><strong>Nhãn định mức thiếu hoặc khác tên</strong>: các định mức của cùng một mã phải có dòng <strong>Nhãn</strong> cùng tên. Cột chi tiết ghi bản nào, dòng nào.</li>
</ul>

<h2>Các mã cùng ruột</h2>
<ol>
<li>Chọn một mã ở ô <strong>Cùng ruột với mã…</strong> (mã hàng hoặc mã ruột) để chỉ còn nhóm của nó. Để trống thì xem mọi nhóm.</li>
<li>Đọc các cột <strong>Lượng ruột</strong>, <strong>Quy cách thùng</strong>, <strong>Nơi làm</strong> để gom đơn. Lượng ruột tính cho một đơn vị thành phẩm, chưa cộng hao hụt.</li>
<li>Bấm một dòng để mở bản định mức.</li>
</ol>
<p>Ruột chưa có mã thì cột <strong>Ruột</strong> ghi <em>Chưa có mã, cùng ruột với</em> kèm mã hàng đại diện.</p>

<h2>Điều cần biết</h2>
<ul>
<li>Thiếu quyền xem định mức hoặc tên pháp lý thì các điều lấy từ đó không hiện, nên bạn có thể thấy ít điều hơn người khác.</li>
<li>Xuất Excel cần thêm quyền xuất sản phẩm; báo cáo <strong>Các mã cùng ruột</strong> cần quyền xuất định mức. Tối đa 30.000 dòng, báo cáo cùng ruột 5.000 dòng.</li>
<li>Dòng <em>Có ... giá trị thuộc tính của các mã đã xóa còn sót trong hệ thống</em> thì báo quản trị, bạn không cần làm gì.</li>
<li>Trên điện thoại, mỗi mã là một thẻ.</li>
</ul>""",
        },
        {
            "title": LOI,
            "icon": "circle-alert",
            "summary": "Bảng hiện tượng, nghĩa là và cách làm cho các lỗi hay gặp ở định mức, pháp lý và xuất Excel",
            "content": f"""<h2>Lỗi thường gặp khi lập định mức và khai pháp lý</h2>
<table>
<thead><tr><th>Hiện tượng</th><th>Nghĩa là</th><th>Làm gì</th></tr></thead>
<tbody>
<tr><td>Không có nút <strong>Sửa</strong> ở bản</td><td>Bản không còn là Nháp, hoặc bạn chưa có quyền sửa.</td><td>Bản <strong>Hiệu lực</strong> thì bấm <strong>Lập bản sửa</strong> ({ref(BAN_SUA, "bài lập bản sửa")}).</td></tr>
<tr><td>Không có nút <strong>Lập bản mới</strong> hay <strong>Lập bản sửa</strong></td><td>Chưa có quyền lập định mức.</td><td>Nhờ quản trị gán vai, xem {ref(CR820_QUYEN, "bài quyền")}.</td></tr>
<tr><td>Thanh lưu báo <em>Còn N ô nhập sai</em>, nút <strong>Lưu</strong> tắt</td><td>Có ô số quá trần số lẻ, lượng bằng 0, hao hụt quá 100%...</td><td>Bấm <strong>Đến ô sai</strong>, sửa theo dòng báo đỏ ({ref(GO_SO, "bài gõ số")}).</td></tr>
<tr><td>Ô số báo vàng <em>Dấu chấm là dấu thập phân</em></td><td>Bạn gõ kiểu <code>1.000</code> nhưng ô hiểu là một.</td><td>Gõ <code>1000</code>.</td></tr>
<tr><td>Hộp <strong>Chưa lưu được</strong> liệt kê lỗi theo dòng</td><td>Máy chủ từ chối một số dòng (thiếu mã hoặc mô tả, vòng lặp định mức...).</td><td>Sửa đúng dòng, bấm <strong>Lưu</strong> lại; dòng đang gõ không mất.</td></tr>
<tr><td>Hộp <strong>Nháp đã bị sửa</strong></td><td>Người khác vừa lưu bản nháp này.</td><td><strong>Mở lại bản mới</strong> hoặc <strong>Giữ bản đang gõ</strong> ({ref(LAP_BAN, "bài lập bản")}).</td></tr>
<tr><td>Báo <em>Đang có người sửa định mức, thử lại sau ít giây</em></td><td>Hai thao tác ghi cùng lúc.</td><td>Chờ vài giây rồi bấm lại.</td></tr>
<tr><td>Không thấy tab <strong>Pháp lý</strong>, <strong>Dùng trong sản phẩm</strong>, nút <strong>In</strong></td><td>Thiếu quyền xem tên pháp lý, xem định mức, in định mức. Riêng <strong>Pháp lý</strong> còn ẩn ở mã không cần tên pháp lý như nắp, chai trơn, nguyên liệu.</td><td>Xem {ref(CR820_QUYEN, "bài quyền")}.</td></tr>
<tr><td>Cột <strong>Pháp lý</strong> ở danh sách mã để trống</td><td>Bạn chưa có quyền xem tên pháp lý (hoặc mã chưa gắn tên).</td><td>Không phải lỗi; nhờ quản trị cấp quyền nếu cần.</td></tr>
<tr><td><strong>Xuất Excel</strong> báo quá số dòng</td><td>Kết quả lọc nhiều hơn 5.000 dòng (danh sách sản phẩm: 30.000 dòng).</td><td>Lọc hẹp lại rồi xuất.</td></tr>
<tr><td><strong>Xuất Excel</strong> báo đang có người khác xuất dữ liệu lớn</td><td>Danh sách sản phẩm chỉ cho 2 lượt xuất chạy cùng lúc.</td><td>Chờ ít giây rồi bấm lại.</td></tr>
<tr><td>Bấm <strong>Xóa</strong> các mã đã tích, hộp báo <strong>Giữ lại … mã đang được dùng</strong></td><td>Mã đã có chứng từ, tồn kho, định mức hoặc hồ sơ pháp lý; hộp ghi rõ vướng gì.</td><td>Các mã còn lại vẫn xóa được. Mã giữ lại thì bấm <strong>Đổi trạng thái</strong>, chọn <em>Ngưng</em>.</td></tr>
<tr><td>Không bấm được <strong>Đổi trạng thái</strong> trong hộp đổi trạng thái</td><td>Chưa chọn trạng thái, hoặc chọn <em>Tạm ngưng</em> / <em>Ngưng</em> mà chưa ghi lý do.</td><td>Chọn trạng thái và ghi <strong>Lý do</strong>.</td></tr>
<tr><td>Không thấy nút <strong>Xuất Excel</strong></td><td>Thiếu quyền xuất của màn đó (xuất định mức, xuất sản phẩm...).</td><td>Nhờ quản trị cấp quyền.</td></tr>
<tr><td>Tạo mã xong báo <em>Hãy kiểm tra và tải lại các ảnh còn thiếu</em></td><td>Mã đã tạo nhưng một số ảnh chờ chưa tải lên được.</td><td>Mở trang mã, tải lại ảnh còn thiếu ({ref(ANH_SP, "bài ảnh sản phẩm")}).</td></tr>
<tr><td>Báo lỗi 403, <em>không có quyền</em></td><td>Việc bạn bấm cần quyền mà tài khoản chưa có (hoặc quyền vừa bị rút).</td><td>Đăng nhập lại; nhờ quản trị gán quyền.</td></tr>
</tbody>
</table>
<p>Quay lại {ref(ROOT_TITLE, "trang đầu phần Sản phẩm: lập định mức, tên pháp lý và tra cứu")}.</p>""",
        },
])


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
        print(f"Đã dựng cây Sản phẩm (lập định mức, tên pháp lý và tra cứu): {total} bài (gốc id={root_id}, sort_order={next_order}).")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
