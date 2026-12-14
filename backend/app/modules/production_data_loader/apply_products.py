"""Ghi bước 5, 6 (duoc-CR-822, phase 02 mục 3, 4): mã qua `create_product` / `update_product`, rồi trạng thái mã.

Mã mới: tạo. Mã đã có: khóa dòng, ĐỌC LẠI, chỉ điền ô còn TRỐNG lúc ghi (không đè sửa tay). Trạng thái chỉ đổi khi mã còn ở mặc định
(1, 0): đã có người đổi thì giữ. Tên trên DB là ô lỗi công thức / chữ giữ chỗ (nạp cũ) coi như trống.
"""
from sqlalchemy import select

from app.core.audit import record
from app.modules.product.model import Product
from app.modules.product.schema import ProductCreate, ProductStatusChange, ProductUpdate
from app.modules.product.service import create_product, update_product
from app.modules.product.status_controller import apply_status_change

from .applier_core import Runner
from .db_snapshot import DbSnapshot
from .planner_products import Candidate
from .planner_products_db import _blank_name

DEFAULT_STATUS = (1, 0)


def _fills(obj: Product, cand: Candidate, brand_ids: dict[str, int]) -> dict:
    """Ô còn trống của `obj` (đã khóa, đọc lại) mà nguồn có giá trị."""
    values, out = cand.values, {}
    if values.get("name") and _blank_name(obj.name):
        out["name"] = values["name"]
    for fname in ("stock_unit_id", "item_group_id"):
        if values.get(fname) and not getattr(obj, fname):
            out[fname] = values[fname]
    if values.get("trade_name") and not (obj.trade_name or "").strip():     # cùng nghĩa ô trống với tên: chỉ có khoảng trắng cũng là trống
        out["trade_name"] = values["trade_name"]
    if cand.brand_code and not obj.brand_id and brand_ids.get(cand.brand_code):
        out["brand_id"] = brand_ids[cand.brand_code]
    if values.get("item_role") and not obj.item_role:
        out["item_role"] = values["item_role"]
    return out


def _create_args(cand: Candidate, brand_ids: dict[str, int]) -> dict:
    v = cand.values
    args = {"code": cand.code, "name": v["name"]}
    for fname in ("stock_unit_id", "item_group_id", "trade_name", "design_note"):
        if v.get(fname):
            args[fname] = v[fname]
    if v.get("item_role"):
        args["item_role"] = v["item_role"]
    if cand.brand_code and brand_ids.get(cand.brand_code):
        args["brand_id"] = brand_ids[cand.brand_code]
    return args


def apply_products(runner: Runner, cands: dict[str, Candidate], snapshot: DbSnapshot, brand_ids: dict[str, int],
                   user_id: int) -> dict[str, int]:
    """Tạo / điền từng mã. Trả {khóa mã: id} của mọi mã có mặt sau bước này (mới hoặc đã có)."""
    ids: dict[str, int] = {}
    for cand in cands.values():
        def work(db, cand=cand):
            known = snapshot.products.get(cand.key)
            query = select(Product).where(Product.id == known["id"] if known else Product.code == cand.code)
            obj = db.execute(query.with_for_update().execution_options(populate_existing=True)).scalars().first()
            if obj is None:
                created = create_product(db, ProductCreate(**_create_args(cand, brand_ids)), user_id)
                ids[cand.key] = created.id
                runner.entities[("tab_product", "ADD")] += 1
                return "added"
            ids[cand.key] = obj.id
            fills = _fills(obj, cand, brand_ids)
            if not fills:
                db.rollback()
                return "skipped"
            update_product(db, obj.id, ProductUpdate(**fills), user_id)
            runner.entities[("tab_product", "UPDATE")] += 1
            return "updated"

        runner.run("product", cand.role, cand.row_no, cand.code, work)
    return ids


def apply_statuses(runner: Runner, cands: dict[str, Candidate], product_ids: dict[str, int], batch_id: int, user_id: int) -> None:
    """Đổi trạng thái mã khi nguồn khác mặc định VÀ mã còn ở mặc định lúc ghi. Chuyển xấu hơn mang ghi chú bắt buộc."""
    note = f"Nạp từ nguồn, lô {batch_id}"
    for cand in cands.values():
        pair = (cand.values.get("biz_status", 1), cand.values.get("design_status", 0))
        pid = product_ids.get(cand.key)
        if pair == DEFAULT_STATUS or pid is None:
            continue

        def work(db, pid=pid, pair=pair):
            obj = db.execute(select(Product).where(Product.id == pid).with_for_update().execution_options(populate_existing=True)
                             ).scalars().first()
            if obj is None or (obj.biz_status, obj.design_status) != DEFAULT_STATUS:
                db.rollback()
                return "skipped"
            lines = apply_status_change(obj, ProductStatusChange(biz_status=pair[0], design_status=pair[1], note=note))
            if not lines:
                db.rollback()
                return "skipped"
            obj.updated_by = user_id
            db.commit()
            record(db, user_id, "product", pid, "product_status", "; ".join(lines) + f". Ghi chú: {note}")
            runner.entities[("product_status", "UPDATE")] += 1
            return "updated"

        runner.run("product_status", cand.role, cand.row_no, cand.code, work)
