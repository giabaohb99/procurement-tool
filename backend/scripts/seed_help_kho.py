# -*- coding: utf-8 -*-
"""Seed nội dung Trung tâm trợ giúp cho phân hệ KHO (bao-CR-810).

Dựng cây bài viết: 1 thẻ phân hệ (hiện ngoài trang chủ "Các Phân hệ") -> các bài chia theo VIỆC người dùng cần làm: các chữ cần
biết / nhận hàng theo ĐMH / sửa số nhận và ghi phần lệch vào sổ kho / lập phiếu kho / xác nhận, thiếu tồn, duyệt / chuyển giữa hai
kho / chuyển ngăn trong cùng kho / in phiếu / sửa sai và kiểm kê / xem tồn / chi tiết một mã và biểu đồ Hàng vào ra / Báo cáo kho /
báo cáo cuối kỳ cho kế toán / thiết lập kho / Loại nhập xuất / lỗi thường gặp / ô Lô và hộp Chi tiết lô /
số seri / điền đơn vị / hỏi tồn, seri và lập phiếu Nháp bằng Trợ lý AI.

Bài Trợ lý AI (bao-CR-810 công cụ AI Kho, plan `doc/erp/kho/plans/261223-cong-cu-ai-kho/plan.md`): nhãn thẻ lấy từ
`frontend-v2/src/modules/assistant/components/stock-*-proposal-card.tsx`, `approval-proposal-card.tsx`. CHƯA có ảnh: chỗ ảnh
đánh dấu bằng chú thích HTML `<!-- ẢNH: ... -->` (không hiện ra), chụp trên dev xong thì thay bằng `figure(...)`.

Màn nguồn: frontend-v2/src/modules/inventory ở trạng thái dev c65473e1a (19/12/2026) cộng các đợt sau đó trên erp-v2. Nhãn nút in
đậm lấy từ mã giao diện.

Chạy trong container api (chỉ LOCAL; dev do điều phối chạy sau khi dựng; prod theo đợt riêng):
    docker compose exec -T api python scripts/seed_help_kho.py
    docker compose exec -T api python scripts/seed_help_kho.py --dry-run   (chỉ kiểm tiêu đề, KHÔNG ghi)

Idempotent: có thẻ gốc cũ thì xóa nguyên cây con (con trước, cha sau, FK tự tham chiếu không cascade) rồi dựng lại.

Ảnh: để ở `scripts/help_kho/hinh/`, trong bài ghi `figure("<tên tệp>", "<chú thích>")`. Lúc chạy thật ảnh được tải lên kho với key cố
định `{env}/help_center/kho/<tên tệp>` (chạy lại là ghi đè, không sinh bản sao); `--dry-run` chỉ kiểm ảnh có đủ, không tải.

Lưu ý: Nội dung ở đây phải KHỚP với `doc/erp/kho/chuc-nang/09-huong-dan-su-dung-kho.md`.
Hai nơi lệch nhau thì người dùng đọc một đằng, tài liệu nói một nẻo.

Lưu ý: Tiêu đề bài phải KHÁC mọi bài đang có: portal tra ngược slug -> id ngay trên client, trùng tiêu đề là liên kết chéo nhảy
nhầm. Mọi tiêu đề mở đầu bằng "Kho — " và hàm `check_unique_titles` chặn trước khi ghi.

Lưu ý: Phạm vi CHƯA CÓ (không hứa trong bài): chốt sổ tháng, giá tạm khi chưa có hóa đơn, bán nội bộ hai công ty, trả hàng giữ hộ.
"""
import os
import re
import sys
import unicodedata

sys.path.insert(0, "/app")

from sqlalchemy import text  # noqa: E402

import app.core.all_models  # noqa: F401,E402 — nạp đủ mapper trước khi query
from app.core.database import SessionLocal  # noqa: E402
from app.core.storage import env_prefix, upload_fileobj  # noqa: E402
from app.modules.help_center.model import (  # noqa: E402
    HelpArticle,
    HelpHomeItem,
    HelpHomeSection,
)

ROOT_TITLE = "Hướng dẫn sử dụng Kho: nhận hàng, phiếu kho, tồn và báo cáo"


IMAGE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "help_kho", "hinh")
IMAGE_PLACEHOLDER = "__HINH__"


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


def figure(name: str, caption: str) -> str:
    """Ảnh trong bài; đường thật điền lúc ghi (xem `upload_images`)."""
    return (
        f'<p style="text-align:center"><img src="{IMAGE_PLACEHOLDER}/{name}" alt="{caption}" style="max-width:100%" /></p>\n'
        f'<p style="text-align:center"><em>{caption}</em></p>'
    )


def ref(target_title: str, label: str) -> str:
    return (
        f'<a href="/{slugify(target_title)}" '
        'style="color:var(--primary,#2563eb);font-weight:600;text-decoration:underline">'
        f"{label}</a>"
    )


CHU = "Kho — Các chữ cần biết: kho vật lý, ngăn, tình trạng hàng, phiếu kho"
NHAN = "Kho — Nhận hàng theo đơn mua hàng (ĐMH)"
SUA_NHAN = "Kho — Sửa số đã nhận và ghi phần lệch vào sổ kho"
LAP = "Kho — Lập phiếu nhập, xuất, chuyển, điều chỉnh"
DONG = "Kho — Dòng hàng của phiếu: hộp chi tiết dòng và đơn vị giao dịch"
XAC_NHAN = "Kho — Xác nhận phiếu, báo không đủ tồn và duyệt phiếu"
HAI_KHO = "Kho — Chuyển hàng giữa hai kho vật lý"
NGAN = "Kho — Chuyển ngăn trong cùng kho: Kiểm đạt, Phát hiện lỗi, Xử lý xong, chờ hủy"
IN = "Kho — In phiếu kho"
SUA_SAI = "Kho — Sửa sai: xóa nháp, hủy phiếu, kiểm kê"
XEM_TON = "Kho — Xem tồn: Kho tổng, Tồn kho và màn một kho"
MOT_MA = "Kho — Chi tiết một mã và biểu đồ Hàng vào ra"
BAO_CAO = "Kho — Màn Báo cáo kho và ô chọn mẫu báo cáo"
CUOI_KY = "Kho — Báo cáo cuối kỳ gửi kế toán"
THIET_LAP = "Kho — Thêm kho, ngăn riêng, giao thủ kho, mức tối thiểu"
LOAI = "Kho — Màn Loại nhập xuất"
LOI = "Kho — Lỗi thường gặp và câu hay hỏi"
LO = "Kho — Ô Lô trên dòng phiếu, hộp Chi tiết lô và hạn dùng"
SERI = "Kho — Số seri: ghi lúc nhận, chọn lúc xuất, tra đang ở đâu"
DON_VI = "Kho — Điền đơn vị cho mã chưa có đơn vị"
MAN_LO = "Kho — Màn Lô hàng và trang một lô"
TRO_LY = "Kho — Hỏi tồn, số seri và lập phiếu Nháp bằng Trợ lý AI"

BACK = f'<p>Quay lại {ref(ROOT_TITLE, "trang đầu phần Kho")}.</p>'

TREE = {
    "title": ROOT_TITLE,
    "icon": "boxes",
    "summary": "Nhận hàng theo ĐMH, lập và xác nhận phiếu kho, chuyển kho, xem tồn, báo cáo kho và thiết lập kho",
    "content": f"""<h2>Phân hệ Kho dùng để làm gì?</h2>
<p>Phân hệ <strong>Kho</strong> trả lời ba câu hỏi:</p>
<ol>
<li><strong>Đang có bao nhiêu hàng, nằm ở kho nào?</strong> Ví dụ: nắp chai NAP-01 còn 2.000 cái ở Kho Nhà máy A.</li>
<li><strong>Hàng vào ra lúc nào, theo chứng từ nào?</strong> Mỗi lần hàng vào hay ra đều có một <strong>phiếu kho</strong>. Từ số tồn lần ra được phiếu, từ phiếu lần ra được đơn mua hàng.</li>
<li><strong>Hàng tồn đáng bao nhiêu tiền?</strong> Phiếu nhập mang giá; phiếu xuất tự lấy giá bình quân lúc xuất. Kế toán lấy bảng kê để nhập phần mềm kế toán.</li>
</ol>

<h2>Ba luật phải nhớ</h2>
<ol>
<li><strong>Tồn chỉ đổi khi phiếu được xác nhận.</strong> Phiếu còn <strong>Nháp</strong> chưa làm đổi số nào.</li>
<li><strong>Không sửa tay số tồn, không xóa phiếu đã xác nhận.</strong> Ghi sai thì hủy phiếu (máy lập phiếu hủy ngược số) rồi lập lại. Xem {ref(SUA_SAI, "bài sửa sai")}.</li>
<li><strong>Không cho tồn âm, và tồn tính riêng từng công ty.</strong> Hàng của Công ty A không xuất được trên phiếu của Công ty B, dù nằm cùng kho.</li>
</ol>

<h2>Các màn trong menu Kho</h2>
<table>
<thead><tr><th>Nhóm menu</th><th>Màn</th><th>Dùng để</th></tr></thead>
<tbody>
<tr><td>Việc hằng ngày</td><td><strong>Nhận hàng theo ĐMH</strong></td><td>Ghi hàng về theo đơn mua hàng; máy lập phiếu nhập</td></tr>
<tr><td>Việc hằng ngày</td><td><strong>Phiếu kho</strong></td><td>Lập phiếu nhập, xuất, chuyển, điều chỉnh; mở phiếu để xác nhận, hủy, in</td></tr>
<tr><td>Tồn kho</td><td><strong>Kho tổng</strong></td><td>Tồn cả công ty theo từng mã, mỗi kho vật lý một cột</td></tr>
<tr><td>Tồn kho</td><td><strong>Tồn kho</strong></td><td>Tra một mã đang ở đâu, bao nhiêu; chọn dòng để chuyển hủy. Bấm mã để mở <strong>Chi tiết một mã</strong></td></tr>
<tr><td>Tồn kho</td><td><strong>Lô hàng</strong></td><td>Mỗi lô một dòng: còn bao nhiêu, ở kho nào, hạn dùng tới khi nào</td></tr>
<tr><td>Tồn kho</td><td><strong>Mã chưa có đơn vị</strong></td><td>Điền đơn vị tồn cho các mã chưa có, theo gợi ý từ các lần đã mua</td></tr>
<tr><td>Kiểm soát</td><td><strong>Báo cáo kho</strong></td><td>Tổng quan kho và các mẫu báo cáo KB02 đến KB16, xuất Excel</td></tr>
<tr><td>Thiết lập</td><td><strong>Danh mục kho</strong></td><td>Kho vật lý, ngăn riêng, thủ kho, mã kho kế toán, mức tối thiểu</td></tr>
<tr><td>Thiết lập</td><td><strong>Loại nhập xuất</strong></td><td>Danh mục lý do nhập xuất và ngăn đi, ngăn đến của từng loại</td></tr>
</tbody>
</table>
<p>Bấm một dòng ở danh sách là mở màn chi tiết; sửa trong màn chi tiết. Bạn chỉ thấy các màn mình có quyền.</p>

<h2>Đọc theo việc bạn cần làm</h2>
<p><strong>Mới dùng:</strong> {ref(CHU, "các chữ cần biết")} · {ref(LOI, "lỗi thường gặp và câu hay hỏi")}.</p>
<p><strong>Thủ kho, việc hằng ngày:</strong> {ref(NHAN, "nhận hàng theo ĐMH")} · {ref(SUA_NHAN, "sửa số nhận, ghi phần lệch")} · {ref(LAP, "lập phiếu")} · {ref(DONG, "dòng hàng và đơn vị giao dịch")} · {ref(XAC_NHAN, "xác nhận, thiếu tồn, duyệt")} · {ref(HAI_KHO, "chuyển giữa hai kho")} · {ref(NGAN, "chuyển ngăn trong kho")} · {ref(IN, "in phiếu")} · {ref(LO, "ô Lô, hạn dùng")} · {ref(SERI, "số seri")}.</p>
<p><strong>Hỏi Trợ lý AI:</strong> {ref(TRO_LY, "hỏi seri, tồn, lô và nhờ lập phiếu Nháp, xác nhận, duyệt qua Trợ lý")}.</p>
<p><strong>Sửa sai:</strong> {ref(SUA_SAI, "xóa nháp, hủy phiếu, kiểm kê")}.</p>
<p><strong>Xem số:</strong> {ref(XEM_TON, "xem tồn")} · {ref(MOT_MA, "chi tiết một mã, biểu đồ Hàng vào ra")} · {ref(MAN_LO, "màn Lô hàng")} · {ref(BAO_CAO, "màn Báo cáo kho")} · {ref(CUOI_KY, "báo cáo cuối kỳ cho kế toán")}.</p>
<p><strong>Quản lý kho, quản trị:</strong> {ref(THIET_LAP, "thêm kho, ngăn, thủ kho, mức tối thiểu")} · {ref(LOAI, "màn Loại nhập xuất")} · {ref(DON_VI, "điền đơn vị cho mã chưa có đơn vị")}.</p>""",
    "children": [],
}

TREE["children"].extend([
    {
        "title": CHU,
        "icon": "book-open",
        "summary": "Kho vật lý, Kho tổng, ngăn Dùng được / Chờ kiểm / Lỗi / Chờ hủy / Giữ hộ, Loại mã, phiếu kho và ba trạng thái",
        "content": f"""<h2>Các chữ trên màn Kho</h2>
<table>
<thead><tr><th>Chữ</th><th>Nghĩa</th><th>Ví dụ</th></tr></thead>
<tbody>
<tr><td><strong>Kho vật lý</strong></td><td>Một chỗ để hàng có thật: nhà máy, kho thương mại, nơi gia công, kho cảng</td><td>Kho Nhà máy A, Kho B</td></tr>
<tr><td><strong>Kho tổng</strong></td><td>Cộng tồn của mọi kho vật lý, Kho cảng và hàng đang đi đường. Chỉ để xem, không lập phiếu vào Kho tổng</td><td>Tổng nắp NAP-01 của cả công ty</td></tr>
<tr><td><strong>Ngăn</strong></td><td>Phần chia trong một kho vật lý theo tình trạng hàng. Mỗi kho có ngăn <strong>Dùng được</strong>; thêm <strong>Chờ kiểm</strong>, <strong>Lỗi</strong>, <strong>Chờ hủy</strong>, <strong>Giữ hộ</strong> nếu cần</td><td>50 chai móp ở ngăn Lỗi của Kho Nhà máy A</td></tr>
<tr><td><strong>Dùng được</strong></td><td>Hàng bình thường, lấy ra dùng ngay được</td><td>3.000 nắp</td></tr>
<tr><td><strong>Chờ kiểm</strong></td><td>Hàng đã về nhưng chưa kiểm xong; tính vào kho tổng, chưa dùng được</td><td></td></tr>
<tr><td><strong>Lỗi</strong></td><td>Hàng hỏng, móp, sai quy cách; tính vào kho tổng và có giá trị, nhưng không xuất cho sản xuất được</td><td></td></tr>
<tr><td><strong>Chờ hủy</strong></td><td>Hàng chờ tiêu hủy; <strong>không</strong> tính vào kho tổng nhưng vẫn giữ giá trị để biết mất bao nhiêu</td><td></td></tr>
<tr><td><strong>Giữ hộ</strong></td><td>Hàng của người khác gửi ở kho mình; không tính vào tồn của mình, không có giá</td><td></td></tr>
<tr><td><strong>Đang vận chuyển</strong></td><td>Hàng đã rời kho đi, chưa tới kho đến</td><td>100 thùng đang trên xe</td></tr>
<tr><td><strong>Loại mã</strong></td><td>Mã hàng thuộc nhóm lớn nào: Vật tư bao bì, Nguyên liệu, Bán thành phẩm, Thành phẩm, Phí, dịch vụ. Gắn với <strong>mã hàng</strong>, không gắn với kho</td><td>Nhãn NHAN-05 là Vật tư bao bì</td></tr>
<tr><td><strong>Phân loại hàng</strong></td><td>Nhóm nhỏ trong Loại mã, đặt ở màn Sản phẩm</td><td>Nhãn, Nắp, Chai, Thùng</td></tr>
<tr><td><strong>Phiếu kho</strong></td><td>Chứng từ ghi hàng vào ra. Bốn kiểu: <strong>Phiếu nhập</strong>, <strong>Phiếu xuất</strong>, <strong>Phiếu chuyển</strong>, <strong>Phiếu điều chỉnh</strong></td><td></td></tr>
<tr><td><strong>Loại nhập xuất</strong></td><td>Lý do của phiếu. Loại quyết định lấy hàng ở ngăn nào và đưa vào ngăn nào</td><td>Xuất sản xuất theo đơn, Phát hiện lỗi</td></tr>
<tr><td><strong>Nháp / Đã xác nhận / Đã hủy</strong></td><td>Ba trạng thái của phiếu. Nháp chưa đổi tồn; bấm xác nhận thì tồn mới đổi; phiếu đã hủy được gỡ bằng một phiếu hủy ngược số</td><td></td></tr>
<tr><td><strong>Mức tối thiểu</strong></td><td>Số tồn thấp nhất muốn giữ của một mã ở một kho. Xuống dưới mức thì báo thiếu</td><td>NAP-01 ở Kho Nhà máy A tối thiểu 1.000</td></tr>
<tr><td><strong>Mã kho kế toán</strong></td><td>Mã của kho bên phần mềm kế toán. Một kho vật lý một mã</td><td></td></tr>
</tbody>
</table>

<h2>Vì sao không còn ngăn Bao bì, Nguyên liệu, Thành phẩm?</h2>
<p>Trước đây mỗi kho chia ngăn theo loại hàng (bao bì, nguyên liệu, thành phẩm). Đó chỉ là cách gom số chứ không phải chỗ để hàng riêng. Nay đó là <strong>Loại mã</strong> của mã hàng: muốn xem riêng bao bì thì lọc theo Loại mã, muốn hẹp hơn (chỉ nắp, chỉ nhãn) thì lọc <strong>Phân loại hàng</strong>.</p>

<h2>Người lập phiếu chỉ trả lời hai câu</h2>
<p><strong>Hàng ở kho nào</strong> (chọn kho vật lý) và <strong>làm việc gì</strong> (chọn loại nhập xuất). Máy tự biết lấy hàng ở ngăn nào và đưa vào ngăn nào. Một phiếu chỉ đi từ một ngăn: muốn trả nhà cung cấp cả hàng tốt lẫn hàng lỗi thì lập hai phiếu. Xem {ref(LAP, "bài lập phiếu")}.</p>
{BACK}""",
    },
    {
        "title": NHAN,
        "icon": "package-check",
        "summary": "Mở đơn, Ghi lần nhận: lần giao, kho nhận, tình trạng hàng, số lượng, nhập theo quy cách (số thùng, quy cách), ngày nhận, lô, kiểm lúc giao; các lỗi hay gặp",
        "content": f"""<h2>Ai làm, khi nào</h2>
<p>Thủ kho của kho nhận, khi xe hàng của nhà cung cấp tới. Danh sách chỉ hiện đơn mua hàng đã duyệt có hàng về kho bạn được giao.</p>

<h2>Tìm đơn</h2>
<ol>
<li>Vào <strong>Kho ▸ Nhận hàng theo ĐMH</strong>.</li>
<li>Gõ vào ô tìm số ĐMH, mã MISA, nhà cung cấp hoặc mã hàng. Lọc thêm theo <strong>Kho nhận</strong>, <strong>Công ty</strong>, <strong>Thương hiệu</strong>, <strong>Tiến độ nhận</strong> và ngày hẹn giao.</li>
<li>Bấm dòng đơn để mở trang <strong>Nhận hàng</strong> của đơn đó.</li>
</ol>
<p>Ô <strong>Tiến độ nhận</strong> có: <em>Chưa nhận đủ</em> (gộp Chờ nhận và Nhận một phần, để xem mọi đơn còn treo), <em>Chờ nhận</em>, <em>Nhận một phần</em>, <em>Đã nhận đủ</em>, và <em>Lệch sổ kho</em> (đơn có lần giao đã nhận bên Thu mua mà sổ kho chưa có, tức lần giao có nút <strong>Ghi vào sổ kho</strong>).</p>
<p>Ô ngày hẹn giao: <em>Hẹn hôm nay</em>, <em>Hẹn tuần này</em> (thứ Hai tới Chủ nhật), <em>Quá hẹn</em> (hẹn tới hôm qua mà chưa nhận đủ), <em>Chọn khoảng ngày…</em>. Máy chỉ tính lần giao chưa nhận đủ. Ví dụ sáng thứ Hai chọn <em>Hẹn tuần này</em> để biết tuần này đơn nào sẽ về mà chuẩn bị chỗ; chọn <em>Quá hẹn</em> để báo thu mua đôn đốc nhà cung cấp.</p>
<p>Bấm tiêu đề cột <strong>Hẹn giao gần nhất</strong> để xếp theo ngày hẹn; đơn không có ngày hẹn luôn nằm cuối.</p>

<h2>Đọc trang một đơn</h2>
<p>Mỗi mã hàng là một thẻ: dòng số <strong>Đặt</strong>, <strong>Đã nhận</strong>, <strong>Còn lại</strong>, và bảng các lần giao (<strong>Lần</strong>, <strong>Kho</strong>, <strong>SL giao</strong>, <strong>Ngày hẹn</strong>, <strong>Đã nhận</strong>, <strong>Số lần nhận</strong>, <strong>Đối chiếu</strong>, <strong>Kiểm lúc giao</strong>...). Cột Kho ghi tên kho, cùng tên ở các lần nhận. <strong>Số lần nhận</strong> là số phiếu nhập kho của lần giao; ghi <em>0</em> khi lần giao đã nhận bên Thu mua mà chưa có phiếu kho (ví dụ nhận trước khi dùng sổ kho). Bấm một dòng lần giao để mở phần chi tiết: các lần nhận đã ghi, nút <strong>Nhật ký</strong>.</p>

<h2>Ghi một lần nhận</h2>
<ol>
<li>Ở thẻ mã hàng bấm <strong>Ghi lần nhận</strong> (hoặc <strong>Ghi lần nhận cho lần giao này</strong> trong phần chi tiết lần giao).</li>
<li><strong>Lần giao</strong>: chọn lần đang tới, ví dụ <em>Lần 1 (Kế hoạch) · còn thiếu 500 cái</em>. Hàng tới ngoài kế hoạch thì chọn <em>Lần nhận ngoài kế hoạch (thêm mới)</em>.</li>
<li><strong>Kho nhận</strong>: chọn kho vật lý nhận hàng. Máy điền sẵn kho của lần nhận trước của dòng đó (hoặc của dòng khác cùng đơn), không thì kho ghi trên đơn. Đơn ghi kho chưa phải kho vật lý (ví dụ tên kho chưa có trong danh mục <em>Kho</em>) thì ô để trống, kèm câu <em>ĐMH ghi kho …, chưa phải kho vật lý; chọn kho nhận thật</em>: chọn đúng kho hàng về.</li>
<li><strong>Tình trạng hàng</strong>: <em>Dùng được</em> (mặc định) hoặc <em>Lỗi</em> nếu hàng móp, rách. Ô <strong>Vào ngăn</strong> cho biết máy sẽ để hàng vào ngăn nào, chỉ để xem.</li>
<li><strong>Số lượng</strong> theo đơn vị trên đơn mua hàng và <strong>Ngày nhận</strong> (không được là ngày tương lai). Mở hộp ra là nhập thẳng: đơn đặt theo Chai thì gõ số chai. Hàng tới theo thùng, kiện thì dùng <strong>Nhập theo quy cách</strong>, xem mục dưới.</li>
<li><strong>Lô</strong> (tùy chọn): hàng có số lô, hạn dùng thì bấm <strong>Thêm lô</strong>, điền <strong>Số lô</strong>, <strong>Ngày sản xuất</strong>, <strong>Hạn dùng</strong>, <strong>Số lượng</strong>. Gõ số lô thì máy gợi ý các lô đã có của mã (cùng nhà cung cấp trên đơn); chọn lô cũ thì hai ngày tự điền. Gõ trùng lô cũ mà ngày khác thì dưới dòng ghi <em>lô … đã có, ngày cũ là …; máy giữ ngày cũ</em>. Một lần nhận có nhiều lô thì bấm <strong>Thêm lô</strong> lần nữa. Mã đã khai số ngày hạn dùng thì chọn ngày sản xuất là máy tự điền hạn dùng, sửa lại được. Tổng các lô nhỏ hơn số nhận thì hộp ghi <em>Còn … chưa gán lô</em>: phần đó máy ghi thành hàng không lô. Ví dụ nhận 40 thùng, lô L01 25 thùng, lô L02 10 thùng: còn 5 thùng không lô. Không cần lô thì bỏ qua bước này. Kho chưa dùng sổ kho thì không có nút <strong>Thêm lô</strong>.</li>
<li><strong>Số seri</strong> (tùy chọn): hàng có số riêng từng cái thì bấm <strong>Số seri</strong>, hoặc nút <strong>Seri</strong> ở dòng lô, rồi dán, quét hay gõ dải số; xem {ref(SERI, "bài Số seri")}.</li>
<li><strong>Kiểm lúc giao</strong> (tùy chọn): bấm <em>Đạt</em>, <em>Thiếu</em>, <em>Lỗi</em> hoặc ghi ngắn tối đa 20 ký tự. Ô này chỉ nói về số lượng và bao bì khi hàng tới, không phải kết quả kiểm nghiệm của Lab.</li>
<li>Bấm <strong>Xác nhận</strong>.</li>
</ol>
<h2>Nhập theo quy cách (đếm theo thùng)</h2>
<p>Ví dụ đơn đặt 480 Chai, xe chở tới 10 thùng, mỗi thùng 24 chai:</p>
<ol>
<li>Dưới ô <strong>Số lượng</strong> bấm <strong>Nhập theo quy cách (Thùng, Hộp, Kiện...)</strong>. Hộp hiện ba ô <strong>Số kiện hàng</strong>, <strong>Đơn vị đóng gói</strong>, <strong>Quy cách</strong> và ô <strong>Số vào kho</strong>.</li>
<li>Gõ <strong>Số kiện hàng</strong> 10, chọn <strong>Đơn vị đóng gói</strong> <em>Thùng</em>.</li>
<li>Ô <strong>Quy cách</strong> chỉ có các quy cách của Thùng. Nhà cung cấp trên đơn đã giao mã này lần nào thì quy cách lần trước của họ chọn sẵn (ghi <em>lần trước của nhà cung cấp này</em>). Chưa có thì gõ số, ví dụ 36, rồi chọn dòng <em>Dùng 1 Thùng = 36 Chai</em>; lần sau số này tự có trong danh sách.</li>
<li><strong>Số vào kho</strong> tự điền 10 × 24 = 240 Chai. Thùng cuối thiếu 2 chai thì sửa thành 238: dưới ô ghi <em>Thiếu 2 Chai so với 10 Thùng × 24 = 240</em>, nút <strong>Tính lại</strong> trả về số máy tính. Đổi số thùng hay quy cách thì máy tính lại, số sửa tay không giữ.</li>
<li>Bấm <strong>Xác nhận</strong>: kho cộng 238 Chai, đơn còn 242 Chai.</li>
</ol>
{figure("quy-cach-o-chon.webp", "Ô Quy cách: mã chưa có quy cách Hộp nào, gõ 50 rồi chọn Dùng 1 Hộp = 50 Cái; chưa chọn thì dưới ô nhắc chọn quy cách")}
{figure("quy-cach-nhan-hang.webp", "Hộp Ghi lần nhận theo quy cách: 40 Bao × 50 = 2.000 Cái, đếm thực tế 1.990 nên sửa tay, dưới ô ghi Thiếu 10 Cái so với 40 Bao × 50 = 2.000")}
<ul>
<li><strong>Máy nhớ quy cách riêng cho từng nhà cung cấp.</strong> Ví dụ cùng một mã, nhà A giao thùng 24, nhà B giao thùng 20. Lần đầu nhận 10 thùng của nhà B, máy không chọn sẵn số nào; số 24 vẫn có trong danh sách nhưng ghi là của nhà A. Đếm đúng 20 thì gõ 20, kho cộng 200 Chai. Từ lần sau máy chọn sẵn 20 cho đơn của nhà B, 24 cho đơn của nhà A.</li>
<li><strong>Không bắt buộc quy cách.</strong> Kiện mỗi kiện một số khác nhau: chọn <em>Kiện</em>, ở ô <strong>Quy cách</strong> chọn <em>Không có quy cách</em>, gõ tổng (ví dụ 2.150) vào <strong>Số vào kho</strong>.</li>
<li>Muốn quay lại gõ số chai thì bấm <strong>Nhập thẳng số Chai</strong> (theo tên đơn vị của mã); số vừa tính được giữ.</li>
<li><strong>Đơn đặt theo Thùng</strong> (đơn vị trên đơn khác đơn vị tồn): hộp mở sẵn phần quy cách, đơn vị đóng gói khóa theo đơn. Đơn ghi đã nhận theo số thùng, kho ghi số vào kho. Ví dụ đặt 20 Thùng, nhận 10 Thùng, sửa còn 238 Chai: đơn đã nhận 10 Thùng, kho cộng 238 Chai.</li>
<li>Kg với Gram, Lít với ML: máy tự đổi theo hệ số chung, không có nút quy cách. Kho chưa dùng sổ kho cũng không có nút này.</li>
<li>Có quy cách thì <strong>lô</strong> và <strong>seri</strong> chia theo <strong>Số vào kho</strong> (đơn vị tồn), vì số này sửa tay được.</li>
</ul>
<p>Sau khi ghi, mục <strong>Các lần nhận</strong> ghi <em>10 Thùng × 24, vào kho 238 Chai</em> kèm câu <em>Thiếu 2 Chai so với 10 Thùng × 24</em>; cột <strong>Đối chiếu</strong> của lần giao ghi <em>Kho thực nhập 238 Chai, thiếu 2</em>, Thu mua thấy cùng câu ở đơn mua hàng. Bản in phiếu nhập ghi câu thiếu, thừa ở ghi chú dòng.</p>

<p><strong>Kết quả:</strong> máy lập phiếu nhập đã xác nhận mang giá theo đơn (thủ kho không thấy giá), tồn tăng ngay, đơn mua hàng cập nhật số đã nhận. Thông báo <em>Đã ghi lần nhận, phiếu PN…</em>. Bấm số phiếu ở mục <strong>Các lần nhận</strong> để mở phiếu kho. Lần nhận có lô thì dưới số phiếu liệt kê từng lô kèm ngày sản xuất, hạn dùng và số lượng; phần không lô ghi <em>Không lô</em>. Lần nhận theo quy cách thì số từng lô theo đơn vị kho.</p>
<p>Một lần giao có cả hàng tốt và hàng lỗi: ghi hai lần nhận, một lần <em>Dùng được</em>, một lần <em>Lỗi</em>. Ví dụ giao 1.000 nhãn, 980 tốt, 20 rách: lần đầu 980 Dùng được, lần hai 20 Lỗi.</p>

<h2>Cảnh báo không chặn</h2>
<ul>
<li><em>Tổng nhận … vượt SL đặt …; vẫn ghi được.</em> Nhận dư vẫn ghi; thu mua xử lý phần chênh.</li>
<li><em>Dòng của đơn chưa tới bước Đã đặt hàng; vẫn ghi được.</em> Thẻ mã hàng có nhãn <em>Đơn chưa tới bước Đã đặt hàng</em>: đơn đã duyệt nhưng Thu mua chưa chuyển dòng sang Đã đặt hàng. Hàng tới thì cứ ghi lần nhận.</li>
</ul>

<h2>Lỗi hay gặp</h2>
<table>
<thead><tr><th>Hiện tượng</th><th>Nghĩa là</th><th>Làm gì</th></tr></thead>
<tbody>
<tr><td><em>Chưa được giao kho nào. Liên hệ quản lý kho để được giao.</em></td><td>Tài khoản có vai thủ kho nhưng chưa được gán vào kho</td><td>Quản trị gán ở {ref(THIET_LAP, "Danh mục kho, tab thủ kho")}</td></tr>
<tr><td>Không thấy đơn trong danh sách</td><td>Đơn về kho khác, đơn chưa duyệt, hoặc đã nhận đủ</td><td>Hỏi thu mua kho nhận trên đơn; bỏ bớt bộ lọc</td></tr>
<tr><td>Nút <strong>Ghi lần nhận</strong> mờ, dưới nút ghi lý do</td><td>Ví dụ <em>Đơn đã hoàn thành</em>, <em>Dòng không thuộc kho bạn được giao</em>, <em>Bạn chỉ có quyền xem</em></td><td>Đọc lý do; cần thì báo quản lý kho</td></tr>
<tr><td><em>… chưa có ngăn Lỗi …; thêm ở màn Danh mục kho hoặc chọn tình trạng hàng khác</em></td><td>Kho chưa có ngăn Lỗi</td><td>Nhờ quản lý kho thêm ngăn, xem {ref(THIET_LAP, "bài thiết lập")}</td></tr>
<tr><td><em>Phiếu nháp … nằm lại; sửa chỗ vướng rồi bấm Thử ghi lại sổ kho ở đầu màn</em></td><td>Phiếu nhập chưa xác nhận được (ví dụ thiếu quy cách)</td><td>Sửa chỗ vướng rồi bấm <strong>Thử ghi lại sổ kho</strong>; đừng ghi lại lần nhận</td></tr>
<tr><td><em>Số nhận trên đơn đã lưu nhưng chưa biết 1 Thùng bằng bao nhiêu Chai của mã … với nhà cung cấp này, nên chưa sang sổ kho …</em> (ở mục <strong>Phần chờ ghi sang bên kia</strong>)</td><td>Thu mua đã ghi số nhận theo Thùng trên đơn, mà kho chưa nhận mã này theo Thùng của nhà cung cấp đó lần nào, nên máy không biết một thùng có bao nhiêu</td><td>Mở màn Nhận hàng của đơn, ở dòng chờ bấm <strong>Chọn quy cách</strong>, chọn gợi ý hoặc gõ 1 Thùng bằng bao nhiêu Chai rồi bấm <strong>Ghi vào sổ kho</strong>. Ví dụ đơn ghi 10 Thùng, chọn 1 Thùng = 24 Chai: kho cộng 240 Chai, số đã nhận trên đơn vẫn là 10. Máy nhớ số này cho nhà cung cấp đó, lần sau tự đổi. <strong>Đừng ghi thêm lần nhận</strong>: đơn đang ghi 10 Thùng, ghi thêm 10 là thành 20. Chưa thấy nút thì nhờ Thu mua đưa số nhận của lần giao về như cũ, rồi thủ kho ghi lần nhận kèm quy cách</td></tr>
<tr><td><em>Mã … chưa có đơn vị tồn … Lần nhận này chưa được lưu …</em></td><td>Thủ kho bấm Ghi lần nhận cho mã chưa có đơn vị Kho đếm, mà máy chưa chắc chọn đơn vị nào: đơn ghi Chai, Hộp, Thùng... (có thể chỉ là cách mua), hoặc các lần mua ghi nhiều đơn vị khác nhau</td><td>Vào <strong>Kho ▸ Mã chưa có đơn vị</strong> chọn đơn vị tồn cho mã (hoặc nhờ người khai mã), xem {ref(DON_VI, "bài điền đơn vị")}, rồi ghi lại lần nhận</td></tr>
<tr><td><em>Mã … chưa có đơn vị tồn … Số nhận trên đơn đã lưu, chỉ phần sang sổ kho đang chờ …</em></td><td>Thu mua đã gõ số nhận trên đơn. Số trên đơn đã lưu, tồn kho chưa tăng</td><td>Chọn đơn vị ở <strong>Kho ▸ Mã chưa có đơn vị</strong> rồi bấm <strong>Ghi đơn vị</strong>: máy tự ghi phần đang chờ vào sổ kho. <strong>Không ghi lại lần nhận</strong>: đơn đã nhận 10, ghi thêm 10 nữa là thành 20</td></tr>
<tr><td><em>Kho … là kho vật lý chưa có ngăn Dùng được đang dùng, máy không biết xếp hàng vào ngăn nào …</em> (ở mục <strong>Phần chờ ghi sang bên kia</strong>)</td><td>Đơn ghi một kho vật lý chưa có ngăn Dùng được. Số trên đơn đã lưu, tồn kho chưa tăng</td><td>Người quản lý kho thêm ngăn Dùng được ở màn <strong>Danh mục kho</strong>, rồi bấm <strong>Thử ghi lại sổ kho</strong>. Không ghi lại lần nhận</td></tr>
<tr><td><em>Kho tổng là Kho tổng (chỉ cộng số, không giữ hàng) …</em> (ở mục <strong>Phần chờ ghi sang bên kia</strong>)</td><td>Lần giao trên đơn ghi Kho tổng, mà Kho tổng chỉ cộng số của các kho</td><td>Thu mua đổi kho của lần giao trên đơn sang một kho vật lý hoặc một ngăn, rồi bấm <strong>Thử ghi lại sổ kho</strong></td></tr>
<tr><td><em>Đơn đặt theo Thùng: đếm theo Thùng, số vào kho sửa được</em></td><td>Đơn đặt theo đơn vị đóng gói mà đếm theo đơn vị khác</td><td>Đếm theo đúng đơn vị trên đơn; lệch thì sửa ô <strong>Số vào kho</strong></td></tr>
<tr><td><em>Không quy cách: gõ tổng số vào kho</em></td><td>Chọn <em>Không có quy cách</em> mà chưa gõ tổng</td><td>Gõ tổng vào <strong>Số vào kho</strong></td></tr>
<tr><td>Ghi sai số đã lưu</td><td></td><td>Bấm <strong>Sửa số nhận</strong>, xem {ref(SUA_NHAN, "bài sửa số nhận")}</td></tr>
</tbody>
</table>
{BACK}""",
    },
    {
        "title": SUA_NHAN,
        "icon": "file-pen-line",
        "summary": "Sửa số nhận, Hủy lần nhận, Ghi vào sổ kho phần lệch, Sửa kiểm lúc giao, Thử ghi lại sổ kho, Bỏ qua phần chờ",
        "content": f"""<h2>Sửa số đã nhận</h2>
<p>Ví dụ đếm được 980 nhưng gõ nhầm 890.</p>
<ol>
<li>Mở đơn ở <strong>Nhận hàng theo ĐMH</strong>, bấm dòng lần giao, tìm lần nhận ở mục <strong>Các lần nhận</strong>.</li>
<li>Bấm <strong>Sửa số nhận</strong>. Hộp ghi: máy hủy phiếu này rồi ghi lần nhận mới cùng kho, cùng ngày với số mới; đơn mua hàng tự cập nhật.</li>
<li>Gõ <strong>Số nhận mới</strong> (980) và <strong>Lý do sửa</strong> (bắt buộc), bấm <strong>Sửa số nhận</strong>.</li>
</ol>
<p>Kết quả: phiếu cũ thành <em>Đã hủy</em>, có phiếu nhập mới với số 980. Lý do ghi vào nhật ký lần giao (nút <strong>Nhật ký</strong>).</p>
<p><strong>Lần nhận theo quy cách</strong>: hộp mở lại <strong>Số kiện hàng</strong>, <strong>Đơn vị đóng gói</strong>, <strong>Quy cách</strong> và <strong>Số vào kho</strong> của lần cũ; sửa ô nào cần rồi ghi lý do. Ví dụ lần cũ 10 Thùng × 24, vào kho 238 Chai, đếm lại được 239: sửa <strong>Số vào kho</strong> thành 239. Bấm <strong>Nhập thẳng số Chai</strong> thì lần mới ghi kiểu nhập thẳng, máy bỏ quy cách của lần cũ.</p>
<p><strong>Lần nhận nhiều lô</strong>: hộp hiện từng lô (ví dụ <em>Lô L01 · NSX 01/12/2026</em>, <em>Không lô</em>) kèm số đang ghi. Gõ số mới vào đúng lô cần sửa, lô không đổi để nguyên; gõ 0 là bỏ lô đó. Không để mọi lô về 0: muốn bỏ cả lần nhận thì bấm <strong>Hủy lần nhận</strong>. Lần nhận một lô sửa một ô như trên, lô giữ nguyên.</p>
<p><strong>Lần nhận nhiều lô theo quy cách</strong>: số từng lô ghi theo đơn vị kho (ví dụ 100 Chai, 138 Chai), kể cả đơn đặt theo Thùng. Ô <strong>Số Thùng</strong> (theo tên đơn vị đóng gói của lần cũ) điền sẵn số cũ, sửa được khi trả lại thùng nguyên. Ví dụ lần cũ 10 Thùng × 24, lô L01 100 Chai, lô L02 138 Chai, trả 1 thùng của lô L02: gõ <strong>Số Thùng</strong> 9, lô L02 114. Dưới bảng ghi <em>Thiếu 2 Chai so với 9 Thùng × 24 = 216</em>. Đơn ghi đã nhận 9 Thùng, kho còn 214 Chai.</p>
<p>Có phiếu không sửa số ở đây được, ví dụ các dòng của phiếu không cùng một lần giao. Máy báo <em>… nên không sửa số ở đây được: hủy phiếu ở màn Phiếu kho rồi ghi lần nhận mới</em>: làm đúng hai việc đó theo thứ tự, xem {ref(SUA_SAI, "bài sửa sai")}.</p>

<h2>Hủy hẳn một lần nhận</h2>
<p>Bấm <strong>Hủy lần nhận</strong>, ghi <strong>Lý do hủy</strong>, bấm <strong>Hủy lần nhận</strong>. Máy lập phiếu hủy ngược lại và trừ số nhận trên đơn mua hàng.</p>

<h2>Ghi phần lệch vào sổ kho</h2>
<p>Cột <strong>Đối chiếu</strong> có nhãn đỏ <strong>Lệch</strong> khi đơn mua hàng ghi đã nhận nhiều hơn sổ kho. Ví dụ đơn ghi đã nhận 1.000, sổ kho mới có 800. Rê chuột lên nhãn để đọc lệch bao nhiêu, vì sao và phải làm gì, ví dụ <em>Đơn đã nhận nhiều hơn sổ kho 200 Cái, phần này chưa vào sổ kho: bấm Ghi vào sổ kho để ghi bù</em>. Chưa ghi bù được thì câu nêu lý do, ví dụ kho chưa bật sổ kho hoặc mã không quản tồn. Sổ kho nhiều hơn đơn thì cũng hiện <em>Lệch</em>: xem lại các lần nhận, lần nào thừa thì hủy.</p>
<ol>
<li>Bấm dòng lần giao đó, bấm <strong>Ghi vào sổ kho 200 cái</strong>.</li>
<li>Ô <strong>Số ghi vào sổ kho</strong> điền sẵn phần lệch (200), sửa nhỏ hơn được, không vượt.</li>
<li>Bấm <strong>Ghi vào sổ kho</strong>. Máy lập phiếu nhập cho phần còn thiếu; số đã nhận trên đơn giữ nguyên.</li>
</ol>
<p>Số đã nhận trên đơn sai thì nhờ Thu mua sửa đơn trước, đừng ghi vào sổ kho.</p>
<p>Đơn ghi <strong>kho vật lý</strong> (không ghi ngăn) thì số Thu mua gõ trên đơn vào ngăn <strong>Dùng được</strong> của kho đó; Thu mua giảm số thì trừ ở đúng ngăn ấy. Ví dụ đơn ghi Kho Nhà máy A, đã nhận 20: ngăn Dùng được của Kho Nhà máy A cộng 20. Đơn đã nhận từ trước mà còn nhãn <strong>Lệch</strong> thì bấm <strong>Ghi vào sổ kho</strong> ở lần giao để ghi bù.</p>

<h2>Sửa kiểm lúc giao</h2>
<p>Bấm bút chì ở cột <strong>Kiểm lúc giao</strong> (chú thích <em>Sửa kiểm lúc giao (không đổi số lượng)</em>), chọn <em>Đạt</em>, <em>Thiếu</em>, <em>Lỗi</em> hoặc ghi ngắn, bấm <strong>Lưu</strong>. Việc này không đổi số lượng.</p>

<h2>Khi đơn còn phần chưa ghi</h2>
<p>Đầu trang báo <em>Đơn còn phần chưa ghi xong giữa đơn mua hàng và sổ kho</em> và có nút <strong>Thử ghi lại sổ kho</strong>. Mở từng lần giao, đọc mục <strong>Phần chờ ghi sang bên kia</strong> để biết lý do. Câu lý do nói rõ ai làm gì (Thu mua, thủ kho hay người quản lý kho): làm xong thì bấm nút. Có hai trường hợp bấm nút không giải quyết được: đơn vị phiếu kho khác đơn vị trên đơn, và lần giao hoặc đơn đã bị xóa; câu lý do sẽ chỉ tới <strong>Bỏ qua</strong>. Người có quyền duyệt phiếu kho có thêm nút <strong>Bỏ qua</strong> (bắt ghi lý do) khi đã xử lý tay xong.</p>
{BACK}""",
    },
    {
        "title": LAP,
        "icon": "clipboard-list",
        "summary": "Tạo phiếu, chọn Loại nhập xuất, Kho, Lấy từ / Đưa vào, Kho đến, thêm dòng, Theo ĐMH, Lưu nháp, Kiểm tồn",
        "content": f"""<h2>Các bước chung</h2>
<ol>
<li>Vào <strong>Kho ▸ Phiếu kho</strong>, bấm <strong>Tạo phiếu</strong>, chọn <strong>Phiếu nhập</strong>, <strong>Phiếu xuất</strong>, <strong>Phiếu chuyển</strong> hoặc <strong>Phiếu điều chỉnh</strong>.</li>
<li>Chọn <strong>Loại nhập xuất</strong> trước (ví dụ <em>Xuất sản xuất theo đơn</em>), rồi <strong>Ngày phiếu</strong>, <strong>Công ty</strong>.</li>
<li><strong>Kho</strong> (phiếu chuyển là <strong>Kho giao</strong>): chọn kho vật lý. Danh sách chia nhóm <em>Nhà máy</em>, <em>Nơi gia công</em>, <em>Thương mại</em>, <em>Kho cảng</em>. Thủ kho chỉ thấy kho mình.</li>
<li>Xem ô <strong>Lấy từ</strong> (mọi phiếu trừ phiếu nhập), và ô <strong>Kho đến</strong> hoặc <strong>Đưa vào</strong> (phiếu chuyển). Cách đọc ở mục dưới.</li>
<li>Bấm <strong>Thêm dòng</strong>, chọn mã hàng, gõ <strong>Số thực</strong>. Hàng có lô, có số seri thì xem {ref(LO, "bài ô Lô")} và {ref(SERI, "bài Số seri")}; không có thì bỏ qua. Phiếu <em>Nhập mua</em> và <em>Xuất trả nhà cung cấp</em> có nút <strong>Theo ĐMH</strong>: chọn dòng đơn mua hàng, bấm <strong>Thêm vào phiếu</strong>, không phải gõ giá.</li>
<li>Bấm <strong>Lưu nháp</strong>. Phiếu có số tạm, có số chính thức khi xác nhận.</li>
<li>Bấm <strong>Kiểm tồn</strong> để xem tồn trước, tồn sau của từng dòng. Sửa phiếu xong màn nhắc <em>bấm Kiểm tồn để tính lại</em>.</li>
<li>Xác nhận, xem {ref(XAC_NHAN, "bài xác nhận")}.</li>
</ol>

<h2>Ô Lấy từ và Đưa vào</h2>
<p>Loại nhập xuất quyết định ngăn. Một phiếu chỉ lấy hàng từ <strong>một</strong> ngăn.</p>
<table>
<thead><tr><th>Loại nhập xuất</th><th>Ô Lấy từ</th><th>Ô Kho đến / Đưa vào</th></tr></thead>
<tbody>
<tr><td>Xuất sản xuất theo đơn, Xuất cho tặng, Xuất mẫu thử, Xuất đưa vào chi phí, Xuất bán nội bộ, Xuất bán cho nơi gia công</td><td>Chỉ xem: <em>Dùng được · Kho …</em></td><td>(hàng ra khỏi kho)</td></tr>
<tr><td>Xuất xử lý hàng lỗi</td><td>Chỉ xem: <em>Lỗi</em></td><td>(ra)</td></tr>
<tr><td>Xuất hủy</td><td>Chỉ xem: <em>Chờ hủy</em></td><td>(ra)</td></tr>
<tr><td>Xuất trả nhà cung cấp, Xuất hao hụt, đổ bỏ, Xuất khác</td><td>Bạn chọn: <em>Dùng được</em>, <em>Chờ kiểm</em> hoặc <em>Lỗi</em></td><td>(ra)</td></tr>
<tr><td>Chuyển kho, Chuyển thương hiệu, Đổi lô, gộp lô</td><td>Bạn chọn</td><td><strong>Kho đến</strong>: chọn kho vật lý khác</td></tr>
<tr><td>Kiểm đạt, Phát hiện lỗi, Xử lý xong, Chuyển chờ hủy</td><td>Chỉ xem (Chuyển chờ hủy: bạn chọn)</td><td><strong>Đưa vào</strong> chỉ xem, cùng kho; xem {ref(NGAN, "bài chuyển ngăn")}</td></tr>
<tr><td>Điều chỉnh (kiểm kê, khác...)</td><td>Bạn chọn, có cả <em>Chờ hủy</em></td><td></td></tr>
</tbody>
</table>
<p>Ví dụ: trả nhà cung cấp 50 chai lỗi và 100 chai tốt ở Kho Nhà máy A. Lập phiếu thứ nhất <em>Xuất trả nhà cung cấp</em>, Lấy từ <em>Lỗi</em>, 50 chai; phiếu thứ hai cùng loại, Lấy từ <em>Dùng được</em>, 100 chai.</p>
<p>Kho chưa có ngăn cần dùng thì dưới ô báo <em>Kho … chưa có ngăn …; thêm ở Danh mục kho.</em></p>
<p>Ngăn của bảng trên là cài đặt sẵn; quản trị đổi được ở {ref(LOAI, "màn Loại nhập xuất")}, nên kho bạn có thể khác đôi chút. Ô chỉ xem luôn ghi đúng ngăn máy sẽ dùng.</p>

<h2>Phiếu nhập: Tình trạng hàng chọn ở từng dòng</h2>
<p>Phiếu nhập không có ô Lấy từ. Mỗi dòng chọn <strong>Tình trạng hàng</strong> <em>Dùng được</em> hoặc <em>Lỗi</em>; cột <strong>Vào ngăn</strong> cho biết máy xếp dòng vào đâu. Dòng gom phía dưới đọc ví dụ <em>Máy sẽ xếp: 3 dòng vào Kho Nhà máy A · 1 dòng vào Lỗi</em>. Có cả dòng tốt và dòng lỗi thì khi xác nhận máy tách thành nhiều phiếu, mỗi nơi vào một phiếu (xem {ref(SUA_SAI, "nhóm phiếu ở bài sửa sai")}).</p>
<p>Không nhập thẳng vào ngăn Chờ hủy được: hàng muốn hủy đi bằng <em>Chuyển chờ hủy</em>.</p>

<h2>Các ô khác theo loại phiếu</h2>
<ul>
<li><strong>Phiếu nhập, phiếu xuất:</strong> Nhà cung cấp, nơi gia công; Chứng từ gốc; Số hóa đơn; Ngày hóa đơn; Mã đơn kế toán; Mã đơn Kinh doanh; thông tin giao nhận (Người giao, Người nhận, Địa chỉ giao, Tài xế, Số xe). Loại nhập xuất bắt buộc chứng từ gốc (ví dụ <em>Nhập mua</em>, <em>Xuất sản xuất theo đơn</em>) thì ô <strong>Chứng từ gốc</strong> có dấu *, gõ số chứng từ là đủ.</li>
<li><strong>Phiếu xuất:</strong> thêm <strong>Khoản mục chi phí</strong> và <strong>Công ty mua</strong> (chỉ loại xuất bán nội bộ). Ô Khoản mục chi phí chỉ hiện ở loại có bật <em>Hỏi khoản mục chi phí</em> (nạp sẵn: <em>Xuất đưa vào chi phí</em>, <em>Xuất hao hụt, đổ bỏ</em>, <em>Xuất hủy</em>, và phiếu điều chỉnh <em>Thiếu hụt khi đối chiếu</em>); ví dụ <em>Xuất sản xuất theo đơn</em> không có ô này. Phiếu cũ đã ghi chữ ở ô này thì ô vẫn hiện.</li>
<li><strong>Mọi phiếu:</strong> Nhân sự yêu cầu, Ghi chú, Ghi chú in trên phiếu.</li>
</ul>
<p>Phiếu đã xác nhận vẫn sửa được ghi chú, số hóa đơn, ngày hóa đơn, mã đơn, khoản mục chi phí và thông tin giao nhận (nút <strong>Lưu thay đổi</strong>); số lượng thì không. Hóa đơn về sau ngày nhận hàng thì mở phiếu nhập, điền <strong>Số hóa đơn</strong> và <strong>Ngày hóa đơn</strong> rồi bấm <strong>Lưu thay đổi</strong>; ngày phiếu giữ nguyên. Phiếu nhập do hệ thống sinh theo ĐMH cũng điền được hai ô này, các ô khác vẫn khóa (số lượng, giá đổi ở ĐMH).</p>
<p>Tìm phiếu nhập mua đã xác nhận mà chưa có số hóa đơn: ở danh sách phiếu kho bấm nút <strong>Chưa có số hóa đơn</strong> (bấm lại để bỏ lọc). Phiếu đã hủy và phiếu nháp không hiện trong lọc này.</p>
<p>Muốn lập phiếu giống một phiếu cũ: mở phiếu cũ, bấm <strong>Sao chép</strong>, máy tạo phiếu nháp mới.</p>
{BACK}""",
    },
    {
        "title": DONG,
        "icon": "list",
        "summary": "Các cột dòng hàng, hộp chi tiết dòng, nhập theo đơn vị khác, (?) đơn vị giao dịch, quy cách, số thùng; Tình trạng hàng chỉ xem",
        "content": f"""<h2>Bảng Dòng hàng</h2>
<p>Bảng ngoài màn phiếu chỉ hiện các cột chính. Bấm <strong>Chi tiết dòng</strong> ở cuối dòng để mở hộp có <strong>đủ mọi cột</strong> của dòng: mã, tên, đơn vị, thương hiệu, tình trạng hàng, lô, số yêu cầu, số thực, đơn vị giao dịch, quy cách, giá, thành tiền, số thùng, quy cách thùng, tồn trước, tồn sau, ghi chú, tệp đính kèm của dòng.</p>
<p>Phiếu còn nháp thì sửa trong hộp, sửa tới đâu ghi vào phiếu tới đó, bấm <strong>Xong</strong>; phiếu chỉ lưu khi bấm <strong>Lưu nháp</strong> của trang. Phiếu đã xác nhận thì hộp chỉ để xem, nút <strong>Đóng</strong>. Ô tồn chưa có số ghi <em>Chưa tính</em> (bấm <strong>Kiểm tồn</strong>).</p>
<p>Ô <strong>Lô</strong> của dòng: phiếu xuất, chuyển thì máy chọn lô hạn gần trước, bấm để đổi; phiếu nhập thì gõ thẳng số lô; xem {ref(LO, "bài ô Lô")}. Ô <strong>Số seri</strong> không bắt buộc, xem {ref(SERI, "bài Số seri")}.</p>

<h2>Nhập theo đơn vị khác (đơn vị giao dịch)</h2>
<p>Dùng khi chứng từ giao nhận ghi đơn vị khác đơn vị kho. Ví dụ nhận 2 thùng, mỗi thùng 24 chai, kho tính chai:</p>
<ol>
<li>Bấm <strong>Nhập theo đơn vị khác</strong>, chọn <strong>Thùng</strong>.</li>
<li><strong>Số theo đơn vị giao dịch</strong>: 2. Ô <strong>Quy cách</strong> chọn sẵn quy cách lần trước của mã (ví dụ <em>1 Thùng = 24 Chai</em>); gõ số để tìm, chưa có thì chọn dòng <em>Dùng 1 Thùng = 24 Chai</em>.</li>
<li>Ô <strong>Số thực</strong> tự ra 48 chai. Đếm thực tế lệch thì sửa ô này, ví dụ đếm được 47: dưới ô ghi <em>Thiếu 1 Chai so với 2 Thùng × 24 = 48</em>, nút <strong>Tính lại</strong> trả về số máy tính.</li>
</ol>
<p>Kiện mỗi kiện một số khác nhau thì chọn <em>Không có quy cách</em> rồi gõ tổng vào <strong>Số thực</strong>. Kg với Gram máy tự đổi, ô Quy cách chỉ ghi hệ số chung. Phiếu đã lưu có số thực lệch quy cách thì dòng ghi câu, ví dụ <em>Thiếu 2 Chai so với 10 Thùng × 24</em>; dòng đó khi xác nhận phiếu xuất thì ô <strong>Thực xuất</strong> hỏi theo đơn vị kho.</p>
<p>Không cần thì bỏ qua, gõ thẳng số theo đơn vị kho. Muốn bỏ thì bấm <strong>Quay lại nhập theo đơn vị kho</strong>. Dấu <strong>(?)</strong> cạnh mỗi ô và tiêu đề cột giải thích kèm ví dụ số.</p>
<p><strong>Số thùng</strong> và <strong>Quy cách thùng</strong> chỉ để in lên phiếu cho người bốc xếp đếm, không đổi số tồn. Hai ô này máy điền khi đơn vị giao dịch là Thùng (ví dụ 2 thùng × 24: Số thùng 2, Quy cách thùng 24), không gõ tay.</p>

<h2>Cột Tình trạng hàng và Ngăn nhận</h2>
<ul>
<li><strong>Phiếu nhập:</strong> chọn <em>Dùng được</em> hoặc <em>Lỗi</em> ở từng dòng.</li>
<li><strong>Phiếu xuất, chuyển, điều chỉnh:</strong> cột <strong>Tình trạng hàng</strong> chỉ xem. Dòng mới ghi <em>Theo ô Lấy từ</em>; lưu xong máy ghi tình trạng hàng theo ngăn của ô Lấy từ.</li>
<li><strong>Phiếu chuyển:</strong> thêm cột <strong>Ngăn nhận</strong>, chỉ xem, dòng mới ghi <em>Theo ngăn đến</em>. Khác bên giao thì tô sáng.</li>
</ul>

<h2>Giá</h2>
<p>Ô giá luôn chỉ xem với dòng theo ĐMH (<em>Giá ĐMH, máy điền lúc xác nhận</em>). Phiếu xuất không ghi giá: máy lấy giá bình quân lúc xuất. Người không có quyền xem giá thì không thấy cột giá, thành tiền.</p>
<p>Tồn sau bị âm hiện đỏ dạng <em>-20 (thiếu 20)</em>: phiếu này chưa xác nhận được.</p>
{BACK}""",
    },
    {
        "title": XAC_NHAN,
        "icon": "check-circle",
        "summary": "Xác nhận, Lưu và xác nhận, Thực xuất, câu Không đủ tồn theo công ty, người xác nhận khác người lập, Duyệt không hỏi lại",
        "content": f"""<h2>Xác nhận phiếu</h2>
<ol>
<li>Mở phiếu nháp đã lưu, bấm <strong>Xác nhận</strong> (phiếu chuyển sang kho khác là <strong>Xác nhận xuất</strong>).</li>
<li>Hộp <strong>Xác nhận phiếu kho</strong> hiện từng dòng: Kho, Tồn trước, Thay đổi, Tồn sau, kèm cảnh báo.</li>
<li>Phiếu xuất và phiếu chuyển có cột <strong>Thực xuất</strong>, điền sẵn bằng số trên phiếu. Bốc được ít hơn thì sửa: lớn hơn 0, không lớn hơn số trên phiếu, không vượt tồn. Ví dụ phiếu ghi 100, bốc được 96: gõ 96, dòng ghi <em>Bốc thiếu 4</em>.</li>
<li>Bấm <strong>Đồng ý xác nhận</strong>. Phiếu có số chính thức, tồn đổi ngay. Hộp đổi tên thành <strong>Chưa xác nhận được phiếu</strong> khi có lỗi chặn (ví dụ thiếu chứng từ gốc, không đủ tồn): hộp chỉ còn nút <strong>Đóng</strong>, sửa phiếu rồi bấm xác nhận lại. Chỉ có cảnh báo thì vẫn đồng ý được. Ví dụ phiếu <em>Xuất bán nội bộ</em> có dòng 2 chưa điền giá: máy ghi <em>Dòng 2, mã NAP-01: chưa có đơn giá bán; phiếu in ra để trống giá của dòng này</em>; đọc xong vẫn xác nhận được.</li>
</ol>
<p>Phiếu chuyển lỗi / hủy trong cùng kho có nút <strong>Lưu và xác nhận</strong>: một lần bấm thay cho Lưu nháp rồi Xác nhận.</p>
<p>Phiếu đã xác nhận vẫn có cột <strong>Tồn trước</strong>, <strong>Tồn sau</strong> ở bảng dòng và trong hộp chi tiết dòng: máy tính lại từ sổ kho theo đúng thứ tự vào sổ, nên phiếu ghi lùi ngày cũng ra đúng số lúc bấm xác nhận. Ví dụ kho có 10, xác nhận phiếu xuất 4: dòng ghi Tồn trước 10, Tồn sau 6. Phiếu đã hủy giữ số tại lúc xác nhận, có câu ghi chú trên bảng dòng. Kho mình không được xem tồn thì hai ô để gạch ngang.</p>

<h2>Khi máy báo không đủ tồn</h2>
<p>Hộp đổi thành <strong>Chưa xác nhận được phiếu</strong>, phiếu vẫn là nháp. Câu báo có dạng:</p>
<p><em>Dòng 2: Không đủ tồn: mã NAP-01, Kho Nhà máy A, thương hiệu DEGO, của Công ty A: tồn 0, cần 322; kho còn 240 của công ty khác (Công ty B), tồn tính riêng từng công ty</em></p>
<p>Nghĩa là: <strong>tồn tính riêng từng công ty</strong>. Hàng đang nằm ở kho, nhưng là hàng của công ty khác. Cách xử lý:</p>
<ul>
<li>Phiếu chọn nhầm công ty: sửa ô <strong>Công ty</strong> của phiếu.</li>
<li>Đúng là cần lấy hàng của công ty kia: làm thủ tục bán hoặc chuyển giữa hai công ty trước, không xuất thẳng.</li>
</ul>
<p>Câu báo có thêm <em>, lô L001</em> thì chỉ lô đó thiếu, lô khác của mã có thể vẫn còn: đổi ở ô <strong>Lô</strong> của dòng. Có thêm <em>, hàng của nơi gia công</em> hoặc <em>, hàng của khách</em> thì máy đang xét phần hàng giữ hộ, không tính chung với hàng của mình.</p>
<p>Bạn không được xem tồn của công ty kia thì câu chỉ ghi <em>kho còn hàng của công ty khác (Công ty B), tồn tính riêng từng công ty</em>, không ghi số. Không công ty nào khác có hàng thì câu dừng ở <em>tồn 0, cần 322</em>: kho thật sự thiếu.</p>

<h2>Người xác nhận phải khác người lập</h2>
<p>Khi quản trị bật ô <strong>Kho sản xuất: người xác nhận phải khác người lập</strong> (bật sẵn), phiếu điều chỉnh, phiếu xuất hủy và phiếu chuyển vào ngăn Chờ hủy phải do người khác người lập xác nhận; hủy phiếu đã xác nhận cũng vậy (<em>Người hủy phiếu phải khác người lập phiếu</em>). Ví dụ quản lý kho lập phiếu xuất hủy thì thủ kho bấm xác nhận. Người lập mở phiếu của mình thì nút <strong>Xác nhận</strong> (hay <strong>Hủy phiếu</strong>) hiện mờ, kèm câu <em>Người lập không tự xác nhận phiếu điều chỉnh; nhờ người khác có quyền xác nhận</em> ở đầu phiếu.</p>

<h2>Duyệt phiếu kho (nếu công ty bật)</h2>
<p>Phiếu kho <strong>xác nhận trước, duyệt sau</strong>: duyệt không chặn hàng đi, không đổi tồn. Kết quả duyệt ghi vào thẻ <strong>Lịch sử duyệt</strong> của phiếu và lên ô ký của bản in. Phiếu không vào luồng duyệt thì thẻ ghi <em>Phiếu này chưa vào luồng duyệt. Ô kế toán, trưởng bộ phận trên bản in để trống để ký tay.</em></p>
<ul>
<li>Người duyệt mở phiếu từ chuông, bấm <strong>Duyệt</strong>: <strong>duyệt ngay, không bật hộp hỏi lại</strong>, hiện <em>Đã duyệt</em>.</li>
<li>Bấm <strong>Từ chối</strong> thì mở hộp, phải ghi <strong>Lý do</strong> (cần sửa gì), bấm <strong>Từ chối phiếu</strong>. Phiếu kho giữ nguyên; người lập và quản lý kho được báo.</li>
<li>Người trình muốn rút khi chưa ai duyệt: bấm <strong>Rút phiên duyệt</strong>, ghi lý do, bấm <strong>Rút phiên</strong>. Phiên đã dừng thì có nút <strong>Gửi kiểm duyệt lại</strong>.</li>
</ul>
{BACK}""",
    },
    {
        "title": HAI_KHO,
        "icon": "truck",
        "summary": "Bốn bước: lập phiếu chuyển, Xác nhận xuất, Đang vận chuyển, Nhận hàng (Đủ như phiếu, Vẫn còn đang đi, Hao hụt)",
        "content": f"""<h2>Bốn bước của một chuyến</h2>
<p>Ví dụ chuyển 100 thùng từ Kho Nhà máy A sang Kho B. Trên phiếu có dải bốn bước:</p>
<ol>
<li><strong>Nháp</strong>: phiếu mới lập, tồn chưa đổi.</li>
<li><strong>Đã xuất khỏi Kho Nhà máy A</strong>: thủ kho kho đi đã xác nhận, hàng rời kho.</li>
<li><strong>Đang vận chuyển</strong> · số ngày đã đi (quá 7 ngày thì nhãn đỏ).</li>
<li><strong>Kho B đã nhận</strong> (nhận dần thì ghi <em>đã nhận 1 lần, còn 20</em>).</li>
</ol>
<p>Dưới dải là dòng <strong>Phiếu của chuyến</strong>: các phiếu nhận, phiếu hao hụt máy đã lập; bấm số phiếu để mở.</p>

<h2>1. Lập phiếu (người lập)</h2>
<p><strong>Tạo phiếu ▸ Phiếu chuyển</strong>, Loại nhập xuất <em>Chuyển kho</em>, <strong>Kho giao</strong>: Kho Nhà máy A, <strong>Lấy từ</strong>: <em>Dùng được</em> (hoặc <em>Lỗi</em> nếu chuyển hàng lỗi), <strong>Kho đến</strong>: Kho B. Thêm dòng, <strong>Lưu nháp</strong>. Dưới ô Kho đến ghi <em>Đi hai bước: hàng sang Đang vận chuyển khi xác nhận xuất, vào kho đến khi thủ kho kho đến nhận.</em></p>

<h2>2. Xác nhận xuất (thủ kho kho đi)</h2>
<p>Mở phiếu, bấm <strong>Xác nhận xuất</strong>, sửa <strong>Thực xuất</strong> nếu bốc thiếu, bấm <strong>Đồng ý xác nhận</strong>. Hàng sang Đang vận chuyển; thủ kho Kho B được báo chuông.</p>

<h2>3. Nhận hàng (thủ kho kho đến)</h2>
<ol>
<li>Mở phiếu từ chuông (hoặc danh sách Phiếu kho, bật <strong>Đang vận chuyển</strong>), bấm <strong>Nhận hàng</strong>.</li>
<li>Hộp <strong>Nhận hàng tại Kho B</strong>: <strong>Ngày nhận</strong>, <strong>Ngăn nhận hàng dùng được</strong>, <strong>Ghi chú lúc nhận</strong> (ví dụ biển số xe, 2 thùng móp).</li>
<li>Từng dòng gõ <strong>Nhận dùng được</strong> và <strong>Nhận lỗi</strong>. Nhận đủ hết thì bấm <strong>Đủ như phiếu</strong> rồi sửa dòng khác thực tế.</li>
<li>Còn thiếu thì chọn ở cột <strong>Phần còn thiếu</strong>: <em>Vẫn còn đang đi</em> (hàng tới sau, lần sau nhận tiếp) hoặc <em>Hao hụt</em> (mất trên đường, máy lập phiếu xuất hao hụt).</li>
<li>Đọc khung <strong>Máy sẽ lập khi bấm Xác nhận nhận hàng</strong>, rồi bấm <strong>Xác nhận nhận hàng</strong>. Chưa chắc thì bấm <strong>Để sau</strong>, chưa có gì được ghi.</li>
</ol>
<p>Ví dụ gửi 96, nhận 90 tốt, 4 lỗi, 2 chọn Hao hụt: máy lập phiếu nhận 90 vào Kho B, phiếu nhận 4 vào ngăn Lỗi của Kho B, phiếu xuất hao hụt 2.</p>

<h2>Hủy trong một chuyến</h2>
<table>
<thead><tr><th>Muốn hủy</th><th>Làm thế nào</th></tr></thead>
<tbody>
<tr><td>Phiếu gửi chưa ai nhận</td><td>Mở phiếu gửi, <strong>Hủy phiếu</strong>. Hàng về lại kho đi</td></tr>
<tr><td>Phiếu gửi đã có phiếu nhận</td><td>Hủy từng phiếu nhận trước (mở từ <strong>Phiếu của chuyến</strong>), rồi mới hủy phiếu gửi</td></tr>
<tr><td>Một lần nhận ghi sai số</td><td>Hủy phiếu nhận đó; chuyến mở lại, bấm <strong>Nhận hàng</strong> ghi lại</td></tr>
</tbody>
</table>
<p>Thủ kho không hủy được phiếu đã xác nhận; quản lý kho làm, xem {ref(SUA_SAI, "bài sửa sai")}.</p>
{BACK}""",
    },
    {
        "title": NGAN,
        "icon": "arrow-left-right",
        "summary": "Phiếu chuyển cùng kho: Kiểm đạt, Phát hiện lỗi, Xử lý xong, Chuyển chờ hủy; ghi lý do; chọn dòng để chuyển hủy",
        "content": f"""<h2>Bốn loại chuyển ngăn trong cùng kho</h2>
<table>
<thead><tr><th>Loại nhập xuất</th><th>Lấy từ</th><th>Đưa vào</th><th>Khi nào dùng</th></tr></thead>
<tbody>
<tr><td><strong>Kiểm đạt</strong></td><td>Chờ kiểm</td><td>Dùng được</td><td>Hàng chờ kiểm đã kiểm xong, đạt. Chỉ dùng ở kho cũ còn ngăn Chờ kiểm (kho mới không tạo ngăn này nữa)</td></tr>
<tr><td><strong>Phát hiện lỗi</strong></td><td>Dùng được</td><td>Lỗi</td><td>Phát hiện hàng hỏng khi đang nằm trong kho</td></tr>
<tr><td><strong>Xử lý xong</strong></td><td>Lỗi</td><td>Dùng được</td><td>Hàng lỗi đã sửa được, dùng lại</td></tr>
<tr><td><strong>Chuyển chờ hủy</strong></td><td>Bạn chọn: Dùng được, Chờ kiểm hoặc Lỗi</td><td>Chờ hủy</td><td>Hàng phải tiêu hủy</td></tr>
</tbody>
</table>

<h2>Cách lập</h2>
<ol>
<li><strong>Tạo phiếu ▸ Phiếu chuyển</strong>, chọn một trong bốn loại trên.</li>
<li>Chọn <strong>Kho</strong>. Ô Kho đến ẩn đi, thay bằng ô chỉ xem <strong>Đưa vào</strong>, ví dụ <em>Lỗi · Kho Nhà máy A</em> (<em>Cùng kho vật lý, theo loại nhập xuất</em>).</li>
<li>Thêm dòng, số lượng.</li>
<li>Phiếu vào hoặc ra ngăn Lỗi, Chờ hủy: ô <strong>Ghi chú (lý do chuyển lỗi / hủy)</strong> bắt buộc, ví dụ <em>Chai móp khi bốc xếp</em>. Thiếu thì báo <em>Phiếu chuyển lỗi / hủy phải ghi lý do (ô Ghi chú)</em>.</li>
<li>Bấm <strong>Lưu và xác nhận</strong>. Một lần là xong, không qua Đang vận chuyển.</li>
</ol>

<h2>Chuyển hủy nhiều dòng một lúc từ màn Tồn kho</h2>
<p>Ở màn <strong>Tồn kho</strong> có nút chọn dòng để chuyển hủy: tick các dòng của cùng một kho và cùng một công ty, bấm chuyển hủy, kiểm số chuyển hủy (mặc định hết tồn của dòng, sửa nếu hủy một phần), ghi <strong>Lý do</strong>, bấm <strong>Lập phiếu</strong>. Máy lập phiếu nháp và mở luôn; bấm <strong>Lưu và xác nhận</strong>. Chi tiết nút ở {ref(XEM_TON, "bài xem tồn")}.</p>

<h2>Sau khi vào Chờ hủy</h2>
<ul>
<li>Tiêu hủy thật (có biên bản): lập <strong>Phiếu xuất</strong>, loại <em>Xuất hủy</em> (Lấy từ tự là <em>Chờ hủy</em>), đính kèm biên bản, người khác người lập xác nhận.</li>
<li>Hàng đã vào Chờ hủy chỉ ra bằng phiếu xuất hủy kèm biên bản. Đưa nhầm thì báo quản lý kho hủy phiếu chuyển đó (cần quyền riêng hủy phiếu đưa vào Chờ hủy); hàng về lại ngăn cũ.</li>
<li>Hàng Chờ hủy không tính vào kho tổng nhưng vẫn giữ giá trị, xem báo cáo <strong>KB15 Hàng lỗi và chờ tiêu hủy</strong>.</li>
</ul>
{BACK}""",
    },
    {
        "title": IN,
        "icon": "printer",
        "summary": "In phiếu, Mẫu in, có chữ ký / không chữ ký / mẫu thuế, In giá, In cả bộ của chuyến, phiếu nháp in được",
        "content": f"""<h2>In một phiếu</h2>
<ol>
<li>Mở phiếu, bấm <strong>In phiếu</strong>. Trang in mở ở tab mới.</li>
<li>Ô <strong>Mẫu in</strong>: máy chọn sẵn mẫu hợp loại phiếu (Phiếu đề nghị xuất kho, nhập kho, chuyển kho, đưa vào chi phí, xuất bán hàng nội bộ; Bộ phiếu xuất kho và phiếu nhập kho; Phiếu chuyển hàng chờ hủy / hàng lỗi; Phiếu kho mẫu chung). Đổi được sang mẫu khác máy cho phép.</li>
<li>Chọn cách in: <strong>Mẫu thường – có chữ ký</strong> (in tên, ảnh chữ ký người đã bấm), <strong>Mẫu thường – không chữ ký</strong> (ký tay), <strong>Mẫu thuế</strong>.</li>
<li>Người được xem giá thấy ô tick <strong>In giá</strong>.</li>
<li>Bấm <strong>In / Lưu PDF</strong>.</li>
</ol>
<p>Phiếu nháp in được, có chữ <em>NHÁP</em>; cột số thực để trống cho thủ kho ghi tay khi bốc. Phiếu nhận, phiếu hao hụt của một chuyến có nút <strong>In cả bộ của chuyến</strong>. Phiếu ghi nhận nội bộ không in.</p>
<p>Ô ký của kế toán, trưởng bộ phận chỉ in tên khi phiếu đã duyệt xong; chưa có luồng duyệt thì để trống để ký tay. Ô <strong>Bộ phận liên quan</strong> (đề nghị xuất kho, xuất bán hàng nội bộ) và ô <strong>Người nhận hàng</strong> (đề nghị chuyển kho, bộ hai tờ, xuất bán hàng nội bộ) luôn để trống để ký tay.</p>
{BACK}""",
    },
    {
        "title": SUA_SAI,
        "icon": "undo-2",
        "summary": "Sửa và Xóa phiếu nháp, Hủy phiếu đã xác nhận, nhóm phiếu nhập, Lập lại từ phiếu này, phiếu tự sinh từ Đơn hàng sản xuất, kiểm kê bằng phiếu điều chỉnh",
        "content": f"""<h2>Phiếu còn nháp</h2>
<p>Mở phiếu, sửa thẳng, <strong>Lưu nháp</strong>. Không dùng nữa thì bấm <strong>Xóa</strong>, hộp hỏi <em>Xóa hẳn phiếu nháp …? Phiếu nháp chưa đổi tồn nên xóa không ảnh hưởng số tồn</em>, bấm <strong>Xóa phiếu</strong>.</p>

<h2>Phiếu đã xác nhận: hủy rồi lập lại</h2>
<p>Người làm: quản lý kho (thủ kho không có quyền hủy). Khi bật luật hai người, người hủy phải khác người lập.</p>
<ol>
<li>Mở phiếu sai, bấm <strong>Hủy phiếu</strong>.</li>
<li>Ghi <strong>Lý do hủy</strong>. Chọn <strong>Ngày của phiếu hủy</strong>: <em>Hôm nay</em> (mặc định) hoặc <em>Ngày phiếu gốc</em> nếu tháng đó còn mở.</li>
<li>Bấm <strong>Hủy phiếu</strong>. Máy lập một phiếu hủy ngược lại và xác nhận ngay; tồn về như trước khi có phiếu; phiếu gốc ghi <em>Đã hủy</em>.</li>
<li>Mở phiếu đã hủy, bấm <strong>Lập lại từ phiếu này</strong>: máy tạo phiếu nháp chép từ phiếu cũ, sửa chỗ sai rồi xác nhận.</li>
</ol>
<p>Phiếu có số seri thì hủy xong seri về đâu, xem {ref(SERI, "bài Số seri")}. Phiếu lập lại không chép số seri, phải ghi lại.</p>
<table>
<thead><tr><th>Ca đặc biệt</th><th>Làm thế nào</th></tr></thead>
<tbody>
<tr><td>Phiếu thuộc <strong>nhóm phiếu nhập</strong> (đầu phiếu ghi <em>Lần nhập này gồm 2 phiếu (máy tách theo ngăn)</em>)</td><td>Hủy một phiếu là cả nhóm cùng hủy. Duyệt và in đi theo cả lần nhập, ở phiếu gốc</td></tr>
<tr><td>Phiếu gửi giữa hai kho đã có phiếu nhận</td><td>Hủy các phiếu nhận trước, rồi mới hủy phiếu gửi</td></tr>
<tr><td>Phiếu nhập do Nhận hàng theo ĐMH lập</td><td>Sửa ở màn Nhận hàng bằng <strong>Sửa số nhận</strong>, xem {ref(SUA_NHAN, "bài sửa số nhận")}</td></tr>
<tr><td>Phiếu do hệ thống sinh từ chứng từ khác</td><td>Không sửa ở phiếu kho; đổi ở chứng từ gốc. Phiếu của Đơn hàng sản xuất xem mục ngay dưới</td></tr>
<tr><td>Phiếu đưa hàng vào Chờ hủy</td><td>Cần quyền riêng hủy phiếu đưa vào Chờ hủy; hàng về lại ngăn cũ</td></tr>
</tbody>
</table>

<h2>Phiếu tự sinh từ Đơn hàng sản xuất</h2>
<p>Bên Sản xuất ghi lần nhập trong Đơn hàng sản xuất thì máy tự lập phiếu kho và xác nhận ngay, người kho không lập lại. Nhận ra bằng ô <strong>Ghi chú</strong> của phiếu, mở đầu là <em>Tự sinh từ đơn DHSX…</em></p>
<table>
<thead><tr><th>Sản xuất ghi</th><th>Kho thấy</th></tr></thead>
<tbody>
<tr><td>Nhập thành phẩm, Nhập mẫu, Nhập dư</td><td>Một phiếu nhập vào kho nơi gia công</td></tr>
<tr><td>Nhận về kho</td><td>Hai phiếu chuyển liền nhau từ kho nơi gia công về kho công ty: <em>Gửi đi (hai bước)</em> và <em>Nhận chuyển tới</em></td></tr>
<tr><td>Trả hàng</td><td>Cũng hai phiếu như trên, chiều từ kho công ty về kho nơi gia công</td></tr>
</tbody>
</table>
<p><strong>Tìm phiếu của một đơn:</strong> vào <strong>Phiếu kho</strong>, gõ số đơn (ví dụ <em>DHSX00082</em>) vào ô tìm.</p>
<p><strong>Sản xuất giảm số Nhận về thì phiếu cũ giữ nguyên.</strong> Máy lập thêm phiếu chuyển ngược đúng phần giảm, cùng ngày với lần nhận về. Ví dụ đã nhận về 2.000, Sản xuất sửa còn 1.500:</p>
<ul>
<li>Phiếu cũ 2.000 vẫn <em>Đã xác nhận</em>.</li>
<li>Có thêm phiếu chuyển 500 từ kho công ty về kho nơi gia công. Ghi chú: <em>Tự sinh từ đơn DHSX00082 dòng 1 lần nhập 2: chuyển ngược phần giảm 500 (sửa số nhận về kho 2.000 -&gt; 1.500)</em>.</li>
<li>Kho công ty còn 1.500, đúng số mới. Đây không phải hàng bị trả lại.</li>
</ul>
<p>Giảm số Trả hàng cũng làm như vậy, theo chiều ngược lại. Còn giảm số Nhập thành phẩm, Nhập mẫu, Nhập dư thì máy hủy phiếu cũ và lập phiếu mới theo số mới. Đổi ngày, hoặc đổi số lô của mã quản theo lô, cũng vậy. Bỏ hẳn lần nhập thì máy hủy phiếu và không lập phiếu mới. Mỗi phiếu bị hủy có thêm một phiếu ghi chú <em>Hủy phiếu …</em>, cũng do máy lập.</p>
<p><strong>Thấy số sai thì báo bên Sản xuất sửa ở đơn, không sửa ở phiếu kho.</strong> Không ai hủy tay được các phiếu này:</p>
<ul>
<li>Phiếu nhập và phiếu gửi: không có nút <strong>Hủy phiếu</strong>, đầu phiếu ghi <em>Phiếu do hệ thống sinh từ chứng từ khác; muốn đổi thì đổi ở chứng từ gốc.</em></li>
<li>Phiếu <em>Nhận chuyển tới</em>: nút <strong>Hủy phiếu</strong> mờ, đầu phiếu ghi <em>Phiếu do Đơn hàng sản xuất DHSX… sinh ra, muốn sửa thì sửa ở đơn.</em></li>
</ul>

<h2>Kiểm kê: tồn thực tế lệch số trên máy</h2>
<ol>
<li><strong>Tạo phiếu ▸ Phiếu điều chỉnh</strong>, loại <em>Điều chỉnh theo kiểm kê</em>, chọn Kho và ô <strong>Lấy từ</strong> (ngăn cần kiểm), <strong>Lưu nháp</strong>.</li>
<li>Bấm <strong>Lấy tồn sổ của kho</strong>: máy thêm mọi dòng đang có hàng ở ngăn đó, kèm <strong>Tồn sổ</strong> tại ngày của phiếu.</li>
<li>Gõ <strong>Số đếm</strong> từng dòng; máy tính <strong>Số chênh</strong>. Bật <strong>Ẩn tồn sổ</strong> nếu muốn người đếm không nhìn số máy.</li>
<li>Lưu, rồi người khác người lập xác nhận.</li>
</ol>
<p>Ví dụ: tồn sổ 1.200 nắp, đếm được 1.185: số chênh -15, xác nhận xong tồn còn 1.185.</p>

<h2>Một mã ghi sai Loại mã</h2>
<p>Ví dụ nhãn bị ghi <em>Nguyên liệu</em>. Sửa Loại mã ở màn Sản phẩm (phân hệ Sản xuất). Không lập phiếu kho: tồn tự hiện đúng nhóm.</p>
{BACK}""",
    },
    {
        "title": XEM_TON,
        "icon": "package-search",
        "summary": "Kho tổng mỗi kho một cột, Tồn kho năm cách xem và Chọn để chuyển hủy, tìm theo số seri, màn một kho: ô số, dải Đang có, bảng Tồn tại kho này",
        "content": f"""<h2>Muốn biết gì thì vào đâu</h2>
<table>
<thead><tr><th>Muốn biết</th><th>Vào đâu</th><th>Làm gì</th></tr></thead>
<tbody>
<tr><td>Tồn cả công ty, mỗi kho bao nhiêu</td><td><strong>Kho tổng</strong></td><td>Mỗi kho vật lý một cột, cộng ra cột Kho tổng</td></tr>
<tr><td>Một mã có ở những kho nào, giá trị bao nhiêu</td><td><strong>Tồn kho</strong></td><td>Gõ mã vào ô tìm; chọn cách xem <strong>Theo kho</strong></td></tr>
<tr><td>Kho X đang có gì, riêng bao bì</td><td><strong>Danh mục kho</strong> ▸ bấm kho X</td><td>Bảng <strong>Tồn tại kho này</strong>, lọc <strong>Loại mã: Vật tư bao bì</strong></td></tr>
<tr><td>Hàng nào sắp thiếu</td><td>Màn kho, tick <strong>Chỉ mã thiếu</strong>; hoặc báo cáo KB06</td><td>Cần có mức tối thiểu trước</td></tr>
<tr><td>Hàng nào đang tới</td><td>Màn kho, cột <strong>Đang tới</strong> và <strong>ĐMH đang về</strong></td><td>Tick <strong>Chỉ mã đang có hàng về</strong></td></tr>
<tr><td>Kho X có những lô nào, lô nào sắp hết hạn</td><td><strong>Lô hàng</strong></td><td>Chọn kho; xem {ref(MAN_LO, "bài Màn Lô hàng")}</td></tr>
<tr><td>Hàng mới về, hoặc nằm lâu chưa nhập thêm</td><td><strong>Tồn kho</strong></td><td>Chọn khoảng ngày ở ô <strong>Nhập gần nhất từ… đến…</strong>; ngày ghi ở cột <strong>Nhập gần nhất</strong> (xem theo kho thì tên cột là <strong>Lần nhập gần nhất</strong>)</td></tr>
<tr><td>Mọi lần vào ra của một mã</td><td>Bấm mã ở bất kỳ màn tồn nào</td><td>Mở {ref(MOT_MA, "Chi tiết một mã")}</td></tr>
</tbody>
</table>

<h2>Màn Kho tổng</h2>
<p>Kho tổng = mọi kho vật lý + Kho cảng + hàng đang vận chuyển. Hàng lỗi và hàng chờ kiểm vẫn tính; ngăn Chờ hủy và Giữ hộ không tính. <strong>ĐMH đang về</strong> chỉ ghi để theo dõi, chưa cộng.</p>
<ul>
<li>Ô số đầu màn: <strong>Mã còn hàng trong kho tổng</strong>, <strong>Giá trị tồn (không gồm Chờ hủy)</strong>, <strong>Mã dưới mức tối thiểu của kho tổng</strong> (so với mức đặt cho Kho tổng, nên khác số ở màn từng kho), <strong>Phiếu đang vận chuyển</strong> (kèm số phiếu quá 7 ngày).</li>
<li>Bảng <strong>Tồn theo kho</strong>: bấm mũi tên ở cột Mã để thấy số theo từng ngăn, ví dụ <em>Kho Nhà máy A › Dùng được 8.400 · Lỗi 150</em>, và phiếu đang chuyển.</li>
<li>Lọc: ô tìm, công ty, <strong>Loại mã</strong>, <strong>Phân loại hàng</strong>, <strong>Thương hiệu</strong>, <strong>Có hàng ở kho</strong>, tick <strong>Chỉ mã thiếu</strong>, <strong>Chỉ mã có lỗi</strong>.</li>
<li>Bảng <strong>Đang vận chuyển</strong> ở cuối: phiếu chuyển chưa nhận, số ngày đã đi; tick <strong>Chỉ quá 7 ngày</strong>.</li>
</ul>

<h2>Màn Tồn kho</h2>
<p>Ô <strong>Xem theo</strong> có năm cách: <strong>Theo mã</strong> (mỗi mã một dòng, cột Dùng được, Lỗi, Đang vận chuyển, Kho cảng, Kho tổng, Giá bình quân, Giá trị...), <strong>Theo kho</strong> (mỗi mã mỗi kho mỗi ngăn một dòng), <strong>Chỉ Lỗi</strong>, <strong>Chỉ Chờ hủy</strong>, <strong>Chỉ Giữ hộ</strong>.</p>
<p><strong>Chuyển hủy nhiều dòng:</strong> ở các cách xem theo kho, bấm <strong>Chọn để chuyển hủy</strong>. Tick các dòng của cùng một kho, một ngăn và một công ty; thanh trên ghi <em>Đã chọn 3 dòng · Kho Nhà máy A › Lỗi · Công ty A</em>. Bấm <strong>Chuyển hủy</strong>, hộp <strong>Lập phiếu chuyển hủy</strong>: kiểm <strong>Số chuyển hủy</strong> (mặc định hết tồn của dòng), ghi <strong>Lý do</strong>, bấm <strong>Lập phiếu</strong>. Máy lập phiếu nháp và mở luôn; bấm <strong>Lưu và xác nhận</strong>. Không chọn được: hàng giữ hộ, hàng ở kho hệ thống, hàng đã ở Chờ hủy, dòng tồn 0 (rê chuột vào ô mờ để xem lý do). Kho chưa bật ngăn Chờ hủy thì nút mờ.</p>

<h2>Màn Quét mã</h2>
<p>Vào <strong>Kho ▸ Quét mã</strong>, hoặc bấm <strong>Quét mã</strong> ở đầu màn <strong>Tồn kho</strong>. Cần quyền xem tồn kho và quyền xem sản phẩm.</p>
<ol>
<li>Bấm nút lớn <strong>Bấm để quét</strong> để bật máy ảnh, đưa mã QR hoặc mã vạch vào giữa khung. Trên máy tính, bấm cò máy quét cầm tay, hoặc gõ mã rồi bấm <strong>Xem</strong>. Tem rách không quét được thì trên điện thoại bấm <strong>Gõ mã bằng tay</strong>.</li>
<li>Quét trúng thì hiện ngay: ảnh, mã, tên, phân loại, thương hiệu, quy cách, mã vạch (ô nào chưa khai thì không hiện); <strong>Tổng tồn</strong> kèm <strong>Dùng được</strong>, <strong>Chờ kiểm</strong>, <strong>Lỗi</strong>, <strong>Đang vận chuyển</strong>, <strong>Đơn mua đang về</strong>, <strong>Mức tối thiểu</strong>; khối <strong>Đang nằm ở</strong> ghi từng kho, từng ngăn, thương hiệu, công ty và lần nhập gần nhất; khối <strong>Lô và hạn dùng</strong> nếu hàng có lô; ba lần nhập xuất gần nhất trong tháng, ghi rõ nhập hay xuất bao nhiêu và tồn kho sau lần đó. Bấm vào dòng nhập xuất hoặc số phiếu để mở phiếu kho, bấm Quay lại thì kết quả quét vẫn còn.</li>
<li>Bấm <strong>Xem toàn bộ</strong> để mở {ref(MOT_MA, "Chi tiết một mã")}, hoặc bấm vào tên hàng ở đầu thẻ để mở trang sản phẩm. Trên điện thoại bấm <strong>Quét tiếp</strong> để quét tiếp.</li>
</ol>
<ul>
<li>Nhận mã hàng, mã vạch nhà sản xuất đã khai ở trang sản phẩm, và số seri.</li>
<li>Mã không có trong hệ thống thì máy báo rõ, kèm lại đúng mã vừa quét.</li>
<li><strong>Vừa quét</strong> giữ mười mã gần nhất, bấm để xem lại; đóng trình duyệt là hết.</li>
<li>Màn này chỉ để xem, chưa ghi số đếm vào phiếu kiểm kê.</li>
</ul>

<h2>Tìm theo số seri</h2>
<p>Ô tìm của <strong>Tồn kho</strong> và <strong>Kho tổng</strong> (<em>Tìm mã, tên hàng, số seri...</em>) nhận cả số seri. Đặt con trỏ vào ô rồi quét tem bằng máy quét, hoặc gõ đúng số seri. Không phân biệt chữ hoa, chữ thường.</p>
<ul>
<li>Bảng chỉ còn mã và thương hiệu của seri đó. Còn đúng một dòng thì máy mở luôn {ref(MOT_MA, "Chi tiết một mã")}, đã lọc thương hiệu của seri, đầu trang ghi số seri vừa quét. Ví dụ quét <em>DEMO-IT004</em> thì mở chi tiết mã HH00005, lọc sẵn thương hiệu của seri.</li>
<li>Cùng một số có ở hai mã hay hai thương hiệu thì bảng còn hai dòng, máy không tự mở: bấm dòng cần xem.</li>
<li>Gõ mã hay tên hàng thì vẫn lọc như cũ, ra một dòng cũng không tự mở.</li>
<li>Seri đã ra khỏi kho mà mã đó không còn tồn thì bảng trống, phía trên ghi <em>Seri DEMO-IT001 đã ra khỏi kho.</em> kèm link <strong>Xem seri ở trang mã HH00005</strong>: trang đó ghim seri lên đầu khối Số seri, bấm dòng để xem lịch sử.</li>
<li>Bấm Quay lại từ trang chi tiết mã thì về bảng, máy không tự mở lần nữa. Muốn quét lại thì xóa ô rồi quét.</li>
</ul>
{figure("seri-quet-o-tim.webp", "Ô tìm màn Tồn kho có số seri DEMO-IT004: bảng chỉ còn mã HH00005 của seri đó")}
<p>Thủ kho chỉ được xem kho mình giữ thì chỉ tìm được seri đang nằm trong kho đó. Seri đã ra khỏi kho không còn thuộc kho nào nên thủ kho không tìm thấy; người xem được mọi kho mới tra được, xem {ref(SERI, "bài Số seri")}.</p>

<h2>Màn một kho</h2>
<p>Vào <strong>Danh mục kho</strong>, bấm dòng kho.</p>
<ul>
<li>Ba thẻ: <strong>Thông tin chung</strong> (mã, công ty, mã kho kế toán, thủ kho), <strong>Địa chỉ và liên hệ</strong>, <strong>Ngăn riêng của kho</strong>.</li>
<li>Ô số: mỗi ngăn một ô (bấm để xem riêng ngăn đó), <strong>Mã dưới mức tối thiểu của kho này</strong>, <strong>Phiếu chuyển đang tới kho này</strong>, <strong>Giá trị tồn tại kho (không gồm Chờ hủy)</strong>.</li>
<li>Dải <strong>Đang có (dùng được), bấm để lọc</strong>: gom theo Loại mã, ví dụ <em>Vật tư bao bì 26.700 (Nhãn 19.400, Nắp 3.000…)</em>.</li>
<li>Bảng <strong>Tồn tại kho này</strong>: cột Tồn dùng được, Lỗi, Giá trị tồn, Chờ hủy, Giữ hộ, Đang tới, ĐMH đang về, Mức tối thiểu, Đủ / thiếu (<em>Thiếu 200</em>, <em>Đủ</em>, <em>Chưa đặt mức</em>). Bấm vào một số để mở sổ giao dịch của ô đó.</li>
<li>Xem riêng ngăn Lỗi có nút <strong>Lấy ra</strong>; ngăn Chờ hủy có nút <strong>Lập phiếu xuất hủy</strong>; mỗi dòng có nút <strong>Sổ giao dịch</strong>.</li>
<li>Nút <strong>Chuyển giữa ngăn</strong>: chuyển nhanh giữa hai ngăn của kho. Đầu kia là Lỗi hay Chờ hủy thì hộp đổi nút thành <strong>Mở phiếu chuyển lỗi / hủy</strong> để mở phiếu điền sẵn loại (Phát hiện lỗi, Xử lý xong hoặc Chuyển chờ hủy), xem {ref(NGAN, "bài chuyển ngăn")}.</li>
</ul>
<p>Thủ kho chỉ thấy kho mình được giao. Cột giá, giá trị chỉ hiện với người có quyền xem giá.</p>
{BACK}""",
    },
    {
        "title": MOT_MA,
        "icon": "chart-column",
        "summary": "Đang xem tại một kho hoặc Kho tổng, ô Thương hiệu, ô số, thẻ Hàng vào ra, các lô của mã, bảng phiếu và ĐMH, đổi trang, sắp xếp, lọc theo ngày; mã có số seri: ô seri, cột Có seri, khối Số seri của mã này, lọc phiếu theo seri",
        "content": f"""<h2>Mở chi tiết một mã</h2>
<p>Bấm mã hàng ở Kho tổng, Tồn kho, màn một kho hoặc trong báo cáo kho. Đầu trang ghi mã, tên, thương hiệu, phân loại, đơn vị.</p>
<ul>
<li>Ô <strong>Đang xem tại</strong>: một kho, hoặc <em>Kho tổng (mọi kho)</em>. Ô công ty mặc định <em>Mọi công ty</em>. Ô <strong>Thương hiệu</strong> mặc định <em>Mọi thương hiệu</em>, chọn <em>Chưa có thương hiệu</em> để xem hàng chưa gắn thương hiệu; ô này lọc mọi khối trừ bảng ĐMH.</li>
<li>Ô số: tồn (dùng được, lỗi, đang vận chuyển), <strong>Giá bình quân</strong>, giá trị tồn, mức tối thiểu (<em>Thiếu so với mức tối thiểu …</em>, <em>Đủ</em> hoặc <em>Chưa đặt mức tối thiểu</em>), <strong>ĐMH đang về</strong>.</li>
<li>Đang xem một kho và có quyền thì có nút <strong>Lập phiếu</strong>.</li>
</ul>

<h2>Thẻ Hàng vào ra</h2>
<p>Hai biểu đồ xếp dọc, cùng trục thời gian: trên là <strong>Tồn cuối mỗi tuần</strong> (hoặc mỗi tháng khi khoảng dài), dưới là <strong>Nhập (lên) và xuất (xuống)</strong>.</p>
<ul>
<li>Khoảng xem mặc định <strong>90 ngày</strong> gần nhất, chia theo tuần. Đổi sang <strong>Quý này</strong>, <strong>6 tháng</strong>, <strong>Năm nay</strong> hoặc <strong>Tự chọn</strong> (chọn khoảng ngày). Khoảng dài hơn khoảng ba tháng thì chia theo tháng.</li>
<li>Câu dưới biểu đồ tóm tắt, ví dụ <em>Nhập 1.200, xuất 950, tồn đầu 400, tồn cuối 650 cái.</em></li>
<li>Rê chuột lên một cột: khoảng ngày, nhập, xuất, tồn cuối, số phiếu.</li>
<li><strong>Bấm một cột</strong> để mở Sổ giao dịch lọc sẵn mã này, khoảng ngày của cột và kho đang xem: thấy từng phiếu.</li>
<li>Không tính hàng ở ngăn Chờ hủy, Giữ hộ, như ô tồn đầu trang. Chuyển giữa các ngăn của cùng một kho không tính là nhập hay xuất. Phiếu hủy trừ ngược vào nhập hoặc xuất của phiếu gốc.</li>
</ul>
<p>Mã không vào ra trong khoảng đã chọn thì thẻ ghi <em>Mã này không vào ra trong khoảng đã chọn; tồn giữ ở …</em>.</p>

<h2>Các bảng bên dưới</h2>
<ul>
<li><strong>Số lượng ở … và các ngăn riêng</strong>: số theo ngăn và theo công ty, cột <strong>Vào gần nhất</strong>. Xem Kho tổng thì mỗi kho một dòng, bấm tên kho để xem riêng kho đó.</li>
<li><strong>Các lô của mã này</strong>: mỗi lô ở mỗi kho một dòng, ghi số lô, nơi làm ra, hạn dùng, kho, tồn. Đầu thẻ ghi số lô còn hàng, ví dụ <em>2 lô còn hàng</em>. Dòng <strong>Chưa ghi lô</strong> là phần tồn không gắn lô nào, nên dòng <strong>Tổng</strong> luôn bằng tồn của mã: lô L01 còn 300, lô L02 còn 100, chưa ghi lô 50 thì tổng 450. Bấm một dòng để mở trang của lô. Mã chưa có lô thì ghi <em>Mã này chưa ghi lô nào.</em></li>
<li><strong>Tiền trong kỳ</strong> (người xem được giá): giá trị đầu kỳ, nhập vào, xuất ra, điều chỉnh giá trị, giá trị cuối kỳ. Phiếu đã hủy được trừ khỏi đúng dòng của nó: nhập 475.000 đ rồi hủy trong cùng kỳ thì <em>Nhập vào</em> không còn 475.000 đ đó. Hủy phiếu nhập của kỳ trước thì <em>Nhập vào</em> có thể ghi số âm. Hủy phiếu nhập lấy hàng ra theo giá bình quân lúc hủy, nên khi các lần nhập khác giá thì <em>Nhập vào</em> còn lại phần chênh: nhập 50 cái giá 16 đ, lúc hủy giá bình quân là 12 đ thì <em>Nhập vào</em> còn 200 đ. Người chỉ được xem một kho thì hàng chuyển sang kho khác tính vào <em>Xuất ra</em>. Hàng ở ngăn Chờ hủy, Giữ hộ không tính vào các số này (dòng <em>Hàng Chờ hủy</em> ghi riêng), nên đưa hàng sang Chờ hủy là <em>Xuất ra</em>, và <em>Giá trị cuối kỳ</em> đến hôm nay bằng giá trị tồn ở đầu trang.</li>
<li><strong>Phiếu kho của mã này</strong>: ngày, số phiếu, lý do, nhập, xuất, tồn sau, phiếu mới nhất ở trên. Ô ngày ngay trên bảng chọn kỳ cần xem, để trống là từ đầu tháng tới hôm nay. Dòng <strong>Tồn đầu kỳ</strong> nằm cuối trang cuối. <strong>Tồn sau</strong> không gồm hàng ở ngăn Chờ hủy, Giữ hộ, nên dòng mới nhất bằng ô tồn đầu trang. Phiếu ở hai ngăn đó vẫn hiện, ghi <em>không tính vào tồn</em> và không làm đổi Tồn sau: đang có 50, chuyển 5 sang Chờ hủy thì dòng ở ngăn Dùng được ghi xuất 5, dòng ở ngăn Chờ hủy ghi nhập 5 chữ xám, Tồn sau là 45.</li>
<li><strong>Đơn mua hàng có mã này</strong> (người có quyền xem ĐMH): đặt, đã nhận, còn về, phiếu nhập kho. Đơn đã đóng có nhãn <em>Hoàn thành</em>, <em>Tạm ngưng</em> hoặc <em>Hủy đơn</em> và <strong>Còn về</strong> là 0. Xem tại một kho thì <strong>Còn về</strong> chỉ tính phần giao về kho đó; đơn giao nhiều kho có dòng nhỏ như <em>40 về kho khác</em>. Hàng nhận trước khi kho dùng sổ kho thì ghi <em>đã nhận, chưa có phiếu kho</em>.</li>
</ul>
{figure("lo-cua-ma-va-phieu.webp", "Chi tiết mã LHDEMO04: thẻ Các lô của mã này có dòng Chưa ghi lô 7 và Tổng 89; bảng Phiếu kho 10 dòng một trang, ô ngày ngay trên bảng")}

<h2>Đổi trang, sắp xếp, lọc theo ngày ở các bảng</h2>
<ul>
<li><strong>Đổi trang:</strong> mỗi bảng hiện 10 dòng một trang. Dưới bảng ghi <em>1–10 trong 247</em> kèm nút số trang; chọn 20 hoặc 50 dòng ở ô <strong>Hiển thị</strong>. Đổi trang chỉ tải lại bảng đó. Bảng từ 10 dòng trở xuống thì không có thanh này. Dòng tổng luôn là tổng của mọi trang.</li>
<li><strong>Sắp xếp:</strong> bấm tên cột có mũi tên. Bấm lần hai thì đảo chiều, lần ba thì về như cũ. Máy xếp trên toàn bộ chứ không riêng trang đang xem. Ví dụ bấm <strong>Nhập</strong> ở bảng Phiếu kho để thấy lần nhập nhiều nhất. Khi đó cột <strong>Tồn sau</strong> vẫn là số tồn ngay sau phiếu ấy theo thứ tự ngày, và dòng Tồn đầu kỳ tạm ẩn.</li>
<li><strong>Lọc theo ngày:</strong> ô ngày nằm ngay trên bảng. Phiếu kho lọc theo ngày phiếu; Đơn mua hàng lọc theo ngày đặt; Số seri lọc theo ngày của lần đi gần nhất. Có sẵn <em>Tháng này</em>, <em>Tháng trước</em>, <em>90 ngày qua</em>, <em>Năm nay</em>. Ô ngày của bảng nào chỉ lọc bảng đó, riêng ô ở bảng Phiếu kho đổi luôn kỳ của thẻ Tiền trong kỳ.</li>
</ul>
<p>Trang, cách xếp và khoảng ngày chỉ là cách xem, không làm đổi số nào.</p>

<h2>Mã có số seri</h2>
<p>Mã đã từng ghi seri thì trang có thêm các chỗ dưới đây, theo đúng ô Đang xem tại, Công ty, Thương hiệu đang chọn. Mã chưa ghi seri bao giờ thì trang như cũ.</p>
<ul>
<li><strong>Ô seri đầu trang</strong>: mở trang nhờ quét seri ở {ref(XEM_TON, "Tồn kho")} thì đầu trang có ô <em>Seri DEMO-IT004</em>. Bấm x để bỏ, thương hiệu vẫn giữ.</li>
<li>Ô số <strong>Có seri trong kho</strong>: <em>7 / 247</em> là 7 seri đang trong kho trên 247 tồn. Xem Kho tổng thì có dòng nhỏ <em>3 đã ra</em>. Xem một kho thì không có dòng này: seri đã ra không còn thuộc kho nào. Số seri ít hơn tồn là do có lần nhập không ghi seri.</li>
<li>Bảng <strong>Số lượng ở …</strong> có cột <strong>Có seri</strong>: số seri đang ở ngăn đó và dải gọn, ví dụ <em>7</em> và <em>DEMO-IT004 → DEMO-IT010</em>. Ngăn không có seri nào ghi <em>0 (chưa ghi)</em>.</li>
<li>Khối <strong>Số seri của mã này</strong>: cột Seri, Lô, Đang ở, Lần đi gần nhất (bấm số phiếu để mở phiếu). Lọc bằng ô tìm seri (đúng số hoặc mấy ký tự đầu) và ô trạng thái. Đang xem một kho thì chỉ còn seri <em>Trong kho</em>. Seri ở ô đầu trang đứng đầu bảng, có viền; quét một seri đã ra khỏi kho như <em>DEMO-IT001</em> thì trang vẫn mở, dòng đứng đầu ghi <em>Đã ra khỏi kho</em> kèm phiếu xuất. Bấm một dòng để xem mọi phiếu đã ghi số đó, ngay trên trang.</li>
<li>Bảng <strong>Phiếu kho của mã này</strong> có cột <strong>Số seri</strong>: seri của mã trên dòng phiếu, số liền nhau gộp thành dải, ví dụ <em>IT001 → IT010 và 5 seri khác</em>. Bấm dải để mở hộp xem đủ seri của dòng phiếu đó.</li>
<li>Ô <strong>Lọc theo số seri</strong> trên bảng Phiếu kho: gõ một số thì bảng chỉ còn các phiếu có seri đó, không giới hạn kỳ, không có dòng Tồn đầu kỳ. Đó là lịch sử vào ra của một cái. Ô này đi cùng ô seri đầu trang: gõ số khác là đổi seri đang xem.</li>
</ul>
{figure("seri-chi-tiet-ma-dau-trang.webp", "Chi tiết mã HH00005 mở từ ô quét: ô Thương hiệu đã lọc, ô Seri DEMO-IT004 có nút x, ô Có seri trong kho 7 / 247 kèm 3 đã ra")}
{figure("seri-cot-co-seri.webp", "Bảng Số lượng ở các kho có cột Có seri: Kho Lab Dego có 7 seri DEMO-IT004 → DEMO-IT010, Kho Dr. Xanh ghi 0 (chưa ghi)")}
{figure("seri-khoi-so-seri-cua-ma.webp", "Khối Số seri của mã này: seri đang xem DEMO-IT004 đứng đầu, có viền; bấm một dòng để xem lịch sử")}
{figure("seri-da-ra-ghim-dau.webp", "Quét seri đã ra khỏi kho DEMO-IT001: dòng đó đứng đầu khối Số seri, có viền, ghi Đã ra khỏi kho và phiếu xuất PX00070")}
{figure("seri-loc-phieu-kho.webp", "Bảng Phiếu kho lọc theo seri DEMO-IT004: chỉ còn phiếu nhập PN00069, cột Số seri ghi dải DEMO-IT001 → DEMO-IT010")}
{BACK}""",
    },
    {
        "title": BAO_CAO,
        "icon": "file-spreadsheet",
        "summary": "Tổng quan năm ô số và ba biểu đồ, ô Chọn mẫu báo cáo có tìm, nhóm và ghim, khối Tóm tắt, lọc và Xuất Excel",
        "content": f"""<h2>Màn tổng quan</h2>
<p>Vào <strong>Kho ▸ Báo cáo kho</strong>. Màn mở ra là tổng quan kho, giống trang chủ:</p>
<ul>
<li>Năm ô số: <strong>Mã đang tồn</strong> (ở bao nhiêu kho vật lý), <strong>Cần đặt thêm</strong>, <strong>Lô sắp hết hạn</strong> (số lô còn hàng hết hạn trong 30 ngày tới, kể cả lô đã quá hạn; bấm vào mở KB05 lọc sẵn 30 ngày), <strong>Lỗi và chờ hủy</strong> (người không xem được tiền thấy <strong>Mã lỗi và chờ hủy</strong>), <strong>Phiếu 90 ngày</strong>. Bấm một ô để mở báo cáo tương ứng.</li>
<li>Ba biểu đồ: <strong>Tồn theo kho vật lý</strong> (giá trị tồn, không gồm hàng chờ hủy, giữ hộ và hàng đang vận chuyển; bấm tên kho để mở kho đó), <strong>Nhập xuất 90 ngày</strong> (số phiếu nhập, xuất mỗi tuần, không tính phiếu chuyển kho; bấm cột một tuần để mở KB03 Xuất nhập tồn của tuần đó), <strong>Hàng lỗi và chờ hủy</strong> theo kho. Dưới mỗi biểu đồ có <strong>Mở báo cáo KB…</strong>.</li>
</ul>
<p>Người không có quyền xem giá thấy số mã, số dòng thay cho tiền.</p>

<h2>Chọn một mẫu báo cáo</h2>
<ol>
<li>Bấm ô <strong>Chọn mẫu báo cáo...</strong> ở góc trên.</li>
<li>Gõ tên, mã hay việc cần xem vào ô <em>Tìm tên, mã, việc cần xem...</em>. Ví dụ gõ <em>misa</em> ra KB03 và KB14; gõ <em>hết hạn</em> ra KB05.</li>
<li>Báo cáo chia nhóm: <strong>Đã ghim</strong>, <strong>Tồn</strong>, <strong>Nhập xuất</strong>, <strong>Tiền</strong>, <strong>Kiểm soát</strong>, <strong>Gửi kế toán</strong>. Bấm ngôi sao để ghim báo cáo hay dùng lên đầu; ghim lưu theo tài khoản, đổi máy vẫn còn.</li>
<li>Bấm tên báo cáo để mở.</li>
</ol>

<h2>Trang một báo cáo</h2>
<ul>
<li>Khối <strong>Tóm tắt</strong> mở sẵn ở trên: vài ô số và, khi có ích, một biểu đồ. KB03 có Đầu kỳ, Nhập, Xuất, Cuối kỳ và biểu đồ cột <strong>Nhập</strong> cạnh <strong>Xuất</strong> (giá trị) theo ngày khi kỳ tới 14 ngày, theo tuần khi kỳ tới 92 ngày, theo tháng khi dài hơn. KB16 có Tổng sổ sách, Dùng được, Chờ kiểm, Lỗi, Chờ hủy và thanh ngang theo kho vật lý, mỗi phần một màu, cuối thanh ghi tổng. KB15 chỉ vẽ thanh khi có từ hai kho. Thanh xếp lớn tới nhỏ, tối đa 10 thanh, các kho còn lại gom vào <strong>Khác</strong>. Biểu đồ KB07 ghi mốc ngày của từng nhóm tuổi tồn. Số trên trục và nhãn ghi gọn (<em>286 tr đ</em>); rê chuột vào cột hay thanh để xem số đủ. Bấm ô hay thanh biểu đồ để lọc bảng; bấm mũi tên để gập.</li>
<li>Thanh lọc: khoảng ngày, kho, công ty, Loại mã, thương hiệu... tùy báo cáo. Ô có chữ <em>(bắt buộc)</em> phải chọn mới ra số; chưa chọn thì bảng ghi <em>Chọn ... để xem báo cáo</em>. Ô <strong>Kho vật lý</strong> (KB13, KB16) chỉ liệt kê kho vật lý và Kho tổng, không liệt kê ngăn.</li>
<li>KB16 có ô <strong>Tính đến ngày</strong>: để trống là hôm nay; chọn ngày trước thì giá trị tính tới hết ngày đó theo ngày phiếu. Ví dụ chọn 30/11 để có số cuối tháng 11; phiếu ngày 28/11 mà 02/12 mới xác nhận vẫn được tính.</li>
<li>Mục <strong>Cách tính</strong> (gập sẵn, trên thanh lọc) giải thích số của báo cáo, ví dụ KB03 tính phiếu tồn ban đầu vào đầu kỳ. Bấm chữ <strong>Cách tính</strong> để mở.</li>
<li>Bảng: bấm mã hàng để mở chi tiết mã, bấm tên kho để mở kho. Tên kho dài tự xuống dòng. Kho chỉ có một ngăn ghi gọn tên kho, ví dụ <em>Đang vận chuyển</em>.</li>
<li><strong>Xuất Excel</strong> lấy đúng bộ lọc và thứ tự đang xem. Đầu tệp ghi tên báo cáo, kỳ, bộ lọc đã chọn (ghi bằng tên), người xuất và giờ xuất (KB16 ghi <em>Tính đến ngày</em> thay cho kỳ); cuối bảng có dòng <strong>Tổng</strong> cộng các cột số lượng và tiền (đơn giá, số ngày không cộng). Người không có quyền xuất không thấy nút.</li>
<li>Nút <strong>Tổng quan</strong> để quay lại màn tổng quan; ô chọn mẫu báo cáo có cả ở đây để đổi nhanh.</li>
</ul>

<h2>Các mẫu báo cáo</h2>
<table>
<thead><tr><th>Mã</th><th>Tên</th><th>Nhóm</th><th>Trả lời câu hỏi</th></tr></thead>
<tbody>
<tr><td>KB02</td><td>Sổ giao dịch</td><td>Nhập xuất</td><td>Một mã ở một kho đã vào, ra những lần nào, mỗi lần xong còn bao nhiêu</td></tr>
<tr><td>KB03</td><td>Xuất nhập tồn theo kỳ</td><td>Nhập xuất</td><td>Đầu kỳ, nhập, xuất, cuối kỳ của từng mã. Ô <strong>Một dòng là</strong>: Kho + thương hiệu + mã, Gộp theo mã, Gộp theo kho vật lý, Gộp theo mã kho Misa. Hàng chỉ đi ngang kho Đang vận chuyển trong kỳ (đầu kỳ, cuối kỳ bằng 0) không hiện dòng; chuyến có hao hụt trên đường vẫn hiện, hao hụt ở cột <strong>Trong đó hao hụt</strong></td></tr>
<tr><td>KB05</td><td>Tồn theo lô và hạn dùng</td><td>Tồn</td><td>Lô nào sắp hết hạn; bấm dòng mở hộp Chi tiết lô, xem {ref(LO, "bài ô Lô")}</td></tr>
<tr><td>KB06</td><td>Cần đặt thêm</td><td>Kiểm soát</td><td>Mã nào dưới mức tối thiểu sau khi tính hàng đang tới và ĐMH đang về, nên đặt thêm bao nhiêu</td></tr>
<tr><td>KB07</td><td>Tuổi tồn và chi phí lưu kho</td><td>Tồn</td><td>Hàng nằm kho bao lâu, hàng chậm luân chuyển</td></tr>
<tr><td>KB08</td><td>Tồn tại nơi gia công</td><td>Tồn</td><td>Hàng của mình đang nằm ở nơi gia công nào</td></tr>
<tr><td>KB12</td><td>So phiếu nhập kho với đơn mua hàng</td><td>Kiểm soát</td><td>Hàng Thu mua đã nhận có nhập đủ vào kho chưa</td></tr>
<tr><td>KB13</td><td>Sổ tổng theo kho tổng</td><td>Kiểm soát</td><td>Vào ra của cả công ty, hàng đang đi đường</td></tr>
<tr><td>KB14</td><td>Bảng kê gửi kế toán</td><td>Gửi kế toán</td><td>Phiếu đã xác nhận theo công ty và khoảng ngày, kèm tài khoản gợi ý</td></tr>
<tr><td>KB15</td><td>Hàng lỗi và chờ tiêu hủy</td><td>Kiểm soát</td><td>Đang có bao nhiêu hàng lỗi, chờ hủy, ở đâu, nằm bao lâu. Cột <strong>Ngăn</strong> ghi Lỗi hoặc Chờ hủy; ô lọc <strong>Ngăn</strong> chọn một trong hai</td></tr>
<tr><td>KB16</td><td>Giá trị tồn theo kho</td><td>Tiền</td><td>Mỗi kho đang giữ bao nhiêu tiền hàng</td></tr>
</tbody>
</table>

<h2>KB03 khi Sản xuất giảm số Nhận về</h2>
<p>Sản xuất sửa một lần nhận về từ 2.000 còn 1.500 thì máy giữ phiếu 2.000 và lập thêm phiếu chuyển ngược 500. Vì vậy báo cáo KB03 ghi cả hai chiều. Ví dụ nơi gia công làm 3.000, đầu kỳ hai kho đều chưa có hàng:</p>
<table>
<thead><tr><th>Kho</th><th>Nhập khác</th><th>Chuyển đến</th><th>Chuyển đi</th><th>Cuối kỳ</th></tr></thead>
<tbody>
<tr><td>Kho công ty</td><td>0</td><td>2.000</td><td>500</td><td><strong>1.500</strong></td></tr>
<tr><td>Kho nơi gia công</td><td>3.000</td><td>500</td><td>2.000</td><td><strong>1.500</strong></td></tr>
</tbody>
</table>
<p>Số này đúng, không phải nhập trùng. Muốn biết số nhận về thật thì lấy <strong>Chuyển đến</strong> trừ <strong>Chuyển đi</strong>: 2.000 - 500 = 1.500 (khi kho công ty không chuyển hàng đó đi đâu khác). Muốn xem từng phiếu thì mở <strong>KB02 Sổ giao dịch</strong>, chọn mã hàng và kho công ty; gõ số đơn vào ô tìm của KB02 chỉ ra phiếu nhập và phiếu gửi, không ra phiếu nhận. Cách máy lập các phiếu này xem {ref(SUA_SAI, "bài sửa sai")}.</p>
{BACK}""",
    },
    {
        "title": CUOI_KY,
        "icon": "calculator",
        "summary": "Thứ tự gợi ý KB14, KB03, KB16, KB15, KB12 và bộ lọc nên chọn, Xuất Excel; việc chưa có",
        "content": f"""<h2>Ai làm</h2>
<p>Kế toán kho (cần quyền xem giá trị tồn mới thấy tiền).</p>

<h2>Thứ tự gợi ý</h2>
<table>
<thead><tr><th>Bước</th><th>Báo cáo</th><th>Để làm gì</th><th>Bộ lọc nên chọn</th></tr></thead>
<tbody>
<tr><td>1</td><td><strong>KB14 Bảng kê gửi kế toán</strong></td><td>Danh sách chứng từ trong kỳ kèm mã kho kế toán, để gửi kế toán</td><td>Khoảng ngày (tháng), Công ty; Loại nhập xuất nếu chỉ cần một nghiệp vụ. Mặc định bỏ phiếu chuyển trong cùng một kho vật lý; tick <strong>Hiện cả chuyển trong cùng kho vật lý</strong> nếu cần</td></tr>
<tr><td>2</td><td><strong>KB03 Xuất nhập tồn theo kỳ</strong></td><td>Đầu kỳ, nhập, xuất, cuối kỳ để đối chiếu</td><td>Khoảng ngày; <strong>Một dòng là</strong>: <em>Gộp theo mã kho Misa</em></td></tr>
<tr><td>3</td><td><strong>KB16 Giá trị tồn theo kho</strong></td><td>Mỗi kho đang giữ bao nhiêu tiền</td><td>Tính đến ngày (ngày cuối kỳ), Công ty, Kho vật lý</td></tr>
<tr><td>4</td><td><strong>KB15 Hàng lỗi và chờ tiêu hủy</strong></td><td>Giá trị hàng lỗi, chờ hủy để xử lý</td><td>Công ty, Ngăn (Lỗi / Chờ hủy)</td></tr>
<tr><td>5</td><td><strong>KB12 So phiếu nhập kho với đơn mua hàng</strong></td><td>Nhận có khớp đơn không, trước khi thanh toán</td><td>Khoảng ngày, Công ty, Nhà cung cấp, Loại lệch</td></tr>
</tbody>
</table>
<p>Bấm <strong>Xuất Excel</strong> ở mỗi báo cáo để lưu. Ở KB14, ô Tóm tắt có Số phiếu, Số dòng, Tổng tiền để soát nhanh trước khi gửi. Ví dụ tháng 11 có 120 phiếu, 860 dòng: so với số dòng bên phần mềm kế toán sau khi nhập.</p>
<p>Mã kho kế toán phải điền ở {ref(THIET_LAP, "Danh mục kho")} trước; kho chưa có mã thì cột mã để trống và KB03 ghi <em>(chưa có mã Misa)</em>.</p>

<h2>Chưa có</h2>
<p>Chốt sổ tháng (khóa không cho sửa tháng cũ) và giá tạm khi chưa có hóa đơn chưa làm.</p>
{BACK}""",
    },
    {
        "title": THIET_LAP,
        "icon": "warehouse",
        "summary": "Thêm kho, Sửa kho, ngăn riêng Lỗi / Chờ hủy / Giữ hộ, mã kho kế toán, Gán thủ kho, người xác nhận khác người lập, mức tối thiểu",
        "content": f"""<h2>Thêm một kho vật lý</h2>
<p>Người làm: quản lý kho hoặc quản trị (quyền thêm kho).</p>
<ol>
<li>Vào <strong>Kho ▸ Danh mục kho</strong>, bấm <strong>Thêm kho</strong>.</li>
<li><strong>Mã kho</strong>: chữ không dấu và số viết liền, khóa sau khi tạo (ví dụ KHOB19). <strong>Tên kho</strong>. <strong>Loại địa điểm</strong>: Nhà máy, Nơi gia công hoặc Thương mại (khóa khi sửa). <strong>Công ty</strong>.</li>
<li><strong>Mã kho kế toán (Misa)</strong>: một mã cho cả kho vật lý. <strong>Mã liên kết</strong>: mã cũ, tên gọi khác, cách nhau dấu phẩy. Nơi gia công phải chọn <strong>Nhà cung cấp gia công</strong>.</li>
<li><strong>Địa chỉ và liên hệ</strong>: địa chỉ, người nhận hàng, điện thoại, giờ nhận hàng, ghi chú giao hàng (hiện cho nhà cung cấp và tài xế).</li>
<li><strong>Ngăn riêng của kho</strong>: hàng dùng được không cần khai. Bật ngăn cần dùng: <strong>Lỗi</strong> (hàng hỏng, chờ xử lý), <strong>Chờ hủy</strong> (không tính vào tồn), <strong>Giữ hộ</strong> (hàng của nơi khác gửi). Máy bật sẵn theo loại địa điểm: Nhà máy có Lỗi, Chờ hủy; Nơi gia công có thêm Giữ hộ; Thương mại có Hàng khách trả lỗi, Chờ hủy. Tên ngăn đổi được.</li>
<li>Bấm <strong>Lưu</strong>.</li>
</ol>
<p>Kho đã có phiếu thì không xóa, chỉ tắt công tắc <strong>Đang dùng</strong> ở hộp sửa. Tắt kho là tắt luôn các ngăn của kho. Kho còn hàng, còn phiếu nháp hoặc còn phiếu chuyển đang trên đường tới thì máy chưa cho tắt và nói rõ còn vướng gì. Kho cảng và Đang vận chuyển là kho hệ thống do máy tạo.</p>

<h2>Sửa kho, sửa ngăn riêng</h2>
<p>Mở kho, bấm <strong>Sửa kho</strong> hoặc <strong>Sửa ngăn riêng</strong> (cùng một hộp). Tắt một ngăn chỉ được khi ngăn đó hết hàng: máy báo <em>Còn 3 mã ở ngăn Lỗi, chuyển hết ra trước khi tắt</em>. Kho chưa có ngăn Chờ hủy thì nút chuyển hủy ở màn tồn bị mờ; chưa có ngăn Lỗi thì không nhận hàng lỗi vào kho đó được.</p>
<p><strong>Công ty</strong> của kho: kho chưa có công ty thì gắn lúc nào cũng được, kể cả khi đã có phiếu; tồn và sổ cũ giữ nguyên. Kho đã có công ty mà ngăn đã có phiếu thì không đổi, không bỏ công ty được nữa, nên chọn cho đúng ngay lần đầu.</p>
<p><strong>Mã kho kế toán</strong> cần cho báo cáo KB14 và KB03 gộp theo mã kho Misa; để trống thì cột mã trống.</p>

<h2>Giao một người làm thủ kho: hai bước</h2>
<ol>
<li><strong>Gán vai:</strong> <em>Quản trị ▸ Phân quyền tài khoản</em>, mở tài khoản, thêm vai <strong>Kho sản xuất — Thủ kho</strong>.</li>
<li><strong>Gán kho:</strong> mở kho ở Danh mục kho, ô <strong>Thủ kho</strong> bấm <strong>Gán thủ kho</strong>. Chọn <strong>Tài khoản thủ kho</strong>, <strong>Nhận hàng của công ty</strong> (<em>Mọi công ty</em> hoặc một công ty), ghi chú, bấm <strong>Gán thủ kho</strong>. Gán ở kho vật lý là gồm mọi ngăn.</li>
</ol>
<p>Thiếu bước 2 thì thủ kho thấy <em>Chưa được giao kho nào</em>. Gỡ: bấm dòng thủ kho trong bảng, bấm <strong>Gỡ khỏi kho</strong>. Bước 2 cần quyền sửa phân quyền.</p>
<p>Thủ kho không thấy giá, không hủy được phiếu đã xác nhận, không xuất Excel. Người vừa giữ kho vừa quản lý thì gán thêm vai <strong>Kho sản xuất — Quản lý sản xuất</strong>, không sửa vai thủ kho (vai dùng chung cho mọi thủ kho). Kế toán dùng vai <strong>Kho sản xuất — Kế toán kho</strong>.</p>

<h2>Người xác nhận phải khác người lập</h2>
<p><em>Quản trị ▸ Cấu hình hệ thống</em>, ô <strong>Kho sản xuất: người xác nhận phải khác người lập</strong> (bật sẵn). Áp cho mọi kho; chỉ tắt khi không kho nào cần hai người. Xem {ref(XAC_NHAN, "bài xác nhận")}.</p>

<h2>Mức tối thiểu</h2>
<p>Mức tối thiểu của một mã ở một kho (và lượng đặt tối thiểu) hiện ở cột <strong>Mức tối thiểu</strong> các màn tồn và dùng cho cảnh báo thiếu, báo cáo KB06. Ví dụ nắp NAP-01 ở Kho Nhà máy A tối thiểu 1.000, đang có 700 dùng được và 100 đang tới: cột Đủ / thiếu ghi <em>Thiếu 200</em>.</p>
<p><strong>Màn chưa có ô để đặt hay sửa mức.</strong> Mức do quản trị nạp từ tệp; cần đặt mới hay đổi thì gửi danh sách (mã, kho, mức, lượng đặt tối thiểu) cho quản trị hệ thống. Mã chưa có mức thì ghi <em>Chưa đặt mức</em>. Mức chung cho mọi thương hiệu ghi kèm <em>(mức chung)</em>.</p>
{BACK}""",
    },
    #  Bài Loại nhập xuất: theo màn mới của Agent 4 (3c4fe1410, lên dev cc13022db): cột Hàng đi thế nào, câu ví dụ trong hộp,
    #  Ngừng dùng / Dùng lại, sửa tên + mô tả. Nhãn lấy từ stock-reason-list-page.tsx, stock-reason-dialog.tsx, stock-reason-bins.ts.
    {
        "title": LOAI,
        "icon": "list-tree",
        "summary": "Cột Hàng đi thế nào, lọc, hộp chi tiết có câu ví dụ, sửa tên / mô tả / ngăn, Ngừng dùng và Dùng lại, loại Hệ thống chỉ xem",
        "content": f"""<h2>Màn này dùng để làm gì</h2>
<p>Mỗi <strong>loại nhập xuất</strong> (lý do của phiếu, ví dụ <em>Xuất mẫu thử</em>, <em>Kiểm đạt</em>) quyết định phiếu lấy hàng ở ngăn nào và đưa vào ngăn nào của cùng kho vật lý. Màn ở <strong>Kho ▸ Thiết lập ▸ Loại nhập xuất</strong>. Ai cũng xem được danh sách; người có quyền sửa kho (quản lý kho, quản trị) mới sửa được.</p>
<p>Màn không có nút thêm loại mới và không xóa loại. Loại không dùng nữa thì bấm <strong>Ngừng dùng</strong>.</p>

<h2>Đọc danh sách</h2>
<table>
<thead><tr><th>Cột</th><th>Ý nghĩa</th></tr></thead>
<tbody>
<tr><td><strong>Mã</strong></td><td>Mã loại, ví dụ XUAT_MAU</td></tr>
<tr><td><strong>Tên</strong></td><td>Tên hiện ở ô chọn khi lập phiếu. Nhãn <strong>Hệ thống</strong> cạnh tên: loại máy dựa vào (phiếu nhận hàng theo đơn mua, in phiếu, báo cáo), chỉ xem</td></tr>
<tr><td><strong>Loại phiếu</strong></td><td>Nhập, xuất, chuyển hay điều chỉnh</td></tr>
<tr><td><strong>Hàng đi thế nào</strong></td><td>Ngăn đi → ngăn đến trên một dòng, cùng màu nhãn ngăn ở Danh mục kho</td></tr>
<tr><td><strong>Trạng thái</strong></td><td><em>Đang dùng</em> (xanh) hoặc <em>Ngừng dùng</em> (xám)</td></tr>
</tbody>
</table>
<p>Đọc cột <strong>Hàng đi thế nào</strong> như sau:</p>
<ul>
<li><em>Chờ kiểm → Dùng được</em>: phiếu loại này trừ ở ngăn Chờ kiểm, cộng vào ngăn Dùng được của cùng kho (loại <em>Kiểm đạt</em>).</li>
<li><em>Chờ hủy → Ra khỏi kho</em>: lấy ở ngăn Chờ hủy rồi hàng ra khỏi kho (loại <em>Xuất hủy</em>).</li>
<li><em>Vào từ ngoài → Theo tình trạng hàng của dòng</em>: loại nhập; hàng vào ngăn theo tình trạng hàng của từng dòng.</li>
<li><em>Người lập chọn</em>: loại không cố định ngăn đi; người lập chọn ở ô <strong>Lấy từ</strong> của phiếu.</li>
<li><em>Kho đến người lập chọn</em>: loại chuyển sang kho khác; người lập chọn kho đến trên phiếu.</li>
</ul>

<h2>Tìm và lọc</h2>
<ul>
<li>Ô <strong>Tìm mã, tên loại…</strong>: gõ không dấu thì tìm bỏ dấu (<em>xuat huy</em> ra <em>Xuất hủy</em>); gõ có dấu thì so đúng dấu (<em>hủy</em> không ra <em>Chuyển kho</em>).</li>
<li><strong>Loại phiếu</strong>: Tất cả, hoặc một loại phiếu. Ô ghi kèm tên ô khi đã chọn, ví dụ <em>Loại phiếu: Phiếu xuất</em>.</li>
<li><strong>Trạng thái</strong>: <em>Trạng thái: Đang dùng</em> / <em>Trạng thái: Ngừng dùng</em>.</li>
<li><strong>Đổi ngăn</strong>: <em>Đổi ngăn: Hệ thống, khóa</em> (loại máy dựa vào, chỉ xem) / <em>Đổi ngăn: Sửa được</em> (loại có ít nhất một ô ngăn sửa được). Loại phiếu nhập không nằm trong nhóm Sửa được vì không có ô ngăn nào để sửa (hàng vào ngăn theo tình trạng hàng của từng dòng).</li>
</ul>
<p>Cuối thanh lọc ghi số loại đang hiện, ví dụ <em>38 loại</em>. Trên điện thoại, ba ô lọc gom vào nút lọc cạnh ô tìm.</p>

<h2>Xem chi tiết một loại</h2>
<p>Bấm dòng để mở hộp chi tiết. Tiêu đề hộp là tên loại (ví dụ <em>Xuất mẫu thử</em>), dòng dưới ghi <em>Loại nhập xuất, mã XUAT_MAU</em>. Hộp bày ra ngoài: <strong>Tên</strong>, <strong>Loại phiếu</strong>, <strong>Cần chứng từ gốc</strong>, <strong>Mô tả</strong>, <strong>Ngăn đi</strong>, <strong>Ngăn đến</strong> và câu ví dụ. Các thông tin ít cần nằm trong mục thu gọn <strong>Thông tin kỹ thuật</strong> (bấm để mở): <strong>Mã</strong>, <strong>Nhóm báo cáo</strong>, <strong>Tính vào hao hụt</strong>, <strong>Hàng vào tính giá 0</strong>, <strong>Máy nạp sẵn</strong>, <strong>Thứ tự trong ô chọn</strong>, và công tắc <strong>Hỏi khoản mục chi phí</strong>: bật thì phiếu loại này có ô Khoản mục chi phí. Người có quyền sửa danh mục kho đổi được công tắc này, kể cả ở loại hệ thống; bấm <strong>Lưu</strong>.</p>
<p>Dưới hai ô ngăn có một <strong>câu ví dụ</strong> đổi ngay khi chọn ngăn khác, để biết trước phiếu sẽ trừ, cộng ở đâu. Ví dụ loại xuất có Ngăn đi = Lỗi: hộp ghi <em>lập phiếu 10 chai ở kho … thì trừ 10 ở ngăn Lỗi, 10 chai ra khỏi kho</em>. Đổi Ngăn đi về trống thì câu đổi thành <em>trừ 10 ở ngăn người lập chọn (chưa chọn là Dùng được)</em>.</p>

<h2>Sửa tên, mô tả, ngăn</h2>
<p>Chỉ loại <strong>không</strong> mang nhãn Hệ thống, và chỉ người có quyền sửa kho.</p>
<ol>
<li>Bấm dòng loại cần sửa.</li>
<li>Sửa <strong>Tên</strong> (bắt buộc, tối đa 100 ký tự, không trùng tên loại khác) và <strong>Mô tả</strong> (tối đa 255 ký tự) nếu cần.</li>
<li>Chọn <strong>Ngăn đi</strong>, <strong>Ngăn đến</strong>. Chọn <em>Người lập chọn</em> để bỏ cố định ngăn đi. Luật: loại phiếu nhập không có ngăn đi; chỉ loại phiếu chuyển mới có ngăn đến; hai ngăn không được trùng nhau.</li>
<li>Đọc lại câu ví dụ, rồi bấm <strong>Lưu</strong>. Nút Lưu chỉ sáng khi có thay đổi.</li>
</ol>
<p>Lỡ bấm <strong>Đóng</strong> (hoặc Esc, bấm ra ngoài) khi còn thay đổi chưa lưu: hộp hỏi lại, chọn <strong>Ở lại sửa tiếp</strong> để quay lại, hoặc <strong>Bỏ thay đổi</strong> để đóng mà không lưu.</p>
<p>Ví dụ: muốn <em>Xuất khác</em> luôn lấy từ ngăn Lỗi thì đặt Ngăn đi = Lỗi; từ đó ô Lấy từ của phiếu loại này thành chỉ xem và ghi Lỗi.</p>
<p><strong>Đổi ngăn chỉ áp cho lần lưu phiếu sau</strong>; phiếu đã lưu giữ nguyên ngăn cũ. Đổi tên thì ô chọn khi lập phiếu hiện tên mới; phiếu cũ vẫn là loại đó.</p>

<h2>Ngừng dùng, Dùng lại</h2>
<ul>
<li>Bấm <strong>Ngừng dùng</strong> trong hộp chi tiết: máy báo <em>Đã ngừng dùng loại …</em> kèm tên loại. Loại không hiện ở ô chọn khi lập phiếu nữa, máy chặn phiếu mới dùng nó. Phiếu đã lập giữ nguyên.</li>
<li>Không xóa hẳn: lọc <strong>Trạng thái: Ngừng dùng</strong>, mở loại đó, bấm <strong>Dùng lại</strong> (máy báo <em>Đã dùng lại loại …</em>) là dùng tiếp được.</li>
<li>Ví dụ: kho không còn cho tặng hàng thì ngừng dùng <em>Nhập cho tặng</em>; người lập phiếu bớt một dòng thừa trong ô chọn.</li>
</ul>

<h2>Loại có nhãn Hệ thống</h2>
<p>Hộp ghi nhãn <em>Loại hệ thống</em> và chỉ xem: không đổi ngăn, tên, mô tả hay ngừng dùng. Đó là các loại máy gọi đích danh, như <em>Nhập mua</em> (nhận hàng theo đơn mua), <em>Kiểm đạt</em>, <em>Phát hiện lỗi</em>, <em>Xử lý xong</em>, <em>Chuyển kho</em>, <em>Chuyển chờ hủy</em>, <em>Xuất hủy</em>. Cần đổi thì báo quản trị hệ thống.</p>
<p>Ngăn của từng loại dùng ra sao khi lập phiếu: xem {ref(LAP, "bài lập phiếu")} và {ref(NGAN, "bài chuyển ngăn trong cùng kho")}.</p>
{BACK}""",
    },
    {
        "title": LOI,
        "icon": "circle-help",
        "summary": "Phiếu nhập rồi mà tồn không đổi, không đủ tồn, không thấy giá, không thấy kho, nút mờ, sửa sai, Kho tổng tính gì",
        "content": f"""<h2>Lỗi thường gặp</h2>
<table>
<thead><tr><th>Hiện tượng</th><th>Nghĩa là</th><th>Làm gì</th></tr></thead>
<tbody>
<tr><td>Lập phiếu rồi mà tồn không đổi</td><td>Phiếu còn <em>Nháp</em></td><td>Mở phiếu bấm <strong>Xác nhận</strong></td></tr>
<tr><td><em>Không đủ tồn: …; kho còn … của công ty khác (Công ty B), tồn tính riêng từng công ty</em></td><td>Hàng ở kho là của công ty khác</td><td>Sửa ô Công ty của phiếu, xem {ref(XAC_NHAN, "bài xác nhận")}</td></tr>
<tr><td><em>Chưa được giao kho nào. Liên hệ quản lý kho để được giao.</em></td><td>Chưa được gán vào kho</td><td>Quản trị gán ở {ref(THIET_LAP, "Danh mục kho")}</td></tr>
<tr><td><em>Kho … chưa có ngăn …; thêm ở Danh mục kho.</em></td><td>Loại nhập xuất cần một ngăn kho chưa bật</td><td>Quản lý kho bật ngăn, hoặc chọn loại khác</td></tr>
<tr><td><em>Phiếu chuyển lỗi / hủy phải ghi lý do (ô Ghi chú)</em></td><td>Phiếu vào hoặc ra ngăn Lỗi, Chờ hủy</td><td>Ghi lý do ở ô Ghi chú</td></tr>
<tr><td><em>Người hủy phiếu phải khác người lập phiếu</em></td><td>Luật hai người đang bật</td><td>Nhờ quản lý kho khác hủy</td></tr>
<tr><td>Bấm Xác nhận phiếu chuyển bị báo không thuộc kho được giao</td><td>Phiếu chuyển do thủ kho kho đi xác nhận xuất; kho đến chỉ bấm <strong>Nhận hàng</strong></td><td>Báo thủ kho kho đi</td></tr>
<tr><td>Không thấy cột giá, thành tiền</td><td>Tài khoản không có quyền xem giá trị tồn (thủ kho mặc định không thấy)</td><td>Cần xem thì xin thêm vai</td></tr>
<tr><td>Không thấy nút <strong>Xuất Excel</strong></td><td>Thiếu quyền xuất</td><td>Xin quyền hoặc nhờ kế toán xuất</td></tr>
<tr><td>Tồn sau đỏ <em>(thiếu …)</em></td><td>Phiếu xuất quá số đang có ở đúng ngăn, đúng công ty</td><td>Giảm số, đổi ô Lấy từ hoặc công ty</td></tr>
</tbody>
</table>

<h2>Câu hay hỏi</h2>
<p><strong>Nhập sai số thì sửa sao?</strong> Phiếu nháp thì sửa thẳng. Phiếu đã xác nhận thì hủy phiếu rồi lập lại; lần nhận theo ĐMH thì bấm <strong>Sửa số nhận</strong>. Không có cách sửa tay số tồn. Xem {ref(SUA_SAI, "bài sửa sai")}.</p>
<p><strong>Sao có phiếu chuyển hàng ngược về nơi gia công mà không ai lập?</strong> Bên Sản xuất vừa giảm số Nhận về ở Đơn hàng sản xuất, máy tự chuyển ngược phần giảm. Không phải hàng bị trả lại và không phải lỗi. Xem {ref(SUA_SAI, "bài sửa sai")}.</p>
<p><strong>Muốn xem riêng tồn bao bì ở một kho?</strong> Mở kho đó, lọc <strong>Loại mã: Vật tư bao bì</strong>.</p>
<p><strong>Một mã đang ghi sai Loại mã?</strong> Sửa ở màn Sản phẩm (phân hệ Sản xuất). Không cần lập phiếu kho.</p>
<p><strong>Kho tổng có tính hàng chờ hủy không?</strong> Không. Kho tổng tính hàng dùng được, chờ kiểm, lỗi, Kho cảng và đang vận chuyển; không tính Chờ hủy và Giữ hộ.</p>
<p><strong>Duyệt phiếu kho có chặn hàng đi không?</strong> Không. Phiếu kho xác nhận trước, duyệt sau; duyệt chỉ ghi lịch sử và ô ký bản in.</p>
<p><strong>Phiếu xuất sao không có ô chọn Tình trạng hàng ở dòng?</strong> Tình trạng hàng theo ô <strong>Lấy từ</strong> ở đầu phiếu; một phiếu một ngăn. Trả cả hàng tốt và hàng lỗi thì lập hai phiếu.</p>
<p><strong>Đặt mức tối thiểu ở đâu?</strong> Màn chưa có ô đặt; gửi danh sách cho quản trị, xem {ref(THIET_LAP, "bài thiết lập")}.</p>
<p><strong>Chưa có gì?</strong> Chốt sổ tháng, giá tạm khi chưa có hóa đơn, bán nội bộ giữa hai công ty, trả hàng giữ hộ.</p>
{BACK}""",
    },
    {
        "title": LO,
        "icon": "calendar-clock",
        "summary": "Ô Lô trên dòng phiếu: máy chọn lô hạn gần trước, đổi lô, Không lô; phiếu nhập gõ thẳng số lô; hộp Chi tiết lô ở KB05; Số ngày hạn dùng của mã",
        "content": f"""<h2>Lô và hạn dùng là gì?</h2>
<p>Một <strong>lô</strong> là một đợt hàng cùng ngày sản xuất, cùng hạn dùng. Ví dụ nhận 400 nắp NAP-01: 300 cái lô <em>L01</em> hạn 30/06/2027, 100 cái lô <em>L02</em> hạn 31/12/2027. Hàng không theo lô thì ghi <em>Không lô</em>.</p>
<p>Lô ghi lúc nhận hàng theo ĐMH, xem {ref(NHAN, "bài nhận hàng")}. Bài này nói ô <strong>Lô</strong> trên dòng phiếu kho, hộp <strong>Chi tiết lô</strong> và ô <strong>Số ngày hạn dùng</strong> của mã. Hàng theo dõi từng cái thì xem {ref(SERI, "bài Số seri")}.</p>

<h2>Phiếu xuất, chuyển: máy chọn lô, bạn đổi được</h2>
<ol>
<li>Lập phiếu như thường, xem {ref(LAP, "bài lập phiếu")}. Lưu nháp xong, máy tự chọn lô cho từng dòng: lô có hạn dùng gần nhất lấy trước. Dòng do máy chọn có nhãn nhỏ <em>máy chọn</em>; dưới bảng ghi <em>Máy lấy lô có hạn dùng gần nhất trước; bấm ô Lô để đổi.</em></li>
<li>Muốn lấy lô khác thì bấm ô <strong>Lô</strong> của dòng. Hộp nhỏ bày các lô còn hàng ở kho của phiếu, mỗi lô ghi hạn dùng, còn bao nhiêu ngày và số còn. Ví dụ: <em>L01 · 30/06/2027 · Còn 300</em>, <em>L02 · 31/12/2027 · Còn 100</em>, <em>Không lô · Còn 50</em>.</li>
<li>Bấm lô cần lấy, hoặc gõ hay quét đúng số lô vào ô <strong>Tìm số lô</strong> rồi nhấn Enter. Số không có trong kho của phiếu thì hộp báo <em>Kho này không có lô LA-99.</em></li>
</ol>
<p>Thứ tự trong hộp giống thứ tự máy chọn: lô còn hạn gần nhất trước, rồi lô chưa ghi hạn dùng, rồi hàng không lô; lô <strong>đã hết hạn</strong> nằm cuối, chữ đỏ. Bạn chọn lô hay chọn <strong>Không lô</strong> thì máy không tự chọn lại dòng đó nữa.</p>
{figure("lo-hop-chon-lo.webp", "Hộp chọn lô: sắp hết hạn trước, chưa ghi hạn, không lô, đã hết hạn cuối")}
<p><strong>Một dòng cần hai lô:</strong> máy tách thành hai dòng, mỗi dòng một lô. Ví dụ xuất 350 nắp NAP-01: dòng 300 cái lô L01 và dòng 50 cái lô L02. Dòng tách mà đang nhập theo đơn vị giao dịch thì máy đổi về đơn vị kho.</p>
<p>Dòng máy chọn mà bạn đổi mã, số lượng, thương hiệu hay tình trạng hàng thì máy chọn lại khi lưu. Lúc xác nhận, lô máy chọn không còn đủ hàng (người khác vừa xuất) thì máy chia lại theo tồn mới nhất.</p>
<p>Dòng có ghi số seri mà bạn chưa chọn lô thì máy lấy lô của seri trước, xem {ref(SERI, "bài Số seri")}.</p>
<p>Người không có quyền xem tồn chỉ thấy số lô và hạn dùng, không thấy số còn.</p>

<h2>Phiếu nhập: gõ thẳng số lô</h2>
<ol>
<li>Gõ hoặc quét số lô thẳng vào ô <strong>Lô</strong> của dòng, rồi nhấn Enter để sang ô kế. Không cần dùng chuột.</li>
<li>Đọc dòng nhỏ máy báo dưới ô (bảng dưới).</li>
<li>Lưu phiếu. Lô mới chỉ được tạo lúc lưu, nên gõ sai rồi sửa lại thì không để lại lô thừa.</li>
</ol>
<table>
<thead><tr><th>Máy báo</th><th>Nghĩa là</th><th>Làm gì</th></tr></thead>
<tbody>
<tr><td><em>Lô đã có</em> kèm hạn dùng</td><td>Mã này đã có đúng lô đó</td><td>Không phải làm gì, máy gắn lô khi lưu</td></tr>
<tr><td><em>Lô mới</em></td><td>Mã chưa có lô này</td><td>Điền <strong>Ngày sản xuất</strong>, <strong>Hạn dùng</strong> nếu biết. Để trống hạn dùng thì máy tính từ ngày sản xuất cộng <strong>Số ngày hạn dùng</strong> của mã (xem mục cuối bài)</td></tr>
<tr><td><em>Số lô này đã có ở nơi khác. Chọn một:</em></td><td>Trùng số với lô của nơi làm ra khác. Phiếu không có nhà cung cấp thì câu là <em>Số lô này có ở nhiều nơi làm ra. Chọn một:</em></td><td>Đúng là lô đó thì bấm <strong>Dùng lô của</strong> nơi ấy; hàng của nhà cung cấp trên phiếu thì bấm <strong>Tạo lô mới cho nơi này</strong></td></tr>
<tr><td><em>Có phải lô L-0512 không?</em></td><td>Gõ <em>L0512</em>, gần giống một lô đã có, chỉ khác dấu gạch, dấu chấm hay khoảng trắng</td><td>Gõ thiếu dấu thì bấm <strong>Dùng L-0512</strong>; đúng là lô khác thì để nguyên</td></tr>
</tbody>
</table>
<ul>
<li>Chữ hoa, chữ thường không tính là khác: gõ <em>l03</em> vẫn ra lô <em>L03</em>. Để trống ô Lô là hàng không lô.</li>
<li>Không nhớ số thì bấm nút mũi tên cạnh ô để chọn trong các lô đã có. Phiếu có nhà cung cấp thì danh sách chỉ bày lô của nhà cung cấp đó.</li>
<li>Lúc bấm Lưu mà máy báo <em>số lô … đã có ở nơi làm ra khác, chọn đúng lô</em> là vì người khác vừa ghi lô cùng số trên phiếu nháp của họ. Phiếu chưa lưu; chọn lô ngay ở dòng đó rồi lưu lại.</li>
<li>Phiếu điều chỉnh: dòng tăng gõ số lô như phiếu nhập, dòng giảm chỉ chọn lô đang có hàng.</li>
</ul>
{figure("lo-go-thang-phieu-nhap.webp", "Ô Lô ở phiếu nhập, từ trên xuống: lô đã có, trùng số với nơi khác, gần giống lô L-0512, lô mới")}

<h2>Dòng không đổi lô được</h2>
<p>Ô Lô chỉ xem ở dòng theo ĐMH (lô ghi lúc nhận hàng), dòng trả nhà cung cấp và dòng kiểm kê. Phiếu đã xác nhận thì ô Lô chỉ xem.</p>

<h2>Xem lô sắp hết hạn: báo cáo KB05</h2>
<ol>
<li>Vào <strong>Báo cáo kho</strong>, gõ <em>hết hạn</em> vào ô tìm mẫu, chọn <strong>KB05 Tồn theo lô và hạn dùng</strong>. Xem {ref(BAO_CAO, "bài Báo cáo kho")}.</li>
<li>Bấm một dòng để mở hộp <strong>Chi tiết lô</strong>: <strong>Số lô</strong>, <strong>Nơi làm ra</strong>, <strong>Ngày sản xuất</strong>, <strong>Hạn dùng</strong>, <strong>Số CAS</strong>, ô <strong>Dùng được</strong>, <strong>Ghi chú Lab</strong>, <strong>Ghi chú</strong>.</li>
<li>Người có quyền sửa tồn kho sửa được các ô rồi bấm <strong>Lưu</strong>; người khác chỉ xem, bấm <strong>Đóng</strong>.</li>
</ol>
<ul>
<li>Bỏ chọn <strong>Dùng được</strong> khi lô không dùng được nữa, ví dụ Lab trả về.</li>
<li>Đổi số lô trùng một lô đã có thì hộp báo cách gộp: lập phiếu loại <strong>Đổi lô, gộp lô</strong>.</li>
<li>Hạn dùng trước ngày sản xuất thì hộp nhắc <em>Hạn dùng đang trước ngày sản xuất, xem lại hai ngày.</em>, vẫn cho lưu.</li>
</ul>
<p><strong>Tìm theo số lô:</strong></p>
<ul>
<li>KB05 có ô lọc <strong>Số lô</strong> ngay sau ô Mã hàng. Gõ một phần số lô, chữ hoa hay chữ thường đều được: gõ <em>l-05</em> ra cả L-0512 và L-0533. Đang lọc số lô thì dòng <em>Không lô</em> không hiện.</li>
<li><strong>Sổ giao dịch</strong> (KB02) cũng có ô <strong>Số lô</strong>, sau ô Phân loại hàng; tồn đầu kỳ và cột <strong>Tồn sau giao dịch</strong> tính riêng cho lô đó. Ô <strong>Từ ngày</strong> mặc định là đầu tháng, nên lô nhận từ tháng trước có thể trông như không có phiếu nào: lùi Từ ngày lại.</li>
<li>Trong hộp <strong>Chi tiết lô</strong>, bấm <strong>Xem mọi phiếu của lô</strong> để mở Sổ giao dịch lọc sẵn mã, số lô và Từ ngày là ngày phiếu đầu tiên của lô. Lô chưa có phiếu nào thì không có nút này.</li>
</ul>
<p>Ở màn một kho, bảng tồn của ngăn có cột <strong>Lô</strong> và <strong>Hạn dùng</strong> khi hàng có lô. Còn 30 ngày trở xuống thì hạn dùng chữ cam kèm <em>(còn N ngày)</em>; quá hạn thì chữ đỏ <em>(đã hết hạn)</em>.</p>
{figure("lo-cot-han-dung.webp", "Cột Hạn dùng ở bảng tồn của ngăn: còn 19 ngày chữ cam, đã hết hạn chữ đỏ")}

<h2>Số ngày hạn dùng của mã</h2>
<p>Ở màn <strong>Sản phẩm</strong> (phân hệ Sản xuất), ô <strong>Số ngày hạn dùng</strong> ghi hàng dùng được bao nhiêu ngày kể từ ngày sản xuất. Ví dụ ghi 730: lô sản xuất 01/01/2027 thì máy tự ghi hạn dùng 01/01/2029. Hàng không có hạn thì để trống. Người có quyền sửa sản phẩm mới sửa được ô này.</p>
{BACK}""",
    },
    {
        "title": SERI,
        "icon": "scan-barcode",
        "summary": "Hộp nhập seri (dán, quét, dải số); ghi seri lúc nhận hàng; chọn seri khi xuất; máy lấy lô theo seri; cảnh báo nào bấm tiếp được; tra seri qua ô tìm Tồn kho và chi tiết mã; hủy phiếu thì seri về đâu",
        "content": f"""<h2>Số seri dùng để làm gì?</h2>
<p><strong>Số seri</strong> là số riêng của từng cái hàng. Ví dụ nhận 5 máy bơm MAY-01, mỗi máy một số từ <em>SN-24001</em> tới <em>SN-24005</em>. Ghi seri thì sau này tra được từng máy đang ở kho nào, đã xuất bằng phiếu nào.</p>
<p><strong>Seri không bắt buộc.</strong> Không ghi thì nhận, xuất vẫn như thường. Ghi một phần cũng được: nhận 5 máy mà chỉ ghi 3 số vẫn lưu. Máy đếm tồn theo <strong>số lượng</strong> của phiếu, không theo số seri.</p>

<h2>Hộp nhập số seri</h2>
<p>Có ba cách, dùng lẫn được trong cùng một hộp:</p>
<ul>
<li><strong>Dán danh sách</strong>: chép cột số từ Excel hoặc tin nhắn, dán vào ô, bấm <strong>Thêm từ danh sách dán</strong>. Các số cách nhau bằng xuống dòng, dấu phẩy hoặc chấm phẩy.</li>
<li><strong>Quét mã vạch</strong>: đặt con trỏ vào ô, quét lần lượt từng cái. Máy quét phải gửi phím Enter sau mỗi số; quét xong mà số chưa vào danh sách thì nhấn Enter.</li>
<li><strong>Dải số</strong>: gõ số đầu <em>SN-24001</em>, số cuối <em>SN-24005</em>, bấm <strong>Sinh dải</strong>, máy ra đủ 5 số. Hai số phải giống phần chữ và kết thúc bằng chữ số.</li>
</ul>
<p>Hộp đếm <em>Đã có 5 seri</em>. Bấm dấu X để bỏ một số, <strong>Xóa hết</strong> để làm lại. Xong bấm <strong>Lưu seri</strong>; seri mới nằm trong phiếu đang mở, bạn vẫn phải lưu hoặc xác nhận phiếu.</p>
{figure("seri-luc-nhan.webp", "Hộp số seri lúc nhận hàng: gõ dải số, máy ra đủ 4 số")}
<p>Số ghi <em>trùng</em> là có hai lần trong danh sách; lưu phiếu thì máy chỉ giữ một. Số ghi <em>đang ở Kho B</em> là máy đang thấy số đó nằm trong kho rồi: xem lại có đọc nhầm số không.</p>
<p>Mỗi số dài tối đa 80 ký tự, mỗi dòng tối đa 5.000 số, mỗi phiếu tối đa 20.000 số.</p>

<h2>Ghi seri lúc nhận hàng theo ĐMH</h2>
<ol>
<li>Mở hộp <strong>Ghi lần nhận</strong> như thường, xem {ref(NHAN, "bài nhận hàng")}.</li>
<li>Hàng không chia lô: bấm <strong>Số seri</strong>.</li>
<li>Hàng có lô: ở dòng của từng lô bấm <strong>Seri</strong>. Phần chưa gán lô thì bấm <strong>Seri phần không lô</strong>.</li>
<li>Bấm <strong>Xác nhận</strong>. Seri hiện ở mục <strong>Các lần nhận</strong>, ví dụ <em>Seri (5): SN-24001, SN-24002…</em></li>
</ol>
<p>Phiếu nhập lập tay thì bấm nút <strong>Seri</strong> ở cột <strong>Số seri</strong> của dòng, xem {ref(LAP, "bài lập phiếu")}.</p>

<h2>Chọn seri khi xuất hoặc chuyển ngăn</h2>
<p>Dùng cho phiếu xuất và phiếu chuyển ngăn trong cùng kho. Phiếu không có cột <strong>Số seri</strong> là phiếu không ghi seri.</p>
<ol>
<li>Ở dòng hàng bấm nút <strong>Seri</strong>.</li>
<li>Phần <strong>Chọn seri đang trong kho</strong> bày các số đang có ở kho của phiếu, kèm lô nếu có. Đánh dấu số cần lấy, gõ đầu số để tìm, hoặc bấm <strong>Chọn cả</strong> để lấy hết các số đang bày. Vẫn dán, quét, gõ dải được. Người không có quyền xem tồn thì không thấy phần này.</li>
<li>Bấm <strong>Lưu seri</strong>, nút đổi thành ví dụ <em>3 seri</em>. Bấm <strong>Lưu nháp</strong> để lưu phiếu.</li>
</ol>
{figure("seri-chon-trong-kho.webp", "Hộp số seri của dòng phiếu xuất: đánh dấu số đang có trong kho, bên phải là số đã chọn")}

<h2>Máy chọn lô khi dòng có seri</h2>
<p>Bạn đã tự chọn lô thì máy giữ nguyên. Chưa chọn thì máy làm theo câu ghi dưới nút: <em>Seri đã có lô thì lấy lô của seri; phần còn lại máy chia lô theo hạn dùng.</em></p>
<p>Ví dụ kho có MAY-01 lô L01 còn 3 cái (hạn gần hơn) và lô L02 còn 20 cái. Bạn xuất 10 cái, ghi một số seri thuộc lô L02. Máy lấy 1 cái lô L02 cho số seri đó; 9 cái còn lại chia theo hạn: 3 cái lô L01, 6 cái lô L02. Phiếu thành hai dòng: L01 3 cái, L02 7 cái.</p>
<p>Hộp <strong>Xác nhận phiếu kho</strong> ghi lô và số seri dưới từng dòng, ví dụ <em>Lô L02 · HSD 31/12/2027 · 1 seri</em>, để bạn đối chiếu trước khi đồng ý. Cách máy chia lô, xem {ref(LO, "bài ô Lô")}.</p>

<h2>Cảnh báo về seri: khi nào bấm tiếp được</h2>
<p>Cảnh báo ở <strong>khung vàng</strong> không chặn: đọc, nhìn lại hàng, đúng thì cứ đồng ý. <strong>Khung đỏ</strong> mới là lỗi phải sửa.</p>
<table>
<thead><tr><th>Câu báo</th><th>Nghĩa là</th><th>Làm gì</th></tr></thead>
<tbody>
<tr><td><em>SN-24001 chưa có trong sổ seri</em></td><td>Lúc nhập không ai ghi số này, hoặc bạn đọc nhầm số</td><td>Số trên hàng đúng thì bấm tiếp</td></tr>
<tr><td><em>SN-24001 theo sổ seri đang ở Kho B</em></td><td>Máy ghi số này nằm ở kho khác. Hay gặp khi hàng đã đổi kho bằng phiếu không ghi seri</td><td>Hàng đang ở trước mặt bạn, số đúng thì bấm tiếp; máy ghi lại theo phiếu này</td></tr>
<tr><td><em>SN-24001 theo sổ seri đã ra khỏi kho</em></td><td>Số này từng xuất đi rồi</td><td>Hàng quay về mà lúc nhập không ghi seri thì bấm tiếp; không thì xem lại số</td></tr>
<tr><td><em>SN-24001 theo sổ seri thuộc lô L02, dòng ghi lô L01</em></td><td>Lô của dòng khác lô lúc nhập của seri</td><td>Xem lô in trên hàng. Lô của dòng sai thì đóng hộp, đổi ô <strong>Lô</strong>; đúng thì bấm tiếp</td></tr>
<tr><td><em>SN-24001 có ở dòng 1 và dòng 3</em></td><td>Một số ghi ở hai dòng của phiếu</td><td>Đóng hộp, bỏ số ở dòng ghi nhầm</td></tr>
<tr><td><em>SN-24001 theo sổ seri đang thuộc pháp nhân khác</em></td><td>Máy ghi hàng của công ty khác</td><td>Xem lại ô <strong>Công ty</strong> của phiếu trước khi bấm tiếp</td></tr>
<tr><td><em>Dòng 1 thực xuất 1 nhưng ghi 2 seri</em></td><td>Bạn giảm <strong>Thực xuất</strong> nhưng phiếu còn ghi cả 2 số. Bấm tiếp thì máy ghi cả 2 số đã ra khỏi kho</td><td>Nên đóng hộp, bỏ số không xuất, lưu phiếu rồi xác nhận lại</td></tr>
</tbody>
</table>
<p>Bạn vừa sửa <strong>Thực xuất</strong> mà có cảnh báo thì lần bấm đầu máy dừng lại, ghi <em>Phiếu chưa ghi sổ</em>. Đọc xong bấm <strong>Đồng ý xác nhận</strong> lần nữa mới ghi.</p>
{figure("seri-canh-bao-xac-nhan.webp", "Hộp xác nhận: giảm Thực xuất còn 1 mà dòng ghi 2 seri, máy dừng lại để bạn đọc cảnh báo")}
<p>Hai câu phải sửa mới đi tiếp được:</p>
<ul>
<li><em>Các lô đã nhận đủ số, không còn phần không lô: ghi seri vào từng lô</em>: lúc nhận hàng, chuyển số seri sang đúng dòng lô.</li>
<li><em>Dòng 1: số seri thuộc nhiều lô và nhiều hơn số lượng, chọn lô cho dòng này</em>: phiếu vẫn lưu nháp được; chọn lô ở ô <strong>Lô</strong>, hoặc bỏ bớt seri cho vừa số lượng.</li>
</ul>

<h2>Tra seri đang ở đâu</h2>
<ol>
<li>Vào <strong>Kho ▸ Tồn kho</strong> (hoặc <strong>Kho tổng</strong>), quét hay gõ đúng số seri vào ô tìm, ví dụ <em>DEMO-IT004</em>. Cần quyền xem tồn kho.</li>
<li>Seri ra đúng một mã thì máy mở luôn {ref(MOT_MA, "chi tiết mã")} của seri, đầu trang có ô <em>Seri DEMO-IT004</em>.</li>
<li>Ở khối <strong>Số seri của mã này</strong>, seri đó đứng đầu, có viền. Đọc cột <strong>Đang ở</strong> (<em>Trong kho</em> kèm tên kho, hoặc <em>Đã ra khỏi kho</em>) và cột <strong>Lần đi gần nhất</strong> (số phiếu, ngày, đối tác).</li>
<li>Bấm dòng đó để xem mọi phiếu đã ghi số đó, mới nhất trước. Bấm số phiếu để mở phiếu.</li>
</ol>
<p>Muốn xem nhiều seri của một mã, ví dụ mọi số đã ra khỏi kho: mở chi tiết mã, gõ mấy ký tự đầu ở ô tìm của khối <strong>Số seri của mã này</strong> và chọn ô <strong>Trạng thái</strong>. Bảng Phiếu kho của mã có ô <strong>Lọc theo số seri</strong> để xem một cái đã đi qua những phiếu nào. Chi tiết xem {ref(XEM_TON, "bài Xem tồn")} và {ref(MOT_MA, "bài Chi tiết một mã")}.</p>
<p>Máy chỉ biết theo <strong>phiếu có ghi seri</strong>. Hàng xuất đi mà phiếu không ghi seri thì màn vẫn báo <em>Trong kho</em>. Muốn tra được thì ghi seri ở cả phiếu nhập lẫn phiếu xuất.</p>
<p>Người chỉ được xem tồn của kho mình giữ thì không thấy số đã ra khỏi kho.</p>

<h2>Hủy phiếu thì seri về đâu?</h2>
<table>
<thead><tr><th>Việc</th><th>Seri</th></tr></thead>
<tbody>
<tr><td>Hủy phiếu xuất</td><td>Về <em>Trong kho</em>, đúng kho cũ</td></tr>
<tr><td>Hủy phiếu chuyển ngăn</td><td>Về ngăn cũ</td></tr>
<tr><td>Hủy phiếu nhập, hủy lần nhận</td><td>Số mới ghi lần đầu ở phiếu đó thành <em>Chưa nhập</em>. Khối Số seri ở chi tiết mã không bày sẵn các số này; chọn <strong>Trạng thái: Chưa nhập</strong> để xem</td></tr>
<tr><td>Hủy phiếu mà seri đã đi tiếp bằng phiếu sau</td><td>Giữ chỗ mới, máy nhắc <em>SN-24001 đã đi tiếp bằng PX00035, sổ seri giữ chỗ mới</em></td></tr>
<tr><td>Bấm <strong>Sửa số nhận</strong></td><td>Máy chép seri sang phiếu mới; lô sửa về 0 thì seri của lô đó không chép</td></tr>
</tbody>
</table>
<p>Phiếu đã xác nhận không sửa seri được. Ghi sai số thì hủy phiếu rồi lập lại, xem {ref(SUA_SAI, "bài sửa sai")}; phiếu lập lại không chép seri cũ, bạn ghi lại số đúng.</p>
{BACK}""",
    },
    {
        "title": DON_VI,
        "icon": "scale",
        "summary": "Màn Mã chưa có đơn vị: đọc gợi ý theo các lần đã mua, chọn đơn vị, Chọn nhanh, Điền cho các dòng đã tick, Ghi đơn vị, xuất và nhập Excel",
        "content": f"""<h2>Vì sao phải điền đơn vị?</h2>
<p>Kho chỉ lập phiếu được cho mã đã có <strong>đơn vị tồn</strong>, tức đơn vị Kho đếm hàng. Ví dụ nắp chai NAP-01 đếm theo <em>Cái</em>, bột BTP-01 đếm theo <em>Kg</em>. Mã chưa có đơn vị thì không xuất được, và nhiều trường hợp không nhận hàng được.</p>
<p>Màn <strong>Kho ▸ Mã chưa có đơn vị</strong> liệt kê các mã đó. Với mỗi mã, máy đọc các lần đã mua (dòng ĐMH, lịch sử mua cũ, sổ Misa) rồi gợi ý một đơn vị kèm lý do. <strong>Màn này không tự ghi.</strong> Bạn xem, sửa nếu cần, tick rồi bấm <strong>Ghi đơn vị</strong>.</p>
<p>Ai thấy màn: người có quyền sửa Sản phẩm, hoặc người có quyền xem Kho. Nút <strong>Ghi đơn vị</strong> cần quyền sửa Sản phẩm; nút <strong>Nhập Excel</strong> cần quyền nhập Sản phẩm. Lần mua theo ĐMH chỉ hiện chi tiết (số đơn, ngày, số lượng) khi ĐMH đó nằm trong phạm vi xem của bạn; ngoài phạm vi thì chỉ được đếm số lần. Tên nhà cung cấp cần thêm quyền xem nhà cung cấp.</p>
{figure("don-vi-man-chinh.webp", "Màn Mã chưa có đơn vị, lọc Kiểu dòng: Một đơn vị. Dòng đầu cho biết còn bao nhiêu mã phải điền; cột Đơn vị chọn đã điền sẵn đơn vị gợi ý")}

<h2>Đọc một dòng</h2>
<table>
<thead><tr><th>Cột</th><th>Nghĩa</th><th>Ví dụ</th></tr></thead>
<tbody>
<tr><td><strong>Đơn vị gợi ý</strong></td><td>Đơn vị đã dùng khi mua mã này; nhiều đơn vị thì kèm số lần</td><td><em>Cái</em>, hoặc <em>Cái (21 lần) · Bộ (1 lần)</em></td></tr>
<tr><td><strong>Lý do</strong></td><td>Căn cứ của gợi ý: mấy lần mua, lần gần nhất ở đâu, ngày nào. Có cảnh báo đóng gói thì hiện chữ màu cam bên dưới</td><td><em>4 lần mua đều ghi Cái; gần nhất lịch sử mua cũ 05/05/2025</em>. Có đơn bạn không được xem thì kèm <em>(trong đó 2 lần ngoài phạm vi xem của bạn)</em></td></tr>
<tr><td><strong>Đơn vị chọn</strong></td><td>Đơn vị sẽ ghi khi bạn bấm Ghi đơn vị. Bấm vào ô để chọn hoặc đổi</td><td><em>Cái</em></td></tr>
</tbody>
</table>
<p>Bấm vào một dòng (ngoài ô tick và ô Đơn vị chọn) để mở hộp chi tiết: đủ các cột và bảng <strong>Các lần mua gần nhất</strong> với nguồn, số chứng từ, ngày, đơn vị, số lượng, nhà cung cấp. Bảng chỉ liệt kê các lần bạn được xem; phần còn lại ghi một câu bên dưới, ví dụ <em>2 lần mua khác ngoài phạm vi xem của bạn.</em> Gợi ý vẫn tính đủ mọi lần mua.</p>
{figure("don-vi-popup-dong.webp", "Hộp chi tiết mã CAN0023: hai lần mua, một lần ghi Bộ, một lần ghi Cái. Tên nhà cung cấp đã che trong ảnh")}

<h2>Bốn kiểu dòng</h2>
<p>Ô <strong>Kiểu dòng</strong> lọc theo bốn kiểu này.</p>
<table>
<thead><tr><th>Kiểu dòng</th><th>Máy làm gì</th><th>Bạn làm gì</th></tr></thead>
<tbody>
<tr><td><strong>Một đơn vị</strong></td><td>Mọi lần mua cùng một đơn vị: điền sẵn đơn vị đó vào ô Đơn vị chọn</td><td>Xem nhanh, tick rồi ghi. Dùng <strong>Chọn nhanh các mã một đơn vị</strong> cho nhiều mã một lúc</td></tr>
<tr><td><strong>Nhiều đơn vị</strong></td><td>Các lần mua ghi khác nhau: không chọn sẵn, chỉ liệt kê</td><td>Hỏi Kho đếm theo gì rồi tự chọn. Ví dụ CAN0005 mua 21 lần theo Cái, 1 lần theo Bộ: thường chọn Cái</td></tr>
<tr><td><strong>Có cảnh báo đóng gói</strong></td><td>Đơn vị đã mua có thể là đơn vị đóng gói (Chai, Hộp, Bịch, Thùng): không chọn sẵn, hiện cảnh báo</td><td>Kiểm lại Kho đếm theo gì. Ví dụ mua theo Bịch nhưng Kho đếm theo Kg thì chọn Kg</td></tr>
<tr><td><strong>Chưa mua lần nào</strong></td><td>Không có căn cứ, ghi <em>Chưa mua lần nào trên hệ thống</em></td><td>Tự chọn nếu biết, hoặc để sau</td></tr>
</tbody>
</table>
{figure("don-vi-nhieu-don-vi.webp", "Lọc Kiểu dòng: Nhiều đơn vị. Ô Đơn vị chọn để trống; dòng BTPM0126 có cảnh báo Bịch là đơn vị đóng gói")}

<h2>Chọn đơn vị và ghi</h2>
<ol>
<li>Bấm ô <strong>Đơn vị chọn</strong> của dòng. Các đơn vị đã mua đứng đầu danh sách, sau đó là cả danh mục đơn vị; gõ vào ô <strong>Tìm đơn vị</strong> để lọc. Chọn xong, dòng tự được tick.</li>
<li>Muốn điền một đơn vị cho nhiều dòng: tick các dòng, chọn đơn vị ở ô <strong>Điền cho các dòng đã tick</strong>, bấm <strong>Áp dụng</strong>. Dòng bạn đã tự chọn đơn vị thì giữ nguyên.</li>
<li>Muốn lấy hết các mã một đơn vị theo bộ lọc, ở mọi trang: bấm <strong>Chọn nhanh các mã một đơn vị</strong>. Mỗi lần lấy tối đa 500 mã; máy báo <em>Đã chọn 500 trong 2.664 mã một đơn vị</em>.</li>
<li>Bấm <strong>Ghi đơn vị</strong>, đọc hộp xác nhận rồi bấm <strong>Ghi</strong>. Còn dòng đã tick mà chưa chọn đơn vị thì máy báo, chưa ghi gì.</li>
</ol>
{figure("don-vi-o-chon.webp", "Ô Đơn vị chọn của CAN0005: Cái và Bộ (hai đơn vị đã mua) đứng đầu, dưới là danh mục đơn vị")}
{figure("don-vi-tick-va-ghi.webp", "Đã chọn Cái cho CAN0005, dòng tự được tick; thanh trên ghi Đã chọn 1 mã và nút Ghi đơn vị sáng lên")}
<p>Ghi xong, máy báo một câu như <em>Đã ghi đơn vị cho 3 mã. 2 lần nhận đang chờ đã sang sổ kho.</em> Còn lần nhận chưa sang sổ được thì câu có thêm <em>1 lần nhận còn chờ:</em> kèm lý do và khung báo chuyển màu vàng: xử lý theo lý do đó rồi lần nhận sẽ sang sổ. Máy cũng liệt kê các mã bỏ qua kèm lý do (ví dụ mã vừa được người khác điền). Mã đã ghi rời khỏi danh sách, dòng đếm ở đầu màn giảm theo.</p>
<p><strong>Lưu ý:</strong> sau khi ghi, mã nào đã có tồn kho thì không đổi đơn vị được nữa. Mã đang có lần nhận chờ thì máy ghi sổ kho ngay lúc đó, nên hãy chắc đơn vị trước khi bấm. Chưa chắc thì để dòng đó lại, hỏi Kho trước.</p>

<h2>Nhận hàng khi mã chưa có đơn vị</h2>
<p>Lúc nhận hàng theo ĐMH, máy tự điền đơn vị tồn <strong>chỉ khi</strong> màn này cũng điền sẵn được: mọi lần mua ghi cùng một đơn vị và không có cảnh báo. Ví dụ NAP-01 mua 5 lần đều ghi <em>Cái</em> thì nhận hàng xong mã có luôn đơn vị <em>Cái</em>.</p>
<p>Các trường hợp còn lại máy báo và chờ người chọn:</p>
<ul>
<li>Đơn vị mua là đơn vị đóng gói: Thùng, Bao, Kiện, Chai, Hộp, Gói, Lon, Can... Ví dụ mua 10 <em>Hộp</em> nhưng Kho có thể đếm theo <em>Cái</em>.</li>
<li>Các lần mua ghi nhiều đơn vị khác nhau, ví dụ khi thì <em>Cái</em>, khi thì <em>Bộ</em>.</li>
<li>Mã nhà cung cấp có khai quy cách, ví dụ 1 Cái = 12 đơn vị tồn.</li>
</ul>
<p>Muốn khỏi vướng lúc hàng về thì chọn đơn vị cho các mã sắp nhận trước ở màn này. Đã vướng rồi thì xem bảng lỗi ở {ref(NHAN, "bài nhận hàng")}.</p>
<p>Nếu Thu mua đã gõ số nhận trên đơn từ trước thì bấm <strong>Ghi đơn vị</strong> xong, máy <strong>tự</strong> ghi phần đang chờ của mã đó vào sổ kho. Phần nào còn vướng thì vẫn chờ, ví dụ đơn ghi Chai mà bạn chọn Cái, máy chưa biết một Chai là mấy Cái. Mở màn Nhận hàng của đơn, đọc lý do ở mục <strong>Phần chờ ghi sang bên kia</strong> rồi làm theo dòng tương ứng trong bảng lỗi đó. Đơn vị bạn vừa chọn vẫn được giữ.</p>

<h2>Làm bằng Excel</h2>
<ol>
<li>Bấm <strong>Xuất Excel</strong>: tệp có đúng các mã theo bộ lọc đang chọn, cột <strong>Đơn vị chọn</strong> đã điền sẵn đơn vị gợi ý của dòng một đơn vị.</li>
<li>Sửa hoặc điền cột <strong>Đơn vị chọn</strong> trong Excel. Máy chỉ đọc hai cột <strong>Mã</strong> và <strong>Đơn vị chọn</strong>; tên đơn vị phải có trong danh mục.</li>
<li>Bấm <strong>Nhập Excel</strong>, kéo thả tệp. Máy đọc tệp và hiện bảng xem trước, <strong>chưa ghi gì</strong>.</li>
<li>Xem cột <strong>Trạng thái</strong>: <em>Sẵn sàng</em>, <em>Mã đã có đơn vị</em>, <em>Không tìm thấy mã</em>, <em>Đơn vị chưa có trong danh mục, thêm ở màn Đơn vị trước</em>, <em>Chưa điền đơn vị, bỏ qua</em>. Bấm <strong>Ghi đơn vị (N mã)</strong> để ghi các dòng Sẵn sàng.</li>
</ol>
{BACK}""",
    },
    {
        "title": TRO_LY,
        "icon": "bot",
        "summary": "Hỏi Trợ lý số seri đang ở đâu, tồn và lô của một mã; nhờ xuất Excel báo cáo Kho; nhờ soạn phiếu kho Nháp, xác nhận phiếu vào sổ, duyệt phiếu kho qua thẻ có nút bấm",
        "content": f"""<h2>Trợ lý làm được gì cho Kho</h2>
<p>Trợ lý AI đọc số tồn, số seri, lô của Kho theo đúng quyền và phạm vi kho của bạn. Trợ lý cũng soạn sẵn phiếu kho để bạn đỡ gõ. <strong>Trợ lý không tự ghi gì vào sổ kho.</strong> Mọi việc làm đổi dữ liệu đều hiện một <strong>thẻ</strong> trong khung chat, chỉ khi bạn bấm nút trên thẻ thì hệ thống mới làm.</p>
<table>
<thead><tr><th>Việc</th><th>Câu hỏi mẫu</th><th>Trợ lý làm gì</th></tr></thead>
<tbody>
<tr><td><strong>Tra số seri</strong></td><td>"seri DEMO-IT004 đang ở đâu?" · "máy số IT010 xuất cho ai?"</td><td>Trả lời ngay: mã nào, đang ở kho nào, lô nào, từng lần vào ra</td></tr>
<tr><td><strong>Tồn và lô của một mã</strong></td><td>"HH00005 còn bao nhiêu, lô nào gần hết hạn?" · "tháng này HH00005 nhập xuất phiếu nào?"</td><td>Trả lời ngay: tồn từng kho, các lô xếp hạn gần trước, các phiếu vào ra</td></tr>
<tr><td><strong>Tồn nhiều mã</strong></td><td>"mã nào đang thiếu so với mức tối thiểu?" · "kho NM1 còn bao nhiêu SP001?"</td><td>Trả lời ngay theo màn Tồn kho</td></tr>
<tr><td><strong>Xuất Excel báo cáo Kho</strong></td><td>"Xuất Excel tồn kho Dego Cần Thơ" · "Xuất Excel lô sắp hết hạn trong 30 ngày"</td><td>Tạo tệp rồi hiện nút <strong>Tải báo cáo</strong> dưới câu trả lời</td></tr>
<tr><td><strong>Soạn phiếu kho Nháp</strong></td><td>"lập phiếu xuất 3 chai HH00005 ở kho NM1 để tặng khách"</td><td>Hiện thẻ <strong>Lập phiếu nháp</strong>. Bấm nút thì phiếu ở trạng thái Nháp, tồn chưa đổi</td></tr>
<tr><td><strong>Xác nhận phiếu Nháp vào sổ</strong></td><td>"xác nhận giúp phiếu điều chỉnh DC00045"</td><td>Hiện thẻ <strong>Xác nhận vào sổ</strong> kèm tồn trước, tồn sau. Bấm nút thì phiếu vào sổ, tồn đổi</td></tr>
<tr><td><strong>Duyệt phiếu kho</strong></td><td>"tôi có phiếu kho nào chờ duyệt?" · "duyệt phiếu PX00123"</td><td>Liệt kê phiếu chờ bạn duyệt; hiện thẻ đề xuất duyệt hoặc từ chối</td></tr>
</tbody>
</table>
<p>Trợ lý <strong>không</strong> sửa phiếu, không hủy phiếu, không sửa Thực xuất: các việc đó làm trên màn phiếu ({ref(SUA_SAI, "bài sửa sai")}). Trợ lý không tự cộng trừ số tồn, chỉ đọc đúng số hệ thống tính, và không hứa ngày hàng về.</p>
<p>Mở Trợ lý: bấm <strong>bong bóng trợ lý AI</strong> ở góc dưới bên phải màn hình. Bạn chỉ thấy việc mình có quyền: không có quyền xem tồn kho thì Trợ lý báo <em>không có quyền</em>; không có quyền lập phiếu kho thì không soạn được phiếu.</p>

<h2>Hỏi số seri đang ở đâu</h2>
<p>Gõ hoặc dán số seri vào câu hỏi, ví dụ <em>seri DEMO-IT004 đang ở đâu?</em></p>
<ul>
<li><strong>Đúng một số:</strong> Trợ lý nói mã hàng, kho và ngăn đang chứa, lô, và các lần vào ra (mới nhất trước), kèm link mở trang chi tiết mã đã lọc sẵn số seri đó.</li>
<li><strong>Seri đã ra khỏi kho:</strong> Trợ lý nói đã xuất và nêu phiếu gần nhất (số phiếu, ngày, đối tác), không nói <em>không ở kho nào</em>.</li>
<li><strong>Gõ thiếu:</strong> Trợ lý liệt kê các số bắt đầu bằng chuỗi đó rồi hỏi bạn số nào.</li>
<li>Phiếu thuộc kho ngoài phạm vi của bạn thì Trợ lý chỉ nói số phiếu, ngày, loại phiếu.</li>
</ul>
{figure("tro-ly-tra-seri.webp", "Trợ lý trả lời seri DEMO-IT004: đang ở Kho Lab Dego, thuộc mã HH00005, phiếu nhập gần nhất PN00069")}
<p>Muốn tự xem trên màn: {ref(SERI, "bài số seri")}.</p>

<h2>Hỏi tồn và lô của một mã</h2>
<p>Ví dụ <em>HH00005 còn bao nhiêu, lô nào gần hết hạn?</em> hoặc <em>kho NM1 tháng 12 HH00005 nhập xuất phiếu nào?</em></p>
<ul>
<li>Trợ lý trả tồn theo từng kho (dùng được, lỗi, chờ kiểm, giữ hộ), các lô xếp theo hạn dùng gần trước, và các phiếu vào ra mới nhất trước. Nhiều phiếu thì Trợ lý đọc tiếp khi bạn hỏi thêm.</li>
<li>Giá vốn và giá trị tồn chỉ hiện khi bạn có quyền xem tiền kho; không có quyền thì Trợ lý nói vậy, không đoán số.</li>
<li>Gõ sai mã thì Trợ lý gợi ý vài mã gần giống để bạn chọn.</li>
</ul>
{figure("tro-ly-tra-ton.webp", "Trợ lý trả lời tồn HH00005 theo từng kho và lô DEMO-AI01 kèm hạn dùng. Giá trị tồn đã che trong ảnh")}
<p>Cùng số đó trên màn: {ref(MOT_MA, "chi tiết một mã")}.</p>

<h2>Nhờ xuất Excel báo cáo Kho</h2>
<p>Nhờ Trợ lý xuất thì được tệp giống hệt tệp bấm <strong>Xuất Excel</strong> ở màn <strong>Kho ▸ Báo cáo kho</strong> với cùng bộ lọc. Hiện có năm báo cáo:</p>
<table>
<thead><tr><th>Câu mẫu</th><th>Báo cáo trong tệp</th></tr></thead>
<tbody>
<tr><td><em>Xuất Excel tồn kho Dego Cần Thơ</em></td><td>KB03 Xuất nhập tồn theo kỳ</td></tr>
<tr><td><em>Xuất Excel nhập xuất tồn nhóm Nguyên liệu</em></td><td>KB03, chỉ các mã thuộc phân loại hàng đó</td></tr>
<tr><td><em>Xuất Excel lô sắp hết hạn trong 30 ngày</em></td><td>KB05 Tồn theo lô và hạn dùng</td></tr>
<tr><td><em>Xuất Excel lô DEMO-T22</em></td><td>KB05, chỉ lô đó</td></tr>
<tr><td><em>Xuất Excel hàng cần đặt thêm</em></td><td>KB06 Cần đặt thêm</td></tr>
<tr><td><em>Xuất Excel tồn ở nơi gia công</em></td><td>KB08 Tồn tại nơi gia công</td></tr>
<tr><td><em>Xuất Excel giá trị tồn theo kho</em></td><td>KB16 Giá trị tồn theo kho</td></tr>
</tbody>
</table>
<p>Nói thêm kho, công ty, mã hàng, thương hiệu hay phân loại hàng thì tệp lọc theo đó; số lô chỉ lọc được ở KB05. Báo cáo nào không có ô lọc bạn nói thì Trợ lý cho biết đã bỏ qua.</p>
<ul>
<li><strong>Không nói kỳ</strong> thì KB03 lấy từ đầu tháng tới hôm nay. Ví dụ hỏi ngày 25/12 thì tệp tính từ 01/12 đến 25/12, cột cuối kỳ là số tồn hiện tại.</li>
<li><strong>Tên trùng</strong> (nhiều kho cùng tên, tên hàng khớp nhiều mã, hay chữ bạn gõ khớp nhiều phân loại hàng): Trợ lý hỏi lại, chưa tạo tệp. Trả lời đúng mã hoặc đúng tên phân loại là được.</li>
<li><strong>Quyền:</strong> cần quyền xuất báo cáo kho. KB16 cần thêm quyền xem giá trị kho; bốn báo cáo kia vẫn xuất được nhưng tệp không có cột tiền.</li>
<li><strong>Tệp của riêng bạn:</strong> chỉ người hỏi tải được. Gửi link cho người khác thì họ không mở được, hãy gửi chính tệp đã tải.</li>
<li><strong>Quá nhiều dòng</strong> thì Trợ lý báo lọc hẹp lại, không đưa tệp thiếu dòng. Nói thêm kho, mã hoặc khoảng ngày ngắn hơn.</li>
</ul>
<p>Báo cáo khác thì mở màn Báo cáo kho rồi bấm Xuất Excel, xem {ref(BAO_CAO, "bài Báo cáo kho")}.</p>

<h2>Nhờ soạn phiếu kho Nháp</h2>
<p>Trợ lý soạn được bốn loại phiếu: <strong>nhập khác</strong>, <strong>xuất</strong>, <strong>chuyển kho</strong>, <strong>điều chỉnh theo kiểm kê</strong>. Câu mẫu:</p>
<ul>
<li><em>lập phiếu xuất 3 chai HH00005 ở kho NM1 để tặng khách</em></li>
<li><em>chuyển 10 thùng TP0001 từ kho NM1 sang kho Cần Thơ</em> (nói theo thùng, máy tự quy đổi ra đơn vị kho theo quy cách)</li>
<li><em>kiểm kê kho NM1, mã HH00005 đếm được 18</em> (máy tự tính số chênh so với sổ)</li>
<li><em>nhập khác 50 chai HH00005 vào kho NM1, lô L2412, hạn 31/12/2027</em></li>
</ul>
<p>Phiếu nhập, phiếu xuất mà bạn không nói loại cụ thể thì Trợ lý lấy loại chung <em>Nhập khác</em> / <em>Xuất khác</em> và ghi trên thẻ. Công ty của phiếu lấy theo kho; kho chưa gắn công ty thì phiếu xuất, chuyển, kiểm kê lấy công ty đang có tồn mã đó ở kho, còn phiếu nhập thì Trợ lý luôn hỏi. Phiếu xuất, chuyển, kiểm kê mà bạn nói một công ty không có tồn mã đó ở kho thì Trợ lý lấy công ty đang có tồn và ghi rõ trên thẻ, ví dụ <em>Công ty: lấy công ty đang có tồn ở kho Dego Cần Thơ (DEGO); bạn nói IDA nhưng công ty đó không có tồn mã này ở kho.</em> Dòng Công ty trên thẻ luôn ghi nguồn: <em>(người dùng nói)</em>, <em>(công ty quản kho)</em> hoặc <em>(lấy theo tồn ở kho)</em>. Còn thiếu thông tin (kho, công ty, mã hàng...) thì Trợ lý trả lời <em>Chưa lập được đề xuất, chưa có phiếu nào</em>, nêu điều cần bổ sung, kèm dòng <em>Đã ghi nhận</em> liệt kê những gì bạn đã nói: chỉ cần trả lời phần còn thiếu. Hàng nhà cung cấp giao theo đơn mua hàng thì nhận ở màn nhận hàng, không dùng phiếu nhập khác.</p>
<p>Trợ lý hiện thẻ <strong>Lập phiếu nháp</strong> gồm:</p>
<ul>
<li>Tóm tắt: loại phiếu, công ty (kèm nguồn: <em>người dùng nói</em>, <em>công ty quản kho</em> hay <em>lấy theo tồn ở kho</em>), kho, loại nhập xuất, ngày, từng dòng hàng.</li>
<li><strong>Cảnh báo của phiếu</strong> (chữ màu cảnh báo), ví dụ mã đã ngừng kinh doanh, lô đã hết hạn. Cảnh báo không chặn nút, nhưng bạn nên đọc.</li>
<li>Dòng chữ nhỏ ghi điều máy tự hiểu, ví dụ <em>Ngày phiếu: hôm nay</em>, công ty lấy theo công ty đang có tồn ở kho, hay <em>người lập không tự xác nhận được phiếu này</em>.</li>
</ul>
<p>Khi có thẻ, Trợ lý chỉ nói <em>Đây là đề xuất phiếu …, CHƯA có phiếu nào</em> và nhắc bấm nút. Thẻ ghi rõ <em>Phiếu chưa được lập</em>. Bấm <strong>Lập phiếu nháp</strong> thì hệ thống tạo phiếu ở trạng thái <strong>Nháp</strong>, tồn chưa đổi, thẻ thu lại thành một thanh có dấu tích, dòng <em>Đã lập phiếu kho … ở trạng thái Nháp, tồn chưa đổi</em> và nút <strong>Mở phiếu</strong>. Bấm <strong>Bỏ qua</strong> nếu không lập.</p>
{figure("tro-ly-the-lap-phieu.webp", "Thẻ Lập phiếu nháp của một phiếu nhập khác: tóm tắt, dòng giữ số lô người dùng nói (lô mới), công ty lấy theo công ty quản kho, dòng Ngày phiếu: hôm nay. Phiếu chưa được lập")}
{figure("tro-ly-the-da-lap.webp", "Sau khi bấm Lập phiếu nháp: thẻ thay bằng dòng Đã lập phiếu kho PX00083 ở trạng thái Nháp, tồn chưa đổi và nút Mở phiếu")}
<p><strong>Lưu ý:</strong></p>
<ul>
<li>Mỗi thẻ chỉ lập được <strong>một</strong> phiếu: bấm lại, kể cả ở tab khác, thì thẻ hiện phiếu đã lập, không lập thêm. Mất mạng lúc bấm thì thẻ báo <em>Mất kết nối tới máy chủ</em>: kiểm tra mạng rồi bấm lại.</li>
<li>Thẻ có hạn 15 phút. Quá hạn, hoặc kho, mã đã đổi từ lúc soạn, thì thẻ báo lỗi: hỏi lại Trợ lý để có thẻ mới.</li>
<li>Phiếu Nháp chưa nhập, chưa xuất gì. Muốn hàng vào sổ thì phải <strong>xác nhận</strong> phiếu (mục dưới, hoặc bấm Xác nhận trên màn phiếu: {ref(XAC_NHAN, "bài xác nhận")}).</li>
</ul>

<h2>Bấm Xác nhận vào sổ qua Trợ lý</h2>
<p>Người có quyền xác nhận phiếu kho (cùng quyền với nút Xác nhận trên màn phiếu) nhờ được Trợ lý, ví dụ <em>xác nhận giúp phiếu điều chỉnh DC00045</em> hoặc <em>xác nhận phiếu xuất vừa lập</em>.</p>
<p>Trợ lý chạy bước xem trước như nút Xác nhận trên web rồi hiện thẻ <strong>Xác nhận vào sổ</strong>:</p>
<ul>
<li>Tóm tắt phiếu; tổng tiền chỉ khi bạn được xem tiền kho.</li>
<li>Bảng <strong>Tồn trước</strong>, <strong>Thay đổi</strong>, <strong>Tồn sau</strong> của từng dòng theo kho.</li>
<li><strong>Cảnh báo trước khi xác nhận</strong> nằm ngay trên nút, ví dụ xuất quá tồn, lô sắp hết hạn. Đọc hết rồi mới bấm.</li>
</ul>
<p>Thẻ ghi <em>Phiếu chưa vào sổ, tồn chưa đổi. Chỉ ghi khi bạn bấm Xác nhận vào sổ.</em> Bấm <strong>Xác nhận vào sổ</strong> thì phiếu có số chính thức và tồn đổi; thẻ hiện <em>Đã xác nhận phiếu kho … vào sổ</em> và link <strong>Mở phiếu</strong>.</p>
{figure("tro-ly-the-xac-nhan.webp", "Thẻ Xác nhận vào sổ của phiếu PN00081: Tồn trước 7, Thay đổi +1, Tồn sau 8, cảnh báo nằm ngay trên nút. Tên người lập và giá đã che")}
<ul>
<li>Phiếu có lỗi chặn (ví dụ thiếu tồn không cho xuất) thì Trợ lý nêu lỗi, không hiện nút: người lập sửa trên màn phiếu.</li>
<li>Người lập phiếu điều chỉnh, phiếu xuất hủy, phiếu chuyển vào kho Chờ hủy <strong>không tự xác nhận</strong> được phiếu của mình: Trợ lý báo câu đó, nhờ người khác xác nhận.</li>
<li>Phiếu, tồn hay cảnh báo đổi từ lúc hiện thẻ thì bấm sẽ báo <em>phiếu vẫn Nháp</em>: hỏi lại Trợ lý để có thẻ mới.</li>
<li>Một số phiếu trùng ở hai công ty thì Trợ lý hỏi bạn phiếu nào.</li>
</ul>

<h2>Duyệt phiếu kho qua Trợ lý</h2>
<p>Hỏi <em>tôi có phiếu kho nào chờ duyệt?</em> để xem danh sách. Muốn duyệt thì nói <em>duyệt phiếu PX00123</em>; từ chối thì nói kèm lý do, ví dụ <em>từ chối phiếu DC00045 vì đếm sai kho</em>. Trợ lý hiện thẻ đề xuất; bấm <strong>Xác nhận duyệt</strong> hoặc <strong>Xác nhận từ chối</strong>, hay <strong>Bỏ qua</strong>.</p>
{figure("tro-ly-the-duyet.webp", "Thẻ đề xuất duyệt phiếu PN00069 (chặng 2): chỉ ghi khi bấm Xác nhận duyệt. Tên người đã che")}
<p><strong>Duyệt khác xác nhận.</strong> Xác nhận là ghi phiếu vào sổ, tồn đổi. Duyệt là ý kiến của người duyệt <em>sau khi</em> phiếu đã vào sổ: duyệt hay từ chối đều <strong>không đổi tồn</strong>. Phiếu bị từ chối vẫn nằm trong sổ tới khi người lập hủy hoặc lập phiếu điều chỉnh. Phiếu nhận hàng của một chuyến chuyển kho dùng phiên duyệt của phiếu gửi: Trợ lý tự đổi sang phiếu gửi và nói rõ.</p>

<h2>Tải lại trang, thẻ vẫn còn</h2>
<p>Lỡ tải lại trang (F5), đóng trình duyệt rồi mở lại, hay mở hội thoại ở máy khác thì thẻ của câu trả lời <strong>cuối cùng</strong> vẫn hiện lại. Thẻ cho biết đề xuất đang thế nào:</p>
<ul>
<li><strong>Chưa bấm, còn trong 15 phút:</strong> thẻ như cũ, bấm được.</li>
<li><strong>Đã bấm rồi:</strong> nút không sáng lại. Thẻ báo việc đã làm, ví dụ <em>đã lập phiếu PX00090 trước đó</em>, kèm nút <strong>Mở phiếu</strong>; phiếu đó bị hủy sau này thì thẻ nói thêm <em>phiếu nay đã hủy</em>.</li>
<li><strong>Quá 15 phút, hoặc phiếu đã đổi từ lúc đề xuất:</strong> thẻ chỉ còn phần tóm tắt và một câu giải thích, không còn nút làm. Nhắn Trợ lý để có thẻ mới.</li>
<li>Đã bấm <strong>Bỏ qua</strong> thì thẻ không hiện lại. Nút <strong>Tải báo cáo</strong> (Trợ lý xuất Word, Excel) vẫn còn.</li>
</ul>
<p>Hỏi thêm một câu khác thì thẻ cũ không còn, vì thẻ chỉ đi với câu trả lời cuối cùng. Các nút mở biểu mẫu điền sẵn (<em>Tạo yêu cầu báo giá</em>, <em>Tạo yêu cầu mua hàng</em>, <em>Tạo đơn nghỉ phép</em>, <em>Tạo đề nghị thanh toán</em>) <strong>chưa</strong> giữ được sau khi tải lại trang: nhắn Trợ lý soạn lại.</p>

<h2>Dùng qua ChatGPT, Claude (cổng MCP)</h2>
<p>Nếu bạn nối ChatGPT hay Claude với ERP bằng khóa riêng, các việc trên dùng được khi quản trị đã bật nhóm <strong>Kho</strong> (tra seri, chi tiết một mã) và <strong>Kho ghi</strong> (lập phiếu Nháp, xác nhận) ở <strong>Kho skill AI › Cấu hình</strong>. Hai nhóm này <strong>tắt sẵn</strong>. Ở ứng dụng ngoài không có nút bấm: AI đưa bản xem trước, bạn trả lời đồng ý rõ ràng thì mới tạo phiếu Nháp hay xác nhận. Khóa chỉ đọc không lập, không xác nhận được phiếu.</p>
<p><strong>Ghi lần nhận hàng theo ĐMH:</strong> gửi ảnh phiếu giao hàng của nhà cung cấp cho ChatGPT hay Claude, AI đề xuất chia vào đơn nào, bạn đồng ý thì mới ghi. Cần quyền sửa đơn mua hàng và quản trị bật nhóm <strong>Ghi nhận hàng vào đơn mua hàng theo phiếu xuất kho NCC</strong> (cũng tắt sẵn). Trợ lý trên web chỉ đề xuất, chưa có nút ghi.</p>
<p>Kho đã bật sổ mà phần sang sổ kho chưa ghi được thì AI báo đủ hai nửa: lần nhận <strong>đã ghi</strong> ở ĐMH; phần sổ kho <strong>chưa ghi</strong>, kèm lý do, việc phải làm và đường dẫn màn Nhận hàng của đơn. Lúc đó làm theo lý do, <strong>đừng ghi lại lần nhận</strong>: đơn đã nhận 10, ghi lại là thành 20.</p>

<h2>Gặp câu này thì làm gì</h2>
<table>
<thead><tr><th>Trợ lý nói</th><th>Nghĩa là</th><th>Làm gì</th></tr></thead>
<tbody>
<tr><td><em>không có quyền</em> xem tồn kho</td><td>Tài khoản chưa có quyền xem Kho</td><td>Nhờ quản trị cấp quyền</td></tr>
<tr><td>Danh sách rỗng, <em>chưa được giao kho</em></td><td>Bạn chỉ được xem kho của mình mà chưa được giao kho nào</td><td>Nhờ quản lý kho giao kho cho bạn, không phải hết hàng</td></tr>
<tr><td>Mã chưa có đơn vị tồn</td><td>Mã chưa có đơn vị Kho đếm</td><td>Điền đơn vị trước: {ref(DON_VI, "bài điền đơn vị")}</td></tr>
<tr><td>Đơn vị giao dịch chưa có quy cách</td><td>Bạn nói theo thùng mà mã chưa khai 1 thùng bằng bao nhiêu</td><td>Nói số theo đơn vị kho, hoặc khai quy cách ở dòng phiếu trên web</td></tr>
<tr><td><em>Đã ghi lần nhận ở ĐMH …, nhưng phần sang sổ kho CHƯA ghi …</em></td><td>Số nhận trên đơn đã lưu, tồn kho chưa tăng</td><td><strong>Không ghi lại lần nhận.</strong> Mã chưa có đơn vị: chọn ở <strong>Kho ▸ Mã chưa có đơn vị</strong>, máy tự sang sổ ({ref(DON_VI, "bài điền đơn vị")}). Thiếu quy cách của nhà cung cấp đó: mở màn Nhận hàng của đơn, bấm <strong>Chọn quy cách</strong> ở dòng chờ ({ref(NHAN, "bài nhận hàng")})</td></tr>
<tr><td>Thẻ báo lỗi khi bấm</td><td>Thẻ quá 15 phút, hoặc phiếu, tồn đã đổi</td><td>Hỏi lại Trợ lý để có thẻ mới</td></tr>
<tr><td>Quá số dòng, quá số seri qua AI</td><td>Phiếu lớn quá giới hạn của Trợ lý</td><td>Lập phiếu trên màn web ({ref(LAP, "bài lập phiếu")})</td></tr>
</tbody>
</table>
{BACK}""",
    },
    {
        "title": MAN_LO,
        "icon": "layers",
        "summary": "Mỗi lô một dòng: bốn ô số, lọc theo kho, hạn dùng, tình trạng; trang một lô: đang ở đâu, số seri, phiếu kho; xuất Excel qua KB05",
        "content": f"""<h2>Màn Lô hàng dùng để làm gì?</h2>
<p>Vào <strong>Kho ▸ Lô hàng</strong>. Mỗi lô một dòng, dù nằm ở mấy kho. Màn này trả lời nhanh: kho này có bao nhiêu lô, lô nào sắp hết hạn, lô L01 đang nằm ở đâu. Ai xem được tồn kho thì mở được; thủ kho chỉ thấy lô ở kho mình. Màn không hiện tiền.</p>

<h2>Bốn ô số đầu màn</h2>
<p>Bấm một ô để bảng chỉ còn các lô thuộc ô đó, bấm lại để bỏ. Số ở ô đổi theo các ô lọc đang chọn, trừ ô <strong>Tình trạng</strong> và tick <strong>Gồm lô đã hết hàng</strong>.</p>
<table>
<thead><tr><th>Ô</th><th>Đếm gì</th></tr></thead>
<tbody>
<tr><td><strong>Lô còn hàng</strong></td><td>Lô còn tồn. Hàng ở ngăn Chờ hủy và Giữ hộ không tính vào tồn của lô</td></tr>
<tr><td><strong>Sắp hết hạn (30 ngày)</strong></td><td>Còn hàng, hạn dùng còn từ 0 tới 30 ngày</td></tr>
<tr><td><strong>Đã hết hạn</strong></td><td>Còn hàng mà hạn dùng đã qua</td></tr>
<tr><td><strong>Không dùng được</strong></td><td>Còn hàng nhưng lô đã bỏ chọn <strong>Dùng được</strong>, ví dụ Lab trả về</td></tr>
</tbody>
</table>

<h2>Tìm và lọc</h2>
<ul>
<li>Ô tìm nhận số lô, mã hàng, tên hàng.</li>
<li><strong>Kho</strong>, <strong>Công ty</strong>, <strong>Nơi làm ra</strong>, <strong>Tình trạng</strong>. Chọn một kho thì gồm mọi ngăn của kho đó và cột <strong>Tồn</strong> chỉ tính kho đó.</li>
<li>Hai ô ngày: <strong>Hạn dùng từ… đến…</strong> và <strong>Ngày sản xuất từ… đến…</strong>.</li>
<li>Tick <strong>Gồm lô đã hết hàng</strong> để thấy cả lô không còn tồn.</li>
<li>Bấm tên cột <strong>Số lô</strong>, <strong>Mã hàng</strong>, <strong>Ngày sản xuất</strong>, <strong>Hạn dùng</strong>, <strong>Tồn</strong> để sắp xếp. Mặc định lô có hạn dùng gần nhất ở trên, lô chưa ghi hạn ở cuối.</li>
</ul>
<p>Cột <strong>Đang ở</strong> ghi tên kho; lô nằm ở nhiều kho thì ghi <em>2 kho</em>, rê chuột để thấy từng kho có bao nhiêu.</p>
{figure("lo-danh-sach.webp", "Màn Lô hàng lọc mã LHDEMO01: bốn ô số ở trên, mỗi lô một dòng, lô hết hạn chữ đỏ, sắp hết hạn chữ cam, lô ở nhiều kho ghi 2 kho")}

<h2>Muốn biết gì thì làm thế nào</h2>
<table>
<thead><tr><th>Muốn biết</th><th>Làm gì</th></tr></thead>
<tbody>
<tr><td>Kho Nhà máy A có bao nhiêu lô</td><td>Chọn kho đó ở ô <strong>Kho</strong>, đọc ô số <strong>Lô còn hàng</strong></td></tr>
<tr><td>Lô nào ở kho đó hết hạn trong 30 ngày tới</td><td>Giữ kho đang chọn, bấm ô <strong>Sắp hết hạn (30 ngày)</strong></td></tr>
<tr><td>Mã NAP-01 có bao nhiêu lô</td><td>Gõ <em>NAP-01</em> vào ô tìm; hoặc mở {ref(MOT_MA, "Chi tiết một mã")}, thẻ <strong>Các lô của mã này</strong> ghi sẵn, ví dụ <em>2 lô còn hàng</em></td></tr>
<tr><td>Lô L01 đang nằm ở đâu</td><td>Gõ <em>L01</em> vào ô tìm, bấm dòng của lô, đọc thẻ <strong>Đang ở đâu</strong></td></tr>
</tbody>
</table>

<h2>Trang một lô</h2>
<p>Bấm một dòng ở màn Lô hàng, hoặc ở thẻ Các lô của mã này trong {ref(MOT_MA, "Chi tiết một mã")}. Trang có các thẻ:</p>
<table>
<thead><tr><th>Thẻ</th><th>Có gì</th></tr></thead>
<tbody>
<tr><td><strong>Thông tin lô</strong></td><td>Số lô, mã hàng, nơi làm ra, ngày sản xuất, hạn dùng, số CAS, dùng được, ghi chú Lab, ghi chú</td></tr>
<tr><td><strong>Đang ở đâu</strong></td><td>Từng kho, ngăn, tình trạng hàng, thương hiệu, công ty và số tồn; dòng Tổng ở cuối. Dòng ngăn Chờ hủy, Giữ hộ ghi <em>không tính vào tồn</em>, không cộng vào Tổng</td></tr>
<tr><td><strong>Số seri của lô</strong></td><td>Chỉ hiện khi lô có số seri; bấm một dòng để xem lịch sử của số đó</td></tr>
<tr><td><strong>Phiếu kho của lô</strong></td><td>Các phiếu đã nhập, xuất lô này, mới nhất ở trên, kèm <strong>Tồn sau của lô</strong>. Chuyển giữa hai kho thì phiếu hiện hai dòng. Lọc được theo ngày phiếu. Phiếu ở ngăn Chờ hủy, Giữ hộ cũng ghi <em>không tính vào tồn</em> và không làm đổi Tồn sau, nên dòng mới nhất bằng Tổng ở thẻ trên</td></tr>
<tr><td><strong>Lịch sử thao tác</strong></td><td>Ai sửa gì ở lô, lúc nào</td></tr>
</tbody>
</table>
{figure("lo-trang-mot-lo.webp", "Trang lô LHD-CO-HUY: thẻ Đang ở đâu có 45 ở ngăn Dùng được và 5 ở ngăn Chờ hủy ghi không tính vào tồn, dòng Tổng 45")}
<p>Người có quyền sửa tồn kho thấy nút <strong>Sửa</strong> ở đầu trang, mở hộp Chi tiết lô; các ô trong hộp xem {ref(LO, "bài ô Lô")}.</p>

<h2>Xuất Excel</h2>
<p>Bấm <strong>Xem và xuất ở KB05</strong> để mở báo cáo KB05 với cùng kho, công ty, mã hàng và chữ đang tìm, rồi xuất Excel ở đó. Các ô lọc khác (nơi làm ra, tình trạng, hai ô ngày) không mang sang. KB05 tính cả hàng ở ngăn Chờ hủy và Giữ hộ nên số có thể lớn hơn màn Lô hàng.</p>
{BACK}""",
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


def collect_images(node) -> set[str]:
    """Tên mọi ảnh mà cây bài dùng."""
    names = set(re.findall(rf"{IMAGE_PLACEHOLDER}/([\w.-]+)", node.get("content", "")))
    for child in node.get("children", []):
        names |= collect_images(child)
    return names


def check_images():
    """Ảnh bài nhắc tới phải có tệp; thiếu thì dừng trước khi ghi."""
    missing = sorted(n for n in collect_images(TREE) if not os.path.isfile(os.path.join(IMAGE_DIR, n)))
    if missing:
        raise SystemExit("Thiếu ảnh trong scripts/help_kho/hinh: " + ", ".join(missing))


def upload_images() -> dict[str, str]:
    """Tải ảnh của bài lên kho, trả {tên tệp: đường}."""
    urls = {}
    for name in sorted(collect_images(TREE)):
        with open(os.path.join(IMAGE_DIR, name), "rb") as f:
            urls[name] = upload_fileobj(f, f"{env_prefix()}/help_center/kho/{name}", "image/webp")
    print(f"Đã tải {len(urls)} ảnh lên kho.")
    return urls


def fill_images(html: str, urls: dict[str, str]) -> str:
    for name, url in urls.items():
        html = html.replace(f"{IMAGE_PLACEHOLDER}/{name}", url)
    return html


def insert_node(db, node, parent_id, order, urls):
    art = HelpArticle(
        parent_id=parent_id,
        title=node["title"],
        content=fill_images(node.get("content", ""), urls),
        summary=node.get("summary"),
        icon=node.get("icon"),
        sort_order=order,
    )
    db.add(art)
    db.flush()
    count = 1
    for i, child in enumerate(node.get("children", [])):
        child_count, _ = insert_node(db, child, art.id, i, urls)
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


def check_links():
    """Mọi liên kết chéo trong cây phải trỏ tới một bài có trong cây (bài chưa viết thì liên kết chết)."""
    slugs = {slugify(t) for t in iter_titles(TREE)}
    nodes = [TREE, *TREE["children"]]
    dead = sorted({m for n in nodes for m in re.findall(r'href="/([a-z0-9-]+)"', n.get("content", "")) if m not in slugs})
    if dead:
        raise SystemExit("Liên kết chéo tới bài không có trong cây: " + "; ".join(dead))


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
    check_links()
    check_images()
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

        total, root_id = insert_node(db, TREE, None, next_order, upload_images())
        attach_home_card(db, root_id)
        db.commit()
        print(f"Đã dựng cây Kho: {total} bài (gốc id={root_id}, sort_order={next_order}).")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
