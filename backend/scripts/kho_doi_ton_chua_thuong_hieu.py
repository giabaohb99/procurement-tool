# -*- coding: utf-8 -*-
"""Dời dòng tồn CHƯA CÓ THƯƠNG HIỆU về kho đích, thương hiệu DEGO (bao-CR-810, N3 kiểm thử lần 2, chủ dự án chốt 15/12/2026).

Dòng xét: hàng của mình (`owner_type` = 1), `brand_id` trống, số lượng khác 0.
- Mã bắt đầu bằng HH dời về kho vật lý `--kho-hh`; mã khác dời về kho vật lý `--kho-khac` (mã kho hoặc id, không viết cứng id).
- Kho con đến: kho con nhận mặc định theo phân loại hàng của mã ở kho vật lý đó (cùng luật nhận theo ĐMH,
  `warehouse_tree.default_receiving_sub`); không có thì kho con Dùng được đầu tiên. Dòng đã nằm ở kho vật lý đích thì giữ kho
  con, chỉ đổi thương hiệu.
- Thương hiệu đến: DEGO cho mọi mã (dữ liệu hiện là dữ liệu thử, sau đồng bộ lại tồn thật).
- Ghi bằng phiếu chuyển (kho đến + thương hiệu đến), mỗi nhóm (công ty, kho con đi, kho con đến) một phiếu, xác nhận qua hàm xác
  nhận chung `posting_service.post_stock_doc`; không sửa thẳng sổ hay tồn. Phiếu lỗi chặn thì lùi phiếu đó, in lý do, chạy tiếp.
- Khác kho vật lý thì đi hai bước như trên màn (phase-02 mục 5.4): máy xếp phiếu thành phiếu gửi vào kho con Đang vận chuyển,
  script xác nhận rồi nhận đủ số ngay vào kho con đến bằng đường *Nhận hàng* (`transit_receive_service.receive`), cùng một giao
  dịch; bước nhận lỗi thì lùi cả phiếu gửi. Cần có kho con của kho Đang vận chuyển (bản rà tích hợp 16/12/2026).

Mặc định CHẠY THỬ (chỉ in bảng); thêm `--apply` mới ghi. Chỉ chạy `--apply` ở DB local; DB dev / prod phải hỏi chủ dự án.

    docker compose exec -T api python scripts/kho_doi_ton_chua_thuong_hieu.py --kho-hh "Kho Dr. Xanh" --kho-khac "Dego Cần Thơ"
    docker compose exec -T api python scripts/kho_doi_ton_chua_thuong_hieu.py --kho-hh 15 --kho-khac 5 --apply
"""
import argparse
import sys
from dataclasses import dataclass
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.exc import OperationalError

sys.path.insert(0, "/app")

import app.core.all_models  # noqa: E402,F401
from app.core.stock_codes import StockDocType, StockOwner, SubWarehouseKind, WarehouseLevel, WarehouseType  # noqa: E402
from app.core.vn_time import vn_today  # noqa: E402
from app.modules.catalog.model import Warehouse  # noqa: E402
from app.modules.product.model import Product  # noqa: E402
from app.modules.stock.model import StockBalance, StockReason  # noqa: E402
from app.modules.stock.warehouse_tree import default_receiving_sub, derive_condition  # noqa: E402

HH_PREFIX = "HH"
NOTE = "Dời tồn chưa có thương hiệu về kho đích, thương hiệu DEGO (bao-CR-810, kiểm thử lần 2 N3)"


@dataclass
class Move:
    balance_id: int
    company_id: int
    product_id: int
    product_code: str
    from_id: int
    from_code: str
    to_id: int
    to_code: str
    qty: Decimal
    value: Decimal
    condition: int
    to_condition: int
    lot_id: int | None


def find_site(db, key: str) -> Warehouse:
    """Kho vật lý theo id (chuỗi số) hoặc theo mã kho."""
    key = (key or "").strip()
    query = db.query(Warehouse).filter(Warehouse.level == int(WarehouseLevel.SITE))
    site = query.filter(Warehouse.id == int(key)).first() if key.isdigit() else query.filter(Warehouse.code == key).first()
    if site is None:
        raise SystemExit(f"Không thấy kho vật lý '{key}' (truyền mã kho hoặc id của kho cấp 1)")
    return site


def target_site(product_code: str, hh_site: Warehouse, other_site: Warehouse) -> Warehouse:
    """Mã HH về kho HH; mã khác về kho còn lại."""
    return hh_site if (product_code or "").strip().upper().startswith(HH_PREFIX) else other_site


def plan_moves(db, hh_site: Warehouse, other_site: Warehouse) -> tuple[list[Move], list[str]]:
    """Mọi dòng sẽ dời, và các dòng bỏ qua kèm lý do."""
    rows = (db.query(StockBalance, Product, Warehouse)
            .join(Product, Product.id == StockBalance.product_id)
            .join(Warehouse, Warehouse.id == StockBalance.warehouse_id)
            .filter(StockBalance.brand_id.is_(None), StockBalance.qty != 0,      # bảng chặn tồn âm: chỉ còn dòng dương
                    StockBalance.owner_type == int(StockOwner.OWN))
            .order_by(Product.code, StockBalance.id).all())
    moves, skipped = [], []
    subs: dict[tuple[int, int | None], Warehouse | None] = {}
    parents: dict[int, Warehouse | None] = {}
    for bal, product, source in rows:
        code = product.code or bal.product_code
        if source.parent_id not in parents:
            parents[source.parent_id] = db.get(Warehouse, source.parent_id) if source.parent_id else None
        parent = parents[source.parent_id]
        if parent is not None and int(parent.warehouse_type or 0) in (int(WarehouseType.TRANSIT), int(WarehouseType.PORT)):
            skipped.append(f"{code} ở {source.code}: hàng đang đi đường hoặc nằm ở cảng, nhận về kho rồi mới đổi thương hiệu")
            continue
        if int(source.sub_kind or 0) == int(SubWarehouseKind.SCRAP):
            skipped.append(f"{code} ở {source.code}: hàng chờ hủy, không dời")
            continue
        site = target_site(code, hh_site, other_site)
        if source.parent_id == site.id:
            target = source                                  # đã ở kho vật lý đích: chỉ đổi thương hiệu
        else:
            key = (site.id, product.item_group_id)
            if key not in subs:
                subs[key] = default_receiving_sub(db, site.id, product.item_group_id)
            target = subs[key]
        if target is None:
            skipped.append(f"{code} ở {source.code}: kho {site.code} không có kho con Dùng được")
            continue
        to_condition = derive_condition(int(target.sub_kind or 0), int(bal.condition)) or int(bal.condition)
        moves.append(Move(bal.id, int(bal.company_id), product.id, code, source.id, source.code, target.id, target.code,
                          Decimal(bal.qty), Decimal(bal.value or 0), int(bal.condition), to_condition, bal.lot_id))
    return moves, skipped


def group_moves(moves: list[Move]) -> dict[tuple[int, int, int], list[Move]]:
    """Một phiếu cho mỗi (công ty, kho con đi, kho con đến)."""
    groups: dict[tuple[int, int, int], list[Move]] = {}
    for m in moves:
        groups.setdefault((m.company_id, m.from_id, m.to_id), []).append(m)
    return groups


def _receive_all(db, send, to_sub_id: int, actor_id: int):
    """Nhận đủ mọi dòng của phiếu gửi vừa xác nhận vào kho con đến; chưa commit. Gọi `receive_once` (không phải `receive`): bản
    thử lại của `receive` lùi giao dịch, mất luôn phiếu gửi chưa commit."""
    from app.modules.stock import transit_receive_service
    from app.modules.stock.model import StockDocLine
    from app.modules.stock.schema import TransitReceiveIn

    lines = db.query(StockDocLine).filter(StockDocLine.doc_id == send.id).order_by(StockDocLine.line_no).all()
    data = TransitReceiveIn(to_sub_id=to_sub_id, note=NOTE,
                            lines=[{"line_id": ln.id, "usable_qty": Decimal(ln.qty)} for ln in lines])
    return transit_receive_service.receive_once(db, send.id, data, actor_id)


def _create_and_post(db, payload: dict, actor_id: int):
    """Lập phiếu nháp rồi xác nhận; hai giao dịch cùng tạo một dòng tồn thì lập lại cả bước. Chưa commit."""
    from app.modules.stock import doc_service, posting_service

    for attempt in range(posting_service.RETRIES):
        doc = doc_service.create_doc(db, payload, actor_id)
        try:
            return posting_service.post_stock_doc(db, doc.id, actor_id, acknowledged=True, enforce_maker_checker=False,
                                                  retry=False)
        except posting_service.ConcurrentWrite:
            db.rollback()
            if attempt == posting_service.RETRIES - 1:
                raise
    raise AssertionError("không tới được")


def apply_moves(db, moves: list[Move], brand_id: int, actor_id: int) -> tuple[list[str], list[str]]:
    """Lập và xác nhận phiếu chuyển theo nhóm. Trả (số phiếu đã ghi, lỗi)."""
    from app.modules.stock import posting_service, transit_service
    from app.modules.stock.reason_seed import REASON_TRANSFER
    from app.modules.stock.schema import MAX_DOC_LINES

    reason_id = db.query(StockReason.id).filter(StockReason.code == REASON_TRANSFER).scalar()
    if not reason_id:
        raise SystemExit("Chưa có loại nhập xuất Chuyển kho; chạy seed loại nhập xuất")
    done, failed = [], []
    for (company_id, from_id, to_id), items in group_moves(moves).items():
        for start in range(0, len(items), MAX_DOC_LINES):
            chunk = items[start:start + MAX_DOC_LINES]
            payload = {"doc_type": int(StockDocType.TRANSFER), "company_id": company_id, "warehouse_id": from_id,
                       "to_warehouse_id": to_id, "reason_id": reason_id, "doc_date": vn_today(), "note": NOTE,
                       "lines": [{"product_id": m.product_id, "brand_id": None, "condition": m.condition, "lot_id": m.lot_id,
                                  "owner_type": int(StockOwner.OWN), "owner_id": 0, "qty": m.qty, "to_brand_id": brand_id,
                                  "to_condition": m.to_condition, "to_lot_id": m.lot_id} for m in chunk]}
            label = f"{chunk[0].from_code} -> {chunk[0].to_code} (công ty {company_id}, {len(chunk)} dòng)"
            try:
                result = _create_and_post(db, payload, actor_id)
            except (HTTPException, posting_service.ConcurrentWrite) as exc:
                db.rollback()
                failed.append(f"{label}: {getattr(exc, 'detail', None) or 'hai giao dịch ghi cùng lúc, chạy lại sau'}")
                continue
            if result.errors:
                db.rollback()
                failed.append(f"{label}: " + "; ".join(i.message for i in result.errors))
                continue
            numbers = [result.doc.doc_no or result.doc.code]
            if transit_service.is_send_doc(result.doc):
                try:
                    received = _receive_all(db, result.doc, chunk[0].to_id, actor_id)
                except (HTTPException, posting_service.ConcurrentWrite, OperationalError) as exc:
                    db.rollback()                     # lùi cả giao dịch: phiếu gửi cũng lùi theo
                    failed.append(f"{label}: nhận hàng lỗi: {getattr(exc, 'detail', None) or exc}")
                    continue
                if not received.posted:
                    db.rollback()
                    failed.append(f"{label}: nhận hàng lỗi: " + "; ".join(i.message for i in received.errors))
                    continue
                numbers += [d.doc_no or d.code for d in received.docs]
            db.commit()
            done.append(f"{label}: phiếu {', '.join(numbers)}")
    return done, failed


def _fmt(value: Decimal) -> str:
    return f"{value:,.3f}".rstrip("0").rstrip(".")


def print_table(moves: list[Move]) -> None:
    print(f"{'Mã':<14} {'Kho đi':<16} {'Kho đến':<16} {'Số lượng':>14} {'Giá trị':>18}")
    for m in moves:
        print(f"{m.product_code:<14} {m.from_code:<16} {m.to_code:<16} {_fmt(m.qty):>14} {m.value:>18,.2f}")
    total = sum((m.value for m in moves), Decimal(0))
    print(f"Tổng: {len(moves)} dòng, {len(group_moves(moves))} phiếu, giá trị {total:,.2f}")


def run(db, hh_key: str, other_key: str, apply: bool, actor_id: int) -> int:
    from app.modules.stock.receipt_brand import find_default_brand_id

    brand_id = find_default_brand_id(db)
    if not brand_id:
        raise SystemExit("Danh mục thương hiệu chưa có DEGO")
    hh_site, other_site = find_site(db, hh_key), find_site(db, other_key)
    print(f"Kho mã HH: {hh_site.code} (id {hh_site.id}); kho mã khác: {other_site.code} (id {other_site.id}); "
          f"thương hiệu đến DEGO (id {brand_id})")
    moves, skipped = plan_moves(db, hh_site, other_site)
    print_table(moves)
    for line in skipped:
        print(f"BỎ QUA: {line}")
    if not apply:
        print("CHẠY THỬ: chưa ghi gì. Thêm --apply để ghi.")
        db.rollback()
        return 0
    done, failed = apply_moves(db, moves, brand_id, actor_id)
    for line in done:
        print(f"ĐÃ GHI: {line}")
    for line in failed:
        print(f"LỖI: {line}")
    return 1 if failed else 0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--kho-hh", required=True, help="kho vật lý nhận mã HH (mã kho hoặc id)")
    parser.add_argument("--kho-khac", required=True, help="kho vật lý nhận mã khác (mã kho hoặc id)")
    parser.add_argument("--actor", type=int, default=1, help="id tài khoản ghi phiếu (mặc định 1)")
    parser.add_argument("--apply", action="store_true", help="ghi thật; không có thì chỉ in")
    args = parser.parse_args()
    from app.core.database import SessionLocal

    db = SessionLocal()
    try:
        sys.exit(run(db, args.kho_hh, args.kho_khac, args.apply, args.actor))
    finally:
        db.close()


if __name__ == "__main__":
    main()
