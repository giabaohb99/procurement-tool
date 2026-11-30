# -*- coding: utf-8 -*-
"""Tính lại YCMH đang "Đã mua hàng" theo luật mới của duoc-CR-803 lượt 5 (anh Được chốt 30/11/2026).

Luật cũ (bao-CR-292): mọi mã hàng có ĐMH đã duyệt + nhập MISA là Đã mua hàng. Luật mới CỘNG THÊM điều kiện mọi dòng
đã nhận đủ số đã đặt (`line_status_service.recompute_status`). Luật mới chặt hơn nên chỉ có MỘT chiều đổi: phiếu
Đã mua hàng mà chưa nhận đủ thì lùi về Đang mua hàng. Script chỉ xét đúng nhóm đó; kết quả tính lại khác
`purchasing` (vd mọi dòng đã Hoàn thành) thì trả nguyên trạng thái cũ, không đụng — tránh gửi chuông hoàn thành.

Chỉ đọc hai cột `qty_ordered` / `qty_received` đã đồng bộ sẵn trên dòng YCMH, không chạy lại đồng bộ từ ĐMH.

Chạy trong container api:
    docker compose exec -T api python scripts/recompute_pr_purchased_cr803.py --dry-run   # in phiếu sẽ đổi
    docker compose exec -T api python scripts/recompute_pr_purchased_cr803.py
"""
import argparse
import sys

sys.path.insert(0, "/app")

import app.core.all_models  # noqa: E402,F401 — nạp đủ model trước khi truy vấn
from app.core.audit import record  # noqa: E402
from app.core.database import SessionLocal  # noqa: E402
from app.modules.purchase_request.base_service import ENTITY  # noqa: E402
from app.modules.purchase_request.line_status_service import recompute_status  # noqa: E402
from app.modules.purchase_request.model import PurchaseRequest  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Tính lại YCMH Đã mua hàng theo luật nhận đủ (duoc-CR-803)")
    parser.add_argument("--dry-run", action="store_true", help="Chỉ in phiếu sẽ đổi, không ghi DB")
    args = parser.parse_args()
    db = SessionLocal()
    #  `recompute_status` tự commit; gom cả lượt vào một giao dịch để chạy thử rollback được, chạy thật ghi một lần.
    real_commit, db.commit = db.commit, db.flush
    changed, kept = [], 0
    try:
        prs = (db.query(PurchaseRequest)
               .filter(PurchaseRequest.status == "purchased", PurchaseRequest.is_deleted.is_(False))
               .order_by(PurchaseRequest.id).all())
        for pr in prs:
            recompute_status(db, pr)
            if pr.status == "purchasing":
                changed.append(pr)
            else:
                kept += 1
                pr.status = "purchased"
        for pr in changed:
            print(f"ĐỔI {pr.code}: Đã mua hàng -> Đang mua hàng (chưa nhận đủ)")
        print(f"Xét {len(prs)} phiếu Đã mua hàng: đổi {len(changed)}, giữ {kept}.")
        if args.dry_run:
            db.rollback()
            print("Chạy thử xong, chưa ghi gì.")
            return
        for pr in changed:
            record(db, 0, ENTITY, pr.id, "update",
                   "Tính lại theo luật mới: Đã mua hàng cần nhận đủ hàng (duoc-CR-803)", commit=False)
        real_commit()
        print("Đã ghi.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
