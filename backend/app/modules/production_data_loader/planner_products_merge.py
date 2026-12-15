"""Hợp nhất một dòng nguồn vào mã đã có ở dòng trước (duoc-CR-822): tách khỏi `planner_products.py` cho dưới 200 dòng.

Cùng vai là lặp (L19, lấy dòng đầu); khác vai thì điền ô trống và ghi L04 khi khác. Là mixin của `ProductPlanner` (dùng `self.plan`, `self._unit`...).
"""
from app.modules.catalog.name_key import normalize_name_key

from .plan_model import LEVEL_INFO, SKIP
from .source_rows import SourceRow


class MergeMixin:
    def _merge(self, cand, row: SourceRow, code: str, name: str, unit_text: str) -> None:
        """Mã đã có ở dòng trước: cùng vai là lặp (L19, lấy dòng đầu); khác vai thì điền ô trống và ghi L04 khi khác."""
        if cand.role == row.role:
            return self.plan.reject("L19", row.role, row.row_no, code, "code", "mã lặp trong cùng sheet, lấy dòng đầu")
        if normalize_name_key(name) != normalize_name_key(cand.values.get("name", "")):
            self.plan.disc("L04", LEVEL_INFO, row.role, row.row_no, code, "name", f"khác sheet {cand.role}: giữ giá trị sheet đó", name[:60], SKIP)
        from .planner_products import Candidate
        probe = Candidate(code, cand.key, row.role, row.row_no, rows=[row])
        self._unit(probe, row, unit_text)
        self._group(probe, row)
        if row.role == "master_list":
            self._master_fields(probe, row)
            cand.brand_code = cand.brand_code or probe.brand_code
            cand.legal_key = cand.legal_key or probe.legal_key
        for fname, value in probe.values.items():
            if fname == "item_role":
                continue
            if fname not in cand.values:
                cand.values[fname] = value
            elif cand.values[fname] != value and fname in ("stock_unit_id", "item_group_id"):
                self.plan.disc("L04", LEVEL_INFO, row.role, row.row_no, code, fname, f"khác sheet {cand.role}: giữ giá trị sheet đó", "", SKIP)
        cand.rows.append(row)
        self.plan.row_op(row.role, SKIP)
        self.plan.stats[(row.role, "gop_vao_ma_co_san")] += 1
