# -*- coding: utf-8 -*-
"""Cập nhật bài HDSD Thu mua theo các lượt 3–7 của duoc-CR-803 (30/11/2026).

  - Lượt 5: YCMH lên **Đã mua hàng** phải đủ mã MISA (luật cũ bao-CR-292) **và** mọi dòng nhận đủ số đã đặt; chưa đủ là
    Đang mua hàng; xóa lần giao làm thiếu hàng thì phiếu lùi lại. Sửa hai bài *Trạng thái yêu cầu mua hàng* (người yêu
    cầu và bản TBP).
  - Lượt 3 + 4: ở lần giao chỉ nhập Ngày nhận mà chưa nhập SL thì dòng **Đang giao**; huy hiệu Giao thiếu chỉ khi đã nhận
    một phần; xóa lần giao / Hủy đơn một dòng thì tiến độ dòng và trạng thái đơn lùi theo. Chèn mục vào bài *Đơn mua
    hàng (PO)* ngay sau danh sách ô của *4. Khai báo Lần giao hàng*.
  - Lượt 9: nút Trả về (đường phòng ban) của YCMH trả về PHÒNG XỬ LÝ TRƯỚC ĐÓ thay vì về thẳng phòng thu mua. Thêm một
    mục vào danh sách *Chuyển đi giữa chừng* của bài *Lập bộ tài khoản phòng tự mua hàng*.
  - Lượt 7: ô Trưởng phòng phê duyệt đổi theo Phòng xử lý, Gửi duyệt chặn người không duyệt được. Lượt 6: mở tab mới
    bằng chuột giữa / Ctrl, cột ID. Thêm một dòng vào bảng *Bước 1* và một mẹo trước *IV. Điều hướng* của hai bài
    *Yêu cầu mua hàng* (người yêu cầu, bản TBP — hai bài khác khuôn bảng: `td-q` có `<p>` và bảng trơn).

Cùng khuôn `seed_help_tra_ve_sua_cong_ty_cr803.py` (dùng hàm của `seed_help_sua_gia_trong_bang_cr802.py`): tìm bài theo
TIÊU ĐỀ dưới thẻ cha; thay cặp chữ cũ → mới (đã có chữ mới thì coi như đã áp; không khớp đúng một chỗ thì báo và bỏ
qua, không đoán); chèn đoạn sau câu neo nếu chưa có dấu nhận. Chạy lại vô hại; nạp lại kho vector cho các bài vừa đổi.
Đã đối chiếu với bài #5, #10, #39, #47, #48 trên local ngày 30/11/2026.

Chạy trong container api:
    docker compose exec -T api python scripts/seed_help_trang_thai_nhan_hang_cr803.py --dry-run
    docker compose exec -T api python scripts/seed_help_trang_thai_nhan_hang_cr803.py

Nội dung phải khớp `doc/erp/thu-mua/chuc-nang/12-yeu-cau-mua-hang.md` (bảng trạng thái), `13-don-mua-hang.md`
(trạng thái dòng, lùi tiến độ) và cẩm nang `app/modules/ai_skill/seed_handbook/10-quy-trinh-thu-mua.md`.
"""
import argparse

from help_seed_common import HelpArticle, SessionLocal, reindex_articles
from seed_help_sua_gia_trong_bang_cr802 import apply_replaces, insert_after_anchor, short

REQUESTER = "Dành cho Người yêu cầu"
APPROVER = "Dành cho TBP phê duyệt yêu cầu"
STAFF = "Dành cho Nhân viên Mua hàng"

#  --- Hai bài *Trạng thái yêu cầu mua hàng* (lượt 5) — chữ bên trong ô, giống nhau ở hai khuôn bảng ---
STATUS_PAIRS = [
    ("Đã có đơn mua hàng nhập mã đơn MISA, nhưng mới phủ được <strong>một phần</strong> mã hàng của phiếu — vẫn còn "
     "mã hàng chưa đơn nào lên MISA.",
     "Đã có đơn mua hàng nhập mã đơn MISA, nhưng mới phủ được <strong>một phần</strong> mã hàng của phiếu, "
     "<strong>hoặc</strong> đã phủ đủ mà hàng chưa về đủ (cột <em>Tiến độ nhận / đặt</em> chưa đầy)."),
    ("<strong>Mọi</strong> mã hàng của phiếu (trừ dòng đã Hủy) đều đã có đơn mua hàng nhập mã đơn MISA. Hàng còn đang "
     "về nên phiếu chưa khép.",
     "<strong>Mọi</strong> mã hàng của phiếu (trừ dòng đã Hủy) đều đã có đơn mua hàng nhập mã đơn MISA "
     "<strong>và</strong> mọi dòng đã nhận đủ số đã đặt (cột <em>Tiến độ nhận / đặt</em> đầy). Phiếu chưa khép vì các "
     "dòng còn chờ chứng từ, thanh toán."),
    ("theo số mã hàng đã có đơn nhập mã đơn MISA: phủ một phần là Đang mua hàng, phủ đủ mọi mã hàng (trừ dòng Hủy) là "
     "Đã mua hàng.",
     "theo mã đơn MISA và hàng đã về: có đơn nhập mã đơn MISA là Đang mua hàng; mọi mã hàng (trừ dòng Hủy) đã có đơn "
     "nhập mã đơn MISA <strong>và</strong> mọi dòng đã nhận đủ số đã đặt là Đã mua hàng. Xóa lần giao làm thiếu hàng "
     "thì phiếu tự lùi về Đang mua hàng."),
]

#  --- Bài *Đơn mua hàng (PO)* (lượt 3 + 4) ---
PO_MARKER = "<h3>Trạng thái giao của dòng và khi gỡ nhận hàng</h3>"
PO_ANCHOR = "<li><strong>Kết quả QC:</strong> Đánh giá Đạt/Thiếu/Lỗi.</li>\n</ul>"
PO_HTML = """
<h3>Trạng thái giao của dòng và khi gỡ nhận hàng</h3>
<ul>
<li><strong>Chỉ nhập Ngày nhận, chưa nhập Số lượng thực nhận:</strong> cột Tiến độ giao hiện huy hiệu <strong>Đang giao</strong>. Trạng thái đơn, tiến độ dòng, phiếu nhập kho, tồn kho, công nợ đều chưa đổi vì chưa có hàng.</li>
<li><strong>Đã nhận một phần</strong> (số thực nhận lớn hơn 0 nhưng chưa đủ số đặt): huy hiệu <strong>Giao thiếu</strong>, dòng lên <em>Đã nhận hàng</em>, đơn sang <em>Đã nhận một phần</em>. Dòng chưa nhận gì thì không hiện Giao thiếu.</li>
<li><strong>Xóa lần giao đã nhận hàng</strong> (bấm thùng rác ở lần giao rồi <strong>Lưu đơn</strong>): dòng mất hết số nhận thì tiến độ tự lùi về <em>Đã đặt hàng</em>, đơn về <em>Đã duyệt</em>, phiếu nhập kho, tồn kho và công nợ của lần giao đó được gỡ.</li>
<li><strong>Hủy đơn một dòng</strong> (nút <strong>Hủy</strong> ở cột Trạng thái của dòng): trạng thái nhận hàng của đơn không còn tính dòng đã hủy. Mọi dòng đều đã hủy thì đơn về <em>Đã duyệt</em>. Hàng đã nhận của dòng hủy vẫn giữ phiếu nhập kho và công nợ.</li>
</ul>"""

#  --- Hai bài *Yêu cầu mua hàng* (lượt 6 + 7): một dòng bảng Bước 1 + một mẹo trước mục Điều hướng ---
APPROVER_ROW_DESC = (
    "Người nhận chuông và bấm Duyệt. Danh sách chỉ gồm người duyệt được phiếu theo Bộ phận yêu cầu và Phòng xử lý; "
    "đổi Phòng xử lý thì danh sách đổi theo, người đã chọn mà không còn duyệt được thì tự bỏ chọn, ô về Trưởng bộ "
    "phận. Gửi duyệt bị chặn nếu người đã chọn không duyệt được phiếu.")
ROW_MARKER = "<strong>Trưởng phòng phê duyệt</strong>"
REQ_ROW_ANCHOR = '<td class="td-q"><p>Trần Văn A</p></td></tr>'
REQ_ROW_HTML = ('<tr><td class="td-q"><p><strong>Trưởng phòng phê duyệt</strong></p></td><td class="td-q"><p>Có</p></td>'
                f'<td class="td-q"><p>{APPROVER_ROW_DESC}</p></td><td class="td-q"><p>Trần Văn A</p></td></tr>')
TBP_ROW_ANCHOR = "<td>Trần Văn A</td></tr>"
TBP_ROW_HTML = (f"<tr><td><strong>Trưởng phòng phê duyệt</strong></td><td>Có</td><td>{APPROVER_ROW_DESC}</td>"
                "<td>Trần Văn A</td></tr>")
TAB_TIP_OLD = "<h2>IV. Điều hướng</h2>"
TAB_TIP_NEW = ("<p><strong>Mẹo mở tab mới:</strong> bấm <strong>chuột giữa</strong> hoặc giữ <strong>Ctrl</strong> rồi "
               "bấm vào phiếu ở danh sách, vào mã đơn mua hàng hay mã yêu cầu báo giá trong phiếu để mở ở tab mới, phiếu "
               "đang xem vẫn giữ nguyên. Cột <strong>ID</strong> ở đầu danh sách là số của phiếu trên đường dẫn.</p>"
               + TAB_TIP_OLD)

#  --- Bài *Lập bộ tài khoản phòng tự mua hàng* (lượt 9) ---
TRANSFER_OLD = ("Mua được nửa phiếu rồi mới muốn nhờ thì tách các dòng chưa mua sang một phiếu mới.</li>")
TRANSFER_NEW = TRANSFER_OLD + (
    "\n<li><strong>Trả về phòng xử lý trước đó</strong> (Yêu cầu mua hàng, từ 30/11/2026): phiếu đã chuyển qua nhiều "
    "phòng thì nút <strong>Trả về</strong>, đường phòng ban, trả phiếu về <strong>phòng xử lý ngay trước</strong> phòng "
    "đang giữ (phòng thứ 3 trả về phòng thứ 2, bấm tiếp thì về phòng thứ 1), không về thẳng phòng thu mua. Hộp chọn và "
    "hộp nhập lý do ghi rõ tên phòng sẽ nhận lại. Phiếu chưa chuyển phòng lần nào thì vẫn trả về phòng thu mua mặc "
    "định. Yêu cầu báo giá giữ cách cũ.</li>")

#  (thẻ cha, tiêu đề bài, [cặp cũ → mới], dấu nhận, câu neo, đoạn chèn ngay sau câu neo) — không chèn thì neo rỗng
EDITS = [
    (REQUESTER, "Trạng thái yêu cầu mua hàng", STATUS_PAIRS, "", "", ""),
    (APPROVER, "Trạng thái yêu cầu mua hàng (TBP)", STATUS_PAIRS, "", "", ""),
    (STAFF, "Đơn mua hàng (PO)", [], PO_MARKER, PO_ANCHOR, PO_HTML),
    (REQUESTER, "Yêu cầu mua hàng", [(TAB_TIP_OLD, TAB_TIP_NEW)], ROW_MARKER, REQ_ROW_ANCHOR, REQ_ROW_HTML),
    (APPROVER, "Yêu cầu mua hàng (TBP)", [(TAB_TIP_OLD, TAB_TIP_NEW)], ROW_MARKER, TBP_ROW_ANCHOR, TBP_ROW_HTML),
    #  Bài này nằm dưới thư mục CON (không phải thẻ gốc) → `None` = tìm thẳng theo tiêu đề, phải duy nhất.
    (None, "Lập bộ tài khoản phòng tự mua hàng", [(TRANSFER_OLD, TRANSFER_NEW)], "", "", ""),
]


def main() -> None:
    p = argparse.ArgumentParser(description="Cập nhật HDSD Thu mua theo duoc-CR-803 lượt 3–7")
    p.add_argument("--dry-run", action="store_true", help="chỉ in bài nào đổi gì, không ghi")
    args = p.parse_args()
    db = SessionLocal()
    touched = []
    try:
        for parent_title, title, pairs, marker, anchor, html in EDITS:
            if parent_title is None:
                found = db.query(HelpArticle).filter(HelpArticle.title == title).all()
                row = found[0] if len(found) == 1 else None
            else:
                parent = (db.query(HelpArticle)
                          .filter(HelpArticle.parent_id.is_(None), HelpArticle.title == parent_title).first())
                row = parent and (db.query(HelpArticle)
                                  .filter(HelpArticle.parent_id == parent.id, HelpArticle.title == title).first())
            if not row:
                print(f"BỎ QUA '{title}': không thấy bài dưới thẻ '{parent_title}' trên hệ này")
                continue
            content, notes = apply_replaces(row.content or "", pairs)
            if marker:
                content, note = insert_after_anchor(content, marker, anchor, html)
                notes.append(note)
            changed = content != (row.content or "")
            print(f"{'ĐỔI' if changed else 'giữ'} #{row.id} '{title}' (dưới '{parent_title}')")
            for line in notes:
                print(f"    {short(line) if len(line) > 160 else line}")
            if changed and not args.dry_run:
                row.content = content
                touched.append(row.id)
        if args.dry_run:
            print("Thử xong, chưa ghi gì.")
            return
        db.commit()
    finally:
        db.close()
    print(f"Đã ghi {len(touched)} bài.")
    reindex_articles(touched)
    print("Xong.")


if __name__ == "__main__":
    main()
