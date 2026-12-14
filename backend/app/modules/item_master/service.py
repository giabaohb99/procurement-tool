"""Nghiệp vụ danh mục mã hàng sản xuất: gợi ý mã theo loại, kiểm mẫu mã, bộ thuộc tính của loại, giá trị thuộc tính, kiểm trùng.

Luật (mô tả ở `doc/erp/san-xuat/chuc-nang/13-cong-cu-qlsx-dot-dau.md` CN-SX-01, 02):
- Mã hàng không đổi, không tái dùng; loại mã chỉ gợi ý, người khai sửa được mã gợi ý nhưng **phải đúng mẫu của loại**.
- Kiểm trùng theo **bộ thuộc tính định danh** của loại mã, chặn ở tầng dịch vụ (lưu thuộc tính), không chỉ ở giao diện.
"""
import re
import unicodedata
from datetime import date
from decimal import Decimal, InvalidOperation

from fastapi import HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.item_master_codes import AttributeDataType, ItemCodeRule

from .model import Attribute, AttributeOption, CodeTypeAttribute, ItemCodeType, ProductAttribute


# ---------------------------------------------------------------- chữ

def fold(text: str | None) -> str:
    """Chữ thường, bỏ dấu, gộp khoảng trắng — để so trùng 'Trắng' = 'trang', 'PET ' = 'pet'."""
    s = unicodedata.normalize("NFD", (text or "").strip().lower()).replace("đ", "d")
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return " ".join(s.split())


# ---------------------------------------------------------------- loại mã, mẫu mã

def get_code_type(db: Session, type_id: int) -> ItemCodeType:
    obj = db.get(ItemCodeType, int(type_id or 0)) if type_id else None
    if not obj:
        raise HTTPException(404, "Không tìm thấy loại mã")
    return obj


def _hh_suffix(hh_code: str) -> str:
    """4 số cuối của mã hàng hóa: HH4995 → 4995; HH00035 → 0035. Không có số → chuỗi rỗng."""
    digits = re.sub(r"\D", "", (hh_code or "").split(".")[0])
    return digits[-4:].zfill(4) if digits else ""


def code_pattern(ct: ItemCodeType) -> re.Pattern | None:
    """Mẫu mã hợp lệ của loại; None = nhập tay, không ràng mẫu."""
    prefix = re.escape(ct.code)
    if ct.code_rule == ItemCodeRule.SEQUENCE:
        return re.compile(rf"^{prefix}\d{{{int(ct.number_width or 4)}}}$")
    if ct.code_rule == ItemCodeRule.HH_SUFFIX:
        return re.compile(rf"^{prefix}\d{{4}}(\.\d{{1,3}})?$")
    return None


def ensure_can_create(ct: ItemCodeType) -> None:
    """Loại mã còn được dùng để tạo mã MỚI không: đang dùng và chưa quá hạn `create_until` (tính theo ngày Việt Nam).

    Chỉ chặn tạo mới — gắn loại cho mã cũ, sửa mã cũ, chứng từ cũ không bị ảnh hưởng (câu 12, BTPM tới 31/12/2026).
    """
    from app.core.vn_time import vn_today

    if not ct.is_active:
        raise HTTPException(400, f"Loại mã {ct.code} đã ngưng dùng, không tạo mã mới được")
    if ct.create_until and vn_today() > ct.create_until:
        raise HTTPException(400, f"Loại mã {ct.code} chỉ tạo mã mới tới hết ngày {ct.create_until:%d/%m/%Y}")


def suggest_code(db: Session, ct: ItemCodeType, hh_code: str = "") -> str:
    """Mã gợi ý kế tiếp. Chỉ là gợi ý, không giữ chỗ: lúc lưu vẫn chặn trùng bằng ràng buộc duy nhất của `tab_product.code`.

    Từ 30/11/2026 (câu 2) mã chốt là mã Kế toán tạo trên MISA; gợi ý ở đây để người khai và Kế toán tham khảo đúng quy tắc.
    """
    from app.modules.product.model import Product

    ensure_can_create(ct)
    if ct.code_rule == ItemCodeRule.MANUAL:
        return ""
    taken = {c for (c,) in db.query(Product.code).filter(Product.code.like(f"{ct.code}%")).all()}
    if ct.code_rule == ItemCodeRule.HH_SUFFIX:
        suffix = _hh_suffix(hh_code)
        if not suffix:
            raise HTTPException(400, f"Loại mã {ct.code} sinh mã theo 4 số cuối mã hàng hóa: nhập mã HH trước")
        base = f"{ct.code}{suffix}"
        if base not in taken:
            return base
        n = 1
        while f"{base}.{n}" in taken:
            n += 1
        return f"{base}.{n}"
    width = int(ct.number_width or 4)
    pat = re.compile(rf"^{re.escape(ct.code)}(\d{{{width}}})$")
    numbers = [int(m.group(1)) for c in taken if (m := pat.match(c))]
    return f"{ct.code}{str((max(numbers) if numbers else 0) + 1).zfill(width)}"


def check_code_matches_type(db: Session, code: str, code_type_id: int, *, creating: bool) -> ItemCodeType | None:
    """Mã phải mang đúng tiền tố của loại; lúc TẠO MỚI còn phải đúng cả mẫu số (mã cũ gắn loại sau thì chỉ xét tiền tố)."""
    if not code_type_id:
        return None
    ct = get_code_type(db, code_type_id)
    if creating:
        ensure_can_create(ct)
    if not code.startswith(ct.code):
        raise HTTPException(400, f"Mã {code} không đúng tiền tố {ct.code} của loại mã {ct.name}")
    pat = code_pattern(ct)
    if creating and pat is not None and not pat.match(code):
        hint = ("tiền tố + 4 số cuối mã HH (+ .1, .2 nếu trùng)" if ct.code_rule == ItemCodeRule.HH_SUFFIX
                else f"tiền tố + {ct.number_width} chữ số")
        raise HTTPException(400, f"Mã {code} không đúng mẫu của loại {ct.code}: {hint}")
    return ct


def code_type_map(db: Session, ids: set[int]) -> dict[int, ItemCodeType]:
    ids = {int(i) for i in ids if i}
    if not ids:
        return {}
    return {ct.id: ct for ct in db.query(ItemCodeType).filter(ItemCodeType.id.in_(ids)).all()}


def attach_code_types(db: Session, rows: list[dict]) -> list[dict]:
    """Gắn mã, tên, nhóm của loại mã vào các dòng sản phẩm — MỘT truy vấn cho cả trang."""
    types = code_type_map(db, {r.get("code_type_id") or 0 for r in rows})
    for r in rows:
        ct = types.get(r.get("code_type_id") or 0)
        r["code_type_code"] = ct.code if ct else ""
        r["code_type_name"] = ct.name if ct else ""
        r["item_kind"] = int(ct.item_kind) if ct else 0
    return rows


def count_products_by_type(db: Session, type_ids: list[int]) -> dict[int, int]:
    from app.modules.product.model import Product

    if not type_ids:
        return {}
    return dict(db.query(Product.code_type_id, func.count(Product.id))
                .filter(Product.code_type_id.in_(type_ids)).group_by(Product.code_type_id).all())


# ---------------------------------------------------------------- bộ thuộc tính của loại mã

def _options_by_attribute(db: Session, attribute_ids: list[int]) -> dict[int, list[AttributeOption]]:
    out: dict[int, list[AttributeOption]] = {}
    if not attribute_ids:
        return out
    rows = (db.query(AttributeOption).filter(AttributeOption.attribute_id.in_(attribute_ids))
            .order_by(AttributeOption.sort_order, AttributeOption.value).all())
    for o in rows:
        out.setdefault(o.attribute_id, []).append(o)
    return out


def list_type_attributes(db: Session, code_type_id: int, *, with_inactive_options: bool = False) -> list[dict]:
    """Ô thuộc tính của một loại mã theo thứ tự hiện trên form, kèm giá trị chọn của ô kiểu chọn."""
    links = (db.query(CodeTypeAttribute, Attribute)
             .join(Attribute, Attribute.id == CodeTypeAttribute.attribute_id)
             .filter(CodeTypeAttribute.code_type_id == code_type_id)
             .order_by(CodeTypeAttribute.sort_order, Attribute.sort_order, Attribute.id).all())
    return _attribute_dicts(db, links, with_inactive_options=with_inactive_options)


def _attribute_dicts(db: Session, links: list, *, with_inactive_options: bool = False) -> list[dict]:
    """Dựng ô thuộc tính từ các cặp (liên kết loại mã hoặc None, thuộc tính). Không có liên kết = thuộc tính RIÊNG của mã."""
    options = _options_by_attribute(db, [a.id for _, a in links])
    out = []
    for link, attr in links:
        opts = options.get(attr.id, [])
        out.append({
            "attribute_id": attr.id, "code": attr.code, "name": attr.name, "data_type": int(attr.data_type),
            "unit_label": attr.unit_label,
            "is_required": bool(link.is_required) if link else False,
            "is_identity": bool(link.is_identity) if link else False,
            "sort_order": link.sort_order if link else attr.sort_order, "is_active": bool(attr.is_active),
            "section": (link.section or "") if link else "",
            "is_extra": link is None,
            "options": [{"id": o.id, "value": o.value, "short_code": o.short_code, "is_active": bool(o.is_active)}
                        for o in opts if with_inactive_options or o.is_active],
        })
    return out


def list_extra_attributes(db: Session, attribute_ids) -> list[dict]:
    """Ô thuộc tính RIÊNG của một mã (kế hoạch 261207): thuộc tính trong từ điển nhưng không thuộc loại mã của mã đó.
    Không bắt buộc, không định danh — không tham gia kiểm trùng."""
    ids = sorted({int(i) for i in attribute_ids})
    if not ids:
        return []
    attrs = db.query(Attribute).filter(Attribute.id.in_(ids)).order_by(Attribute.sort_order, Attribute.name).all()
    return _attribute_dicts(db, [(None, a) for a in attrs])


def list_addable_attributes(db: Session, product) -> list[dict]:
    """Thuộc tính còn THÊM được vào trang của một mã: đang dùng, chưa thuộc loại mã, mã chưa có giá trị."""
    taken = {d["attribute_id"] for d in list_type_attributes(db, product.code_type_id)} if product.code_type_id else set()
    taken |= {aid for (aid,) in db.query(ProductAttribute.attribute_id).filter(ProductAttribute.product_id == product.id)}
    q = db.query(Attribute.id).filter(Attribute.is_active == True)  # noqa: E712
    if taken:
        q = q.filter(Attribute.id.notin_(taken))
    return list_extra_attributes(db, [aid for (aid,) in q.all()])


def set_type_attributes(db: Session, code_type_id: int, items: list) -> None:
    """Thay bộ thuộc tính của loại mã. Bỏ một thuộc tính khỏi loại KHÔNG xóa giá trị đã lưu trên mã hàng (chỉ thôi hiện)."""
    get_code_type(db, code_type_id)
    ids = [i.attribute_id for i in items]
    if len(ids) != len(set(ids)):
        raise HTTPException(400, "Một thuộc tính chỉ được khai một lần trong loại mã")
    found = {a for (a,) in db.query(Attribute.id).filter(Attribute.id.in_(ids)).all()} if ids else set()
    missing = set(ids) - found
    if missing:
        raise HTTPException(400, f"Không tìm thấy thuộc tính id {sorted(missing)}")
    current = {link.attribute_id: link for link in
               db.query(CodeTypeAttribute).filter(CodeTypeAttribute.code_type_id == code_type_id).all()}
    for it in items:
        link = current.pop(it.attribute_id, None) or CodeTypeAttribute(code_type_id=code_type_id, attribute_id=it.attribute_id)
        link.is_required, link.is_identity, link.sort_order = it.is_required, it.is_identity, it.sort_order
        link.section = (it.section or "").strip()
        db.add(link)
    for link in current.values():
        db.delete(link)


def set_attribute_options(db: Session, attribute_id: int, options: list) -> None:
    """Thay danh sách giá trị chọn. Giá trị đã có mã hàng dùng thì không xóa, chỉ chuyển sang ngưng dùng."""
    attr = db.get(Attribute, attribute_id)
    if not attr:
        raise HTTPException(404, "Không tìm thấy thuộc tính")
    if attr.data_type != AttributeDataType.SELECT:
        raise HTTPException(400, "Chỉ thuộc tính kiểu chọn mới có danh sách giá trị")
    folded = [fold(o.value) for o in options]
    if len(folded) != len(set(folded)):
        raise HTTPException(400, "Danh sách giá trị chọn có hai dòng trùng nhau")
    current = {o.id: o for o in db.query(AttributeOption).filter(AttributeOption.attribute_id == attribute_id).all()}
    keep: set[int] = set()
    for o in options:
        row = current.get(o.id) if o.id else None
        if o.id and row is None:
            raise HTTPException(400, f"Giá trị chọn id {o.id} không thuộc thuộc tính này")
        row = row or AttributeOption(attribute_id=attribute_id)
        row.value, row.short_code, row.sort_order, row.is_active = o.value, o.short_code, o.sort_order, o.is_active
        db.add(row)
        if row.id:
            keep.add(row.id)
    removed = [o for oid, o in current.items() if oid not in keep]
    if removed:
        used = {oid for (oid,) in db.query(ProductAttribute.value_option_id)
                .filter(ProductAttribute.value_option_id.in_([o.id for o in removed])).distinct().all()}
        for o in removed:
            if o.id in used:
                o.is_active = False
            else:
                db.delete(o)


# ---------------------------------------------------------------- giá trị thuộc tính của mã hàng

def _normalize(attr: dict, raw) -> tuple[str, Decimal | None, int] | None:
    """Đổi giá trị gửi lên thành (value_text, value_num, value_option_id); None = bỏ giá trị. Sai kiểu → 422."""
    if raw is None or (isinstance(raw, str) and not raw.strip()):
        return None
    name, dtype = attr["name"], attr["data_type"]
    if dtype == AttributeDataType.SELECT:
        try:
            oid = int(raw)
        except (TypeError, ValueError):
            raise HTTPException(422, f"{name}: phải chọn từ danh sách") from None
        opt = next((o for o in attr["options"] if o["id"] == oid), None)
        if opt is None:
            raise HTTPException(422, f"{name}: giá trị chọn không thuộc danh sách hoặc đã ngưng dùng")
        return opt["value"], None, oid
    if dtype == AttributeDataType.NUMBER:
        try:
            num = Decimal(str(raw).replace(",", ".").strip())
        except InvalidOperation:
            raise HTTPException(422, f"{name}: phải là số") from None
        if not num.is_finite() or abs(num) >= Decimal("1e14"):
            raise HTTPException(422, f"{name}: số không hợp lệ")
        num = num.quantize(Decimal("0.0001"))
        return format(num.normalize(), "f"), num, 0
    if dtype == AttributeDataType.BOOL:
        val = raw if isinstance(raw, bool) else str(raw).strip().lower() in ("1", "true", "co", "có", "x")
        return ("Có" if val else "Không"), Decimal(1 if val else 0), 0
    if dtype == AttributeDataType.DATE:
        try:
            d = date.fromisoformat(str(raw).strip()[:10])
        except ValueError:
            raise HTTPException(422, f"{name}: ngày phải theo dạng YYYY-MM-DD") from None
        if not (1900 <= d.year <= 2200):
            raise HTTPException(422, f"{name}: năm ngoài khoảng 1900–2200")
        return d.isoformat(), None, 0
    text = str(raw).strip()
    if len(text) > 255:
        raise HTTPException(422, f"{name}: tối đa 255 ký tự")
    return text, None, 0


def _compare_key(dtype: int, text: str, num, option_id: int) -> str:
    if dtype == AttributeDataType.SELECT:
        return f"o{int(option_id)}"
    if dtype in (AttributeDataType.NUMBER, AttributeDataType.BOOL) and num is not None:
        return f"n{format(Decimal(num).normalize(), 'f')}"
    return f"t{fold(text)}"


def find_duplicates(db: Session, code_type_id: int, identity: dict[int, str | None],
                    exclude_product_id: int = 0) -> list[str]:
    """Mã hàng CÙNG loại mã có mọi thuộc tính định danh trùng `identity` ({attribute_id: khóa so, None = để trống}).

    Ô định danh để trống chỉ khớp với mã cũng để trống ô đó (không có dòng giá trị, hoặc dòng rỗng). Trả danh sách mã.
    """
    from app.modules.product.model import Product

    if not identity or all(v is None for v in identity.values()):
        return []
    attrs = {a.id: a for a in db.query(Attribute).filter(Attribute.id.in_(list(identity))).all()}
    rows = (db.query(ProductAttribute.product_id, ProductAttribute.attribute_id, ProductAttribute.value_text,
                     ProductAttribute.value_num, ProductAttribute.value_option_id)
            .join(Product, Product.id == ProductAttribute.product_id)
            .filter(Product.code_type_id == code_type_id, Product.id != int(exclude_product_id or 0),
                    ProductAttribute.attribute_id.in_(list(identity))).all())
    actual: dict[int, dict[int, str | None]] = {}
    for pid, aid, text, num, oid in rows:
        blank = not (text or "").strip() and num is None and not oid
        actual.setdefault(pid, {})[aid] = None if blank else _compare_key(attrs[aid].data_type, text, num, oid)
    dup_ids = [pid for pid, got in actual.items() if all(got.get(aid) == key for aid, key in identity.items())]
    if not dup_ids:
        return []
    return [c for (c,) in db.query(Product.code).filter(Product.id.in_(dup_ids)).order_by(Product.code).all()]


def _identity_of(defs: dict[int, dict], normalized: dict[int, tuple]) -> dict[int, str | None] | None:
    """Khóa so của các thuộc tính định danh. Thiếu một ô định danh BẮT BUỘC thì chưa kiểm trùng (chưa đủ để kết luận —
    lúc lưu đã bị chặn vì thiếu ô bắt buộc); ô định danh không bắt buộc để trống thì so như giá trị trống (None)."""
    ident_ids = [aid for aid, d in defs.items() if d["is_identity"]]
    if not ident_ids or any(defs[aid]["is_required"] and aid not in normalized for aid in ident_ids):
        return None
    return {aid: (_compare_key(defs[aid]["data_type"], *normalized[aid]) if aid in normalized else None)
            for aid in ident_ids}


def normalize_values(db: Session, code_type_id: int, values: list, *,
                     extra_product_id: int = 0) -> tuple[dict[int, dict], dict[int, tuple]]:
    """Chuẩn hóa giá trị gửi lên theo bộ ô của loại mã. `extra_product_id` > 0 thì nhận thêm thuộc tính RIÊNG của mã đó:
    thuộc tính đang dùng trong từ điển, hoặc thuộc tính mã đã có giá trị từ trước (kể cả đã ngưng dùng)."""
    defs = {d["attribute_id"]: d for d in list_type_attributes(db, code_type_id)} if code_type_id else {}
    if extra_product_id:
        asked = {v.attribute_id for v in values} - set(defs)
        if asked:
            saved = {aid for (aid,) in db.query(ProductAttribute.attribute_id).filter(
                ProductAttribute.product_id == extra_product_id, ProductAttribute.attribute_id.in_(asked))}
            for d in list_extra_attributes(db, asked):
                if d["is_active"] or d["attribute_id"] in saved:
                    defs[d["attribute_id"]] = d
    normalized: dict[int, tuple] = {}
    for v in values:
        d = defs.get(v.attribute_id)
        if d is None:
            raise HTTPException(422, f"Thuộc tính id {v.attribute_id} không thuộc loại mã này")
        n = _normalize(d, v.value)
        if n is not None:
            normalized[v.attribute_id] = n
    return defs, normalized


def check_duplicate(db: Session, code_type_id: int, values: list, exclude_product_id: int = 0) -> list[str]:
    defs, normalized = normalize_values(db, code_type_id, values)
    identity = _identity_of(defs, normalized)
    return find_duplicates(db, code_type_id, identity, exclude_product_id) if identity else []


def get_product_attributes(db: Session, product) -> dict:
    """Ô thuộc tính của một mã kèm giá trị: `fields` theo loại mã, `extra_fields` là thuộc tính RIÊNG của mã (thêm ngay trên
    trang sản phẩm, hoặc thuộc tính đã bị bỏ khỏi loại mã mà mã còn giá trị — vẫn hiện để không ai tưởng dữ liệu đã mất)."""
    defs = list_type_attributes(db, product.code_type_id) if product.code_type_id else []
    saved = {pa.attribute_id: pa for pa in
             db.query(ProductAttribute).filter(ProductAttribute.product_id == product.id).all()}
    fields = [_field_with_value(d, saved.pop(d["attribute_id"], None)) for d in defs]
    extra = [_field_with_value(d, saved.get(d["attribute_id"])) for d in list_extra_attributes(db, saved)]
    return {"code_type_id": product.code_type_id, "fields": fields, "extra_fields": extra}


def _field_with_value(d: dict, pa) -> dict:
    """Ghép giá trị đã lưu vào một ô thuộc tính (dạng giao diện cần: id giá trị chọn, cờ có / không, hoặc chữ)."""
    value = None
    if pa is not None:
        if d["data_type"] == AttributeDataType.SELECT:
            value = pa.value_option_id or None
            if value and not any(o["id"] == value for o in d["options"]):
                #  giá trị đã ngưng dùng vẫn phải hiện đúng chữ đã lưu
                d["options"].append({"id": value, "value": pa.value_text, "short_code": "", "is_active": False})
        elif d["data_type"] == AttributeDataType.BOOL:
            value = bool(pa.value_num)
        else:
            value = pa.value_text
    return {**d, "value": value, "value_text": pa.value_text if pa else ""}


def set_product_attributes(db: Session, product, values: list, *, allow_extra: bool = False) -> list[str]:
    """Ghi giá trị thuộc tính. Chặn thiếu ô bắt buộc (422) và trùng bộ định danh với mã khác cùng loại (409).

    Mặc định chỉ nhận thuộc tính THUỘC loại mã (khai mã mới, nạp tệp). `allow_extra` (trang sản phẩm, kế hoạch 261207) nhận
    thêm thuộc tính riêng của mã — kể cả mã chưa gắn loại; gửi giá trị rỗng là gỡ thuộc tính riêng khỏi mã. Thuộc tính
    không gửi thì giữ nguyên. Trả danh sách tên ô đã đổi.
    """
    if not product.code_type_id and not allow_extra:
        raise HTTPException(400, "Mã hàng chưa gắn loại mã, chưa khai được thuộc tính")
    defs, normalized = normalize_values(db, product.code_type_id, values,
                                        extra_product_id=product.id if allow_extra else 0)
    sent = {v.attribute_id for v in values}
    missing = [d["name"] for aid, d in defs.items() if d["is_required"] and aid not in normalized
               and (aid in sent or not _has_saved(db, product.id, aid))]
    if missing:
        raise HTTPException(422, "Thiếu thuộc tính bắt buộc: " + ", ".join(missing))
    #  Bộ so = giá trị đã lưu, đè bằng giá trị vừa gửi; ô vừa gửi rỗng (xóa giá trị) thì bỏ khỏi bộ so.
    merged = {**_saved_normalized(db, product.id, defs), **normalized}
    for aid in sent - set(normalized):
        merged.pop(aid, None)
    identity = _identity_of(defs, merged)
    if identity:
        dups = find_duplicates(db, product.code_type_id, identity, product.id)
        if dups:
            raise HTTPException(409, "Trùng thuộc tính định danh với mã đã có: " + ", ".join(dups[:10]))
    current = {pa.attribute_id: pa for pa in db.query(ProductAttribute)
               .filter(ProductAttribute.product_id == product.id, ProductAttribute.attribute_id.in_(list(sent))).all()} \
        if sent else {}
    changed = []
    for aid in sent:
        n = normalized.get(aid)
        pa = current.get(aid)
        if n is None:
            if pa is not None:
                db.delete(pa)
                changed.append(defs[aid]["name"])
            continue
        text, num, oid = n
        if pa is None:
            pa = ProductAttribute(product_id=product.id, attribute_id=aid)
        if (pa.value_text, pa.value_num, pa.value_option_id or 0) != (text, num, oid):
            changed.append(defs[aid]["name"])
        pa.value_text, pa.value_num, pa.value_option_id = text, num, oid
        db.add(pa)
    return changed


def _has_saved(db: Session, product_id: int, attribute_id: int) -> bool:
    return db.query(ProductAttribute.id).filter(ProductAttribute.product_id == product_id,
                                                ProductAttribute.attribute_id == attribute_id).first() is not None


def _saved_normalized(db: Session, product_id: int, defs: dict[int, dict]) -> dict[int, tuple]:
    rows = db.query(ProductAttribute).filter(ProductAttribute.product_id == product_id,
                                             ProductAttribute.attribute_id.in_(list(defs))).all() if defs else []
    return {pa.attribute_id: (pa.value_text, pa.value_num, pa.value_option_id or 0) for pa in rows}


# ---------------------------------------------------------------- mã NCC gia công (DEGO ↔ NCC)

MAP_KEY_FIELDS = ("supplier_code", "supplier_item_code", "product_code", "qty_per_unit")


def check_map_references(db: Session, supplier_code: str | None, product_code: str | None) -> None:
    """NCC và mã DEGO phải có thật trong danh mục (400 nếu không) — cặp trỏ vào mã không tồn tại thì không đổi mã được."""
    from app.modules.product.model import Product
    from app.modules.supplier.model import Supplier

    if supplier_code is not None and not db.query(Supplier.id).filter(Supplier.code == supplier_code).first():
        raise HTTPException(400, f"Không có nhà cung cấp mã {supplier_code} trong danh mục")
    if product_code is not None and not db.query(Product.id).filter(Product.code == product_code).first():
        raise HTTPException(400, f"Không có mã DEGO {product_code} trong danh mục mã hàng")


def reset_if_key_changed(obj, values: dict) -> bool:
    """Cặp ĐÃ CHỐT mà đổi NCC / mã NCC / mã DEGO thì quay về Chưa chốt (phải chốt lại). Trả True nếu đã đặt lại."""
    from app.core.item_master_codes import SupplierItemMapStatus as S

    changed = any(k in values and values[k] is not None and values[k] != getattr(obj, k) for k in MAP_KEY_FIELDS)
    if changed and obj.status == S.CONFIRMED:
        obj.status, obj.confirmed_by, obj.confirmed_at = int(S.DRAFT), 0, None
        return True
    return False


def get_map_makers(row) -> set[int]:
    """Người NHẬP một cặp mã: người tạo dòng và người sửa nội dung gần nhất (0 = máy / script nạp, không tính)."""
    return {uid for uid in (row.created_by, row.updated_by) if uid}


def set_map_status(db: Session, ids: list[int], confirm: bool, user_id: int) -> list:
    """Chốt hoặc bỏ chốt nhiều cặp. Cặp ngưng dùng không chốt được. Trả các dòng thật sự đổi trạng thái.

    Người nhập và người chốt là HAI người (chốt 30/11/2026): ai đã tạo hay sửa dòng thì không tự chốt dòng đó, kể cả khi
    giữ cả hai vai trò. Đổi trạng thái không ghi `updated_by` để cột đó luôn chỉ người sửa nội dung gần nhất.
    """
    from datetime import datetime

    from app.core.item_master_codes import SupplierItemMapStatus as S

    from .model import SupplierItemMap

    rows = db.query(SupplierItemMap).filter(SupplierItemMap.id.in_(ids)).all()
    if len(rows) != len(set(ids)):
        raise HTTPException(404, "Có dòng mã NCC không tồn tại")
    if confirm:
        inactive = [r.supplier_item_code for r in rows if r.status == S.INACTIVE]
        if inactive:
            raise HTTPException(400, "Không chốt được cặp đang ngưng dùng: " + ", ".join(inactive[:10]))
        own = [r.supplier_item_code for r in rows if r.status != S.CONFIRMED and user_id in get_map_makers(r)]
        if own:
            raise HTTPException(400, "Người nhập cặp mã không tự chốt được, cần người khác chốt: " + ", ".join(own[:10]))
        check_map_references_bulk(db, rows)
    changed = []
    for r in rows:
        target = S.CONFIRMED if confirm else S.DRAFT
        if r.status == target or (not confirm and r.status != S.CONFIRMED):
            continue
        r.status = int(target)
        #  Giờ máy chủ như các cột `*_at` khác của hệ (AuditMixin dùng giờ máy chủ CSDL).
        r.confirmed_by, r.confirmed_at = (user_id, datetime.now()) if confirm else (0, None)
        changed.append(r)
    return changed


def build_map_decision_evidence(db: Session, row) -> list[tuple[str, object]]:
    """Căn cứ chụp lúc chốt / bỏ chốt một cặp mã: cặp mã, số lượng, người nhập và người sửa gần nhất (để soát luật hai người)."""
    from app.core.audit import resolve_actor

    return [("Nơi gia công", row.supplier_code), ("Mã của NCC", row.supplier_item_code),
            ("Tên của NCC", row.supplier_item_name), ("Mã DEGO", row.product_code),
            ("Số lượng trên một mã NCC", f"{row.qty_per_unit.normalize():f}" if row.qty_per_unit is not None else ""),
            ("Người nhập", resolve_actor(db, row.created_by)), ("Người sửa gần nhất", resolve_actor(db, row.updated_by))]


def check_map_references_bulk(db: Session, rows: list) -> None:
    """Trước khi chốt: mã DEGO của mọi cặp phải còn trong danh mục (nạp từ sheet có thể trỏ mã chưa có trên ERP)."""
    from app.modules.product.model import Product

    codes = {r.product_code for r in rows}
    have = {c for (c,) in db.query(Product.code).filter(Product.code.in_(codes)).all()} if codes else set()
    missing = sorted(codes - have)
    if missing:
        raise HTTPException(400, "Chưa chốt được: mã DEGO không có trong danh mục mã hàng: " + ", ".join(missing[:10]))


def enrich_maps(db: Session, rows: list[dict]) -> None:
    """Gắn tên NCC, tên mã DEGO, cờ mã DEGO có tồn tại, tên người chốt — mỗi loại MỘT truy vấn cho cả trang."""
    from app.modules.employee.model import Employee
    from app.modules.product.model import Product
    from app.modules.supplier.model import Supplier
    from app.modules.user.model import User

    sup = {r["supplier_code"] for r in rows}
    prod = {r["product_code"] for r in rows}
    users = {r["confirmed_by"] for r in rows if r.get("confirmed_by")}
    sup_names = dict(db.query(Supplier.code, Supplier.name).filter(Supplier.code.in_(sup)).all()) if sup else {}
    prod_names = dict(db.query(Product.code, Product.name).filter(Product.code.in_(prod)).all()) if prod else {}
    user_names = {}
    if users:
        #  Cùng cách gọi tên của `core.audit.resolve_actor`: họ tên nhân sự, không có thì email.
        for uid, email, emp_name in (db.query(User.id, User.email, Employee.full_name)
                                     .outerjoin(Employee, Employee.id == User.employee_id)
                                     .filter(User.id.in_(users)).all()):
            user_names[uid] = emp_name or email or ""
    for r in rows:
        r["supplier_name"] = sup_names.get(r["supplier_code"], "")
        r["product_name"] = prod_names.get(r["product_code"], "")
        r["product_exists"] = r["product_code"] in prod_names
        r["confirmed_by_name"] = user_names.get(r.get("confirmed_by") or 0, "")
