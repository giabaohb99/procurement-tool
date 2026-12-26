"""Khung chung của hai báo cáo điều thiếu (B09, B16, duoc-CR-915): đếm theo từng điều, lọc, xếp, phân trang, dựng tệp.

Mỗi báo cáo đưa vào một `IssueScan`: điều tính được bằng SQL là biểu thức trên `Product` (`conditions`), điều phải tính bằng hàm có sẵn
(giấy tờ pháp lý, tỷ trọng, cổ chai) là `{id mã: chi tiết}` (`found`). Một câu đọc cờ của mọi mã trong phạm vi lọc theo đúng thứ tự xếp, số
đếm và phân trang làm trong bộ nhớ (vài nghìn tới hơn mười nghìn dòng số), rồi một câu lấy chữ cho trang. Số truy vấn không phụ thuộc số mã.
"""
from dataclasses import dataclass, field

from fastapi import HTTPException
from sqlalchemy import case, select
from sqlalchemy.orm import Session

from app.core.export_stream import hold_export_slot, iter_rows_by_chunk
from app.core.export_xlsx import Col, check_row_limit
from app.core.sort_order import build_blank_last_order, with_stable_tiebreak
from app.modules.catalog.model import Unit
from app.modules.export_log.xlsx_log import finish_xlsx_stream
from app.modules.product.model import Product, ProductBrand

from .issue_catalog import Issue

MAX_EXPORT_ROWS = 30_000
SORT_KEYS = {"code": Product.code, "name": Product.name, "brand_name": ProductBrand.name}
COUNT_KEY = "issue_count"


@dataclass
class IssueScan:
    issues: list[Issue]
    conditions: dict = field(default_factory=dict)            # khóa -> biểu thức SQL trên `Product`
    found: dict[str, dict[int, dict]] = field(default_factory=dict)   # khóa -> {id mã: {detail, bom_id...}}


def _sort(sort_by: str | None, sort_dir: str | None) -> tuple[str, str]:
    key, direction = (sort_by or "").strip() or "code", (sort_dir or "asc").lower()
    if direction not in ("asc", "desc"):
        raise HTTPException(422, "sort_dir phải là asc hoặc desc")
    if key != COUNT_KEY and key not in SORT_KEYS:
        raise HTTPException(422, "Khóa xếp không hợp lệ: " + ", ".join(sorted([*SORT_KEYS, COUNT_KEY])))
    return key, direction


def scan_products(query, scan: IssueScan, wanted: set[str], sort_by: str | None, sort_dir: str | None):
    """`(danh sách (id, khóa điều thiếu) theo thứ tự xếp, số đếm từng điều, số liệu biểu đồ)`. Số đếm và biểu đồ KHÔNG chịu lọc theo điều, để bấm qua lại vẫn thấy đủ."""
    key, direction = _sort(sort_by, sort_dir)
    order = build_blank_last_order(SORT_KEYS.get(key, Product.code), direction if key != COUNT_KEY else "asc")
    sql_keys = list(scan.conditions)
    rows = (query.outerjoin(ProductBrand, ProductBrand.id == Product.brand_id)
            .with_entities(Product.id, *[case((scan.conditions[k], 1), else_=0) for k in sql_keys])
            .order_by(*with_stable_tiebreak(order, Product.id)).all())
    position = {k: n for n, k in enumerate(sql_keys, start=1)}
    keys = [i.key for i in scan.issues]
    counts, hits = dict.fromkeys(keys, 0), []
    department_of = {i.key: i.department for i in scan.issues}
    by_department, by_size = dict.fromkeys(department_of.values(), 0), {}
    for row in rows:
        pid = row[0]
        mine = [k for k in keys if (row[position[k]] if k in position else pid in scan.found.get(k, ()))]
        for k in mine:
            counts[k] += 1
        for name in {department_of[k] for k in mine}:
            by_department[name] += 1
        if mine:
            by_size[len(mine)] = by_size.get(len(mine), 0) + 1
        if mine and (not wanted or wanted.intersection(mine)):
            hits.append((pid, mine))
    if key == COUNT_KEY:
        hits.sort(key=lambda h: len(h[1]) if direction == "asc" else -len(h[1]))      # xếp ổn định: cùng số thì theo mã
    charts = {"scanned": len(rows), "affected": sum(by_size.values()),
              "departments": [{"name": n, "count": c} for n, c in by_department.items()],
              "issue_counts": [{"issues": n, "count": by_size[n]} for n in sorted(by_size)]}
    return hits, counts, charts


def _load_products(db: Session, ids: list[int]) -> dict[int, dict]:
    if not ids:
        return {}
    stmt = (select(Product.id, Product.code, Product.name, Product.item_role, Product.item_group, Product.legal_name_id,
                   Product.stock_unit_id, Product.design_status, Unit.name.label("unit_name"),
                   ProductBrand.name.label("brand_name"))
            .outerjoin(ProductBrand, ProductBrand.id == Product.brand_id).outerjoin(Unit, Unit.id == Product.stock_unit_id)
            .where(Product.id.in_(ids)))
    out = {}
    for r in db.execute(stmt).mappings():
        row = Product(item_role=r["item_role"], design_status=r["design_status"], biz_status=1, legal_status=0)
        out[r["id"]] = {"id": r["id"], "code": r["code"], "name": r["name"], "item_role": r["item_role"],
                        "item_role_label": row.item_role_label, "item_group": r["item_group"], "brand_name": r["brand_name"] or "",
                        "unit_name": r["unit_name"] or "", "stock_unit_id": r["stock_unit_id"],
                        "legal_name_id": r["legal_name_id"], "design_status_label": row.design_status_label}
    return out


def build_rows(db: Session, hits: list[tuple[int, list[str]]], scan: IssueScan) -> list[dict]:
    """Dòng của một trang: thông tin mã kèm từng điều thiếu (nhãn, chi tiết, chỗ sửa). Mã không còn thì bỏ qua."""
    products = _load_products(db, [pid for pid, _ in hits])
    by_key = {i.key: i for i in scan.issues}
    out = []
    for pid, keys in hits:
        row = products.get(pid)
        if row is None:
            continue
        issues = []
        for k in keys:
            extra = scan.found.get(k, {}).get(pid) or {}
            detail = extra.get("detail", "")
            if k == "design_pending":
                detail = row["design_status_label"]
            elif k == "unit_no_category":
                detail = row["unit_name"]
            elif k == "no_attributes":
                detail = row["item_group"]
            issues.append({"key": k, "label": by_key[k].label, "department": by_key[k].department, "detail": detail,
                           "bom_id": extra.get("bom_id")})
        departments = list(dict.fromkeys(i["department"] for i in issues))
        out.append({**{k: v for k, v in row.items() if k != "design_status_label"}, "issues": issues,
                    "issue_count": len(issues), "departments": departments})
    return out


def build_page(db: Session, query, scan: IssueScan, wanted: set[str], sort_by, sort_dir, offset: int, limit: int) -> dict:
    hits, counts, charts = scan_products(query, scan, wanted, sort_by, sort_dir)
    return {"total": len(hits), "items": build_rows(db, hits[offset:offset + limit], scan),
            "summary": [{"key": i.key, "label": i.label, "department": i.department, "count": counts[i.key]} for i in scan.issues],
            "charts": charts}


def export_rows(db: Session, user, query, scan: IssueScan, wanted: set[str], sort_by, sort_dir, file_stem: str, sheet: str,
                filters: dict):
    """Tệp Excel cùng dòng và thứ tự với màn: mỗi điều một cột đánh dấu, thêm cột chi tiết và bộ phận cần xử lý."""
    with hold_export_slot():
        hits, _, _ = scan_products(query, scan, wanted, sort_by, sort_dir)
        check_row_limit(len(hits), MAX_EXPORT_ROWS)
        keys_of = dict(hits)

        def load(part: list[int]) -> list[dict]:
            rows = build_rows(db, [(pid, keys_of[pid]) for pid in part], scan)
            for r in rows:
                mine = {i["key"] for i in r["issues"]}
                r.update({f"has_{i.key}": i.key in mine for i in scan.issues})
                r["department_text"] = ", ".join(r["departments"])
                r["detail_text"] = "; ".join(f"{i['label']}: {i['detail']}" for i in r["issues"] if i["detail"])
            return rows

        columns = [Col("code", "Mã", width=18), Col("name", "Tên", width=32), Col("item_role_label", "Loại mã", width=16),
                   Col("brand_name", "Thương hiệu", width=16), Col("issue_count", "Số điều cần sửa", kind="int", width=14),
                   *[Col(f"has_{i.key}", i.label, kind="bool", width=18) for i in scan.issues],
                   Col("detail_text", "Chi tiết", width=48), Col("department_text", "Bộ phận cần xử lý", width=24)]
        return finish_xlsx_stream(db, user, "product", file_stem, columns, iter_rows_by_chunk(list(keys_of), load), sheet, filters)
