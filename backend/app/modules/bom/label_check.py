"""Nhãn giữa các định mức của cùng một mã phải CÙNG TÊN (duoc-CR-928, anh Được 29/12/2026).

Một mã có nhiều định mức (nhiều nơi làm, nhiều quy cách) nhưng dán chung một tên nhãn; lệch tên là in nhầm nhãn. Luật:
  * chỉ xét bản nháp, chờ duyệt, hiệu lực; bản hết hiệu lực bỏ qua vì không sửa được nữa;
  * tên nhãn = tên của mã ở dòng loại *Nhãn*, dòng chưa có mã thì lấy phần chữ gõ tay; so không kể hoa thường và khoảng trắng thừa;
  * bản có nhiều dòng *Nhãn* (mặt trước, mặt sau) so cả bộ tên, không kể thứ tự;
  * tên chuẩn là bộ tên nhiều bản dùng nhất; bằng nhau thì theo bản mặc định, rồi bản lập trước;
  * bản không có dòng *Nhãn* là thiếu, khi mã là thành phẩm hoặc khi bản khác của mã đó có nhãn.
Tính lúc đọc, không lưu, không chặn lưu. Dòng *Nhãn* gắn nhầm mã thuộc loại người xem không được thấy thì bỏ qua (`line_conds`).
"""
from collections import Counter
from dataclasses import dataclass, field
from typing import Iterable

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core import bom_codes as bc
from app.core.product_codes import ItemRole
from app.modules.product.model import Product

from .model import Bom, BomLine
from .production_usage import find_used_boms

MISSING = "missing"
DIFFERENT = "different"


@dataclass
class LabelBom:
    """Một bản kèm các dòng nhãn `{line_id, component_id, line_no, code, name}`; `problem` trống là đúng."""

    bom_id: int
    code: str
    version_no: int
    is_default: bool
    labels: list[dict] = field(default_factory=list)
    problem: str | None = None

    @property
    def key(self) -> tuple[str, ...]:
        return tuple(sorted({normalize_name(label["name"]) for label in self.labels}))


def normalize_name(name: str) -> str:
    return " ".join((name or "").split()).casefold()


def judge_labels(boms: list[LabelBom], *, is_finished: bool) -> LabelBom | None:
    """Ghi `problem` cho từng bản của MỘT mã; trả bản mang tên chuẩn, `None` khi chưa bản nào có nhãn."""
    labelled = [b for b in boms if b.labels]
    votes = Counter(b.key for b in labelled)
    expected = min(labelled, key=lambda b: (-votes[b.key], not b.is_default, b.version_no, b.bom_id), default=None)
    for b in boms:
        if not b.labels:
            b.problem = MISSING if is_finished or expected else None
        elif b.key != expected.key:
            b.problem = DIFFERENT
    return expected


def load_label_boms(db: Session, *conds, line_conds: Iterable = ()) -> dict[int, tuple[bool, list[LabelBom]]]:
    """`{id mã: (là thành phẩm, các bản còn dùng)}`: hai truy vấn bất kể số mã. `line_conds`: chỉ xét dòng người xem được thấy."""
    kept = (Bom.status.in_(bc.NOT_RETIRED), *conds)
    out: dict[int, tuple[bool, list[LabelBom]]] = {}
    by_id: dict[int, LabelBom] = {}
    for r in db.execute(select(Bom.id, Bom.code, Bom.version_no, Bom.is_default, Bom.product_id, Product.item_role)
                        .join(Product, Product.id == Bom.product_id).where(*kept).order_by(Bom.version_no, Bom.id)):
        by_id[r.id] = LabelBom(r.id, r.code, r.version_no, bool(r.is_default))
        out.setdefault(r.product_id, (r.item_role == int(ItemRole.FINISHED), []))[1].append(by_id[r.id])
    for r in db.execute(select(BomLine.bom_id, BomLine.id, BomLine.component_id, BomLine.line_no, BomLine.component_code, BomLine.component_text, Product.name)
                        .join(Bom, Bom.id == BomLine.bom_id).outerjoin(Product, Product.id == BomLine.component_id)
                        .where(*kept, *line_conds, BomLine.line_role == int(bc.BomLineRole.LABEL)).order_by(BomLine.line_no, BomLine.id)):
        if r.bom_id in by_id:
            by_id[r.bom_id].labels.append({"line_id": r.id, "component_id": r.component_id, "line_no": r.line_no,
                                           "code": r.component_code, "name": r.name or r.component_text})
    return out


def check_product_labels(db: Session, product_id: int, *conds, line_conds: Iterable = ()) -> dict:
    """Kết quả kiểm nhãn của một mã; `items` chỉ gồm bản cần sửa, rỗng là mọi bản đã khớp.

    `can_fix_label`: bản đang hiệu lực chưa sản xuất lần nào nên sửa thẳng mã nhãn được (`label_fix_service`).
    """
    is_finished, boms = load_label_boms(db, Bom.product_id == product_id, *conds, line_conds=line_conds).get(product_id, (False, []))
    expected = judge_labels(boms, is_finished=is_finished)
    wrong = {b.bom_id: b for b in boms if b.problem}
    rows = {b.id: b for b in db.scalars(select(Bom).where(Bom.id.in_(wrong)))} if wrong else {}
    active = [b for b in rows.values() if b.status == bc.BomStatus.ACTIVE]
    used = find_used_boms(db, active) if active else set()
    return {
        "expected_names": [label["name"] for label in expected.labels] if expected else [],
        "expected_labels": expected.labels if expected else [],
        "expected_bom_code": expected.code if expected else "",
        "matching_bom_codes": [b.code for b in boms if b.labels and not b.problem],
        "items": [{"id": b.bom_id, "code": b.code, "status": rows[b.bom_id].status,
                   "status_label": bc.BOM_STATUS_SET.label_of(str(rows[b.bom_id].status)),
                   "problem": b.problem, "labels": b.labels,
                   "can_fix_label": rows[b.bom_id].status == bc.BomStatus.ACTIVE and b.bom_id not in used} for b in wrong.values() if b.bom_id in rows],
    }


def should_retire_replaced(db: Session, source: Bom, revision: Bom) -> bool:
    """Bản sửa sắp lên hiệu lực có làm bản cũ hết hiệu lực không: chỉ khi hai bản khác tên nhãn và bản cũ mới là bản sai.

    Bản sửa chưa có nhãn, hoặc bản cũ đang khớp tên chuẩn của các bản còn lại (tức bản sửa mới lệch), thì giữ bản cũ.
    """
    _finished, boms = load_label_boms(db, Bom.product_id == source.product_id).get(source.product_id, (False, []))
    keys = {b.bom_id: b.key for b in boms}
    if not keys.get(revision.id) or keys.get(source.id) == keys[revision.id]:
        return False
    expected = judge_labels([b for b in boms if b.bom_id not in (source.id, revision.id)], is_finished=False)
    return expected is None or expected.key != keys.get(source.id)


def scan_label_problems(db: Session, *conds, line_conds: Iterable = ()) -> dict[int, dict]:
    """Mọi mã có nhãn thiếu hoặc khác tên: `{id mã: {detail, bom_id}}`, cho báo cáo *Dữ liệu chưa sạch*."""
    out: dict[int, dict] = {}
    for product_id, (is_finished, boms) in load_label_boms(db, *conds, line_conds=line_conds).items():
        judge_labels(boms, is_finished=is_finished)
        wrong = [b for b in boms if b.problem]
        if wrong:
            parts = [f"{b.code} " + ("chưa có nhãn" if b.problem == MISSING else
                                     "khác tên ở dòng " + ", ".join(str(label["line_no"]) for label in b.labels)) for b in wrong[:3]]
            more = f" và {len(wrong) - 3} bản khác" if len(wrong) > 3 else ""
            out[product_id] = {"detail": "; ".join(parts) + more, "bom_id": wrong[0].bom_id}
    return out
