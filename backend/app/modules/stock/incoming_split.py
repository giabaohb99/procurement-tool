"""Phần còn phải nhận của dòng ĐMH thuộc kho nào (Y5, Y6 biên bản `doc/erp/kho/kiem-thu/261221-ra-ma-lo-cum-a-b.md` mục 22).

Một dòng ĐMH có thể giao về nhiều kho: kho của lần giao trước, trống thì kho của dòng, cùng luật với màn Nhận hàng
(`receiving_service._effective_code`). Phần chưa lập lần giao tính về kho của dòng. Thẻ *ĐMH đang về*, bảng *Đơn mua hàng có mã này* và
*Cần đặt thêm* đều lấy số ở đây.
"""
from collections import defaultdict
from decimal import Decimal

from sqlalchemy import func

ZERO = Decimal("0")


def normalize_code(value) -> str:
    """Mã kho, mã hàng để so: bỏ dấu cách hai đầu và hoa thường, vì MySQL coi *kva* và *KVA* là một còn Python thì không."""
    return (value or "").strip().lower()


def normalized(column):
    """`normalize_code` ở phía SQL."""
    return func.lower(func.trim(column))


def split_remaining(remaining: Decimal, line_code: str, deliveries) -> dict[str, Decimal]:
    """Chia `remaining` theo kho. `deliveries`: (mã kho, số giao, số đã nhận) theo thứ tự lần giao.

    Tổng luôn đúng bằng `remaining`. Các lần giao hẹn nhiều hơn phần còn lại thì:
    - kho nhận vượt số giao (kể cả lần nhận ngoài kế hoạch, số giao 0): phần vượt trừ vào phần còn thiếu của lần giao khác cùng kho (Y10);
    - lần chưa nhận gì tính trước, rồi lần giao sau trước lần giao trước: lần nhận thiếu rồi lập lần mới sang kho khác thì phần còn lại
      thuộc kho của lần mới, kể cả khi kho đó đã nhận một ít (Y9).
    Phần không lần giao nào giữ thì về kho của dòng."""
    line = normalize_code(line_code)
    out: dict[str, Decimal] = defaultdict(lambda: ZERO)
    over: dict[str, Decimal] = defaultdict(lambda: ZERO)
    waiting = []
    for code, ship, received in deliveries:
        key = normalize_code(code) or line
        if received > ship:
            over[key] += received - ship
        elif ship > received:
            waiting.append([key, ship - received, received > 0])
    waiting.reverse()
    waiting.sort(key=lambda w: w[2])  # chưa nhận gì trước; trong mỗi nhóm lần giao sau trước
    for entry in waiting[::-1]:  # phần nhận vượt bù cho lần giao xếp cuối trước
        cut = min(entry[1], over[entry[0]])
        over[entry[0]] -= cut
        entry[1] -= cut
    left = remaining
    for key, qty, _ in waiting:
        take = min(left, qty)
        if take > 0:
            out[key] += take
            left -= take
    if left > 0:
        out[line] += left
    return dict(out)


def load_deliveries(db, item_ids) -> dict[int, list[tuple[str, Decimal, Decimal]]]:
    """Lần giao của các dòng ĐMH, theo thứ tự lần giao. `item_ids`: danh sách id hoặc câu truy vấn con."""
    from app.modules.purchase_order.model import PODelivery

    out: dict[int, list] = defaultdict(list)
    for item_id, code, ship, received in (
            db.query(PODelivery.po_item_id, PODelivery.warehouse_code, PODelivery.ship_qty, PODelivery.received_qty)
            .filter(PODelivery.po_item_id.in_(item_ids)).order_by(PODelivery.po_item_id, PODelivery.delivery_no, PODelivery.id)):
        out[item_id].append((code, Decimal(str(ship or 0)), Decimal(str(received or 0))))
    return out


def delivers_to(codes):
    """Điều kiện SQL: dòng ĐMH ghi một trong các kho `codes` (đã qua `normalize_code`), ở dòng hoặc ở lần giao."""
    from sqlalchemy import or_, select

    from app.modules.purchase_order.model import PODelivery, POItem

    return or_(normalized(POItem.warehouse_code).in_(codes),
               POItem.id.in_(select(PODelivery.po_item_id).where(normalized(PODelivery.warehouse_code).in_(codes))))
