# -*- coding: utf-8 -*-
"""Seed nội dung Trung tâm trợ giúp cho phân hệ KẾ TOÁN – QUYỀN KẾT NỐI VPN (duoc-CR-805, giao diện điện thoại
duoc-CR-806, viết 10/12/2026).

Trước bản này phân hệ Kế toán chưa có bài hướng dẫn nào. Cây bài: 1 thẻ phân hệ (hiện ngoài trang chủ "Các Phân hệ")
-> 8 bài chia theo TÁC VỤ: tổng quan & ai dùng / nhân viên cài app và xem kết nối của mình / cấp & thu quyền / cấp tài
khoản VPN / quản lý máy chủ kế toán / thiết bị / giám sát phiên, ngắt kết nối, chặn IP / lỗi thường gặp.

Chạy trong container api:
    docker compose exec -T api python scripts/seed_help_ke_toan_vpn.py

Idempotent: có thẻ gốc cũ thì xóa nguyên cây con (con trước, cha sau — FK tự tham chiếu không cascade) rồi dựng lại.

Nội dung ở đây và ở seed phải khớp nhau với `doc/erp/ke-toan/chuc-nang/10-quyen-ket-noi-vpn.md` và cẩm nang trợ lý
(`app/modules/ai_skill/seed_handbook/85-ke-toan-vpn.md`). Ba nơi lệch nhau thì người dùng đọc một đằng, trợ lý trả lời
một nẻo. Nhãn nút / tiêu đề lấy đúng chữ ở `frontend-v2/src/modules/accounting/`.

Các bước trên ỨNG DỤNG MÁY BÀN Dego Ketoan (đăng nhập, quên mật khẩu, chọn máy chủ, bấm kết nối) tả theo hợp đồng API
(`doc/erp/ke-toan/tai-lieu-ky-thuat/api.md` §8), không ghi nhãn nút của app — app Go/Wails nằm ở repo dego-ketoan. Anh
Được duyệt mức mô tả này là đủ (10/12/2026); app đổi luồng thì sửa lại bài NHAN_VIEN.

Tiêu đề bài phải KHÁC mọi bài đang có trong Trung tâm trợ giúp: portal tra ngược slug -> id ngay trên client, hai bài
trùng tiêu đề là trùng slug và liên kết chéo nhảy nhầm bài. Vì vậy mọi tiêu đề ở đây đều mang chữ "VPN" hoặc "máy chủ
kế toán", và `check_unique_titles` chặn trước khi ghi.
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

ROOT_TITLE = "Hướng dẫn sử dụng Kế toán – Quyền kết nối VPN"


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


TONG_QUAN = "Tổng quan phân hệ Kế toán và quyền kết nối VPN"
NHAN_VIEN = "Nhân viên: cài ứng dụng VPN kế toán và xem kết nối của tôi"
CAP_QUYEN = "Cấp và thu quyền kết nối VPN cho nhân sự"
CAP_TAI_KHOAN = "Cấp tài khoản VPN cho nhân sự"
MAY_CHU = "Quản lý máy chủ kế toán: thêm, sửa, phạm vi và tên miền"
THIET_BI = "Quản lý thiết bị VPN: đổi tên và xóa thiết bị"
GIAM_SAT = "Giám sát phiên kết nối VPN, ngắt kết nối và chặn IP"
LOI = "Lỗi thường gặp khi dùng quyền kết nối VPN"

ALL_TITLES = (ROOT_TITLE, TONG_QUAN, NHAN_VIEN, CAP_QUYEN, CAP_TAI_KHOAN, MAY_CHU, THIET_BI, GIAM_SAT, LOI)

TREE = {
    "title": ROOT_TITLE,
    "icon": "shield-check",
    "summary": "Ai được nối VPN vào máy chủ kế toán (MISA): cấp / thu quyền, máy chủ, thiết bị, giám sát phiên",
    "content": f"""<h2>Phân hệ này để làm gì</h2>
<p>Nhân viên kế toán làm việc trên <strong>máy chủ phần mềm kế toán (MISA)</strong> qua một đường <strong>VPN</strong>: cài ứng dụng <strong>Dego Ketoan</strong> trên máy tính, đăng nhập, chọn máy chủ được phép rồi kết nối. Phân hệ <strong>Kế toán</strong> trên ERP là nơi quản lý việc đó: <strong>ai được nối vào máy chủ nào</strong>, máy chủ nào đang chạy, máy tính nào đã ghi danh, ai đang kết nối lúc này.</p>
<p>Menu <strong>Kế toán</strong> gồm <strong>Tổng quan</strong> và nhóm <strong>Phân quyền kết nối</strong> với bốn mục: <strong>Quyền kết nối</strong>, <strong>Máy chủ kế toán</strong>, <strong>Thiết bị</strong>, <strong>Phiên kết nối</strong>.</p>

<h2>Bạn cần đọc bài nào</h2>
<table>
<thead><tr><th>Bạn là</th><th>Việc thường làm</th><th>Đọc bài</th></tr></thead>
<tbody>
<tr><td><strong>Nhân viên</strong> dùng VPN</td><td>Tải app, xem mình được nối máy chủ nào, lịch sử kết nối của mình.</td><td>{ref(NHAN_VIEN, "Nhân viên")}</td></tr>
<tr><td><strong>Kế toán trưởng / quản trị</strong></td><td>Cấp tài khoản, bật / tắt quyền từng máy chủ, cấp hàng loạt.</td><td>{ref(CAP_TAI_KHOAN, "Cấp tài khoản")} · {ref(CAP_QUYEN, "Cấp và thu quyền")}</td></tr>
<tr><td><strong>Quản trị máy chủ</strong></td><td>Thêm máy chủ, gắn thiết bị, phạm vi công ty / phòng ban, tên miền; quản lý thiết bị.</td><td>{ref(MAY_CHU, "Máy chủ kế toán")} · {ref(THIET_BI, "Thiết bị")}</td></tr>
<tr><td><strong>Người giám sát</strong></td><td>Xem ai đang kết nối, ngắt phiên, chặn IP lạ.</td><td>{ref(GIAM_SAT, "Giám sát")}</td></tr>
</tbody>
</table>
<p>Gặp câu báo lạ hay nút bị mờ: {ref(LOI, "bài Lỗi thường gặp")}. Hiểu cách phân hệ chạy (bản gương webvpn, một chiều / hai chiều, ai thấy gì): {ref(TONG_QUAN, "bài Tổng quan")}.</p>""",
    "children": [
        {
            "title": TONG_QUAN,
            "icon": "layout-dashboard",
            "summary": "Bốn màn của Phân quyền kết nối, ai thấy gì, ERP và webvpn đồng bộ thế nào",
            "content": f"""<h2>Bốn màn và trang Tổng quan</h2>
<table>
<thead><tr><th>Màn</th><th>Đường dẫn</th><th>Làm gì</th></tr></thead>
<tbody>
<tr><td><strong>Tổng quan</strong></td><td><code>/accounting</code></td><td>Dải số liệu, ô tải app, khối <strong>Giám sát truy cập</strong> (ai đang nối) và <strong>Hoạt động</strong>. Tự làm mới khoảng 15 giây một lần.</td></tr>
<tr><td><strong>Quyền kết nối</strong></td><td><code>/accounting/vpn-access</code></td><td>Ma trận nhân sự × máy chủ: mỗi máy chủ một công tắc. Bấm một dòng mở trang chi tiết nhân sự.</td></tr>
<tr><td><strong>Máy chủ kế toán</strong></td><td><code>/accounting/vpn-servers</code></td><td>Danh sách máy chủ; bấm một dòng mở trang chi tiết (thông tin, tên miền, phạm vi, người có quyền).</td></tr>
<tr><td><strong>Thiết bị</strong></td><td><code>/accounting/vpn-devices</code></td><td>Máy tính và máy chủ đã ghi danh vào mạng VPN (NetBird).</td></tr>
<tr><td><strong>Phiên kết nối</strong></td><td><code>/accounting/vpn-sessions</code></td><td>Dòng thời gian của mọi người: kết nối máy chủ, đăng nhập và đăng xuất ứng dụng.</td></tr>
</tbody>
</table>

<h2>Ai thấy gì</h2>
<p>Mỗi màn gác bằng một quyền riêng, quản trị tick ở màn <strong>Phân quyền</strong> (nhóm <em>Kế toán</em>). Mặc định <strong>không vai trò chuẩn nào có sẵn</strong> các quyền này — phải gán tay.</p>
<table>
<thead><tr><th>Quyền</th><th>Mở được</th><th>Thao tác thêm</th></tr></thead>
<tbody>
<tr><td>Kế toán › Quyền kết nối máy chủ kế toán</td><td>Quyền kết nối, chi tiết nhân sự</td><td><em>Sửa</em>: gạt công tắc, cấp / thu hàng loạt · <em>Tạo</em>: <strong>Cấp tài khoản VPN</strong> · <em>Duyệt</em>: cấp quyền cho người <strong>ngoài phạm vi</strong> của máy chủ</td></tr>
<tr><td>Kế toán › Máy chủ kế toán</td><td>Máy chủ kế toán</td><td><em>Tạo</em>: <strong>Thêm máy chủ</strong> · <em>Sửa</em>: thông tin, phạm vi, tên miền, Ngừng / Mở lại · <em>Xóa</em></td></tr>
<tr><td>Kế toán › Thiết bị VPN</td><td>Thiết bị</td><td><em>Sửa</em>: <strong>Đổi tên</strong> · <em>Xóa</em>: <strong>Xóa thiết bị</strong></td></tr>
<tr><td>Kế toán › Phiên kết nối VPN</td><td>Phiên kết nối, khối Giám sát truy cập</td><td><em>Sửa</em>: <strong>Ngắt</strong> phiên, <strong>Chặn</strong> / <strong>Bỏ chặn</strong> IP</td></tr>
</tbody>
</table>
<p>Có <strong>một</strong> quyền bất kỳ ở trên là thấy mục <strong>Tổng quan</strong>; trên đó khối nào thiếu quyền thì không hiện. Phạm vi dữ liệu theo nhân sự: phạm vi <em>Của mình</em> chỉ thấy tài khoản của chính mình, <em>Phòng ban</em> thấy người cùng phòng… Người <strong>chỉ có phạm vi của mình</strong> (và không có quyền Máy chủ kế toán) thấy trang Tổng quan dạng <strong>riêng cho nhân viên</strong> — xem {ref(NHAN_VIEN, "bài Nhân viên")}.</p>

<h2>ERP và webvpn</h2>
<p>Hệ cấp quyền VPN gốc là <strong>webvpn</strong> (trang quản trị VPN cũ). Dữ liệu trên ERP là <strong>bản gương</strong> của webvpn: webvpn đổi gì thì vài giây sau ERP đổi theo; hai bên cùng sửa một chỗ thì <strong>webvpn thắng</strong>.</p>
<ul>
<li><strong>Đồng bộ hai chiều</strong> (đang bật): thao tác trên ERP (gạt quyền, thêm máy chủ, ngắt phiên, chặn IP…) được gửi ngay sang webvpn. Webvpn vẫn áp luật của nó và có thể <strong>từ chối</strong> — câu báo sẽ ghi lý do.</li>
<li><strong>Một chiều</strong> (webvpn → ERP): ERP chỉ xem; mọi công tắc và nút thao tác <strong>mờ</strong>, rê chuột thấy câu <em>Đang đồng bộ một chiều (webvpn → ERP)</em>. Lúc đó sửa ở webvpn, hoặc nhờ quản trị bật lại ô <strong>Đồng bộ hai chiều với webvpn</strong> ở <strong>Quản trị ▸ Cấu hình hệ thống</strong>, tab <strong>Webvpn (VPN kế toán)</strong>.</li>
</ul>
<p>Vì là bản gương nên sau mỗi thao tác có thể phải chờ vài giây dòng mới đổi; bấm <strong>Làm mới</strong> (hoặc nút tải lại của bảng) nếu chưa thấy.</p>

<h2>Trên điện thoại</h2>
<p>Các bảng (Quyền kết nối, Máy chủ kế toán, Thiết bị, Người có quyền, Giám sát truy cập) hiện dạng <strong>thẻ</strong>: mỗi người / máy một thẻ, thao tác nằm ngay trong thẻ. Các ô lọc xếp thành lưới hai cột dưới ô tìm.</p>""",
        },
        {
            "title": NHAN_VIEN,
            "icon": "download",
            "summary": "Tải app Dego Ketoan, đăng nhập bằng mã NV, xem máy chủ được phép và lịch sử kết nối của mình",
            "content": f"""<h2>Tải ứng dụng</h2>
<p>Ứng dụng nối VPN tới máy chủ MISA tên là <strong>Dego Ketoan</strong>, chạy trên <strong>Windows</strong>. Vào <strong>Kế toán ▸ Tổng quan</strong>, ở thẻ <strong>Tải ứng dụng Dego Ketoan</strong> bấm <strong>Tải xuống cho Windows</strong> rồi chạy bộ cài. Thẻ ghi <em>Chưa cấu hình link tải. Báo quản trị hệ thống để được gửi bộ cài.</em> thì xin bộ cài từ quản trị.</p>
<p>Nhân viên chỉ vào được phân hệ <strong>Kế toán</strong> khi quản trị phân quyền Kế toán cho mình (quyền xem phạm vi <em>Của mình</em>); khi đó bạn chỉ thấy <strong>Tổng quan riêng của chính mình</strong> — máy chủ được phép, hoạt động, thiết bị, địa chỉ IP và thẻ tải app — không thấy dữ liệu của người khác và không cấp quyền được.</p>
<p>Không thấy menu <strong>Kế toán</strong>: tài khoản ERP của bạn chưa được gán quyền xem phân hệ này — vẫn dùng app được nếu đã có tài khoản VPN, xin bộ cài từ kế toán trưởng / quản trị.</p>

<h2>Tài khoản để đăng nhập app</h2>
<p>Tài khoản VPN do kế toán trưởng / quản trị cấp ({ref(CAP_TAI_KHOAN, "bài Cấp tài khoản VPN")}). Khi được cấp, bạn nhận <strong>mail đặt mật khẩu</strong> ở email trong hồ sơ nhân sự; mật khẩu ban đầu là <strong>mã NV</strong> của bạn.</p>
<ol>
<li>Mở app <strong>Dego Ketoan</strong>, đăng nhập bằng <strong>mã NV hoặc email</strong> và mật khẩu.</li>
<li>Lần đầu, app tự ghi danh máy tính của bạn vào mạng VPN.</li>
<li>App liệt kê các máy chủ kế toán bạn được phép; chọn máy chủ và kết nối. Kết nối xong thì mở MISA như bình thường.</li>
<li>Quên mật khẩu: dùng chức năng quên mật khẩu trên app — mã xác nhận 6 số gửi <strong>qua email</strong>; đặt lại xong mọi máy đang đăng nhập bị đăng xuất.</li>
</ol>

<h2>Trang Tổng quan của riêng bạn</h2>
<p>Nhân viên chỉ được xem dữ liệu của mình thấy <strong>Kế toán ▸ Tổng quan</strong> dạng riêng, không có số liệu của cả công ty:</p>
<ul>
<li><strong>Thẻ hồ sơ</strong>: tên, mã NV, vai trò và trạng thái trên VPN, số máy chủ / thiết bị / IP, email, công ty, phòng ban.</li>
<li><strong>Máy chủ của tôi</strong>: các máy chủ kế toán bạn được nối VPN tới. Chấm xanh kèm dòng <em>Đang kết nối từ …</em> là máy bạn đang nối lúc này. Cần thêm máy chủ thì báo kế toán trưởng hoặc quản trị — bạn không tự bật được.</li>
<li><strong>Hoạt động</strong>: dòng thời gian kết nối máy chủ, đăng nhập / đăng xuất app của bạn (ý nghĩa từng dòng ở {ref(GIAM_SAT, "bài Giám sát")}).</li>
<li><strong>Thiết bị</strong> và <strong>Địa chỉ IP</strong>: máy tính đã ghi danh (IP ảo, lần cuối thấy) và các IP bạn từng kết nối.</li>
</ul>
<p>Trang chỉ có câu <em>Tài khoản của bạn chưa có quyền VPN kế toán.</em> nghĩa là ERP chưa thấy tài khoản VPN nào ứng với hồ sơ nhân sự của bạn: cài app ở thẻ bên cạnh rồi báo kế toán trưởng hoặc quản trị để được tạo tài khoản và cấp máy chủ.</p>""",
        },
        {
            "title": CAP_QUYEN,
            "icon": "key-round",
            "summary": "Ma trận Quyền kết nối: gạt công tắc từng máy chủ, cấp / thu hàng loạt, cấp ngoài phạm vi",
            "content": f"""<h2>Màn Quyền kết nối</h2>
<p>Menu <strong>Kế toán ▸ Quyền kết nối</strong>. Mỗi dòng một nhân sự (Mã NV · Họ tên · Công ty · Phòng ban), mỗi cột máy chủ một <strong>công tắc</strong>: bật là người đó được nối VPN tới máy chủ đó.</p>
<p>Lọc: ô tìm <em>Tìm kiếm theo mã NV, họ tên...</em>, ô <strong>Tất cả Công ty</strong>, <strong>Tất cả Phòng ban</strong>, <strong>Tất cả Quyền VPN</strong> (chọn <em>Có quyền &lt;tên máy chủ&gt;</em> để chỉ xem người đang có quyền vào máy đó).</p>

<h2>Bật / tắt quyền một người</h2>
<ol>
<li>Tìm người cần sửa, gạt công tắc ở cột máy chủ.</li>
<li>Lệnh gửi ngay sang webvpn. Câu báo <em>Đã bật quyền … cho …</em> / <em>Đã tắt quyền …</em> là xong.</li>
</ol>
<p>Chấm nhỏ cạnh công tắc:</p>
<ul>
<li><strong>Chấm vàng</strong> — <em>Chờ gửi sang webvpn</em>: đã lưu ở ERP nhưng chưa gửi được (câu báo <em>Đã lưu, chưa gửi được sang webvpn — hệ thống sẽ gửi lại</em>). Hệ thống tự gửi lại, không cần gạt lần nữa.</li>
<li><strong>Chấm đỏ</strong> — <em>Webvpn đã từ chối lần đổi gần nhất</em>: ô đã trả về giá trị cũ; câu báo <em>Webvpn từ chối: …</em> ghi lý do.</li>
</ul>
<p>Tắt quyền thì phiên đang mở của người đó tới máy chủ đó bị ngắt.</p>

<h2>Người ngoài phạm vi của máy chủ</h2>
<p>Mỗi máy chủ có <strong>phạm vi</strong> công ty / phòng ban ({ref(MAY_CHU, "bài Máy chủ kế toán")}). Cấp quyền cho người <strong>ngoài</strong> phạm vi đó thì webvpn từ chối. Người có quyền <em>Duyệt</em> Quyền kết nối sẽ được hỏi lại bằng hộp <strong>Cấp quyền ngoài phạm vi</strong>: bấm <strong>Vẫn cấp quyền</strong> để cấp, <strong>Hủy</strong> để thôi. Không có quyền Duyệt thì chỉ thấy câu từ chối — nhờ người có quyền làm.</p>

<h2>Cấp / thu quyền hàng loạt</h2>
<ol>
<li>Tick ô đầu dòng những người cần đổi (giữ được khi sang trang khác; ô ở tiêu đề tick cả trang).</li>
<li>Thanh nổi hiện ở đáy màn: số <strong>nhân sự đã chọn</strong>, nút <strong>Bỏ chọn</strong>, ô <strong>Máy chủ</strong> (mặc định chọn hết, bỏ bớt máy không cần; phải còn ít nhất một).</li>
<li>Bấm <strong>Cấp quyền</strong> hoặc <strong>Thu quyền</strong>, đọc hộp hỏi lại rồi xác nhận.</li>
<li>Câu báo đếm kết quả: <em>Đã cấp n ô</em>, ô vốn đã có / không có quyền, ô ngoài phạm vi được sửa (bỏ qua), ô webvpn từ chối, ô chưa gửi được — kể tên tối đa 3 ô lỗi kèm lý do.</li>
</ol>
<p>Một lượt tối đa <strong>200 người</strong> và <strong>500 ô</strong> (người × máy chủ); quá trần thì hai nút mờ, bỏ bớt người hoặc máy chủ. Cấp hàng loạt mà có ô ngoài phạm vi thì người có quyền Duyệt cũng được hỏi <strong>Vẫn cấp quyền</strong> cho riêng các ô đó.</p>

<h2>Chi tiết một nhân sự</h2>
<p>Bấm một dòng (trên điện thoại: bấm tên người) để mở trang chi tiết: thẻ đầu ghi Mã NV, Email, Công ty, Phòng ban kèm số <strong>Máy chủ</strong> (có quyền / tổng), <strong>Thiết bị</strong>, <strong>IP</strong>. Cột phải gộp <strong>Quyền truy cập máy chủ</strong> (mỗi máy một công tắc, máy đang nối có chấm xanh và IP), <strong>Thiết bị đã đăng nhập</strong>, <strong>Địa chỉ IP</strong>; bên trái là <strong>Hoạt động</strong> của người đó. Nút mũi tên <strong>Về Quyền kết nối</strong> ở đầu trang.</p>

<h2>Trên điện thoại</h2>
<p>Mỗi người một thẻ: tên, huy hiệu số máy chủ đang có quyền, mã NV · phòng ban · công ty, rồi hàng công tắc. Thẻ hiện sẵn 4 máy chủ, còn lại bấm <strong>+N máy chủ khác</strong> (bấm <strong>Thu gọn</strong> để gập). Ô tick chọn hàng loạt nằm ở góc thẻ.</p>""",
        },
        {
            "title": CAP_TAI_KHOAN,
            "icon": "user-plus",
            "summary": "Tạo tài khoản app VPN cho nhân sự ERP: chọn người, hệ thống gửi mail đặt mật khẩu",
            "content": f"""<h2>Khi nào cần</h2>
<p>Nhân sự mới cần nối VPN vào máy chủ kế toán mà chưa có tài khoản app. Tài khoản được tạo từ <strong>hồ sơ nhân sự ERP</strong> (mã NV, họ tên, email, công ty, phòng ban) — không phải gõ lại.</p>

<h2>Các bước</h2>
<ol>
<li>Vào <strong>Kế toán ▸ Quyền kết nối</strong>, bấm <strong>Cấp tài khoản VPN</strong> ở góc phải (cần quyền <em>Tạo</em> ở Quyền kết nối).</li>
<li>Ở ô <strong>Nhân sự</strong>, tìm theo tên hoặc mã rồi chọn. Hộp hiện Mã NV, Email, Công ty, Phòng ban để soát.</li>
<li>Bấm <strong>Cấp tài khoản</strong>. Câu báo <em>Đã cấp tài khoản VPN cho …</em> kèm <em>Mail đặt mật khẩu đã gửi tới …</em>.</li>
<li>Vài giây sau người mới hiện ở ma trận. Quyền máy chủ được cấp <strong>tự động</strong> theo phạm vi công ty / phòng ban của từng máy; cần thêm máy nào thì gạt công tắc ({ref(CAP_QUYEN, "bài Cấp và thu quyền")}).</li>
</ol>
<p>Nhân viên đăng nhập app bằng mã NV (hoặc email); mật khẩu ban đầu là mã NV, đổi qua link trong mail.</p>

<h2>Chưa cấp được</h2>
<p>Người chưa đủ điều kiện vẫn hiện trong danh sách, kèm lý do; chọn người đó thì nút <strong>Cấp tài khoản</strong> mờ và hộp ghi <em>Chưa cấp được: …</em>.</p>
<table>
<thead><tr><th>Lý do</th><th>Làm gì</th></tr></thead>
<tbody>
<tr><td>Đã có tài khoản VPN</td><td>Không cần cấp nữa; tìm người đó ở ma trận để gạt quyền.</td></tr>
<tr><td>Hồ sơ chưa có email</td><td>Nhờ phòng Nhân sự bổ sung email ở hồ sơ, rồi cấp lại.</td></tr>
<tr><td>Công ty của nhân sự chưa có bên webvpn</td><td>Pháp nhân đó chưa được khai bên webvpn — báo quản trị VPN.</td></tr>
<tr><td>Phòng ban của nhân sự chưa có bên webvpn</td><td>Phòng ban đó chưa được khai bên webvpn — báo quản trị VPN.</td></tr>
</tbody>
</table>
<p>Nút <strong>Cấp tài khoản VPN</strong> mờ ngay từ đầu: đang đồng bộ một chiều ({ref(LOI, "bài Lỗi thường gặp")}).</p>""",
        },
        {
            "title": MAY_CHU,
            "icon": "server",
            "summary": "Thêm máy chủ, sửa thông tin, gắn thiết bị, phạm vi tự cấp quyền theo công ty / phòng ban, tên miền",
            "content": f"""<h2>Danh sách máy chủ</h2>
<p>Menu <strong>Kế toán ▸ Máy chủ kế toán</strong>. Cột: <strong>Tên máy chủ</strong> · <strong>Địa chỉ</strong> · <strong>Trạng thái</strong> (<em>Đang dùng</em> / <em>Ngừng</em>) · <strong>Thiết bị</strong> (<em>Đã liên kết</em> / <em>Chưa gắn</em>) · <strong>Phạm vi truy cập</strong> · <strong>Người có quyền</strong>. Lọc bằng ô <em>Tìm tên, địa chỉ, tên miền…</em>, <strong>Tất cả trạng thái</strong>, <strong>Tất cả thiết bị</strong>, <strong>Tất cả phạm vi</strong>. Bấm một dòng mở trang chi tiết.</p>

<h2>Thêm máy chủ</h2>
<ol>
<li>Bấm <strong>Thêm máy chủ</strong>.</li>
<li>Điền <strong>Tên máy chủ</strong> và <strong>Địa chỉ</strong> (IP hoặc tên máy, bắt buộc), <strong>Cổng</strong> (mặc định 1433 — cổng SQL của MISA), <strong>Mô tả</strong>.</li>
<li><strong>Công ty</strong>: chọn ít nhất một. <strong>Phòng ban</strong>: để trống = cả công ty dùng chung.</li>
<li>Bấm <strong>Thêm máy chủ</strong>. Webvpn tạo nhóm và chính sách kết nối, rồi <strong>tự cấp quyền</strong> cho người thuộc phạm vi. Webvpn từ chối thì hộp giữ nguyên để sửa tiếp.</li>
</ol>

<h2>Trang chi tiết — tab Thông tin</h2>
<p>Đầu trang là thẻ danh tính: <strong>Tên miền chính</strong>, <strong>Địa chỉ</strong>, <strong>Thiết bị</strong>, <strong>Phạm vi truy cập</strong> và ba ô số <strong>Có quyền</strong> · <strong>Đang kết nối</strong> · <strong>Tên miền</strong>. Bên dưới có ba thẻ:</p>
<ul>
<li><strong>Thông tin</strong> — sửa ngay tại chỗ: <strong>Tên máy chủ</strong>, <strong>Thiết bị</strong> (máy MISA đã cài phần mềm kết nối; chọn máy là ô <strong>Địa chỉ (IP/hostname)</strong> tự điền IP của máy, vẫn sửa lại được), <strong>Cổng SQL</strong> (đừng gõ cổng vào ô Địa chỉ), <strong>Ghi chú</strong> (tối đa 255 ký tự). Chân thẻ báo <em>Có thay đổi chưa lưu.</em>; bấm <strong>Lưu thay đổi</strong>, hoặc <strong>Hoàn tác</strong> để bỏ.</li>
<li><strong>Tên miền (mật danh)</strong> — tên thay cho IP thật, hiện ở danh sách và trên app nhân viên. Gõ <strong>nhãn</strong> (ví dụ <code>misa</code>, chỉ chữ không dấu, số, gạch ngang; phần đuôi hệ thống tự ghép) rồi bấm <strong>Gán</strong>. Máy có nhiều tên thì bấm <strong>Đặt hiển thị</strong> ở tên muốn làm tên chính (nhãn <em>Hiển thị</em>); nút thùng rác để <strong>Gỡ</strong>. Nhãn <em>Tự động</em> là tên hệ thống tự tạo.</li>
<li><strong>Phạm vi truy cập</strong> — hai tab <strong>Công ty</strong> / <strong>Phòng ban</strong>, mỗi tab có nút <strong>Lưu</strong> riêng. Nhân sự cùng công ty hoặc cùng phòng ban với máy được <strong>cấp quyền tự động</strong>. Phòng ban để trống = mọi phòng ban của các công ty đã chọn đều dùng chung. Để trống cả hai thì máy <em>Chưa phân loại</em>, phải cấp tay ở Quyền kết nối.</li>
</ul>
<p>Lưu ý phạm vi: thêm công ty / phòng ban thì người mới thuộc phạm vi được cấp quyền; <strong>gỡ</strong> công ty chỉ đổi phạm vi, quyền đã cấp vẫn còn — muốn thu thì thu ở Quyền kết nối.</p>

<h2>Tab Người có quyền</h2>
<p>Tab <strong>Người có quyền (n)</strong>: những ai đang được bật quyền vào máy này. Lọc theo mã NV / họ tên, <strong>Tất cả Công ty</strong>, <strong>Tất cả Phòng ban</strong>, <strong>Tất cả Phiên</strong> (<em>Đang kết nối</em> / <em>Không kết nối</em>). Cột <strong>Phiên</strong> ghi IP, thiết bị, giờ nối của người đang kết nối, kèm nút <strong>Ngắt</strong>. Cột <strong>Quyền</strong> là công tắc để thu ngay tại chỗ. Tick nhiều người thì thanh nổi chỉ có nút <strong>Thu quyền</strong> (ai trong danh sách cũng đã có quyền). Thêm người mới thì làm ở {ref(CAP_QUYEN, "màn Quyền kết nối")}.</p>

<h2>Ngừng, mở lại, xóa máy chủ</h2>
<p>Nút ba chấm (⋯) ở cuối dòng danh sách hoặc đầu trang chi tiết:</p>
<ul>
<li><strong>Ngừng</strong>: mọi quyền vào máy bị thu hồi và phiên đang mở bị ngắt.</li>
<li><strong>Mở lại</strong>: máy dùng lại được, nhưng quyền đã thu lúc ngừng <strong>không tự cấp lại</strong> — cấp lại ở Quyền kết nối.</li>
<li><strong>Xóa</strong>: webvpn dọn kết nối, xóa mọi quyền, phiên và tên miền của máy. Không hoàn tác được.</li>
</ul>

<h2>Cảnh báo Mất thiết bị</h2>
<p>Khung đỏ <strong>Mất thiết bị</strong> ở trang chi tiết: máy chủ đang trỏ tới một thiết bị không còn trong mạng VPN. Nhân viên vẫn bấm kết nối được nhưng không tới được máy. Chọn lại ở ô <strong>Thiết bị</strong> của thẻ Thông tin rồi bấm <strong>Lưu thay đổi</strong>.</p>""",
        },
        {
            "title": THIET_BI,
            "icon": "laptop",
            "summary": "Danh sách máy đã ghi danh VPN, lọc, đổi tên, xóa thiết bị; bản chụp khi webvpn không trả lời",
            "content": f"""<h2>Màn Thiết bị</h2>
<p>Menu <strong>Kế toán ▸ Thiết bị</strong>: mọi máy đã ghi danh vào mạng VPN (NetBird) — cả máy tính nhân viên lẫn máy chủ MISA. Cột: <strong>Tên</strong> · <strong>Loại</strong> (<em>Thiết bị</em> / <em>Máy chủ</em>) · <strong>Người dùng</strong> · <strong>IP</strong> · <strong>Trạng thái</strong> (<em>Online</em> / <em>Offline</em>) · <strong>OS</strong> · <strong>Version</strong> · <strong>Last seen</strong> (lần cuối thấy).</p>
<p>Lọc: ô <em>Tìm tên, tên máy, IP...</em>, <strong>Loại máy</strong>, <strong>Trạng thái</strong>, <strong>Hệ điều hành</strong>, <strong>Phiên bản app</strong>. Màn này dành cho người quản lý; nhân viên chỉ có phạm vi của mình thấy câu <em>Danh sách thiết bị dành cho người quản lý. Thiết bị của bạn xem ở trang Tổng quan.</em></p>

<h2>Đổi tên thiết bị</h2>
<ol>
<li>Bấm nút ba chấm (⋯) cuối dòng, chọn <strong>Đổi tên</strong>.</li>
<li>Gõ tên mới (ví dụ <em>Laptop kế toán Lan</em>) rồi bấm <strong>Lưu</strong>.</li>
</ol>

<h2>Xóa thiết bị</h2>
<p>Chọn <strong>Xóa thiết bị</strong> trong menu ba chấm, xác nhận ở hộp <strong>Xóa thiết bị khỏi NetBird?</strong>. Máy bị gỡ hoàn toàn và <strong>phải ghi danh lại</strong> (đăng nhập lại app) mới kết nối được. Dùng khi máy hỏng, mất, hay nhân viên nghỉ việc. Xóa nhầm máy chủ MISA thì máy chủ đó báo <em>Mất thiết bị</em> ({ref(MAY_CHU, "bài Máy chủ kế toán")}).</p>

<h2>Khi webvpn không trả lời</h2>
<p>Danh sách là <strong>bản chụp</strong> lưu trong ERP, chụp lại mỗi lần mở màn (và định kỳ 5 phút). Không gọi được webvpn thì màn vẫn hiện lần chụp gần nhất kèm dòng vàng <em>Không gọi được webvpn nên đang hiện bản chụp lúc …</em>; trạng thái Online / Offline là lúc chụp, nút ba chấm khóa (đổi tên / xóa phải đi qua mạng VPN). Bấm nút tải lại của bảng để thử lại.</p>""",
        },
        {
            "title": GIAM_SAT,
            "icon": "activity",
            "summary": "Khối Giám sát truy cập: ai đang nối, Ngắt / Ngắt tất cả, Chặn IP; dòng thời gian Hoạt động",
            "content": f"""<h2>Dải số liệu ở Tổng quan</h2>
<p><strong>Kế toán ▸ Tổng quan</strong> (bản quản trị) có các ô: <strong>Máy chủ đang chạy</strong>, <strong>Nhân sự có quyền</strong>, <strong>Đang kết nối</strong> (kèm số người đang mở app), <strong>Đăng nhập hôm nay</strong>, <strong>Thiết bị</strong>, và ô tải app. Bấm ô số để sang màn tương ứng.</p>

<h2>Khối Giám sát truy cập</h2>
<p>Mỗi người <strong>đang mở app hoặc đang kết nối</strong> một dòng: <strong>Mã NV</strong> · <strong>Họ tên</strong> · <strong>Thiết bị</strong> · <strong>IP</strong> · <strong>Máy chủ đang nối</strong> (số máy) · <strong>Online</strong> (đã online bao lâu). Bấm dòng để mở các máy chủ người đó đang nối (giờ nối, thời gian); nút đầu tiêu đề <em>Mở hết</em> / <em>Đóng hết</em>. Dòng con <em>Mở app, chưa nối máy chủ nào</em> nghĩa là đang đăng nhập app nhưng chưa kết nối.</p>
<p>Thao tác nhanh (cần quyền <em>Sửa</em> ở Phiên kết nối):</p>
<table>
<thead><tr><th>Nút</th><th>Làm gì</th><th>Lưu ý</th></tr></thead>
<tbody>
<tr><td><strong>Ngắt</strong> (dòng con)</td><td>Ngắt một phiên tới một máy chủ.</td><td>Người đó còn quyền thì kết nối lại được.</td></tr>
<tr><td><strong>Ngắt tất cả</strong></td><td>Ngắt mọi máy chủ người đó đang nối.</td><td>Vẫn còn quyền; muốn chặn hẳn thì Chặn IP hoặc {ref(CAP_QUYEN, "thu quyền")}.</td></tr>
<tr><td><strong>Chặn</strong> (cạnh IP)</td><td>Chặn địa chỉ IP đó.</td><td>Chặn <strong>mọi người dùng</strong> từ IP đó, không riêng người đang xem. Đã chặn thì dòng hiện nhãn <em>Đã chặn</em>.</td></tr>
</tbody>
</table>
<p>Mọi nút đều hỏi lại trước khi chạy. Thao tác xong vài giây dòng mới đổi; bấm <strong>Làm mới</strong> nếu cần. Đông người quá thì cuối khối có dòng <em>và N người khác — xem ở Phiên kết nối</em>.</p>

<h2>Hộp IP bị chặn</h2>
<p>Nút <strong>IP bị chặn (n)</strong> ở đầu khối Giám sát truy cập mở danh sách IP đang bị chặn (lý do, giờ chặn). Người có quyền thấy thêm ô <strong>Địa chỉ IP</strong> + <strong>Lý do</strong> (không bắt buộc) và nút <strong>Chặn IP</strong> để chặn một địa chỉ bất kỳ; mỗi dòng có nút <strong>Bỏ chặn</strong>. App của người bị chặn báo <em>IP của bạn đã bị chặn</em>.</p>

<h2>Hoạt động và màn Phiên kết nối</h2>
<p>Khối <strong>Hoạt động</strong> ở Tổng quan và màn <strong>Kế toán ▸ Phiên kết nối</strong> là cùng một dòng thời gian, mới nhất ở trên. Lọc <strong>Nhân sự</strong>, <strong>Máy chủ</strong>, <strong>Từ ngày</strong>, <strong>Đến ngày</strong>; bấm <strong>Xóa lọc</strong> để bỏ. Lọc theo máy chủ thì không còn dòng đăng nhập app (app không gắn máy chủ). Từ ngày sau Đến ngày thì khối báo <em>Từ ngày phải trước hoặc bằng Đến ngày.</em></p>
<table>
<thead><tr><th>Dòng ghi</th><th>Nghĩa là</th></tr></thead>
<tbody>
<tr><td>Đang kết nối &lt;máy chủ&gt; (chấm xanh)</td><td>Phiên đang mở.</td></tr>
<tr><td>Đã ngắt kết nối &lt;máy chủ&gt; · thời gian truy cập …</td><td>Phiên đã kết thúc: người dùng tự ngắt, hoặc app mất tín hiệu.</td></tr>
<tr><td>Bị buộc ngắt &lt;máy chủ&gt; (chấm đỏ)</td><td>Bị ngắt từ phía hệ thống: người quản lý bấm Ngắt, hoặc người đó vừa mất quyền (thu quyền, ngừng máy chủ, khóa tài khoản).</td></tr>
<tr><td>Đăng nhập ứng dụng</td><td>Mở app và đăng nhập.</td></tr>
<tr><td>Đăng xuất ứng dụng / Thoát ứng dụng</td><td>Tự đăng xuất hoặc tắt app.</td></tr>
<tr><td>Đăng xuất do mất kết nối (chấm đỏ)</td><td>App mất liên lạc (mất mạng, tắt máy đột ngột).</td></tr>
</tbody>
</table>
<p>Bấm tên người ở đầu dòng để mở trang chi tiết nhân sự. Dòng hoạt động chỉ để xem; ngắt phiên / chặn IP làm ở khối Giám sát truy cập hoặc tab <strong>Người có quyền</strong> của máy chủ.</p>""",
        },
        {
            "title": LOI,
            "icon": "alert-triangle",
            "summary": "Nút mờ do một chiều, chấm vàng / đỏ, webvpn từ chối, mất thiết bị, không có quyền",
            "content": f"""<h2>Bảng tra</h2>
<table>
<thead><tr><th>Hiện tượng</th><th>Nghĩa là</th><th>Làm gì</th></tr></thead>
<tbody>
<tr><td>Công tắc và các nút thao tác mờ, rê chuột thấy <em>Đang đồng bộ một chiều (webvpn → ERP)</em></td><td>ERP đang ở chế độ chỉ nhận từ webvpn.</td><td>Sửa ở webvpn, hoặc nhờ quản trị bật <strong>Đồng bộ hai chiều với webvpn</strong> (Quản trị ▸ Cấu hình hệ thống ▸ tab <strong>Webvpn (VPN kế toán)</strong>).</td></tr>
<tr><td>Màn Thiết bị có dòng vàng <em>Không gọi được webvpn nên đang hiện bản chụp lúc …</em>, nút ba chấm khóa</td><td>Webvpn đang tắt hoặc mất kết nối; đang xem lần chụp gần nhất.</td><td>Chờ rồi bấm tải lại. Báo quản trị nếu kéo dài.</td></tr>
<tr><td><em>Không đọc được thiết bị từ webvpn và chưa có bản chụp nào</em></td><td>Webvpn không trả lời và ERP chưa chụp lần nào.</td><td>Bấm tải lại sau; báo quản trị.</td></tr>
<tr><td>Câu báo <em>Chưa gửi được sang webvpn, thử lại sau: …</em> khi ngắt phiên, chặn IP, sửa máy chủ, tên miền, thiết bị</td><td>Không gọi được webvpn — lệnh <strong>chưa chạy</strong>.</td><td>Bấm lại sau ít phút.</td></tr>
<tr><td>Câu báo <em>Webvpn từ chối: …</em>, hoặc chấm đỏ cạnh công tắc</td><td>Webvpn nhận lệnh nhưng không làm, lý do ghi sau dấu hai chấm.</td><td>Sửa theo lý do (ví dụ gán tên miền cho máy chưa gắn thiết bị: gắn thiết bị trước).</td></tr>
<tr><td>Chấm vàng cạnh công tắc, câu <em>Đã lưu, chưa gửi được sang webvpn — hệ thống sẽ gửi lại</em></td><td>Đã ghi ở ERP, chờ gửi.</td><td>Không cần làm gì; hệ thống tự gửi lại.</td></tr>
<tr><td>Hộp <strong>Cấp quyền ngoài phạm vi</strong></td><td>Người được cấp không thuộc công ty / phòng ban của máy chủ.</td><td>Đúng ý thì bấm <strong>Vẫn cấp quyền</strong>; không có quyền Duyệt thì nhờ người có quyền.</td></tr>
<tr><td>Khung đỏ <strong>Mất thiết bị</strong> ở trang máy chủ; nhân viên kết nối được nhưng không vào được MISA</td><td>Máy chủ trỏ tới thiết bị không còn trong mạng (máy MISA cài lại, bị xóa thiết bị).</td><td>Chọn lại ô <strong>Thiết bị</strong> ở thẻ Thông tin, bấm <strong>Lưu thay đổi</strong>.</td></tr>
<tr><td>Nhân viên mở lại máy chủ nhưng vẫn không vào được</td><td><strong>Mở lại</strong> không trả lại quyền đã thu lúc <strong>Ngừng</strong>.</td><td>Cấp lại ở Quyền kết nối (có thể cấp hàng loạt).</td></tr>
<tr><td>Không thấy menu <strong>Kế toán</strong> hoặc thiếu một mục</td><td>Tài khoản ERP chưa được gán quyền của mục đó.</td><td>Báo quản trị gán quyền ở màn Phân quyền (nhóm Kế toán).</td></tr>
<tr><td>Trang chi tiết nhân sự báo <em>Không tìm thấy nhân sự này, hoặc người này nằm ngoài phạm vi bạn được xem.</em></td><td>Người đó ngoài phạm vi dữ liệu của bạn, hoặc đã bị xóa bên webvpn.</td><td>Nhờ người có phạm vi rộng hơn xem.</td></tr>
<tr><td>Tổng quan chỉ có <em>Tài khoản của bạn chưa có quyền VPN kế toán.</em></td><td>Chưa có tài khoản VPN ứng với hồ sơ nhân sự của bạn.</td><td>Báo kế toán trưởng / quản trị cấp tài khoản ({ref(CAP_TAI_KHOAN, "bài Cấp tài khoản VPN")}).</td></tr>
<tr><td>Ma trận ghi <em>Chưa có nhân sự nào đồng bộ từ webvpn.</em></td><td>Bản gương chưa có dữ liệu (đồng bộ chưa chạy).</td><td>Báo quản trị kiểm cầu dao <strong>Bật đồng bộ với webvpn</strong>.</td></tr>
<tr><td>Hộp Cấp tài khoản ghi <em>Chưa cấp được: …</em></td><td>Hồ sơ nhân sự chưa đủ.</td><td>Xem bảng lý do ở {ref(CAP_TAI_KHOAN, "bài Cấp tài khoản VPN")}.</td></tr>
<tr><td>App báo <em>IP của bạn đã bị chặn</em></td><td>IP mạng bạn đang dùng nằm trong danh sách chặn.</td><td>Đổi mạng, hoặc nhờ người quản lý <strong>Bỏ chặn</strong> ở hộp <strong>IP bị chặn</strong>.</td></tr>
<tr><td>Ô tải app ghi <em>Chưa cấu hình link tải…</em></td><td>Quản trị chưa đặt link bộ cài.</td><td>Xin bộ cài từ quản trị.</td></tr>
</tbody>
</table>
<p>Không có trong bảng: báo quản trị kèm ảnh màn và giờ xảy ra.</p>""",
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
        print(f"Đã dựng cây Kế toán – Quyền kết nối VPN: {total} bài (gốc id={root_id}, sort_order={next_order}).")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
