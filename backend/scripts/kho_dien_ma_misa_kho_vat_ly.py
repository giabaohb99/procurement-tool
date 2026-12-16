# -*- coding: utf-8 -*-
"""Điền mã kho Misa cho kho vật lý đang trống mã (bao-CR-810, plan `261216-nhap-tu-xep-kho-con-va-bao-cao` mục 7 điểm 14).

Dữ liệu hiện chỉ kho con Dùng được có mã Misa. Kho vật lý trống mã được điền mã chung của các kho con Dùng được, CHỈ KHI mọi kho
con Dùng được có mã đều cùng một mã; kho có nhiều mã khác nhau để trống cho người phụ trách tự chọn ở màn 4. Kho đã có mã không
đụng. Ghi qua ORM (luật cấm ghi chữ tiếng Việt thẳng bằng mysql -e), một giao dịch.

Mặc định CHỈ IN bảng; thêm `--apply` mới ghi. Chạy thử ở DB local; DB dev / prod phải xin chủ dự án qua Điều phối.

    docker compose exec -T api python scripts/kho_dien_ma_misa_kho_vat_ly.py          # xem trước
    docker compose exec -T api python scripts/kho_dien_ma_misa_kho_vat_ly.py --apply  # ghi
"""
import argparse
import sys

sys.path.insert(0, "/app")

import app.core.all_models  # noqa: E402,F401
from app.core.database import SessionLocal  # noqa: E402
from app.modules.stock.misa_code import apply_site_misa_fill, plan_site_misa_fill  # noqa: E402

ACTOR_ID = 1
ACTION_LABELS = {"fill": "điền", "conflict": "để trống: nhiều mã khác nhau", "none": "để trống: kho con chưa có mã"}


def print_plan(plan: list[dict]) -> None:
    print(f"{'Mã kho':<14} {'Tên kho':<36} {'Mã Misa kho con Dùng được':<30} Việc")
    for step in plan:
        codes = ", ".join(step["codes"]) or "-"
        print(f"{step['site_code']:<14} {step['site_name'][:36]:<36} {codes[:30]:<30} {ACTION_LABELS[step['action']]}")
    count = {key: sum(1 for s in plan if s["action"] == key) for key in ACTION_LABELS}
    print(f"Tổng: {len(plan)} kho vật lý trống mã Misa; {count['fill']} sẽ điền, {count['conflict']} nhiều mã khác nhau, "
          f"{count['none']} kho con chưa có mã.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Điền mã kho Misa cho kho vật lý từ mã chung của các kho con Dùng được.")
    parser.add_argument("--apply", action="store_true", help="Ghi thật (mặc định chỉ in)")
    args = parser.parse_args()
    db = SessionLocal()
    try:
        plan = plan_site_misa_fill(db)
        print_plan(plan)
        if not args.apply:
            print("Chỉ in. Thêm --apply để ghi.")
            return
        done = apply_site_misa_fill(db, plan, ACTOR_ID)
        db.commit()
        print(f"Đã ghi mã Misa cho {done} kho vật lý.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
