"""Đường API đọc của Kho sản xuất (bao-CR-810): loại nhập xuất và tồn kho hiện tại (KB01, màn M4).

Tồn kho gác hai lớp: `require("stock", "read")` và phạm vi theo pháp nhân của dòng tồn (`apply_scope`). Cột tiền (giá trị, giá
bình quân) chỉ có ở dòng mà người xem giữ `stock_value.read` TRONG PHẠM VI công ty của dòng đó; máy chủ bỏ hẳn, không che ở giao
diện. Báo cáo đầy đủ (KB02 trở đi), xuất Excel làm ở bước L7.
"""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.core.auth import get_perm_profile, require, require_any, user_has_permission
from app.core.base_controller import apply_sort_from_request, pagination
from app.core.database import get_db
from app.core.product_codes import STOCK_CONDITION_LABELS
from app.core.response import success
from app.core.scoping import apply_scope, scope_condition
from app.core.audit import record
from app.core.vn_time import vn_today
from app.core.stock_codes import STOCK_DOC_TYPE_LABELS, STOCK_OWNER_LABELS, SUB_WAREHOUSE_KIND_LABELS, StockDocType
from app.modules.catalog.model import Unit, Warehouse
from app.modules.catalog.warehouse_rules import get_descendant_ids, keeper_scope_message
from app.modules.company.model import Company
from app.modules.product.model import Product, ProductBrand

from .model import StockBalance, StockLot, StockReason
from .reason_seed import BIN_LOCKED_REASONS
from .receipt_brand import NO_BRAND_LABEL
from .warehouse_tree import balance_bucket, condition_bucket, load_tree, site_kind

router = APIRouter(prefix="/api/stock", tags=["stock"])

STOCK_ENTITY = "stock"
VALUE_ENTITY = "stock_value"
_DOC_TYPE_LABELS = {int(k): v for k, v in STOCK_DOC_TYPE_LABELS.items()}
_CONDITION_LABELS = {int(k): v for k, v in STOCK_CONDITION_LABELS.items()}
_OWNER_LABELS = {int(k): v for k, v in STOCK_OWNER_LABELS.items()}
_BALANCE_SORTABLE = {"product_code", "qty", "value", "avg_cost", "last_in_date", "last_out_date", "condition"}


def _int_param(request: Request, key: str) -> int | None:
    raw = (request.query_params.get(key) or "").strip()
    if not raw:
        return None
    if not raw.isdigit():
        raise HTTPException(400, f"Tham số {key} phải là số")
    return int(raw)


@router.get("/reasons")
def list_stock_reasons(request: Request, db: Session = Depends(get_db),
                       user=Depends(require_any(("stock_doc", "read"), ("stock", "read"), ("warehouse", "read")))):
    """Danh sách loại nhập xuất (cột Phân loại trên sheet), dùng cho ô chọn của phiếu kho và bộ lọc.

    Quyền `stock_doc.read`, `stock.read` hoặc `warehouse.read` (màn danh mục Loại nhập xuất). Danh mục dùng chung, không lọc phạm vi. Lọc `doc_type`, `is_active` (1 / 0).
    Mỗi loại kèm `from_sub_kind` (ngăn đi) và `to_sub_kind` (ngăn đến cùng kho vật lý), số `SubWarehouseKind` hoặc null: null ở
    ngăn đi là người lập chọn ở ô Lấy từ (gửi `source_sub_kind`), null ở ngăn đến là không chuyển trong một kho.
    """
    query = db.query(StockReason)
    doc_type = _int_param(request, "doc_type")
    if doc_type is not None:
        query = query.filter(StockReason.doc_type == doc_type)
    is_active = (request.query_params.get("is_active") or "").strip().lower()
    if is_active in ("1", "true", "0", "false"):
        query = query.filter(StockReason.is_active == (is_active in ("1", "true")))
    rows = query.order_by(StockReason.sort_order, StockReason.id).all()
    items = [_reason_out(r) for r in rows]
    return success({"total": len(items), "items": items})


def _reason_out(r: StockReason) -> dict:
    return {
        "id": r.id, "code": r.code, "name": r.name, "doc_type": r.doc_type,
        "doc_type_label": _DOC_TYPE_LABELS.get(int(r.doc_type), ""), "report_group": r.report_group,
        "is_loss": r.is_loss, "is_zero_cost": r.is_zero_cost, "needs_source": r.needs_source,
        "needs_cost_note": bool(r.needs_cost_note), "is_system": r.is_system,
        "is_active": r.is_active, "sort_order": r.sort_order, "description": r.description,
        "from_sub_kind": r.from_sub_kind, "to_sub_kind": r.to_sub_kind,
        #  Loại máy gọi đích danh: ngăn chỉ xem ở màn (A1 chốt 19/12, phương án B).
        "bins_locked": r.code in BIN_LOCKED_REASONS,
    }


class ReasonPatchIn(BaseModel):
    """Hai ô ngăn + tên, mô tả, đang dùng; gửi kèm ô khác (mã, loại phiếu, cờ...) là 422. Ô không gửi giữ nguyên; ngăn null là để
    trống, mô tả null là xóa trắng; tên và đang dùng không nhận null."""
    model_config = ConfigDict(extra="forbid")

    from_sub_kind: int | None = Field(None, ge=1, le=5)
    to_sub_kind: int | None = Field(None, ge=1, le=5)
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)] | None = None
    description: Annotated[str, StringConstraints(strip_whitespace=True, max_length=255)] | None = None
    is_active: bool | None = None
    needs_cost_note: bool | None = None

    @field_validator("name", "is_active", "needs_cost_note")
    @classmethod
    def _not_null(cls, value):
        if value is None:
            raise ValueError("không được để trống")
        return value


def _kind_label(kind: int | None) -> str:
    return SUB_WAREHOUSE_KIND_LABELS.get(kind, str(kind)) if kind else "trống"


def _text_label(value: str | None) -> str:
    return f'"{value}"' if value else "trống"


@router.patch("/reasons/{reason_id}")
def update_stock_reason(reason_id: int, data: ReasonPatchIn, db: Session = Depends(get_db),
                        user=Depends(require("warehouse", "write"))):
    """Sửa một loại nhập xuất ở màn danh mục Loại nhập xuất (plan 261219 mục 5 và 11; A1 giao 21/12 thêm tên, mô tả, ngừng dùng).

    Quyền `warehouse.write` (cùng khóa Danh mục kho). Nhận `from_sub_kind`, `to_sub_kind` (1..5 theo `SubWarehouseKind` hoặc null),
    `name` (bỏ khoảng trắng hai đầu, không rỗng, tối đa 100, không trùng tên loại khác), `description` (tối đa 255), `is_active`
    (ngừng dùng / dùng lại; không xóa thật), `needs_cost_note` (*Hỏi khoản mục chi phí*: phiếu hiện ô Khoản mục chi phí; sửa được
    cả ở loại `bins_locked` vì mã không gọi cờ này). Mã, loại phiếu và các cờ khác không sửa ở đây (ô lạ: 422). 404: không có loại.
    400: loại hệ thống máy gọi đích danh (`bins_locked`, danh sách `reason_seed.BIN_LOCKED_REASONS`) — mọi ô trừ `needs_cost_note`; tên trùng;
    loại phiếu nhập có ngăn đi; ngăn đến ở loại không phải phiếu chuyển; ngăn đi trùng ngăn đến. Đổi ngăn chỉ áp cho lần lưu phiếu
    sau, phiếu đã lưu giữ nguyên. Loại ngừng dùng thì ô chọn khi lập phiếu tự ẩn và `rules.py` chặn phiếu mới dùng nó.
    Ghi một dòng nhật ký thao tác liệt kê từng ô đổi.
    """
    reason = db.query(StockReason).filter(StockReason.id == reason_id).first()
    if reason is None:
        raise HTTPException(404, "Không tìm thấy loại nhập xuất")
    values = data.model_dump(exclude_unset=True)
    if reason.code in BIN_LOCKED_REASONS and set(values) - {"needs_cost_note"}:
        raise HTTPException(400, "Loại hệ thống, không sửa ở đây; cần đổi thì báo quản trị hệ thống.")
    new_from = values.get("from_sub_kind", reason.from_sub_kind)
    new_to = values.get("to_sub_kind", reason.to_sub_kind)
    if "from_sub_kind" in values or "to_sub_kind" in values:
        doc_type = int(reason.doc_type)
        if new_from and doc_type == int(StockDocType.RECEIPT):
            raise HTTPException(400, "Loại phiếu nhập không có ngăn đi: hàng vào từ ngoài")
        if new_to and doc_type != int(StockDocType.TRANSFER):
            raise HTTPException(400, "Chỉ loại phiếu chuyển mới có ngăn đến")
        if new_from and new_from == new_to:
            raise HTTPException(400, "Ngăn đi và ngăn đến không được trùng nhau")
    new_name = values.get("name", reason.name)
    if new_name != reason.name:
        taken = db.query(StockReason.id).filter(func.lower(StockReason.name) == new_name.lower(),
                                                StockReason.id != reason.id).first()
        if taken:
            raise HTTPException(400, f"Đã có loại nhập xuất tên {new_name}")
    new_desc = (values["description"] or "") if "description" in values else (reason.description or "")
    new_active = values.get("is_active", reason.is_active)
    changes = [f"{label} {_kind_label(old)} → {_kind_label(new)}"
               for label, old, new in (("ngăn đi", reason.from_sub_kind, new_from), ("ngăn đến", reason.to_sub_kind, new_to))
               if old != new]
    if new_name != reason.name:
        changes.append(f"tên {_text_label(reason.name)} → {_text_label(new_name)}")
    if new_desc != (reason.description or ""):
        changes.append(f"mô tả {_text_label(reason.description)} → {_text_label(new_desc)}")
    if bool(new_active) != bool(reason.is_active):
        changes.append("dùng lại" if new_active else "ngừng dùng")
    new_cost_note = bool(values.get("needs_cost_note", reason.needs_cost_note))
    if new_cost_note != bool(reason.needs_cost_note):
        changes.append("bật hỏi khoản mục chi phí" if new_cost_note else "tắt hỏi khoản mục chi phí")
    if changes:
        reason.from_sub_kind, reason.to_sub_kind = new_from, new_to
        reason.name, reason.description, reason.is_active = new_name, new_desc, bool(new_active)
        reason.needs_cost_note = new_cost_note
        reason.updated_by = user.id
        db.commit()
        record(db, user.id, "stock_reason", reason.id, "update", f"Sửa {reason.code}: " + ", ".join(changes),
               doc_code=reason.code)
    return success(_reason_out(reason), "Đã lưu loại nhập xuất")


def _names(db: Session, model, ids: set, column: str = "name") -> dict:
    ids = {i for i in ids if i}
    if not ids:
        return {}
    return dict(db.query(model.id, getattr(model, column)).filter(model.id.in_(ids)).all())


@router.get("/balances")
def list_stock_balances(request: Request, pg: dict = Depends(pagination), db: Session = Depends(get_db),
                        user=Depends(require(STOCK_ENTITY, "read"))):
    """Tồn kho hiện tại theo từng dòng tồn (màn Tồn kho của Kho sản xuất).

    Quyền `stock.read`, phạm vi theo pháp nhân của dòng tồn. Lọc: `warehouse_id` (chọn kho tổng thì gồm mọi kho con),
    `company_id`, `brand_id` (0 là hàng chưa có thương hiệu), `product_id`, `condition`, `owner_type`, `has_stock=1` (chỉ dòng còn hàng),
    `q` (mã hoặc tên hàng), `order=expiry` (thứ tự máy chọn lô: còn hạn gần trước, lô không hạn, không lô, hết hạn; thiết kế lô
    08 mục 3.3). Mỗi dòng có `exp_date` của lô. Cột tiền chỉ có ở dòng người xem giữ `stock_value.read` trong phạm vi công ty của dòng.
    `scope_message`: *Chưa được giao kho nào* khi mọi quyền đọc `stock` là *của mình* mà chưa gán kho (cùng luật bốn đường tồn).
    Mỗi dòng có `site_name`, `site_kind` (site / transit / port) và `bucket` (usable / pending_qc / defect / held / scrap) theo
    luật ngăn của màn Tồn kho.
    """
    profile = get_perm_profile(db, user)
    query = apply_scope(db.query(StockBalance), StockBalance, STOCK_ENTITY, user, profile)
    warehouse_id = _int_param(request, "warehouse_id")
    if warehouse_id is not None:
        query = query.filter(StockBalance.warehouse_id.in_(get_descendant_ids(db, warehouse_id)))
    for key in ("company_id", "product_id", "condition", "owner_type"):
        value = _int_param(request, key)
        if value is not None:
            query = query.filter(getattr(StockBalance, key) == value)
    brand_id = _int_param(request, "brand_id")
    if brand_id is not None:
        query = query.filter(StockBalance.brand_id.is_(None) if brand_id == 0 else StockBalance.brand_id == brand_id)
    if (request.query_params.get("has_stock") or "").strip() in ("1", "true"):
        query = query.filter(StockBalance.qty > 0)
    keyword = (request.query_params.get("q") or "").strip()
    if keyword:
        from .search_text import contains, contains_any

        matched = db.query(Product.id).filter(contains_any(keyword, Product.code, Product.name))
        query = query.filter(or_(contains(StockBalance.product_code, keyword), StockBalance.product_id.in_(matched)))
    total = query.count()
    sort_by = (request.query_params.get("sort_by") or "").strip()
    can_value = user_has_permission(db, user, VALUE_ENTITY, "read")
    if sort_by in ("value", "avg_cost") and not can_value:
        sort_by = ""      # cột bị che theo quyền không cho xếp (luật 8 của quy ước đặt tên)
    if sort_by and sort_by not in _BALANCE_SORTABLE:
        sort_by = ""
    if sort_by:
        query = apply_sort_from_request(query, StockBalance, request)
    elif (request.query_params.get("order") or "").strip() == "expiry":
        #  Hộp gợi ý lô khi xuất (08 mục 3.3): cùng thứ tự máy chọn lô; luật nằm ở `lot_service`.
        from .lot_service import pick_order_sql

        query = (query.outerjoin(StockLot, StockLot.id == StockBalance.lot_id)
                 .order_by(*pick_order_sql(vn_today())))
    else:
        query = query.order_by(StockBalance.warehouse_id, StockBalance.product_code, StockBalance.brand_key,
                               StockBalance.condition, StockBalance.id)
    rows = query.offset(pg["offset"]).limit(pg["limit"]).all()

    value_ids: set[int] = set()
    if can_value and rows:
        value_query = db.query(StockBalance.id).filter(StockBalance.id.in_([r.id for r in rows]))
        cond = scope_condition(StockBalance, VALUE_ENTITY, user, profile, "read")
        if cond is not None:
            value_query = value_query.filter(cond)
        value_ids = {i for (i,) in value_query.all()}
    products = {p.id: p for p in db.query(Product).filter(Product.id.in_({r.product_id for r in rows})).all()} if rows else {}
    units = {u.id: u.name for u in db.query(Unit).all()}
    warehouses = _names(db, Warehouse, {r.warehouse_id for r in rows})
    companies = _names(db, Company, {r.company_id for r in rows})
    brands = _names(db, ProductBrand, {r.brand_id for r in rows})
    lot_ids = {r.lot_id for r in rows if r.lot_id}
    lots = {r.id: r for r in db.query(StockLot.id, StockLot.lot_no, StockLot.exp_date)
            .filter(StockLot.id.in_(lot_ids)).all()} if lot_ids else {}
    tree = load_tree(db) if rows else None
    items = []
    for r in rows:
        product = products.get(r.product_id)
        site = tree.site_of(r.warehouse_id) if tree is not None else None
        kind = site_kind(site) if site is not None else ""
        sub = tree.by_id.get(r.warehouse_id) if tree is not None else None
        #  Kho cũ chưa xếp vào kho vật lý tính như kho thường, cùng luật màn Tồn kho (bản rà tích hợp ngày 16/12/2026, mục 8).
        bucket = (balance_bucket(sub, kind or "site", r.condition, r.owner_type) if sub is not None
                  else condition_bucket(r.condition, r.owner_type))
        item = {
            "id": r.id, "company_id": r.company_id, "company_name": companies.get(r.company_id, ""),
            "warehouse_id": r.warehouse_id, "warehouse_name": warehouses.get(r.warehouse_id, ""),
            "product_id": r.product_id, "product_code": r.product_code, "product_name": product.name if product else "",
            "unit_name": units.get(product.stock_unit_id, "") if product else "",   # theo id như lúc lập phiếu
            "brand_id": r.brand_id, "brand_name": brands.get(r.brand_id, "") if r.brand_id else NO_BRAND_LABEL,
            "condition": r.condition, "condition_label": _CONDITION_LABELS.get(int(r.condition), ""),
            "lot_id": r.lot_id, "lot_no": lots[r.lot_id].lot_no if r.lot_id in lots else "",
            "exp_date": lots[r.lot_id].exp_date if r.lot_id in lots else None,     # hạn dùng của lô (08 mục 4)
            "owner_type": r.owner_type, "owner_type_label": _OWNER_LABELS.get(int(r.owner_type), ""), "owner_id": r.owner_id,
            "qty": r.qty, "last_in_date": r.last_in_date, "last_out_date": r.last_out_date,
            "can_see_value": r.id in value_ids,
            #  Bản rà tích hợp Sản phẩm - Kho N3 (16/12/2026): ngăn của dòng tồn theo đúng luật màn Tồn kho, để tab Tồn kho ở màn
            #  Sản phẩm không cộng hàng giữ hộ / đang vận chuyển vào số dùng được. `site_kind`: site / transit / port, trống là kho
            #  cũ chưa xếp ba cấp.
            "site_name": site.name if site is not None else "", "site_kind": kind, "bucket": bucket,
        }
        if r.id in value_ids:
            item["value"], item["avg_cost"] = r.value, r.avg_cost
        items.append(item)
    return success({"total": total, "items": items,
                    "scope_message": keeper_scope_message(db, user, profile, STOCK_ENTITY)})


# ── Báo cáo kho (KB02, KB03, KB05..KB08, KB12..KB14): một đường xem, một đường xuất Excel ──────────────

_INT_FILTERS = {"warehouse", "warehouse_group", "brand", "product", "company", "supplier", "reason", "number", "doc_type", "condition",
                "lot"}
_EXPORT_KINDS = {"qty": "qty", "money": "money", "price": "price", "int": "int", "days": "int", "date": "date",
                 "percent": "percent", "bool": "bool"}


def _read_report_params(report, request: Request) -> dict:
    """Đọc giá trị lọc theo kiểu của từng ô; ô thiếu thì lấy mặc định; ô bắt buộc mà trống thì 400."""
    from datetime import date as _date

    params = {}
    for f in report.filters:
        raw = (request.query_params.get(f.key) or "").strip()
        if raw == "" and f.default is not None:
            raw = str(f.default() if callable(f.default) else f.default)
        if raw == "":
            if f.required:
                raise HTTPException(400, f"Chưa chọn ô bắt buộc: {f.label}")
            continue
        if f.type in ("date_from", "date_to"):
            try:
                params[f.key] = _date.fromisoformat(raw)
            except ValueError:
                raise HTTPException(400, f"{f.label} không đúng dạng năm-tháng-ngày") from None
        elif f.type in _INT_FILTERS:
            if not raw.lstrip("-").isdigit() or len(raw) > 18:
                raise HTTPException(400, f"{f.label} phải là số")
            params[f.key] = int(raw)
        elif f.type == "bool":
            params[f.key] = raw.lower() in ("1", "true", "yes", "on")
        elif f.type == "select":
            allowed = {str(v) for v, _ in f.options}
            if raw not in allowed:
                raise HTTPException(400, f"{f.label}: lựa chọn không hợp lệ")
            option = next(v for v, _ in f.options if str(v) == raw)
            params[f.key] = option
        else:
            params[f.key] = raw[:100]
    return params


def _run_report(code: str, request: Request, db: Session, user, *, with_summary: bool = False):
    from .report_charts import attach
    from .report_service import REPORTS_BY_CODE, ReportContext

    report = REPORTS_BY_CODE.get(code.upper())
    if report is None:
        raise HTTPException(404, "Không có báo cáo này")
    can_value = user_has_permission(db, user, VALUE_ENTITY, "read")
    ctx = ReportContext(db, user, get_perm_profile(db, user), _read_report_params(report, request), can_value)
    result = report.build(ctx)
    if with_summary:
        attach(report.code, ctx, result)
    columns = [c for c in result.columns if not c.money or can_value]
    rows = result.rows
    sort_by = (request.query_params.get("sort_by") or "").strip()
    sort_dir = (request.query_params.get("sort_dir") or "asc").strip().lower()
    sortable = {c.key for c in columns if c.sortable and c.kind != "breakdown"}
    if sort_by not in sortable:
        sort_by, sort_dir = result.default_sort or ("", "asc")
    if sort_by:
        def sort_key(row):
            value = row.get(sort_by)
            return (value is None or value == "", value.casefold() if isinstance(value, str) else value)
        present = [r for r in rows if r.get(sort_by) not in (None, "")]
        blank = [r for r in rows if r.get(sort_by) in (None, "")]
        present.sort(key=sort_key, reverse=sort_dir == "desc")
        rows = present + blank          # ô trống luôn xuống cuối cả hai chiều
    hidden = {c.key for c in result.columns} - {c.key for c in columns}
    if hidden:
        rows = [{k: v for k, v in r.items() if k not in hidden} for r in rows]
    if result.summary and not can_value:
        result.summary["items"] = [i for i in result.summary["items"] if i.get("kind") != "money"]
    return report, columns, rows, result


@router.get("/reports")
def list_stock_reports(db: Session = Depends(get_db), user=Depends(require(STOCK_ENTITY, "read"))):
    """Danh sách báo cáo kho kèm các ô lọc của từng báo cáo; giao diện dựng ô lọc theo đây.

    Quyền `stock.read`. KB01 (tồn kho) và KB04 (danh sách phiếu) có màn riêng nên không nằm ở đây. Báo cáo cần quyền xem giá
    (KB16) chỉ liệt kê cho người giữ `stock_value.read`.
    """
    from .report_service import REPORT_GROUPS, REPORTS

    can_value = user_has_permission(db, user, VALUE_ENTITY, "read")
    return success({"items": [r.as_dict() for r in REPORTS if can_value or not r.needs_value],
                    "groups": [{"key": k, "label": label} for k, label in REPORT_GROUPS]})


@router.get("/reports/overview")
def stock_report_overview(db: Session = Depends(get_db), user=Depends(require(STOCK_ENTITY, "read"))):
    """Trang tổng quan của màn Báo cáo kho (chưa chọn báo cáo): ô số và ba biểu đồ (tồn theo kho vật lý, nhập xuất 90 ngày, hàng
    lỗi và chờ hủy). Quyền `stock.read`, cùng phạm vi với các báo cáo; ô và hình tiền chỉ có khi giữ `stock_value.read`.
    """
    from .report_overview import build_overview
    from .report_service import ReportContext

    can_value = user_has_permission(db, user, VALUE_ENTITY, "read")
    return success(build_overview(ReportContext(db, user, get_perm_profile(db, user), {}, can_value)))


@router.get("/reports/{code}")
def get_stock_report(code: str, request: Request, pg: dict = Depends(pagination), db: Session = Depends(get_db),
                     user=Depends(require(STOCK_ENTITY, "read"))):
    """Một báo cáo kho theo bộ lọc: cột, các dòng (xếp, phân trang tại máy chủ), dòng tổng hoặc dòng kiểm, chú thích.

    Quyền `stock.read`, phạm vi theo pháp nhân. Cột tiền chỉ có khi giữ `stock_value.read`; dòng của công ty ngoài phạm vi
    xem giá thì ô tiền trống. Ô lọc `company_id` (KB02, KB03, KB05, KB14, KB15, KB16) chỉ thu hẹp trong phạm vi đó: công ty
    ngoài phạm vi trả danh sách rỗng, không 403. Thiếu ô lọc bắt buộc hoặc giá trị sai kiểu: 400.
    """
    from .report_charts import strip_money

    report, columns, rows, result = _run_report(code, request, db, user, with_summary=True)
    page = rows[pg["offset"]:pg["offset"] + pg["limit"]]
    tiles, chart = strip_money(result.tiles, result.chart, user_has_permission(db, user, VALUE_ENTITY, "read"))
    return success({"code": report.code, "title": report.title, "columns": [c.as_dict() for c in columns], "total": len(rows),
                    "items": page, "summary": result.summary, "notes": result.notes, "tiles": tiles, "chart": chart})


@router.get("/reports/{code}/export")
def export_stock_report(code: str, request: Request, db: Session = Depends(get_db),
                        user=Depends(require(STOCK_ENTITY, "export"))):
    """Xuất Excel một báo cáo kho theo đúng bộ lọc và thứ tự đang xem.

    Quyền `stock.export`; che tiền và lọc công ty như đường xem. Quá trần số dòng của tệp xuất: 400, lọc hẹp lại.
    Đầu tệp có khối chữ (tên báo cáo, kỳ, bộ lọc ghi bằng tên, người xuất, giờ xuất), cuối bảng có dòng Tổng cho cột số lượng
    và tiền (KB16 đã có dòng Kho tổng nên không thêm).
    """
    from app.core.audit import record
    from app.core.export_xlsx import Col, xlsx_response

    report, columns, rows, _ = _run_report(code, request, db, user)
    out_cols, out_rows = [], []
    for c in columns:
        out_cols.append(Col(c.key, c.label, _EXPORT_KINDS.get(c.kind, "text"), width=14 if c.kind != "text" else 22))
    for row in rows:
        item = dict(row)
        for c in columns:
            if c.kind == "breakdown" and isinstance(item.get(c.key), dict):
                item[c.key] = "; ".join(f"{k}: {v.normalize():f}" if hasattr(v, "normalize") else f"{k}: {v}"
                                        for k, v in item[c.key].items())
        out_rows.append(item)
    record(db, user.id, STOCK_ENTITY, 0, "export", f"Xuất báo cáo {report.code} {report.title}: {len(out_rows)} dòng")
    totals = [] if report.code in _OWN_TOTAL_ROW else [c.key for c in columns if c.kind in _TOTAL_KINDS]
    return xlsx_response(f"bao-cao-kho-{report.code.lower()}", out_cols, out_rows, report.title[:31],
                         header_lines=_export_header(report, request, db, user), total_keys=totals, tidy_numbers=True)


#  Mọi mẫu có khối đầu tệp và dòng Tổng (soát Báo cáo kho 21/12/2026). KB14 cũng vậy: chủ dự án chốt chưa cần nạp thẳng tệp vào Misa.
#  Cột được cộng ở dòng Tổng: số lượng và tiền. Đơn giá, số ngày, phần trăm không cộng.
_TOTAL_KINDS = {"qty", "money"}
#  Báo cáo đã có dòng tổng trong bảng (KB16 dòng cuối Kho tổng): không thêm dòng Tổng, kẻo cộng hai lần (mở tệp thật trên dev 21/12).
_OWN_TOTAL_ROW = {"KB16"}


def _gone_label(value) -> str:
    """Chữ bộ lọc khi mã không còn trong danh mục (đã xóa): không bao giờ ghi id trơn kiểu `#1` (soát dev 21/12)."""
    return f"đã xóa (mã {value})"


def _export_header(report, request: Request, db: Session, user) -> list[str]:
    """Khối chữ đầu tệp Excel: tên báo cáo, kỳ, bộ lọc ghi bằng TÊN (không ghi id), người xuất, giờ xuất (giờ VN)."""
    from datetime import datetime, timedelta

    from app.modules.employee.model import Employee
    from app.modules.supplier.model import Supplier
    from .report_service import _warehouse_labels

    params = _read_report_params(report, request)
    lines = [f"{report.code} {report.title}"]
    date_from, date_to = params.get("date_from"), params.get("date_to")
    if date_to and not any(f.type == "date_from" for f in report.filters):
        lines.append(f"Tính đến ngày: {date_to:%d/%m/%Y}")      # KB16 chỉ có một ô ngày
    elif date_from or date_to:
        lines.append("Kỳ: " + " đến ".join(d.strftime("%d/%m/%Y") if d else "..." for d in (date_from, date_to)))
    parts = []
    for f in report.filters:
        if f.type in ("date_from", "date_to") or f.key not in params:
            continue
        value = params[f.key]
        if f.type == "bool":
            if not value:
                continue
            text = "có"
        elif f.type == "select":
            text = dict(f.options).get(value, str(value))
        elif f.type in ("warehouse", "warehouse_group"):
            text = _warehouse_labels(db, [value]).get(value, _gone_label(value))
        elif f.type == "company":
            text = (db.query(Company.name).filter(Company.id == value).scalar()) or _gone_label(value)
        elif f.type == "brand":
            text = (db.query(ProductBrand.name).filter(ProductBrand.id == value).scalar()) or _gone_label(value)
        elif f.type == "product":
            row = db.query(Product.code, Product.name).filter(Product.id == value).first()
            text = f"{row[0]} {row[1]}" if row else _gone_label(value)
        elif f.type == "supplier":
            text = (db.query(Supplier.name).filter(Supplier.id == value).scalar()) or _gone_label(value)
        elif f.type == "reason":
            text = (db.query(StockReason.name).filter(StockReason.id == value).scalar()) or _gone_label(value)
        elif f.type == "doc_type":
            text = _DOC_TYPE_LABELS.get(value, str(value))
        elif f.type == "condition":
            text = _CONDITION_LABELS.get(value, str(value))
        elif f.type == "lot":
            text = (db.query(StockLot.lot_no).filter(StockLot.id == value).scalar()) or _gone_label(value)
        else:
            text = str(value)
        label = f.label.split(" (", 1)[0]
        parts.append(f"{label}: {text}")
    lines.append("Bộ lọc: " + ("; ".join(parts) if parts else "không lọc"))
    name = (db.query(Employee.full_name).filter(Employee.id == user.employee_id).scalar()
            if user.employee_id else None)
    lines.append(f"Người xuất: {name or user.email or f'Tài khoản #{user.id}'}")
    lines.append(f"Giờ xuất: {(datetime.utcnow() + timedelta(hours=7)).strftime('%d/%m/%Y %H:%M')}")
    return lines
