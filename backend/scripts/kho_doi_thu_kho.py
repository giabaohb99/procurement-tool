# -*- coding: utf-8 -*-
"""Dời dòng gán thủ kho đang nằm ở kho con lên kho vật lý cha (bao-CR-810 phần A cụm b, plan mục 7.2).

Từ cụm b thủ kho gán theo kho vật lý và thấy mọi kho con. Dòng gán cũ ở kho con vẫn được tính lên kho vật lý cha, script này chỉ
dọn cho gọn: dòng trùng (cùng người, cùng kho vật lý, cùng công ty) thì gộp ghi chú vào một dòng. Kho cũ chưa xếp không đụng.
Mặc định CHỈ IN; thêm `--apply` mới ghi (một giao dịch, có nhật ký ở kho vật lý nhận dòng). Chỉ chạy ở DB local; DB dev / prod phải xin chủ dự án qua Điều phối.

    docker compose exec -T api python scripts/kho_doi_thu_kho.py          # xem trước
    docker compose exec -T api python scripts/kho_doi_thu_kho.py --apply  # ghi
"""
import argparse
import sys

sys.path.insert(0, "/app")

import app.core.all_models  # noqa: E402,F401
from app.core.database import SessionLocal  # noqa: E402
from app.modules.catalog.keeper_service import apply_keeper_moves, plan_keeper_moves  # noqa: E402

ACTOR_ID = 1


def main() -> None:
    parser = argparse.ArgumentParser(description="Dời dòng gán thủ kho ở kho con lên kho vật lý.")
    parser.add_argument("--apply", action="store_true", help="Ghi thật (mặc định chỉ in)")
    args = parser.parse_args()
    db = SessionLocal()
    try:
        plan = plan_keeper_moves(db)
        for step in plan:
            what = "dời" if step["action"] == "move" else f"gộp vào dòng #{step['into_id']}"
            print(f"#{step['keeper_id']} {step['user_name'] or '(không tên)'} (tài khoản {step['user_id']}), công ty "
                  f"{step['company_id'] or 'mọi'}: {step['from_name']} ({step['from_code']}) -> {step['to_name']} "
                  f"({step['to_code']}) ({what})")
            if step["truncated"]:
                print(f"    CẮT GHI CHÚ: ghi chú gộp dài quá 255 ký tự, chỉ giữ: {step['note']}")
        moved = sum(1 for s in plan if s["action"] == "move")
        cut = sum(1 for s in plan if s["truncated"])
        print(f"Tổng: {len(plan)} dòng ở kho con; {moved} dời, {len(plan) - moved} gộp, {cut} ghi chú bị cắt.")
        if not args.apply:
            print("Chỉ in. Thêm --apply để ghi.")
            return
        apply_keeper_moves(db, plan, ACTOR_ID)
        db.commit()
        print("Đã ghi.")
    finally:
        db.close()


if __name__ == "__main__":
    main()
