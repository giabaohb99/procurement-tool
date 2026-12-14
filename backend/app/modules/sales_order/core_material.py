"""Dòng công thức chọn được theo tên pháp lý trên đơn hàng, và màu BTP ruột đọc từ tên ruột (10/12/2026).

Mã NL / BTP ruột là **bảo mật cấp 2**: kinh doanh không được thấy mã, chỉ thấy tên pháp lý và chọn *dòng* (V1, V2…) của tên
pháp lý đó. Ruột của một tên pháp lý gồm dòng BTP trong BĐM thành phẩm các mã HH cùng tên pháp lý, cộng các mã BTP mang tên
pháp lý trong tên (`BTPM - Thuốc trừ sâu - TENPL 35WG - V1 - Cốm - Trắng ngà`). Tên ruột theo khuôn
`<loại> - <nhóm> - <tên pháp lý> - <dòng> - <dạng> - <màu>`, nên dòng = "Dòng V1" và Màu BTP ruột = "Dạng cốm màu trắng ngà",
đúng cách sổ đặt hàng KD ghi. Tên không theo khuôn thì bỏ qua. Đường API chỉ trả dòng + màu + mã HH đang dùng, KHÔNG trả mã ruột.
"""
from sqlalchemy.orm import Session

from app.core.production_codes import FinishedBomRole

_MIN_PARTS = 6
_LIQUID_FORMS = ("nước", "gel", "dung dịch", "lỏng")


def parse_core_name(name: str) -> tuple[str, str]:
    """"BTPM - Thuốc trừ sâu - TENPL 35WG - V1 - Cốm - Trắng ngà" -> ("Dòng V1", "Dạng cốm màu trắng ngà");
    "... - V2 - Nước - Đỏ" -> ("Dòng V2", "Nước đỏ"); sai khuôn thì ("", "")."""
    parts = [p.strip() for p in (name or "").split(" - ")]
    if len(parts) < _MIN_PARTS or not all(parts[-3:]):
        return "", ""
    form, color = parts[-2].lower(), parts[-1].lower()
    #  Sổ KD ghi dạng lỏng là "Nước đỏ", "Gel nâu đen"; dạng rắn là "Dạng cốm màu trắng ngà".
    shown = f"{form.capitalize()} {color}" if form in _LIQUID_FORMS else f"Dạng {form} màu {color}"
    return f"Dòng {parts[-3]}", shown


def _bom_cores(db: Session, fg_codes: list[str]) -> dict[str, list[str]]:
    """{mã ruột: [mã HH dùng ruột đó]} theo dòng BTP của BĐM thành phẩm."""
    from app.modules.finished_bom.model import FinishedBom, FinishedBomLine

    if not fg_codes:
        return {}
    rows = (db.query(FinishedBom.fg_code, FinishedBomLine.material_code)
            .join(FinishedBomLine, FinishedBomLine.bom_id == FinishedBom.id)
            .filter(FinishedBom.fg_code.in_(fg_codes), FinishedBomLine.role == int(FinishedBomRole.BTP)).all())
    out: dict[str, list[str]] = {}
    for fg, code in rows:
        out.setdefault(code, []).append(fg)
    return out


def formula_line_options(db: Session, legal_name: str, product_code: str = "") -> dict:
    """Các dòng công thức của một tên pháp lý (kèm màu BTP ruột và mã HH đang dùng), và dòng mặc định của mã hàng đang chọn.
    Không trả mã ruột."""
    from app.modules.product.model import Product

    legal = (legal_name or "").strip()
    product_code = (product_code or "").strip()
    fgs = [c for (c,) in db.query(Product.code).filter(Product.legal_name == legal)] if legal else []
    used = _bom_cores(db, sorted(set(fgs) | ({product_code} if product_code else set())))
    named = ([c for (c,) in db.query(Product.code).filter(Product.code.like("BTP%"),
                                                         Product.name.like(f"% - {legal} - %"))] if legal else [])
    codes = sorted(set(used) | set(named))
    names = dict(db.query(Product.code, Product.name).filter(Product.code.in_(codes)).all()) if codes else {}
    lines: dict[str, dict] = {}
    default = ""
    for code in codes:
        line, color = parse_core_name(names.get(code, ""))
        if not line:
            continue
        item = lines.setdefault(line, {"line": line, "btp_color": color, "used_by": []})
        item["used_by"] = sorted(set(item["used_by"]) | set(used.get(code, [])))
        if product_code and product_code in used.get(code, []) and not default:
            default = line
    return {"legal_name": legal, "items": sorted(lines.values(), key=lambda x: x["line"]), "default_line": default}
