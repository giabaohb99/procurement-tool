"""Dựng bản tóm tắt chỉ có SỐ ĐẾM từ kế hoạch (duoc-CR-822, phase 03 mục 1): dùng chung cho sheet `tong-hop` và tệp `.md`."""
from collections import Counter

from .plan_model import ADD, LOAI, REJECT, SKIP, UPDATE, Plan
from .source_rows import SheetResult

Section = tuple[str, list[list]]


def _pct(part: int, whole: int) -> str:
    return f"{part * 100 / whole:.1f}%" if whole else "0.0%"


def build_sections(plan: Plan, results: dict[str, SheetResult], context: dict) -> list[Section]:
    sections: list[Section] = [("Chạy thử", [[k, v] for k, v in context.items()])]
    rows = [["vai", "sheet", "dòng tiêu đề", "dòng nguồn", ADD, UPDATE, SKIP, REJECT, "cột nhận", "cột không nhận (L15)"]]
    for role, res in results.items():
        ops = plan.row_ops.get(role, Counter())
        rows.append([role, res.sheet_name, res.header_row, res.total_rows, ops[ADD], ops[UPDATE], ops[SKIP], ops[REJECT],
                     len(res.field_columns), res.unmapped_columns])
    sections.append(("Số dòng nguồn theo sheet (ADD / UPDATE = sẽ nạp; SKIP = đã có hoặc gộp; REJECT = bị loại)", rows))
    rows = [["vai", "loại lệch", "cột", "số dòng bị loại"]]
    rows += [[r, loai, col, n] for (r, loai, col), n in sorted(plan.reject_by.items())]
    sections.append(("Dòng bị loại theo vai, loại lệch, cột (không kèm giá trị)", rows))
    rows = [["bảng / việc", "hành động", "số"]] + [[t, op, n] for (t, op), n in sorted(plan.entity_ops.items())]
    sections.append(("Kế hoạch theo bảng", rows))
    by_loai = plan.counts_by_loai()
    rows = [["mã", "loại", "số dòng lệch", "bộ phận soát"]] + [[c, LOAI[c][0], by_loai[c], LOAI[c][1]] for c in sorted(by_loai)]
    sections.append(("Số lệch theo loại", rows))
    sections.append(("Ô lỗi công thức và ô thiếu theo cột (số dòng, không kèm giá trị)", _error_rows(plan)))
    sections.append(("Mã sạch (sẽ nạp) theo vai", _clean_rows(plan)))
    if plan.notes:
        sections.append(("Ghi chú", [[n] for n in plan.notes]))
    return sections


_METRIC_LABELS = {"ten_loi": "tên là ô lỗi / chữ giữ chỗ", "ten_trong": "tên trống", "dvt_loi": "ĐVT là ô lỗi / chữ giữ chỗ",
                  "dvt_trong": "ĐVT trống", "ma_db_ten_loi_se_dien": "mã đã có trên DB mang tên lỗi (sẽ điền tên đúng)",
                  "gop_vao_ma_co_san": "dòng gộp vào mã đã có ở sheet khác"}


def _error_rows(plan: Plan) -> list[list]:
    rows = [["vai", "chỉ số", "số dòng", "dòng có mã", "tỷ lệ"]]
    for key, n in sorted(plan.stats.items(), key=lambda kv: str(kv[0])):
        role = key[0]
        base = plan.stats[(role, "co_ma")] or plan.row_total[role]
        if len(key) == 3 and key[1] == "loi_o":
            rows.append([role, f"ô lỗi công thức ở cột {key[2]}", n, base, _pct(n, base)])
        elif len(key) == 2 and key[1] in _METRIC_LABELS:
            rows.append([role, _METRIC_LABELS[key[1]], n, base, _pct(n, base)])
    return rows


def _clean_rows(plan: Plan) -> list[list]:
    rows = [["vai", "dòng có mã", "sạch sẽ nạp (ADD+UPDATE)", "trong đó đủ tên + ĐVT", "trong đó đủ tên + ĐVT + phân loại"]]
    for role in sorted({k[0] for k in plan.stats if len(k) == 2 and k[1] == "nap_duoc"}):
        rows.append([role, plan.stats[(role, "co_ma")] or "(mã khác nhau, đã gộp giữa các sheet)", plan.stats[(role, "nap_duoc")], plan.stats[(role, "nap_du_ten_dvt")],
                     plan.stats[(role, "nap_du_ten_dvt_phan_loai")]])
    return rows


def render_markdown(sections: list[Section]) -> str:
    out = ["# Tóm tắt chạy thử P7a (chỉ số đếm, không giá trị dữ liệu)", ""]
    for title, rows in sections:
        out += [f"## {title}", ""]
        if rows and len(rows[0]) > 2:
            out += ["| " + " | ".join(str(c) for c in rows[0]) + " |", "|" + "---|" * len(rows[0])]
            out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows[1:]]
        else:
            out += [f"- {' : '.join(str(c) for c in r)}" for r in rows]
        out.append("")
    return "\n".join(out)
