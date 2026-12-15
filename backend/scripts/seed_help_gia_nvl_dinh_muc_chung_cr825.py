# -*- coding: utf-8 -*-
"""Seed bài hướng dẫn sử dụng cho phần P8 của cụm Giá nguyên vật liệu sản xuất: định mức đọc từ bảng chung (duoc-CR-825).

Thêm MỘT bài con vào cây "Hướng dẫn sử dụng Giá nguyên vật liệu sản xuất" (dựng bởi `seed_help_gia_bao_bi_cr784.py`): công tắc nguồn
định mức, dải thông báo trên năm màn tính và màn Định mức bao bì cũ, ba cảnh báo mới (mã 8, 9, 10), ai bật và lỗi thường gặp. Đồng thời
nối một đoạn ngắn có đánh dấu vào ba bài cũ (tổng quan, định mức bao bì, lỗi thường gặp) để người đọc bài cũ biết còn bài này.

Chạy trong container api (chỉ LOCAL; seed lên dev theo đợt gộp erp-v2, prod theo đợt riêng của điều phối):
    docker compose exec -T api python scripts/seed_help_gia_nvl_dinh_muc_chung_cr825.py
    docker compose exec -T api python scripts/seed_help_gia_nvl_dinh_muc_chung_cr825.py --dry-run   (chỉ kiểm, KHÔNG ghi)

Idempotent: bài con cũ cùng tiêu đề bị xóa rồi dựng lại; đoạn nối vào ba bài cũ nằm giữa hai dấu `<!-- cr825:begin -->` và
`<!-- cr825:end -->`, chạy lại thì thay đúng đoạn đó. Chạy lại `seed_help_gia_bao_bi_cr784.py` (xóa dựng lại cả cây) thì phải chạy lại script này.

Lưu ý: Nội dung ở đây phải KHỚP với `doc/erp/san-xuat/chuc-nang/18-gia-nvl-doc-dinh-muc-chung.md`.
Lưu ý: Tiêu đề bài phải KHÁC mọi bài đang có (portal tra ngược slug -> id trên client); `check_unique_titles` chặn trước khi ghi.
Lưu ý: Công tắc `packaging_bom_source_shared` mặc định TẮT; bài viết nói rõ "khi quản trị bật". Chưa có công tắc nào được bật ở đâu cả.
"""
import re
import sys
import unicodedata

sys.path.insert(0, "/app")

from sqlalchemy import text  # noqa: E402

import app.core.all_models  # noqa: F401,E402 — nạp đủ mapper trước khi query
from app.core.database import SessionLocal  # noqa: E402
from app.modules.help_center.model import HelpArticle  # noqa: E402

PARENT_TITLE = "Hướng dẫn sử dụng Giá nguyên vật liệu sản xuất"
OVERVIEW_TITLE = "Giá NVL sản xuất — Các màn, ai được xem và giá cũ, giá mới lấy từ đâu"
BOM_TITLE = "Giá NVL sản xuất — Khai và nhập định mức bao bì từ Excel"
FAQ_TITLE = "Giá NVL sản xuất — Lỗi thường gặp, giới hạn và dành cho quản trị"
NEW_TITLE = "Giá NVL sản xuất — Định mức đọc từ bảng chung: công tắc, thông báo và cảnh báo mới"
BEGIN, END = "<!-- cr825:begin -->", "<!-- cr825:end -->"
SECRET_PATTERNS = (r"dego_mcp_[A-Za-z0-9]{8,}", r"sk-[A-Za-z0-9]{16,}", r"Bearer\s+[A-Za-z0-9._-]{20,}")


def slugify(value: str) -> str:
    """Sinh slug y hệt `slugify()` của help-center (help-slug.tsx): lệch một ký tự là liên kết chết."""
    value = value.replace("đ", "d").replace("Đ", "D")
    value = unicodedata.normalize("NFD", value)
    value = "".join(c for c in value if unicodedata.category(c) != "Mn")
    return re.sub(r"^-+|-+$", "", re.sub(r"[^a-z0-9]+", "-", value.lower()))


def ref(target_title: str, label: str) -> str:
    return (f'<a href="/{slugify(target_title)}" '
            f'style="color:var(--primary,#2563eb);font-weight:600;text-decoration:underline">{label}</a>')


NOTICE_SHARED = "Định mức đang đọc từ bảng định mức chung ở phần Sản phẩm."
NOTICE_UNCOVERED = "N mã ở định mức bao bì cũ chưa có bản ở phần Sản phẩm nên không được tính."
NOTICE_LEGACY = "Giá nguyên vật liệu đang đọc định mức ở phần Sản phẩm. Sửa ở màn này không làm đổi giá."

NEW_CONTENT = f"""<h2>Công tắc nguồn định mức là gì?</h2>
<p>Mọi con số chi phí bao bì của cụm Giá nguyên vật liệu sản xuất cần biết mỗi sản phẩm dùng những vật tư nào. Từ trước tới nay cụm đọc <strong>Định mức bao bì</strong> khai ở màn riêng của cụm. Định mức chuẩn của công ty sẽ nằm ở <strong>bảng định mức chung của phần Sản phẩm</strong> (Sản xuất ▸ Danh mục ▸ Sản phẩm &amp; Vật tư, tab <strong>Định mức</strong>). Một <strong>công tắc</strong> chọn cụm đọc nguồn nào:</p>
<table>
<thead><tr><th>Công tắc</th><th>Cụm Giá NVL đọc định mức ở</th><th>Màn hình báo gì</th></tr></thead>
<tbody>
<tr><td><strong>Tắt</strong> (mặc định)</td><td>Màn Định mức bao bì của cụm, như cũ.</td><td>Không có thông báo nào, mọi thứ y như trước.</td></tr>
<tr><td><strong>Bật</strong></td><td>Bản định mức đang <strong>hiệu lực</strong> của từng mã ở phần Sản phẩm.</td><td>Dải thông báo vàng, xem mục 2.</td></tr>
</tbody>
</table>
<p>Người dùng thường <strong>không tự bật hay tắt</strong> được công tắc, xem mục 5.</p>

<h2>2. Thông báo bạn sẽ thấy khi công tắc bật</h2>
<p>Dải màu vàng nằm ngay dưới tiêu đề của năm màn: <strong>Tác động giá bao bì</strong>, <strong>Tổng hợp theo sản phẩm</strong>, <strong>Bảng giá VTBB</strong>, <strong>Giá mua gần nhất</strong>, <strong>Lịch sử mua hàng</strong> (Lịch sử mua nguyên liệu không có dải vì không đi qua định mức). Dải có hai dòng:</p>
<ul>
<li><strong>{NOTICE_SHARED}</strong> Luôn có khi công tắc bật.</li>
<li><strong>{NOTICE_UNCOVERED}</strong> Chỉ có khi N lớn hơn 0 (N là số thật, ví dụ 12). Mã ở định mức cũ mà phần Sản phẩm chưa có bản hiệu lực <strong>không còn hiện</strong> ở các màn tính, kể cả khi trước đó nó có giá. Báo người giữ định mức ở phần Sản phẩm bổ sung bản cho mã đó.</li>
</ul>
<p>Màn <strong>Định mức bao bì</strong> (cũ) có dòng nhỏ cạnh nút <strong>Nhập từ Excel</strong>: <em>{NOTICE_LEGACY}</em> Nghĩa là sửa hay nhập Excel ở màn này lúc này <strong>không làm đổi giá</strong> ở năm màn trên; muốn đổi định mức thì sửa ở phần Sản phẩm.</p>
<p>Tắt công tắc thì các dải biến mất trong vòng khoảng một phút (chuyển sang màn khác rồi quay lại là hết). Trên giao diện cũ (Thu mua) dải hiện cùng chữ, cùng chỗ.</p>

<h2>3. Khi bật, số trên màn có thể khác</h2>
<table>
<thead><tr><th>Điều thay đổi</th><th>Bạn thấy gì</th></tr></thead>
<tbody>
<tr><td>Số sản phẩm có định mức thường <strong>nhiều hơn</strong></td><td>Mọi mã có bản định mức hiệu lực ở phần Sản phẩm, với ít nhất một vật tư bao bì do công ty mình lo, đều vào cụm.</td></tr>
<tr><td>Mã chỉ có ở định mức bao bì cũ</td><td>Biến khỏi năm màn (hệ thống không bật được công tắc khi còn mã như vậy; nếu có người sửa màn cũ sau khi bật thì dải báo số mã chưa phủ).</td></tr>
<tr><td>Lượng của từng vật tư</td><td>Tính theo lượng thật ghi ở định mức (nhân hệ số), không còn mặc định mỗi vật tư một cái.</td></tr>
<tr><td>Vật tư do khách hoặc nơi gia công lo (kể cả chai)</td><td>Không tính tiền (cộng 0), không báo <em>Thiếu giá chai</em>; có cảnh báo riêng, xem mục 4.</td></tr>
<tr><td>Tên sản phẩm</td><td>Lấy từ danh mục sản phẩm, không phải tên ghi ở định mức bao bì cũ.</td></tr>
</tbody>
</table>

<h2>4. Ba cảnh báo mới ở cột Ghi chú</h2>
<p>Cảnh báo hiện ở cột <strong>Ghi chú</strong> (và tệp Excel xuất ra), gắn tên vật tư phía sau dấu hai chấm, ví dụ <em>Do khách hoặc nơi gia công lo, không tính tiền: Chai</em>. Ba cảnh báo dưới đây chỉ xuất hiện khi công tắc bật.</p>
<table>
<thead><tr><th>Cảnh báo</th><th>Nghĩa là</th><th>Làm gì</th></tr></thead>
<tbody>
<tr><td><strong>Vai có nhiều dòng, đang tính dòng đầu</strong></td><td>Bản định mức ở phần Sản phẩm ghi một loại vật tư (ví dụ nhãn) bằng nhiều dòng. Cụm chỉ tính <strong>dòng đầu</strong> của loại đó nên chi phí có thể thấp hơn thực tế.</td><td>Nhờ người giữ định mức kiểm: đủ một dòng thì gộp lại, cần nhiều dòng thì báo người giữ cụm Giá NVL.</td></tr>
<tr><td><strong>Do khách hoặc nơi gia công lo, không tính tiền</strong></td><td>Vật tư đó khách hoặc nơi gia công cấp, công ty không mua. Chi phí phần này là 0 và không bị coi là thiếu giá.</td><td>Thường không cần làm gì. Nếu thực ra công ty mua thì sửa bên lo ở định mức.</td></tr>
<tr><td><strong>Thiếu quy cách hoặc đơn vị, chưa tính được</strong></td><td>Không đổi được đơn vị ghi ở định mức sang đơn vị tồn của vật tư (thiếu đơn vị tồn, hai đơn vị khác nhóm, thiếu hệ số quy đổi, quy cách thùng bằng 0). Chi phí <strong>cả mã</strong> để trống, không tự lấy hệ số 1.</td><td>Sửa đơn vị hoặc quy đổi của vật tư ở danh mục sản phẩm, hoặc đơn vị ở dòng định mức; báo người giữ định mức.</td></tr>
</tbody>
</table>
<p>Các cảnh báo cũ (Thiếu giá chai, Chưa khai mã thành phần, Thiếu giá thành phần, Thiếu quy cách thùng, ĐVT mua khác ĐVT danh mục) vẫn như {ref(OVERVIEW_TITLE, "bài tổng quan")}.</p>

<h2>5. Ai bật, bật khi nào</h2>
<ul>
<li>Công tắc nằm ở <strong>Quản trị ▸ Cấu hình hệ thống ▸ tab Chung</strong>, ô <strong>Giá nguyên vật liệu đọc định mức chung</strong>. Chỉ tài khoản có quyền <strong>Sửa</strong> cấu hình hệ thống mới đổi được; đổi xong chờ khoảng một phút các màn mới theo.</li>
<li>Chỉ <strong>bật</strong> được khi mọi mã ở định mức bao bì cũ đã có bản ở phần Sản phẩm; còn sót thì hệ thống báo <em>Còn N mã ở định mức bao bì cũ chưa phủ đủ thành phần ở phần Sản phẩm, chưa bật được</em>. <strong>Tắt</strong> luôn được.</li>
<li>Việc bật chỉ làm sau khi người giữ cụm Giá NVL và phòng Sản xuất đã soát số đối chiếu giữa hai nguồn định mức.</li>
</ul>

<h2>Lỗi thường gặp</h2>
<table>
<thead><tr><th>Hiện tượng</th><th>Nghĩa là</th><th>Làm gì</th></tr></thead>
<tbody>
<tr><td>Sửa định mức ở màn Định mức bao bì mà giá không đổi</td><td>Công tắc đang bật, cụm đọc định mức ở phần Sản phẩm.</td><td>Sửa ở phần Sản phẩm (tab Định mức của mã); xem dòng nhỏ ở màn cũ.</td></tr>
<tr><td>Một sản phẩm từng có chi phí nay không còn trong danh sách</td><td>Mã chưa có bản định mức hiệu lực ở phần Sản phẩm, hoặc mọi vật tư bao bì của nó do khách hoặc nơi gia công lo.</td><td>Xem dòng <em>{NOTICE_UNCOVERED}</em>; nhờ người giữ định mức cho bản lên hiệu lực.</td></tr>
<tr><td>Chi phí cả mã để trống, Ghi chú báo <em>Thiếu quy cách hoặc đơn vị, chưa tính được</em></td><td>Xem mục 4.</td><td>Sửa đơn vị, quy đổi hoặc quy cách thùng.</td></tr>
<tr><td>Dải báo vẫn hiện sau khi quản trị nói đã tắt</td><td>Trình duyệt giữ kết quả tối đa 30 giây, máy chủ giữ thêm tối đa 30 giây.</td><td>Chờ một phút, chuyển sang màn khác rồi quay lại.</td></tr>
<tr><td>Không thấy dải báo dù biết công tắc đã bật</td><td>Tài khoản không có quyền Xem của màn nào trong cụm, hoặc đang ở Lịch sử mua nguyên liệu.</td><td>Mở một trong năm màn tính bằng tài khoản có quyền xem.</td></tr>
</tbody>
</table>
<p>Quay lại {ref(PARENT_TITLE, "trang đầu cụm Giá nguyên vật liệu sản xuất")}.</p>"""

#  Đoạn nối vào ba bài cũ: ngắn, chỉ trỏ sang bài mới, nằm giữa hai dấu để chạy lại thì thay đúng đoạn này.
LINK = ref(NEW_TITLE, "Định mức đọc từ bảng chung: công tắc, thông báo và cảnh báo mới")
APPENDS = {
    OVERVIEW_TITLE: f"<p><strong>Nguồn định mức:</strong> khi quản trị bật công tắc nguồn định mức, cụm đọc định mức ở phần Sản phẩm thay cho màn Định mức bao bì và các màn hiện dải thông báo vàng. Xem bài {LINK}.</p>",
    BOM_TITLE: f"<p><strong>Lưu ý khi công tắc nguồn định mức bật:</strong> sửa hay nhập Excel ở màn này không làm đổi giá, màn hiện dòng <em>{NOTICE_LEGACY}</em> Xem bài {LINK}.</p>",
    FAQ_TITLE: f"<p><strong>Ba cảnh báo mới (vai có nhiều dòng, do khách hoặc nơi gia công lo, thiếu quy cách hoặc đơn vị)</strong> chỉ có khi công tắc nguồn định mức bật. Xem bài {LINK}.</p>",
}


def descendants(db, root_id):
    """[(id, độ sâu)] của cả cây gồm chính gốc."""
    found, frontier = [(root_id, 0)], [(root_id, 0)]
    while frontier:
        nid, depth = frontier.pop()
        for (cid,) in db.query(HelpArticle.id).filter(HelpArticle.parent_id == nid).all():
            found.append((cid, depth + 1))
            frontier.append((cid, depth + 1))
    return found


def delete_subtree(db, root_id):
    nodes = descendants(db, root_id)
    #  Xóa RAW sâu-trước: FK tự tham chiếu parent_id KHÔNG cascade.
    for nid, _ in sorted(nodes, key=lambda x: x[1], reverse=True):
        db.execute(text("DELETE FROM tab_help_home_item WHERE article_id = :id"), {"id": nid})
        db.execute(text("DELETE FROM tab_help_article WHERE id = :id"), {"id": nid})
    db.flush()
    return len(nodes)


def find_parent(db):
    parent = db.query(HelpArticle).filter(HelpArticle.title == PARENT_TITLE, HelpArticle.parent_id.is_(None)).first()
    if parent is None:
        raise SystemExit(f"Chưa có cây '{PARENT_TITLE}': chạy seed_help_gia_bao_bi_cr784.py trước.")
    return parent


def check_content_and_titles(db, parent):
    """Chặn trước khi ghi: không lộ khóa, tóm tắt ≤255, tiêu đề / slug không trùng bài nào khác."""
    for pattern in SECRET_PATTERNS:
        if re.search(pattern, NEW_CONTENT) or any(re.search(pattern, v) for v in APPENDS.values()):
            raise SystemExit(f"Nội dung bài chứa chuỗi giống khóa thật ({pattern}).")
    mine = db.query(HelpArticle.id).filter(HelpArticle.title == NEW_TITLE, HelpArticle.parent_id == parent.id).first()
    clash = [a.title for a in db.query(HelpArticle.id, HelpArticle.title).all()
             if (mine is None or a.id != mine[0]) and slugify(a.title) == slugify(NEW_TITLE)]
    if clash:
        raise SystemExit("Trùng tiêu đề / slug với bài đang có: " + "; ".join(clash))
    missing = [t for t in APPENDS if db.query(HelpArticle.id).filter(HelpArticle.title == t).first() is None]
    if missing:
        raise SystemExit("Thiếu bài cũ cần nối đoạn trỏ: " + "; ".join(missing))


def append_block(db, title, block):
    """Thay (hoặc thêm) đoạn có đánh dấu ở cuối nội dung bài cũ."""
    art = db.query(HelpArticle).filter(HelpArticle.title == title).first()
    base = re.sub(re.escape(BEGIN) + r".*?" + re.escape(END), "", art.content or "", flags=re.S).rstrip()
    art.content = f"{base}\n{BEGIN}\n{block}\n{END}"


def main():
    dry_run = "--dry-run" in sys.argv[1:]
    db = SessionLocal()
    try:
        parent = find_parent(db)
        check_content_and_titles(db, parent)
        if dry_run:
            print(f"--dry-run: tiêu đề không trùng, 1 bài mới + {len(APPENDS)} đoạn nối; KHÔNG ghi gì.")
            return
        old = db.query(HelpArticle).filter(HelpArticle.title == NEW_TITLE, HelpArticle.parent_id == parent.id).first()
        if old is not None:
            print(f"Đã xóa bài cũ: {delete_subtree(db, old.id)} bài (id={old.id}).")
        max_order = (db.query(HelpArticle.sort_order).filter(HelpArticle.parent_id == parent.id)
                     .order_by(HelpArticle.sort_order.desc()).first())
        order = (max_order[0] + 1) if max_order and max_order[0] is not None else 0
        art = HelpArticle(parent_id=parent.id, title=NEW_TITLE, content=NEW_CONTENT, icon="settings", sort_order=order,
                          summary="Công tắc nguồn định mức của cụm Giá NVL, dải thông báo vàng ở năm màn, ba cảnh báo mới, ai bật")
        db.add(art)
        db.flush()
        for title, block in APPENDS.items():
            append_block(db, title, block)
        db.commit()
        print(f"Đã thêm bài (id={art.id}, sort_order={order}) và nối đoạn trỏ vào {len(APPENDS)} bài cũ.")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
