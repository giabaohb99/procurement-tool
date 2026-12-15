"""Nạp THỬ định mức bao bì cũ sang định mức CHUNG trên DB LOCAL (duoc-CR-825, để thử P8). KHÔNG phải định mức thật của phòng Sản xuất.

    # xem trước (chỉ đọc, in số liệu dự kiến)
    docker compose exec -T api python -m scripts.nap_thu_dinh_muc_bao_bi_local_cr825 --dry-run
    # ghi (cần đủ ba cờ chặn đích + sao lưu; lần đầu bị từ chối thì câu từ chối in mã máy để gõ lại ở --xac-nhan-may)
    docker compose exec -T -e P7_LOCAL_DB_HOSTNAME=<@@hostname của db> api python -m scripts.nap_thu_dinh_muc_bao_bi_local_cr825 \\
        --cho-ghi-local --xac-nhan-db procurement --xac-nhan-may <@@server_uuid> --thu-muc-sao-luu /tmp/p8-sao-luu
    # dọn một lệnh: xóa đúng các bản đã nạp (mã `THU825_*` VÀ ghi chú mang nhãn), không đụng bản khác (ví dụ ZZ-CR*)
    ... --xoa-lo --cho-ghi-local --xac-nhan-db procurement --xac-nhan-may <...> --thu-muc-sao-luu /tmp/p8-sao-luu

Mỗi mã hàng cũ thành MỘT bản nội bộ (không công ty, nơi làm trống) đã LÊN HIỆU LỰC và mặc định, đi qua dịch vụ thật (`create_bom`,
`save_lines`, `activate_bom`) nên đủ luật. Dòng ruột = thành phần cũ: vai 1 đến 3 lượng 1 theo đầu ra, vai 4 lượng 1 theo thùng (hệ số 1, đúng nghĩa
bảng cũ vốn không có lượng / đơn vị). Chạy lại không đẻ trùng (mã `THU825_<mã hàng>` đã có thì bỏ qua). Mã hàng không có / ngưng dùng trong
`tab_product` thì bỏ cả bản; thành phần không có / ngưng dùng thì bỏ riêng dòng đó; cả hai được liệt kê.
"""
import argparse
import sys
from dataclasses import dataclass, field

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

import app.core.all_models  # noqa: F401 — nạp đủ model
from app.core.bom_codes import BomPurpose
from app.modules.audit.model import AuditLog
from app.modules.bom.header_service import create_bom
from app.modules.bom.lifecycle_service import activate_bom
from app.modules.bom.line_service import save_lines
from app.modules.bom.model import Bom, BomLine
from app.modules.packaging_cost.model import PackagingBom, PackagingBomPart
from app.modules.product.model import Product

CODE_PREFIX = "THU825_"
NOTE_MARK = "[THU LOCAL CR-825]"
NOTE = f"{NOTE_MARK} Nạp thử từ định mức bao bì cũ, KHÔNG phải định mức thật; dọn bằng --xoa-lo"
PER_CARTON_ROLES = (4, 5)
OWN_SUPPLIER = 1


@dataclass
class Plan:
    """Kết quả xem trước: bản sẽ nạp và các mã bị bỏ kèm lý do."""

    boms: list[dict] = field(default_factory=list)          # {fg_code, product_id, carton_qty, lines: [dòng]}
    skipped: list[tuple[str, str]] = field(default_factory=list)       # (mã hàng, lý do)
    dropped_lines: list[tuple[str, str, str]] = field(default_factory=list)       # (mã hàng, vai, lý do)
    already: int = 0


def build_plan(db: Session) -> Plan:
    """Đọc bảng cũ và `tab_product`, quyết từng mã hàng nạp hay bỏ. Chỉ đọc."""
    products = {p.code.lower(): p for p in db.scalars(select(Product))}
    loaded = set(db.scalars(select(Bom.code).where(Bom.code.like(CODE_PREFIX + "%"))))
    owners_with_boms = set(db.scalars(select(Bom.product_id).distinct()))
    parts: dict[int, list[PackagingBomPart]] = {}
    for part in db.scalars(select(PackagingBomPart).order_by(PackagingBomPart.part_type)):
        parts.setdefault(part.bom_id, []).append(part)
    plan = Plan()
    for legacy in db.scalars(select(PackagingBom).order_by(PackagingBom.fg_code)):
        owner = products.get(legacy.fg_code.lower())
        if CODE_PREFIX + legacy.fg_code in loaded:
            plan.already += 1
        elif owner is None:
            plan.skipped.append((legacy.fg_code, "mã hàng không có trong tab_product"))
        elif not owner.is_active or not owner.stock_unit_id:
            plan.skipped.append((legacy.fg_code, "mã hàng ngưng dùng hoặc chưa có đơn vị tồn"))
        elif owner.id in owners_with_boms:
            plan.skipped.append((legacy.fg_code, "mã hàng đã có bản định mức khác"))
        else:
            lines = []
            for part in parts.get(legacy.id, []):
                comp = products.get((part.part_code or "").lower())
                if comp is None or not comp.is_active:
                    plan.dropped_lines.append((legacy.fg_code, str(part.part_type), f"thành phần {part.part_code} không có hoặc ngưng dùng"))
                    continue
                lines.append({"line_no": len(lines) + 1, "line_role": int(part.part_type), "component_id": comp.id, "qty": 1,
                              "qty_basis": 2 if int(part.part_type) in PER_CARTON_ROLES else 1, "supplied_by": OWN_SUPPLIER})
            if lines:
                plan.boms.append({"fg_code": legacy.fg_code, "product_id": owner.id, "carton_qty": int(legacy.carton_qty or 0), "lines": lines})
            else:
                plan.skipped.append((legacy.fg_code, "không còn dòng thành phần hợp lệ"))
    return plan


def apply_plan(db: Session, plan: Plan, user_id: int, echo=print) -> int:
    """Lập nháp, lưu dòng, lên hiệu lực từng bản. Một bản lỗi thì ghi vào `plan.skipped` rồi đi tiếp. Trả số bản đã nạp."""
    done = 0
    for item in plan.boms:
        try:
            bom = create_bom(db, {"product_id": item["product_id"], "code": CODE_PREFIX + item["fg_code"], "note": NOTE,
                                  "carton_qty": item["carton_qty"], "purpose": int(BomPurpose.INTERNAL)}, user_id)
            save_lines(db, bom.id, item["lines"], user_id)
            activate_bom(db, bom.id, user_id)
            done += 1
        except Exception as exc:  # noqa: BLE001 — một mã lỗi không dừng cả lô; lý do được in ra cuối
            db.rollback()
            plan.skipped.append((item["fg_code"], f"lỗi khi nạp: {getattr(exc, 'detail', exc)}"))
        if done and done % 100 == 0:
            echo(f"  ... đã nạp {done}/{len(plan.boms)}")
    return done


def delete_loaded(db: Session) -> tuple[int, int]:
    """Xóa đúng bản đã nạp (mã `THU825_%` VÀ ghi chú mang nhãn, kể cả khi ghi chú đã thêm phần sau) cùng dòng và nhật ký của chúng."""
    ids = list(db.scalars(select(Bom.id).where(Bom.code.like(CODE_PREFIX + "%"), Bom.note.like(f"%{NOTE_MARK}%"))))
    lines = 0
    for start in range(0, len(ids), 500):
        chunk = ids[start:start + 500]
        lines += db.execute(delete(BomLine).where(BomLine.bom_id.in_(chunk))).rowcount or 0
        db.execute(delete(AuditLog).where(AuditLog.entity == "bom", AuditLog.entity_id.in_(chunk)))
        db.execute(delete(Bom).where(Bom.id.in_(chunk)))
    db.commit()
    return len(ids), lines


def _echo_plan(plan: Plan, echo=print) -> None:
    echo(f"Dự kiến nạp {len(plan.boms)} bản, {sum(len(b['lines']) for b in plan.boms)} dòng; đã nạp từ trước {plan.already}.")
    echo(f"Bỏ {len(plan.skipped)} mã: " + "; ".join(f"{c} ({why})" for c, why in plan.skipped[:20]))
    for code, role, why in plan.dropped_lines:
        echo(f"  bỏ dòng: {code} vai {role}: {why}")


def _guard_and_backup(args) -> int:
    """Kiểm đích GHI bằng bộ chặn của bộ nạp P7 rồi sao lưu bắt buộc. Trả id tài khoản nạp liệu."""
    from app.core.database import SessionLocal
    from app.modules.production_data_loader.backup_gate import ensure_backup
    from app.modules.production_data_loader.loader_account import ensure_loader_user
    from app.modules.production_data_loader.target_guard import check_output_dir, decide_write_target, read_connection_facts

    with SessionLocal() as db:
        facts = read_connection_facts(db)
        mode = decide_write_target(facts, allow_local=args.cho_ghi_local, confirm_db=args.xac_nhan_db, confirm_machine=args.xac_nhan_may)
        if mode == "local":
            out = check_output_dir(args.thu_muc_sao_luu)
            import os
            os.makedirs(out, exist_ok=True)
            print("Đã sao lưu:", ensure_backup(out, facts.database, args.da_sao_luu))
        return ensure_loader_user(db)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dry-run", action="store_true", help="chỉ in số liệu dự kiến, không ghi")
    ap.add_argument("--xoa-lo", action="store_true", help="xóa các bản đã nạp bởi script này")
    ap.add_argument("--cho-ghi-local", action="store_true")
    ap.add_argument("--xac-nhan-db", default="")
    ap.add_argument("--xac-nhan-may", default="")
    ap.add_argument("--thu-muc-sao-luu", default="/tmp/p8-sao-luu", help="thư mục sao lưu (ngoài repo, ngoài /app và /repo)")
    ap.add_argument("--da-sao-luu", default=None, help="tệp sao lưu có sẵn (mới hơn 24 giờ) thay vì tự mysqldump")
    args = ap.parse_args(argv)
    from app.core.database import SessionLocal
    from app.modules.production_data_loader.source_rows import SourceError

    if args.dry_run and not args.xoa_lo:
        with SessionLocal() as db:
            _echo_plan(build_plan(db))
        return 0
    try:
        user_id = _guard_and_backup(args)
    except SourceError as exc:
        print(exc)
        return 2
    with SessionLocal() as db:
        if args.xoa_lo:
            boms, lines = delete_loaded(db)
            print(f"Đã xóa {boms} bản, {lines} dòng.")
            return 0
        plan = build_plan(db)
        _echo_plan(plan)
        done = apply_plan(db, plan, user_id)
        print(f"Đã nạp {done} bản; tổng bản nhãn nạp thử: {db.scalar(select(func.count(Bom.id)).where(Bom.code.like(CODE_PREFIX + '%')))}")
        _echo_plan(Plan(skipped=plan.skipped))
    return 0


if __name__ == "__main__":
    sys.exit(main())
