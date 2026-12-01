"""Sửa câu nói về nút Hủy cả đơn trong bài HDSD Thu mua DỰNG TAY *Đơn mua hàng (PO)* (bao-CR-804, 01/12/2026).

Từ bao-CR-804 ba vai trò nhân viên thu mua có quyền Hủy đơn mua hàng nhưng chỉ khi MỌI dòng còn *Chưa đặt hàng*, đã
*Hủy đơn*, hoặc *Tạm ngưng* từ lúc chưa đặt (`purchase_order/controller.cancel_po`); người có quyền Duyệt đơn (quản lý,
admin thu mua) giữ luật cũ. Script thay đúng một câu trong bài #10 (id local, dev, prod khác nhau — tìm theo TIÊU ĐỀ dưới
thẻ cha tìm theo TIÊU ĐỀ). Câu cũ không có hoặc có nhiều hơn một chỗ thì báo *không khớp* và bỏ qua; câu mới đã có thì
coi như đã áp. Chạy lại vô hại; nạp lại kho vector cho đúng bài vừa đổi. Đã đối chiếu với bài #10 trên prod ngày 01/12/2026.

Chạy trong container api:
    docker compose exec -T api python scripts/seed_help_nstm_huy_don_cr804.py --dry-run
    docker compose exec -T api python scripts/seed_help_nstm_huy_don_cr804.py

Nội dung phải khớp tài liệu chức năng `doc/erp/thu-mua/chuc-nang/13-don-mua-hang.md` (mục vai trò, người hủy).
"""
import argparse

from help_seed_common import HelpArticle, SessionLocal, reindex_articles

PARENT = "Dành cho Nhân viên Mua hàng"
TITLE = "Đơn mua hàng (PO)"
OLD = ("<li><strong>Hủy</strong> hủy cả đơn, bắt nhập lý do (nút trong hộp ghi <strong>Hủy đơn</strong>). Đơn đã có "
       "dòng <em>Hoàn thành</em> thì không còn nút này.</li>")
NEW = ("<li><strong>Hủy</strong> hủy cả đơn, bắt nhập lý do (nút trong hộp ghi <strong>Hủy đơn</strong>). Đơn đã có "
       "dòng <em>Hoàn thành</em> thì không còn nút này. <strong>Nhân viên thu mua</strong> chỉ thấy nút khi mọi dòng của "
       "đơn còn <em>Chưa đặt hàng</em>, đã <em>Hủy đơn</em>, hoặc <em>Tạm ngưng</em> từ lúc chưa đặt; đơn đã có dòng "
       "<em>Đã đặt hàng</em> trở đi thì nhờ quản lý hoặc admin thu mua hủy giúp.</li>")


def main() -> None:
    p = argparse.ArgumentParser(description="Sửa câu nút Hủy cả đơn trong bài HDSD Đơn mua hàng (bao-CR-804)")
    p.add_argument("--dry-run", action="store_true", help="chỉ in bài nào đổi gì, không ghi")
    args = p.parse_args()
    db = SessionLocal()
    touched = []
    try:
        parent = db.query(HelpArticle).filter(HelpArticle.parent_id.is_(None), HelpArticle.title == PARENT).first()
        row = parent and (db.query(HelpArticle)
                          .filter(HelpArticle.parent_id == parent.id, HelpArticle.title == TITLE).first())
        if not row:
            print(f"BỎ QUA '{TITLE}': không thấy bài dưới thẻ '{PARENT}' trên hệ này")
            return
        content = row.content or ""
        if NEW in content:
            print(f"giữ #{row.id} '{TITLE}': đã có câu mới")
        elif content.count(OLD) != 1:
            print(f"KHÔNG KHỚP #{row.id} '{TITLE}': câu cũ có {content.count(OLD)} chỗ, cần đúng 1 — sửa tay trên giao diện")
        else:
            print(f"ĐỔI #{row.id} '{TITLE}': thay câu nút Hủy cả đơn")
            if not args.dry_run:
                row.content = content.replace(OLD, NEW)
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
