"""Kiểm vòng lặp và trần 10 tầng của định mức, XÉT THEO MÃ (duoc-CR-814, luật 7, plan quyết 6, 7).

`check_bom_graph(db, product_id, lock=True)` ném 400 khi có vòng hoặc chuỗi quá 10 tầng.

Cạnh: mã P chứa mã C khi có dòng `component_id = C` thuộc một bản của P CHƯA hết hiệu lực (1, 2, 3: mọi nơi làm, cả nháp). Ghim
`component_bom_id` không đổi cạnh nên không kiểm riêng. Duyệt TỪNG TẦNG bằng Python, mỗi tầng một truy vấn `IN` (KHÔNG
`WITH RECURSIVE ... UNION`: bản đó quét cả dữ liệu, đo 13,9 giây ở một báo cáo khác). Tập của từng tầng tính riêng, KHÔNG bỏ mã đã
gặp ở tầng trước, nên số tầng là chuỗi DÀI NHẤT. Tối đa 11 truy vấn xuống + 11 truy vấn lên.

Trần: số tầng xuống dài nhất + số tầng lên dài nhất không quá `MAX_LEVELS` (10). `lock=True` thì mọi câu là `FOR SHARE`
(`with_for_update(read=True)`): phiên đã đọc dữ liệu từ bước xác thực nên ảnh chụp repeatable-read cũ sẽ không thấy dòng người
khác vừa commit. Chế độ đo chỉ đọc gọi `lock=False`.
"""
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import bom_codes as bc
from app.modules.product.model import Product

from .model import Bom, BomLine

MAX_LEVELS = 10
_CHAIN_SHOWN = 12   # số mã tối đa nêu trong câu lỗi


def _edges_down(db: Session, product_ids: list[int], lock: bool) -> list[tuple[int, int]]:
    stmt = (select(Bom.product_id, BomLine.component_id).distinct()
            .join(BomLine, BomLine.bom_id == Bom.id)
            .where(Bom.product_id.in_(product_ids), Bom.status.in_(bc.NOT_RETIRED), BomLine.component_id.is_not(None)))
    if lock:
        stmt = stmt.with_for_update(read=True)
    return [(int(a), int(b)) for a, b in db.execute(stmt)]


def _edges_up(db: Session, product_ids: list[int], lock: bool) -> list[tuple[int, int]]:
    """(mã dùng, mã được dùng) theo `component_id IN (...)`."""
    stmt = (select(Bom.product_id, BomLine.component_id).distinct()
            .join(BomLine, BomLine.bom_id == Bom.id)
            .where(BomLine.component_id.in_(product_ids), Bom.status.in_(bc.NOT_RETIRED)))
    if lock:
        stmt = stmt.with_for_update(read=True)
    return [(int(a), int(b)) for a, b in db.execute(stmt)]


def _codes(db: Session, ids: list[int]) -> list[str]:
    rows = dict(db.execute(select(Product.id, Product.code).where(Product.id.in_(set(ids)))).all())
    shown = [str(rows.get(i, i)) for i in ids[:_CHAIN_SHOWN]]
    return shown + (["..."] if len(ids) > _CHAIN_SHOWN else [])


def _walk(db: Session, start: int, step, lock: bool, stop_on_start: bool):
    """Duyệt từng tầng. Trả (số tầng khác rỗng, chuỗi mã tới tầng cuối đã đi, gặp lại mã đầu?).

    `step(ids)` trả các cặp (mã đang xét, mã kế tiếp). Mỗi mã kế tiếp giữ MỘT mã cha cho lần gặp đầu ở tầng đó để dựng chuỗi.
    Dừng ở tầng thứ `MAX_LEVELS + 1` (chạm trần) để vòng không liên quan tới `start` cũng không chạy vô hạn.
    """
    level_ids = [start]
    parents: list[dict[int, int]] = []
    for depth in range(1, MAX_LEVELS + 2):
        nxt: dict[int, int] = {}
        for src, dst in step(level_ids):
            nxt.setdefault(dst, src)
        if not nxt:
            return depth - 1, None, False
        parents.append(nxt)
        level_ids = sorted(nxt)
        if stop_on_start and start in nxt:
            return depth, _chain(parents, start), True
    return MAX_LEVELS + 1, _chain(parents, level_ids[0]), False


def _chain(parents: list[dict[int, int]], tail: int) -> list[int]:
    """Chuỗi từ mã đầu tới `tail` (đi ngược bằng mã cha đã giữ)."""
    chain = [tail]
    for level in reversed(parents):
        chain.append(level[chain[-1]])
    chain.reverse()
    return chain


def check_bom_graph(db: Session, product_id: int, lock: bool = True, *, name_chain: bool = False) -> None:
    """Ném 400 khi lưu `product_id` tạo vòng lặp hoặc làm chuỗi định mức quá 10 tầng. Không ghi gì.

    `name_chain`: kể tên các mã trong chuỗi. Chuỗi đi qua định mức của mã khác nên chỉ bật khi người gọi xem được MỌI định mức (duoc-CR-933).
    """
    def tail(ids: list[int], lead: str) -> str:
        return lead + " -> ".join(_codes(db, ids)) if name_chain and ids else ""

    down, chain, cycled = _walk(db, product_id, lambda ids: _edges_down(db, ids, lock), lock, stop_on_start=True)
    if cycled:
        raise HTTPException(400, "Định mức bị vòng lặp, có thành phần lại chứa chính mã này ở tầng dưới" + tail(chain, ": "))
    if down > MAX_LEVELS:
        raise HTTPException(400, f"Chuỗi định mức quá {MAX_LEVELS} tầng, đã đi tới tầng {MAX_LEVELS + 1}" + tail(chain, ": "))
    up, up_chain, _ = _walk(db, product_id, lambda ids: [(b, a) for a, b in _edges_up(db, ids, lock)], lock, stop_on_start=False)
    if up > MAX_LEVELS or up + down > MAX_LEVELS:
        shown = up_chain[::-1] if up_chain else []
        raise HTTPException(400, f"Chuỗi định mức quá {MAX_LEVELS} tầng (lên {up} + xuống {down} tầng, qua mã đang lưu)"
                                 + tail(shown, ": "))
