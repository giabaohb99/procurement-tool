"""Ghi bước 7, 8 (duoc-CR-822, phase 02 mục 3): gắn tên pháp lý cho mã và giá trị tính chất (kèm nhãn lựa chọn mới).

Gắn tên: lô tối đa 200 mã một tên, chỉ mã còn TRỐNG tên lúc ghi (mã đã gắn tên khác giữ nguyên, L02 đã ở kế hoạch).
Tính chất: chỉ tính chất mã chưa có giá trị lúc ghi (đọc lại dưới khóa dòng mã); nhãn lựa chọn lạ tạo bằng `add_option`.
"""
from collections import defaultdict

from sqlalchemy import select

from app.modules.catalog.name_key import normalize_name_key
from app.modules.legal_name.product_link_service import link_products
from app.modules.product.model import Product
from app.modules.product_attribute.model import Attribute, AttributeOption, AttributeValue
from app.modules.product_attribute.option_service import add_option
from app.modules.product_attribute.schema import AttributeOptionCreate, AttributeValueInput
from app.modules.product_attribute.value_service import save_product_values

from .applier_core import Runner
from .plan_model import Plan
from .planner_attributes import extract
from .planner_products import Candidate

LINK_BATCH = 200


def apply_links(runner: Runner, cands: dict[str, Candidate], product_ids: dict[str, int], name_ids: dict[str, list[int]], user_id: int) -> None:
    """`name_ids`: {khóa tên: các pháp lý cùng tên} của MỌI tên có mặt (mới nạp lẫn đã có sẵn); mã gắn đủ mọi pháp lý cùng tên."""
    by_name: dict[tuple[int, ...], list[int]] = defaultdict(list)
    for cand in cands.values():
        ids = tuple(name_ids.get(cand.legal_key, ())) if cand.legal_key else ()
        if ids and cand.key in product_ids:
            by_name[ids].append(product_ids[cand.key])
    for ids, pids in sorted(by_name.items()):
        for start in range(0, len(pids), LINK_BATCH):
            chunk = pids[start:start + LINK_BATCH]

            def work(db, chunk=chunk, ids=ids):
                products = list(db.execute(select(Product).where(Product.id.in_(chunk), Product.legal_name_id.is_(None)).order_by(Product.id)
                                           .with_for_update().execution_options(populate_existing=True)).scalars())
                if not products:
                    db.rollback()
                    return "skipped"
                results = [link_products(db, products, len(products), name_id, user_id) for name_id in ids]
                runner.entities[("product_legal_link", "ADD")] += results[0]["changed"]      # đếm theo MÃ, khớp kế hoạch
                return "updated"

            runner.run("legal_link", "master_list", 0, "", work)


def attribute_items(cand: Candidate) -> list[tuple[str, str, object]]:
    """Giá trị tính chất của một mã gộp từ mọi dòng nguồn của nó; mỗi tính chất lấy giá trị đầu tiên (luật của bộ lập kế hoạch)."""
    scratch, done, out = Plan(), set(), []
    for row in cand.rows:
        for attr_code, kind, payload in extract(scratch, row, cand.code):
            if attr_code not in done:
                done.add(attr_code)
                out.append((attr_code, kind, payload))
    return out


def _attribute_ids(db) -> dict[str, tuple[int, int]]:
    return {code: (aid, dtype) for aid, code, dtype in db.execute(select(Attribute.id, Attribute.code, Attribute.data_type))}


def _option_ids(db) -> dict[tuple[int, str], int]:
    return {(aid, key): oid for oid, aid, key in db.execute(select(AttributeOption.id, AttributeOption.attribute_id, AttributeOption.label_key))}


def apply_options(runner: Runner, items: dict[str, list], session_factory, user_id: int) -> None:
    """Tạo nhãn lựa chọn còn thiếu (mỗi nhãn một giao dịch)."""
    with session_factory() as db:
        attrs, have = _attribute_ids(db), _option_ids(db)
    wanted: dict[tuple[str, str], str] = {}
    for rows in items.values():
        for attr_code, kind, payload in rows:
            if kind == "opt" and attr_code in attrs:
                wanted.setdefault((attr_code, normalize_name_key(str(payload))), str(payload))
    for (attr_code, key), label in sorted(wanted.items()):
        if (attrs[attr_code][0], key) in have:
            continue

        def work(db, aid=attrs[attr_code][0], key=key, label=label):
            if (aid, key) in _option_ids(db):
                return "skipped"
            add_option(db, aid, AttributeOptionCreate(label=label), user_id)
            runner.entities[("tab_attribute_option", "ADD")] += 1
            return "added"

        runner.run("attribute_option", "", 0, attr_code, work)


def apply_values(runner: Runner, cands: dict[str, Candidate], items: dict[str, list], product_ids: dict[str, int], session_factory,
                 user_id: int) -> None:
    with session_factory() as db:
        attrs, options = _attribute_ids(db), _option_ids(db)
    for cand in cands.values():
        pid, rows = product_ids.get(cand.key), items.get(cand.key, [])
        if pid is None or not rows:
            continue

        def work(db, pid=pid, rows=rows):
            product = db.execute(select(Product).where(Product.id == pid).with_for_update().execution_options(populate_existing=True)
                                 ).scalars().first()
            if product is None:
                db.rollback()
                return "skipped"
            have = set(db.execute(select(AttributeValue.attribute_id).where(AttributeValue.source_type == 1,
                                                                             AttributeValue.source_id == pid)).scalars())
            inputs = []
            for attr_code, kind, payload in rows:
                if attr_code not in attrs or attrs[attr_code][0] in have:
                    continue
                aid = attrs[attr_code][0]
                if kind == "num":
                    inputs.append(AttributeValueInput(attribute_id=aid, value=float(payload)))     # type: ignore[arg-type]
                else:
                    option_id = options.get((aid, normalize_name_key(str(payload))))
                    if option_id:
                        inputs.append(AttributeValueInput(attribute_id=aid, option_id=option_id))
            if not inputs:
                db.rollback()
                return "skipped"
            result = save_product_values(db, product, inputs, user_id)
            runner.entities[("tab_attribute_value", "ADD")] += result["added"]
            return "updated"

        runner.run("attribute_value", cand.role, cand.row_no, cand.code, work)
