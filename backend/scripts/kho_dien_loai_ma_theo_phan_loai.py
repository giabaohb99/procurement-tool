# -*- coding: utf-8 -*-
"""Điền Loại mã (`tab_product.item_role`) theo Phân loại cho mã đang để trống (bao-CR-810, plan
`doc/erp/kho/plans/261216-rut-gon-kho-con-theo-loai-ma/plan.md` mục 5).

Mặc định CHỈ IN; thêm `--apply` mới ghi. Ghi qua ORM theo lô 500 mã, nên bộ đồng bộ `before_flush` của `tab_product` chạy như mọi
đường ghi khác. Nhật ký thay đổi: script mở ngữ cảnh ghi (`request_context.open_context`, nguồn Script, người ghi id 1) nên mỗi mã có
dòng `tab_change_log` riêng (cột `item_role` trước, sau); ghi xuống sau mỗi lô đã commit. Người ghi kiểu *hệ thống* chứ không phải
*script nhập liệu*, vì kiểu sau gộp mọi dòng thành một dòng đếm. Cột thuộc phần Sản phẩm: báo người phụ trách Sản phẩm và chủ dự án
trước khi chạy prod.

    docker compose exec -T api python scripts/kho_dien_loai_ma_theo_phan_loai.py              # xem trước
    docker compose exec -T api python scripts/kho_dien_loai_ma_theo_phan_loai.py --apply      # ghi
    docker compose exec -T api python scripts/kho_dien_loai_ma_theo_phan_loai.py --material-only [--apply]

`--material-only` (22/12/2026, chủ dự án duyệt): chỉ điền họ nguyên liệu (*NL*, *NL NK*, *NL Icare*, *NL Nhập khẩu*...: cùng luật
`is_material_group_name` mà bộ đồng bộ dùng cho mã tạo mới), không đụng phân loại bao bì; in số mã từng phân loại họ NL theo Loại
mã trước và sau khi ghi.

Luật: chỉ ghi mã đang `item_role = 0`; mã đã có Loại mã khác 0 không đụng. So chữ Phân loại không phân biệt hoa thường, bỏ khoảng
trắng đầu cuối; chữ trống mà có `item_group_id` thì lấy tên phân loại theo id. Phân loại ngoài bảng để trống và in ra kèm số mã.
"""
import argparse
import sys
from collections import Counter

sys.path.insert(0, "/app")

import app.core.all_models  # noqa: E402,F401
from fastapi import HTTPException  # noqa: E402

from app.core.change_tracker import flush_changes  # noqa: E402
from app.core.database import SessionLocal  # noqa: E402
from app.core.logging_codes import ACTOR_KIND_SYSTEM, SOURCE_SCRIPT  # noqa: E402
from app.core.product_codes import ITEM_ROLE_LABELS, ItemRole  # noqa: E402
from app.core.request_context import open_context  # noqa: E402
from app.modules.catalog.item_group_rules import is_material_group_name  # noqa: E402
from app.modules.catalog.model import ItemGroup  # noqa: E402
from app.modules.product.model import Product  # noqa: E402

BATCH = 500
ACTOR_ID = 1

#  Phân loại (chữ đã chuẩn hóa) -> Loại mã. Tài sản, công cụ dụng cụ: để sau (plan mục 5). NDT (nhãn dán thùng), Cóc, Xô, Lon,
#  Tem, Seal, Bồn, Băng keo, Vật tư là vật tư bao bì (chủ dự án chốt 17/12; `doc/erp/san-xuat/chuc-nang/11-san-pham.md`).
ROLE_BY_GROUP = {
    **{name.casefold(): ItemRole.PACKAGING for name in ("Nhãn", "Nhãn Thùng", "Thùng", "Chai", "Nắp", "Hộp", "Can", "Nhãn Phụ",
                                                        "Bao", "Túi", "ICARE", "NDT", "Cóc", "Xô", "Lon", "Tem", "Seal", "Bồn",
                                                        "Băng keo", "Vật tư", "Chai Hdpe", "Chai Pet", "Nắp Hdpe",
                                                        "Nắp Pet")},
    "nl": ItemRole.MATERIAL,
}


def normalize_group(text: str | None) -> str:
    return (text or "").strip().casefold()


def role_for(text: str) -> ItemRole | None:
    """Loại mã theo chữ Phân loại: bảng trên, rồi cả họ *NL ...* (như mã tạo mới ở `sync_rules`)."""
    role = ROLE_BY_GROUP.get(normalize_group(text))
    if role is None and is_material_group_name(text):
        role = ItemRole.MATERIAL
    return role


def group_text(product: Product, group_names: dict[int, str]) -> str:
    """Chữ Phân loại để so: cột chữ, trống thì tên phân loại theo id."""
    text = (product.item_group or "").strip()
    if not text and product.item_group_id:
        text = (group_names.get(product.item_group_id) or "").strip()
    return text


def plan_fill(db, material_only: bool = False) -> tuple[list[tuple[int, int]], Counter, Counter, int]:
    """(danh sách (id mã, Loại mã sẽ điền), số mã theo Phân loại sẽ điền, số mã theo Phân loại chưa ánh xạ, số mã loại 0).
    `material_only`: chỉ lấy mã họ nguyên liệu, mã khác không tính vào hai bảng đếm."""
    group_names = dict(db.query(ItemGroup.id, ItemGroup.name).all())
    fills: list[tuple[int, int]] = []
    mapped: Counter = Counter()
    unmapped: Counter = Counter()
    rows = (db.query(Product).filter(Product.item_role == int(ItemRole.UNCLASSIFIED)).order_by(Product.id).all())
    for product in rows:
        text = group_text(product, group_names)
        role = role_for(text)
        if material_only and role != ItemRole.MATERIAL:
            continue
        if role is None:
            unmapped[text or "(trống)"] += 1
            continue
        mapped[(text, int(role))] += 1
        fills.append((product.id, int(role)))
    return fills, mapped, unmapped, len(rows)


def apply_fill(db, fills: list[tuple[int, int]]) -> tuple[int, list[str]]:
    """Ghi theo lô trong ngữ cảnh nhật ký; lô lỗi thì ghi lại từng mã để bỏ đúng mã lỗi. Trả (số mã đã ghi, danh sách lỗi)."""
    done, errors = 0, []
    with open_context(SOURCE_SCRIPT, user_id=ACTOR_ID, actor_kind=ACTOR_KIND_SYSTEM) as ctx:
        for start in range(0, len(fills), BATCH):
            batch = fills[start:start + BATCH]
            try:
                done += _write(db, batch)
                db.commit()
            except HTTPException:
                db.rollback()
                for one in batch:
                    try:
                        done += _write(db, [one])
                        db.commit()
                    except HTTPException as exc:
                        db.rollback()
                        product = db.get(Product, one[0])
                        errors.append(f"{product.code if product else one[0]}: {exc.detail}")
            #  Ghi nhật ký của lô vừa commit (giữ bộ đệm nhỏ: quá 500 dòng chờ thì lớp nhật ký gộp thành dòng đếm).
            flush_changes(ctx)
    return done, errors


def _write(db, batch: list[tuple[int, int]]) -> int:
    ids = [pid for pid, _ in batch]
    products = {p.id: p for p in db.query(Product).filter(Product.id.in_(ids)).all()}
    n = 0
    for pid, role in batch:
        product = products.get(pid)
        if product is None or int(product.item_role or 0) != int(ItemRole.UNCLASSIFIED):
            continue                                    # chạy lại, hoặc người khác vừa điền: không đè
        product.item_role = role
        product.updated_by = ACTOR_ID
        n += 1
    db.flush()
    return n


def material_family_counts(db) -> Counter:
    """Số mã theo (Phân loại họ NL, Loại mã), mọi Loại mã, để so trước và sau khi ghi."""
    group_names = dict(db.query(ItemGroup.id, ItemGroup.name).all())
    counts: Counter = Counter()
    for product in db.query(Product).order_by(Product.id).all():
        text = group_text(product, group_names)
        if is_material_group_name(text):
            counts[(text, int(product.item_role or 0))] += 1
    return counts


def print_family(title: str, counts: Counter) -> None:
    print(title)
    for text in sorted({g for g, _ in counts}):
        cells = ", ".join(f"{ITEM_ROLE_LABELS.get(role, role)} {n}" for (g, role), n in sorted(counts.items()) if g == text)
        print(f"  {text:<20} {cells}")


def run(db, apply: bool, material_only: bool = False) -> int:
    if material_only:
        print_family("Họ nguyên liệu TRƯỚC (Phân loại: Loại mã số mã):", material_family_counts(db))
    fills, mapped, unmapped, total = plan_fill(db, material_only)
    print(f"Mã đang để trống Loại mã: {total}")
    print(f"{'Phân loại':<20} {'Số mã':>8}  Sẽ điền")
    for (text, role), n in sorted(mapped.items(), key=lambda kv: (-kv[1], kv[0][0])):
        print(f"{text:<20} {n:>8}  {ITEM_ROLE_LABELS.get(role, role)} ({role})")
    print(f"Phân loại chưa ánh xạ (để trống): {sum(unmapped.values())} mã")
    for text, n in sorted(unmapped.items(), key=lambda kv: (-kv[1], kv[0])):
        print(f"  {text:<20} {n:>8}")
    print(f"Tổng: {len(fills)} mã sẽ điền, {sum(unmapped.values())} mã để trống")
    if not apply:
        db.rollback()
        print("Chỉ in. Thêm --apply để ghi.")
        return 0
    done, errors = apply_fill(db, fills)
    for e in errors:
        print(f"LỖI: {e}")
    print(f"Đã điền {done} mã; lỗi {len(errors)} mã")
    if material_only:
        db.expire_all()
        print_family("Họ nguyên liệu SAU:", material_family_counts(db))
    return 0 if not errors else 1


def main() -> None:
    parser = argparse.ArgumentParser(description="Điền Loại mã theo Phân loại cho mã đang để trống.")
    parser.add_argument("--apply", action="store_true", help="Ghi thật (mặc định chỉ in)")
    parser.add_argument("--material-only", action="store_true", help="Chỉ điền họ nguyên liệu (NL, NL NK, NL Icare...)")
    args = parser.parse_args()
    db = SessionLocal()
    try:
        code = run(db, args.apply, args.material_only)
    finally:
        db.close()
    sys.exit(code)


if __name__ == "__main__":
    main()
