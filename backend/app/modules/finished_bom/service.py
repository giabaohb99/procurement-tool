"""Định mức thành phẩm (BĐM) — đọc, gợi ý từ định mức bao bì, lưu nháp, duyệt. Xem docstring `model.py` vì sao tách khỏi định mức
bao bì. Bản đã duyệt là nguồn vật tư cho kế hoạch NVL và lệnh gia công (`production_order.material_plan.bom_for`)."""
from datetime import datetime
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.core.decision_codes import DecisionAction
from app.core.packaging_price_codes import PackagingRole
from app.core.production_codes import FinishedBomRole as R, FinishedBomStatus as S, SupplySource, label_of
from app.modules.decision_log.service import record_decision
from app.modules.product.model import Product

from .model import FinishedBom, FinishedBomLine

ENTITY = "product"      # vết quyết định gắn lên trang sản phẩm (không có khóa quyền riêng)
_PACKAGING_TO_ROLE = {PackagingRole.BOTTLE: R.CONTAINER, PackagingRole.CAP: R.CAP, PackagingRole.LABEL: R.LABEL,
                      PackagingRole.CARTON_LABEL: R.CARTON_LABEL, PackagingRole.CARTON: R.CARTON}
_Q6 = Decimal("0.000001")


def bom_of(db: Session, fg_code: str) -> FinishedBom | None:
    return db.query(FinishedBom).filter(FinishedBom.fg_code == fg_code).first()


def lines_of(db: Session, bom_id: int) -> list[FinishedBomLine]:
    return (db.query(FinishedBomLine).filter(FinishedBomLine.bom_id == bom_id)
            .order_by(FinishedBomLine.line_no, FinishedBomLine.id).all())


def approved_lines(db: Session, fg_code: str) -> list[FinishedBomLine] | None:
    """Dòng của BĐM ĐÃ DUYỆT; None khi mã chưa có BĐM hoặc bản đang là nháp (nơi gọi lùi về định mức bao bì)."""
    bom = bom_of(db, fg_code)
    if bom is None or bom.status != S.APPROVED:
        return None
    return lines_of(db, bom.id)


def _materials(db: Session, codes: set[str]) -> dict[str, Product]:
    return {p.code: p for p in db.query(Product).filter(Product.code.in_(codes))} if codes else {}


def _btp_suggestion(db: Session, product: Product) -> dict | None:
    """BTP ruột lấy từ thuộc tính "Mã BTP ruột"; số dùng = Thể tích quy đổi (g / ml) / 1000 khi BTP tính theo kg."""
    from app.modules.item_master.model import Attribute, ProductAttribute

    vals = dict(db.query(Attribute.code, ProductAttribute)
                .join(ProductAttribute, ProductAttribute.attribute_id == Attribute.id)
                .filter(ProductAttribute.product_id == product.id,
                        Attribute.code.in_(["ma_btp_ruot", "the_tich_quy_doi", "trong_luong_sp"])).all())
    code = (vals["ma_btp_ruot"].value_text or "").strip() if "ma_btp_ruot" in vals else ""
    if not code:
        return None
    btp = db.query(Product).filter(Product.code == code).first()
    unit = (btp.unit if btp else "") or "Kg"
    grams = next((vals[k].value_num for k in ("the_tich_quy_doi", "trong_luong_sp") if k in vals and vals[k].value_num),
                 None)
    qty = float((Decimal(grams) / 1000).quantize(_Q6)) if grams and unit.lower() == "kg" else None
    return {"material_code": code, "role": int(R.BTP), "qty_per_unit": qty, "unit": unit,
            "supply_source": int(SupplySource.COMPANY), "note": ""}


def suggest(db: Session, product: Product) -> list[dict]:
    """Gợi ý dòng cho BĐM chưa lập: BTP ruột (thuộc tính) + thành phần định mức bao bì. Người lập sửa rồi mới lưu."""
    from app.modules.product.related_service import get_packaging

    out = []
    btp = _btp_suggestion(db, product)
    if btp:
        out.append(btp)
    pack = get_packaging(db, product)
    for p in pack["parts"]:
        out.append({"material_code": p["code"], "role": int(_PACKAGING_TO_ROLE.get(PackagingRole(p["role"]), R.OTHER)),
                    "qty_per_unit": p["qty_per_unit"], "unit": p.get("unit") or "",
                    "supply_source": int(SupplySource.COMPANY), "note": ""})
    return out


def serialize(db: Session, product: Product) -> dict:
    from app.core.audit import resolve_actor

    bom = bom_of(db, product.code)
    raw = [{"material_code": ln.material_code, "role": ln.role, "qty_per_unit": float(ln.qty_per_unit), "unit": ln.unit,
            "supply_source": ln.supply_source, "note": ln.note} for ln in lines_of(db, bom.id)] if bom else suggest(db, product)
    mats = _materials(db, {r["material_code"] for r in raw})
    lines = []
    for r in raw:
        m = mats.get(r["material_code"])
        lines.append({**r, "material_name": m.name if m else "", "material_id": m.id if m else 0,
                      "unit": r["unit"] or (m.unit if m else "") or "",
                      "role_label": label_of("finished_bom_role", r["role"]),
                      "supply_source_label": label_of("supply_source", r["supply_source"])})
    if bom is None:
        return {"exists": False, "suggested": bool(lines), "status": 0, "status_label": "", "note": "", "lines": lines,
                "approved_by_name": "", "approved_at": None, "updated_at": None}
    return {"exists": True, "suggested": False, "id": bom.id, "status": bom.status,
            "status_label": label_of("finished_bom_status", bom.status), "note": bom.note, "lines": lines,
            "approved_by_name": resolve_actor(db, bom.approved_by) if bom.approved_by else "",
            "approved_at": bom.approved_at.isoformat() if bom.approved_at else None,
            "updated_at": bom.updated_at.isoformat() if bom.updated_at else None}


def save(db: Session, product: Product, data, user) -> FinishedBom:
    """Lưu BĐM (thay toàn bộ dòng). Lưu là về NHÁP — bản đã duyệt sửa xong phải duyệt lại mới dùng cho lệnh gia công."""
    codes = [ln.material_code for ln in data.lines]
    dup = sorted({c for c in codes if codes.count(c) > 1})
    if dup:
        raise HTTPException(422, "Mỗi vật tư chỉ một dòng, đang lặp: " + ", ".join(dup))
    if product.code in codes:
        raise HTTPException(422, "Định mức không chứa chính mã thành phẩm")
    mats = _materials(db, set(codes))
    missing = [c for c in codes if c not in mats]
    if missing:
        raise HTTPException(422, "Mã vật tư không có trong danh mục: " + ", ".join(missing[:10]))
    bom = bom_of(db, product.code)
    was_approved = bom is not None and bom.status == S.APPROVED
    if bom is None:
        bom = FinishedBom(fg_code=product.code, created_by=user.id)
        db.add(bom)
        db.flush()
    db.query(FinishedBomLine).filter(FinishedBomLine.bom_id == bom.id).delete()
    for i, ln in enumerate(data.lines, start=1):
        db.add(FinishedBomLine(bom_id=bom.id, line_no=i, material_code=ln.material_code, role=int(ln.role),
                               qty_per_unit=Decimal(ln.qty_per_unit).quantize(_Q6),
                               unit=(ln.unit or mats[ln.material_code].unit or "").strip(),
                               supply_source=int(ln.supply_source), note=ln.note.strip()))
    bom.note, bom.status, bom.updated_by = data.note.strip(), int(S.DRAFT), user.id
    bom.approved_by, bom.approved_at = 0, None
    record_decision(db, user.id, ENTITY, product.id, DecisionAction.CHANGE_BOM, doc_code=product.code,
                    evidence=[("Định mức thành phẩm", f"{len(data.lines)} dòng"),
                              ("Trạng thái", "Về nháp, chờ duyệt lại" if was_approved else "Nháp")])
    db.flush()
    return bom


def approve(db: Session, product: Product, user) -> FinishedBom:
    bom = bom_of(db, product.code)
    if bom is None or not lines_of(db, bom.id):
        raise HTTPException(400, f"Mã {product.code} chưa có định mức thành phẩm để duyệt")
    if bom.status == S.APPROVED:
        raise HTTPException(400, "Định mức này đã duyệt")
    bom.status, bom.approved_by, bom.approved_at, bom.updated_by = int(S.APPROVED), user.id, datetime.now(), user.id
    record_decision(db, user.id, ENTITY, product.id, DecisionAction.APPROVE, doc_code=product.code,
                    evidence=[("Định mức thành phẩm", f"{len(lines_of(db, bom.id))} dòng")])
    db.flush()
    return bom
