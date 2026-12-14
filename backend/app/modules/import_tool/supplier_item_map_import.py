"""Nhập Excel bảng MÃ NCC GIA CÔNG → mã DEGO (QLSX đợt đầu, kế hoạch 261128 P1 mục 1.8).

Thay script chạy tay `scripts/nap_ma_ncc_gia_cong.py` bằng một bộ chuyển của khung nhập dùng chung (`catalog_import`): chạy
thử trước, xem nhật ký từng dòng, ghi thật, hoàn tác được.

Luật dòng:
- Khóa một dòng là bộ ba (NCC, mã hàng của NCC, mã DEGO). Một mã NCC ứng NHIỀU mã DEGO = một BỘ (Hà Long: chai + nắp), mỗi
  thành phần một dòng.
- NCC khớp danh mục theo mã hoặc tên, không phân biệt hoa thường / dấu. Mã DEGO phải có trong danh mục mã hàng (so không
  phân biệt hoa thường); không có thì báo lỗi dòng — khai mã trước rồi nạp lại.
- Dòng mới vào ở trạng thái **Chưa chốt**, người nhập là người tải tệp (nên người đó không tự chốt được, luật hai người).
- Dòng đã có: ô trống giữ nguyên; đổi số lượng của dòng ĐÃ CHỐT thì dòng quay về Chưa chốt (cùng luật với màn sửa).
- Không xóa qua tệp; muốn bỏ thì chuyển dòng sang Ngưng dùng trên màn.
"""
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal, InvalidOperation

from sqlalchemy.orm import Session

from app.core.item_master_codes import SupplierItemMapStatus as S

MAX_ROWS = 5000


def _fold(value) -> str:
    s = unicodedata.normalize("NFD", str(value or "").strip().lower()).replace("đ", "d")
    return " ".join("".join(c for c in s if unicodedata.category(c) != "Mn").split())


def _text(value) -> str:
    return "" if value is None else str(value).strip()


@dataclass
class _Ctx:
    created_by: int
    suppliers: dict = field(default_factory=dict)      # tên / mã đã gấp -> mã NCC
    products: dict = field(default_factory=dict)       # mã DEGO viết hoa -> (mã đúng chữ, item_kind)
    seen: dict = field(default_factory=dict)           # bộ ba -> số dòng đầu tiên trong tệp
    pre_logs: list = field(default_factory=list)


def prepare(db: Session, batch, field_col: dict, apply: bool) -> _Ctx:
    """Nạp sẵn danh mục NCC và mã hàng một lần cho cả lô (tệp vài nghìn dòng, khỏi truy vấn từng dòng)."""
    from app.modules.item_master.model import ItemCodeType
    from app.modules.product.model import Product
    from app.modules.supplier.model import Supplier

    ctx = _Ctx(created_by=batch.created_by or 0)
    for code, name in db.query(Supplier.code, Supplier.name).all():
        ctx.suppliers.setdefault(_fold(code), code)
        ctx.suppliers.setdefault(_fold(name), code)
    for code, kind in (db.query(Product.code, ItemCodeType.item_kind)
                       .outerjoin(ItemCodeType, ItemCodeType.id == Product.code_type_id).all()):
        ctx.products.setdefault(code.upper(), (code, int(kind or 0)))
    return ctx


def _parse_qty(raw):
    """Ô trống -> None (giữ nguyên / mặc định 1). Trả Decimal > 0, hoặc chuỗi lỗi."""
    if raw is None or _text(raw) == "":
        return None
    try:
        qty = Decimal(str(raw).replace(",", ".").strip())
    except (InvalidOperation, ValueError):
        return f"Số lượng '{raw}' không phải số"
    if qty <= 0 or qty >= Decimal("1000000"):
        return f"Số lượng phải lớn hơn 0 và nhỏ hơn 1.000.000 (đang là {raw})"
    return qty.quantize(Decimal("0.001"))


def apply_row(db: Session, ctx: _Ctx, row_no: int, code: str, raw: dict, log) -> dict:
    """Một dòng của tệp -> tạo / cập nhật / không đổi / lỗi (khung `catalog_import.run` đếm và ghi nhật ký)."""
    from app.modules.import_tool.model import LogLevel
    from app.modules.item_master.model import SupplierItemMap

    sup_raw = _text(raw.get("supplier_code"))
    item_code = _text(raw.get("supplier_item_code"))
    dego_raw = _text(raw.get("product_code"))
    missing = [label for label, v in (("NCC gia công", sup_raw), ("Mã hàng của NCC", item_code), ("Mã DEGO", dego_raw))
               if not v]
    if missing:
        log(row_no, LogLevel.ERROR, "missing_required", f"Thiếu trường bắt buộc: {', '.join(missing)} — bỏ qua dòng",
            ref_key=item_code)
        return {"outcome": "error"}
    if len(item_code) > 50:
        log(row_no, LogLevel.ERROR, "too_long", f"Mã hàng của NCC dài quá 50 ký tự: '{item_code[:60]}'",
            ref_key=item_code[:50])
        return {"outcome": "error"}
    supplier = ctx.suppliers.get(_fold(sup_raw))
    if not supplier:
        log(row_no, LogLevel.ERROR, "ref_not_found", f"NCC '{sup_raw}' không có trong danh mục nhà cung cấp",
            ref_key=item_code)
        return {"outcome": "error"}
    product = ctx.products.get(dego_raw.upper())
    if not product:
        log(row_no, LogLevel.ERROR, "ref_not_found",
            f"Mã DEGO '{dego_raw}' chưa có trong danh mục mã hàng — khai mã trước rồi nạp lại", ref_key=item_code)
        return {"outcome": "error"}
    product_code, item_kind = product
    qty = _parse_qty(raw.get("qty_per_unit"))
    if isinstance(qty, str):
        log(row_no, LogLevel.ERROR, "invalid_value", qty, ref_key=item_code)
        return {"outcome": "error"}

    key = (supplier, item_code, product_code)
    label = f"{item_code} → {product_code}"
    if key in ctx.seen:
        log(row_no, LogLevel.ERROR, "duplicate", f"Trùng cặp {label} của {supplier} ở dòng {ctx.seen[key]} — bỏ qua",
            ref_key=item_code)
        return {"outcome": "error"}
    ctx.seen[key] = row_no

    name = _text(raw.get("supplier_item_name"))[:255]
    note = _text(raw.get("note"))[:500]
    existing = (db.query(SupplierItemMap)
                .filter(SupplierItemMap.supplier_code == supplier, SupplierItemMap.supplier_item_code == item_code,
                        SupplierItemMap.product_code == product_code).first())
    if existing is None:
        obj = SupplierItemMap(supplier_code=supplier, supplier_item_code=item_code, supplier_item_name=name,
                              product_code=product_code, qty_per_unit=qty or Decimal(1), item_kind=item_kind,
                              status=int(S.DRAFT), note=note, created_by=ctx.created_by, updated_by=ctx.created_by)
        db.add(obj)
        db.flush()
        return {"outcome": "created", "code": label, "target_id": obj.id}

    new = {}
    if name and name != existing.supplier_item_name:
        new["supplier_item_name"] = name
    if note and note != existing.note:
        new["note"] = note
    if qty is not None and Decimal(existing.qty_per_unit) != qty:
        new["qty_per_unit"] = qty
    if not new:
        return {"outcome": "unchanged", "code": label}
    old = {k: getattr(existing, k) for k in (*new, "status", "confirmed_by", "confirmed_at", "updated_by")}
    for k, v in new.items():
        setattr(existing, k, v)
    if "qty_per_unit" in new and existing.status == S.CONFIRMED:
        existing.status, existing.confirmed_by, existing.confirmed_at = int(S.DRAFT), 0, None
        log(row_no, LogLevel.WARNING, "unconfirmed", f"Đổi số lượng của cặp đã chốt {label} — cặp về Chưa chốt",
            ref_key=item_code)
    existing.updated_by = ctx.created_by
    db.flush()
    snapshot = {k: (v.isoformat() if isinstance(v, datetime) else str(v) if isinstance(v, Decimal) else v)
                for k, v in old.items()}
    return {"outcome": "updated", "code": label, "target_id": existing.id, "snapshot": snapshot}


def revert(db: Session, changes, user_id: int) -> tuple[int, int]:
    """Hoàn tác lô: dòng mới -> xóa; dòng sửa -> trả các cột cũ (kể cả trạng thái chốt bị đặt lại)."""
    import json

    from app.modules.item_master.model import SupplierItemMap

    deleted = restored = 0
    for ch in changes:
        obj = db.get(SupplierItemMap, ch.survey_id)   # survey_id = id bản ghi (khung dùng chung)
        if obj is None:
            continue
        if ch.was_new:
            db.delete(obj)
            deleted += 1
            continue
        cols = json.loads(ch.snapshot).get("cols", {}) if ch.snapshot else {}
        for k, v in cols.items():
            if k == "confirmed_at":
                v = datetime.fromisoformat(v) if v else None
            elif k == "qty_per_unit":
                v = Decimal(v)
            setattr(obj, k, v)
        restored += 1
    return deleted, restored


TEMPLATE_NOTES = [
    ("NCC gia công (mã/tên) *", "Mã hoặc tên NCC trong danh mục Nhà cung cấp, không phân biệt hoa thường / dấu (vd Hà Long)"),
    ("Mã hàng của NCC *", "Mã NCC gửi trên tồn kho / công nợ, tối đa 50 ký tự"),
    ("Tên hàng của NCC", "Tên NCC đặt cho mã đó; để trống khi sửa = giữ tên cũ"),
    ("Mã DEGO *", "Mã hàng đã có trên ERP. Một mã NCC là BỘ nhiều mã DEGO (chai + nắp) thì ghi mỗi thành phần một dòng"),
    ("Số lượng trong 1 đơn vị NCC", "Số mã DEGO trong một đơn vị mã NCC; để trống = 1. Đổi số của cặp đã chốt thì cặp về Chưa chốt"),
    ("Ghi chú", "Tùy chọn"),
    ("(chung)", "Dòng mới vào ở trạng thái Chưa chốt; người tải tệp không tự chốt được. Không xóa qua tệp"),
]
