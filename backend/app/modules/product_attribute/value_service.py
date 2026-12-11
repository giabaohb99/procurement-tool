"""Lưu giá trị tính chất của một mã theo PHẦN CHÊNH (duoc-CR-811, tệp 01 mục 4.6, 8 luật 18 và 19, plan P2 phase-01 mục 3.4).

Một lần gọi = một giao dịch: khóa dòng mã (`SELECT ... FOR UPDATE`), đọc các dòng giá trị CŨNG bằng khóa (MySQL repeatable-read: một
`SELECT` thường sau khi đã đọc phiên người dùng sẽ thấy ảnh cũ nên hai luồng cùng lưu ra hai dòng), so với thân rồi thêm / sửa /
xóa. Luật theo kiểu:

  * Chữ: `value_text`. Số: đổi về đơn vị gốc (`unit_conversion`), nhớ đơn vị người nhập. Có / không: dòng 1 hoặc 0.
  * Chọn một: lựa chọn phải thuộc đúng tính chất và còn dùng; có dòng cũ thì `UPDATE value_option_id` TẠI CHỖ (khóa duy nhất
    có `value_option_id` nên DB không tự giữ "một dòng mỗi tính chất", chỉ khóa dòng mã giữ được).
  * Tính chất ngưng: chỉ được xóa giá trị, không đặt mới. Tối đa 60 tính chất có giá trị mỗi mã, đếm SAU khi áp phần chênh.
  * Lưu mà không đổi gì thì không ghi nhật ký; có đổi thì ghi đúng MỘT dòng `product_attribute` ở cấp mã.
"""
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.audit import record
from app.core.crud import commit_or_conflict
from app.core.product_codes import MAX_ATTRIBUTES_PER_PRODUCT, AttributeDataType, AttributeSourceType
from app.modules.catalog.model import Unit
from app.modules.product.model import Product

from .model import Attribute, AttributeOption, AttributeValue
from .schema import AttributeValueInput
from .unit_conversion import to_base_value, to_decimal

ENTITY = "product"
SOURCE = int(AttributeSourceType.PRODUCT)


def _load_context(db: Session, product_id: int, items: list[AttributeValueInput]):
    """Khóa dòng mã rồi nạp MỘT lần: tính chất, lựa chọn, đơn vị, các dòng giá trị hiện có (khóa)."""
    if db.query(Product.id).filter(Product.id == product_id).with_for_update().first() is None:
        db.rollback()                         # mã vừa bị xóa giữa lúc đọc và lúc khóa: không chèn giá trị mồ côi
        raise HTTPException(404, "Không tìm thấy sản phẩm")
    attrs = {a.id: a for a in db.query(Attribute).filter(Attribute.id.in_([i.attribute_id for i in items]))}
    missing = sorted({i.attribute_id for i in items} - set(attrs))
    if missing:
        raise HTTPException(400, f"Không tìm thấy tính chất số {missing[0]}")
    rows: dict[int, list[AttributeValue]] = {}
    for r in (db.query(AttributeValue).filter(AttributeValue.source_type == SOURCE, AttributeValue.source_id == product_id)
              .order_by(AttributeValue.id).with_for_update()):
        rows.setdefault(r.attribute_id, []).append(r)
    opt_ids = [i.option_id for i in items if i.option_id is not None]
    options = {o.id: o for o in db.query(AttributeOption).filter(AttributeOption.id.in_(opt_ids))} if opt_ids else {}
    unit_ids = {i.unit_id for i in items if i.unit_id} | {a.unit_id for a in attrs.values() if a.unit_id}
    units = {u.id: u for u in db.query(Unit).filter(Unit.id.in_(unit_ids))} if unit_ids else {}
    return attrs, rows, options, units


def _target(attr: Attribute, item: AttributeValueInput, options: dict, units: dict) -> dict:
    """Cột đích của dòng giá trị theo kiểu; mọi luật kiểu / đơn vị / lựa chọn nằm ở đây (400)."""
    kind, v = attr.data_type, item.value
    if kind != AttributeDataType.NUMBER and item.unit_id is not None:
        raise HTTPException(400, f"Tính chất \"{attr.name}\" không có đơn vị")
    if kind == AttributeDataType.CHOICE:
        opt = options.get(item.option_id) if item.option_id is not None else None
        if item.option_id is None or v is not None:
            raise HTTPException(400, f"Tính chất \"{attr.name}\" là kiểu chọn một: gửi option_id")
        if opt is None or opt.attribute_id != attr.id:
            raise HTTPException(400, f"Lựa chọn không thuộc tính chất \"{attr.name}\"")
        #  Lựa chọn đã ngưng KHÔNG chặn ở đây mà ở `_plan`, SAU khi biết giá trị có đổi không (rà mã N2).
        return {"value_option_id": opt.id, "value_text": "", "value_num": None, "value_unit_id": None}
    if item.option_id is not None:
        raise HTTPException(400, f"Tính chất \"{attr.name}\" không phải kiểu chọn một")
    if kind == AttributeDataType.TEXT:
        if not isinstance(v, str):
            raise HTTPException(400, f"Tính chất \"{attr.name}\" là kiểu chữ")
        return {"value_option_id": 0, "value_text": v, "value_num": None, "value_unit_id": None}
    if kind == AttributeDataType.BOOLEAN:
        if not isinstance(v, bool):
            raise HTTPException(400, f"Tính chất \"{attr.name}\" là kiểu có / không: gửi true hoặc false")
        return {"value_option_id": 0, "value_text": "", "value_num": Decimal(int(v)), "value_unit_id": None}
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise HTTPException(400, f"Tính chất \"{attr.name}\" là kiểu số")
    base = units.get(attr.unit_id) if attr.unit_id else None
    if base is None and item.unit_id is not None:
        raise HTTPException(400, f"Tính chất \"{attr.name}\" là số đếm, không có đơn vị")
    given = units.get(item.unit_id or attr.unit_id) if base is not None else None
    if base is not None and given is None:
        raise HTTPException(400, "Không tìm thấy đơn vị")
    stored = to_base_value(v, given, base, attr.name)
    return {"value_option_id": 0, "value_text": "", "value_num": stored, "value_unit_id": given.id if given else None}


def _same(row: AttributeValue, target: dict) -> bool:
    num = None if row.value_num is None else to_decimal(row.value_num)
    return (row.value_option_id == target["value_option_id"] and (row.value_text or "") == target["value_text"]
            and num == target["value_num"] and row.value_unit_id == target["value_unit_id"])


def _is_clear(item: AttributeValueInput) -> bool:
    return item.clear or (item.value is None and item.option_id is None)


def _plan(items, attrs, rows, options, units):
    """Phần chênh: (thêm, sửa, xóa, tên đổi). Chưa đụng phiên nên lỗi 400 nào cũng không để lại gì."""
    add, edit, drop = [], [], []
    for item in items:
        attr, have = attrs[item.attribute_id], rows.get(item.attribute_id, [])
        if _is_clear(item):
            drop += [(attr, r) for r in have]
            continue
        target = _target(attr, item, options, units)
        keep = next((r for r in have if r.value_option_id == target["value_option_id"]), have[0] if have else None)
        #  Rà mã N2 (duoc-CR-811): gửi LẠI đúng giá trị đang có thì bỏ qua, kể cả khi tính chất / lựa chọn đã ngưng —
        #  ngưng lựa chọn thừa là thao tác thường (mục 15), biểu mẫu gửi cả bộ ô không được vì thế mà không lưu nổi mã.
        if keep is not None and len(have) == 1 and _same(keep, target):
            continue
        if not attr.is_active:
            raise HTTPException(400, f"Tính chất \"{attr.name}\" đã ngưng dùng, chỉ xóa được giá trị")
        opt = options.get(target["value_option_id"]) if target["value_option_id"] else None
        if opt is not None and not opt.is_active:
            raise HTTPException(400, f"Lựa chọn \"{opt.label}\" đã ngưng dùng")
        drop += [(attr, r) for r in have if r is not keep]      # dòng thừa của dữ liệu cũ: giữ đúng một
        if keep is None:
            add.append((attr, target))
        elif not _same(keep, target):
            edit.append((attr, keep, target))
    return add, edit, drop


def save_product_values(db: Session, product: Product, items: list[AttributeValueInput], user_id: int) -> dict:
    """Áp phần chênh lên giá trị của `product`, commit, ghi nhật ký. Trả `{added, updated, removed}`."""
    attrs, rows, options, units = _load_context(db, product.id, items)
    add, edit, drop = _plan(items, attrs, rows, options, units)
    cleared = {i.attribute_id for i in items if _is_clear(i)}
    final = (set(rows) - cleared) | {a.id for a, _ in add}
    if add and len(final) > MAX_ATTRIBUTES_PER_PRODUCT:
        raise HTTPException(400, f"Mỗi mã tối đa {MAX_ATTRIBUTES_PER_PRODUCT} tính chất có giá trị (sau khi lưu sẽ là {len(final)})")
    for attr, target in add:
        db.add(AttributeValue(source_type=SOURCE, source_id=product.id, attribute_id=attr.id, created_by=user_id,
                              updated_by=user_id, **target))
    for _, row, target in edit:
        for col, val in target.items():
            setattr(row, col, val)
        row.updated_by = user_id
    for _, row in drop:
        db.delete(row)
    if not (add or edit or drop):
        db.rollback()                         # nhả khóa dòng mã
        return {"added": 0, "updated": 0, "removed": 0}
    # Soạn câu nhật ký và số đếm TRƯỚC khi commit: sau commit mọi dòng bị hết hạn, đọc `.name` là một truy vấn mỗi tính chất.
    parts = [f"{label}: " + ", ".join(sorted({p[0].name for p in group})) for label, group in (("thêm", add), ("sửa", edit), ("xóa", drop)) if group]
    result = {"added": len(add), "updated": len(edit), "removed": len({r.id for _, r in drop})}
    product_code = product.code
    commit_or_conflict(db, "Mã vừa được người khác sửa tính chất, hãy mở lại rồi lưu")
    record(db, user_id, ENTITY, product.id, "product_attribute", "Tính chất " + "; ".join(parts), doc_code=product_code)
    return result
