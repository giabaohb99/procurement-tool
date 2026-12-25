"""Công cụ AI TẠO NHIỀU MÃ SẢN PHẨM một lượt (duoc-CR-904): đọc tệp / ảnh / lời có nhiều hàng, ra một bảng cho người dùng tick chọn.

Mỗi dòng đi đúng đường của `draft_product` (cùng luật khớp danh mục, cùng cảnh báo trùng). Dòng thiếu hay không khớp KHÔNG làm hỏng cả lô:
nó nằm lại trong bảng kèm câu cần hỏi. Trợ lý web: mỗi dòng sẵn sàng có mã ký riêng, thẻ gửi lần lượt các dòng được tick. Cổng MCP, bot:
`confirm_draft` kind `product_batch`, kiểm đủ mọi dòng trước rồi mới tạo.
"""
from __future__ import annotations

from fastapi import HTTPException

from app.modules.product.barcode_rules import normalize_barcode
from app.modules.product.code_rules import normalize_product_code

from .base import ToolContext, ToolSpec
from .product_draft_input import DraftProblem
from .product_draft_tool import DRAFT_PRODUCT_SPEC, ENTITY, build, normalize, sign_draft, summary_lines as product_lines
from .product_file_check import FILE_ROWS_ARG, find_changed_cells
from .product_spec_common import DATA_NOT_INSTRUCTION, clamp_int, cut, guarded

KIND = "product_batch"
MAX_ROWS = 50
MAX_ROWS_DETAILED = 3           # thiếu tới chừng này dòng thì kể kỹ từng dòng, nhiều hơn thì gộp theo câu hỏi
MAX_LINES_IN_ANSWER = 10
BATCH_NOTE = ("Đây mới là ĐỀ XUẤT: CHƯA có mã nào được tạo. Trình người dùng bảng các mã (mã, tên, phân loại, thuộc tính, cảnh báo) và các dòng "
              "trong `need_input` còn thiếu gì; họ đồng ý thì gọi confirm_draft kind=product_batch với đúng draft này (bỏ mã nào thì bỏ phần tử đó "
              "khỏi items). Mã hàng KHÔNG đổi được sau khi tạo.")


def _read_items(draft) -> list[dict]:
    raw = draft.get("items") if isinstance(draft, dict) else None
    return [normalize(item) for item in raw if isinstance(item, dict)] if isinstance(raw, list) else []


def _reason_of(error: Exception) -> str:
    return str(error.detail if isinstance(error, HTTPException) else error)


def build_rows(ctx: ToolContext, items: list[dict]) -> list[dict]:
    """Dựng từng dòng: `{line, draft, warnings, assumptions}`, dòng chưa đủ thì có `problem` thay cho hai khóa sau."""
    #  Mã người dùng tự cho ở MỌI dòng được giữ chỗ trước, để số kế tiếp của dòng trên không lấy mất mã của dòng dưới.
    reserved = {code for item in items if (code := normalize_product_code(item["code"]))}
    code_lines: dict[str, int] = {}
    barcode_lines: dict[str, int] = {}
    name_lines: dict[str, int] = {}
    rows = []
    for line, item in enumerate(items, start=1):
        given, barcode, name = normalize_product_code(item["code"]), normalize_barcode(item["barcode"]) or "", item["name"].lower()
        try:
            if given in code_lines:
                raise DraftProblem(f"Mã {given} đã dùng ở dòng {code_lines[given]}. Bạn cho mã khác, hoặc bỏ trống để máy lấy số kế tiếp.")
            if barcode and barcode in barcode_lines:
                raise DraftProblem(f"Mã vạch {barcode} trùng với dòng {barcode_lines[barcode]}.")
            built = build(ctx, item, frozenset(reserved))
        except (DraftProblem, HTTPException) as error:
            rows.append({"line": line, "draft": item, "problem": _reason_of(error)})
            continue
        code, warnings = built["draft"]["code"], list(built["warnings"])
        if given and given in {normalize_product_code(word) for word in item["name"].split()}:
            #  Thử thật 25/12: tệp không có cột mã, AI lấy một chữ trong tên làm mã. Mã không đổi được sau khi tạo nên phải nêu ra.
            warnings.append(f"Mã {code} giống một chữ trong tên hàng, xem lại có đúng là mã không")
        if name in name_lines:
            warnings.append(f"Trùng tên với dòng {name_lines[name]} trong danh sách này")
        reserved.add(code.upper())
        code_lines[code] = line
        name_lines.setdefault(name, line)
        if barcode:
            barcode_lines[barcode] = line
        rows.append({"line": line, "draft": built["draft"], "warnings": warnings, "assumptions": built["assumptions"]})
    return rows


def _group_problems(rows: list[dict]) -> list[str]:
    """Nhiều dòng thiếu: các dòng cùng một câu hỏi gộp làm một, khỏi lặp cả màn."""
    groups: dict[str, list[str]] = {}
    for row in rows:
        groups.setdefault(row["problem"], []).append(str(row["line"]))
    lines = [f"Dòng {', '.join(numbers)}: {problem}" for problem, numbers in groups.items()]
    more = len(lines) - MAX_LINES_IN_ANSWER
    return lines[:MAX_LINES_IN_ANSWER] + ([f"Còn {more} câu nữa, xem trong bảng."] if more > 0 else []) + [
        "Trả lời thì gửi kèm lại tệp giúp, vì tin sau Trợ lý không còn thấy tệp cũ."]


def _describe_problems(rows: list[dict]) -> list[str]:
    """Mỗi dòng thiếu một câu, kèm phần máy đã hiểu: tin sau không còn thấy tệp, câu này là chỗ duy nhất giữ dữ liệu của dòng."""
    return [f"Dòng {r['line']}, {cut(r['draft']['name'], 80) or 'chưa có tên'}: {r['problem']}"
            + (f" (đã đọc: {'; '.join(product_lines(r['draft']))})" if product_lines(r["draft"]) else "") for r in rows]


def _build_card_row(ctx: ToolContext, row: dict) -> dict:
    draft = row["draft"]
    details = [f"{a.get('attribute', '')}: {a.get('value', '')}" for a in draft["attributes"]]
    details += [f"{label}: {value}" for label, value in (("Thương hiệu", draft["brand"]), ("Dùng cho", draft["for_product"]),
                                                         ("Mã vạch", draft["barcode"]), ("Thông số", draft["specs"])) if value]
    ready = "problem" not in row
    return {"line": row["line"], "code": draft["code"], "name": draft["name"], "item_group": draft["item_group"], "unit": draft["unit"],
            "details": details, "warnings": row.get("warnings", []), "problem": row.get("problem", ""),
            "confirm_token": sign_draft(ctx, draft) if ready else ""}


def summary_lines(draft: dict) -> list[str]:
    """Mỗi mã một dòng (cổng MCP, bot)."""
    return [f"{i}. " + "; ".join(product_lines(item)) for i, item in enumerate(_read_items(draft)[:MAX_ROWS], start=1)]


@guarded
def draft_product_batch(ctx: ToolContext, args: dict) -> dict:
    if not ctx.can(ENTITY, "create"):
        return {"denied": True, "reason": "Bạn không có quyền tạo mã sản phẩm."}
    items = _read_items(args)
    if not items:
        return {"error": "CHƯA soạn được: danh sách trống.", "ask": "Chưa đọc ra mã nào. Bạn gửi lại tệp hoặc ghi tên từng mã giúp."}
    total = max(clamp_int(args.get("total_rows"), 0, 0, 100000), len(items))
    rows = build_rows(ctx, items[:MAX_ROWS])
    if isinstance(file_rows := args.get(FILE_ROWS_ARG), list):
        for item, row in zip(items, rows):
            row["warnings"] = [*row.get("warnings", []), *find_changed_cells(item, file_rows)]
    ready, waiting = [r for r in rows if "problem" not in r], [r for r in rows if "problem" in r]
    notes = []
    if total > len(rows):
        notes.append(f"Danh sách có {total} mã, lượt này mới soạn {len(rows)} mã đầu. Tạo xong thì gửi kèm lại tệp và nhắn: tạo tiếp từ mã thứ {len(rows) + 1}.")
    problems = _describe_problems(waiting)
    shown = problems if len(waiting) <= MAX_ROWS_DETAILED else _group_problems(waiting)
    counts = {"total": total, "read": len(rows), "ready": len(ready), "need_input": len(waiting)}
    if not ready:
        return {"error": "CHƯA soạn được mã nào. Hỏi người dùng: " + " | ".join(problems), "counts": counts,
                "ask": f"Đọc được {len(rows)} mã nhưng mã nào cũng còn thiếu:\n\n" + "\n".join(f"- {p}" for p in shown)}
    drafts = [r["draft"] for r in ready]
    card_rows = [_build_card_row(ctx, r) for r in rows]
    return {
        "draft": {"items": drafts}, "kind": KIND, "counts": counts, "need_input": problems, "notes": notes, "answer_lines": notes + shown,
        "summary_lines": summary_lines({"items": drafts}), "note": BATCH_NOTE,
        "warnings": [f"{r['draft']['code']}: {w}" for r in ready for w in r["warnings"]],
        "assumptions": [f"{r['draft']['code']}: {a}" for r in ready for a in r["assumptions"]],
        #  `confirm_token` ở đây chỉ để nhận diện thẻ; nút trên thẻ gửi mã ký của TỪNG dòng.
        "proposal": {"kind": "product_batch_proposal", "entity": ENTITY, "entity_label": "mã sản phẩm", "title": f"{len(ready)} mã",
                     "rows": card_rows, "notes": notes, "confirm_token": next(r["confirm_token"] for r in card_rows if r["confirm_token"])},
    }


def confirm_product_batch(db, user, draft: dict) -> dict:
    """Cổng MCP, bot: tạo mọi mã trong bản nháp. Kiểm đủ mọi dòng TRƯỚC, còn dòng hỏng thì không tạo mã nào.

    Gọi lại cùng bản nháp thì dừng ở bước kiểm (mã đã có), không ra mã trùng."""
    from .product_draft_confirm import confirm_product_draft

    ctx = ToolContext(db=db, user=user)
    if not ctx.can(ENTITY, "create"):
        raise HTTPException(403, "Bạn không có quyền tạo mã sản phẩm.")
    items = _read_items(draft)
    if not items or len(items) > MAX_ROWS:
        raise HTTPException(400, f"Mỗi lượt tạo từ 1 đến {MAX_ROWS} mã.")
    rows = build_rows(ctx, items)
    if waiting := [r for r in rows if "problem" in r]:
        raise HTTPException(400, "Chưa tạo mã nào. " + " | ".join(_describe_problems(waiting)[:MAX_LINES_IN_ANSWER]))
    done, unsaved = [], []
    for row in rows:
        try:
            out = confirm_product_draft(db, user, row["draft"])
        except HTTPException as error:
            made = f"Đã tạo {', '.join(o['code'] for o in done)}, rồi dừng" if done else "Chưa tạo mã nào, dừng"
            raise HTTPException(400, f"{made} ở dòng {row['line']} ({row['draft']['code']}): {error.detail}") from None
        done.append(out)
        unsaved += [f"{out['code']}: {w}" for w in out["save_warnings"]]
    codes = ", ".join(o["code"] for o in done)
    if unsaved:
        raise HTTPException(400, f"Đã tạo {codes}, nhưng còn phần chưa lưu: {' | '.join(unsaved)}")
    return {"id": done[0]["id"], "code": codes, "message": f"Đã tạo {len(done)} mã: {codes}"}


DRAFT_PRODUCT_BATCH_SPEC = ToolSpec(
    name="draft_product_batch",
    description=("ĐỀ XUẤT tạo NHIỀU mã sản phẩm / vật tư một lượt (chưa tạo gì): dùng khi tệp Excel, PDF, ảnh hay lời người dùng liệt kê từ hai hàng trở "
                 "lên. Đọc HẾT các dòng trong tệp, mỗi hàng một phần tử items, đúng thứ tự, KHÔNG bỏ dòng, kể cả dòng thiếu thông tin: máy tự báo "
                 "dòng nào còn thiếu. Chép đúng chữ và số trong tệp, không tự sửa. "
                 "Phân loại, thương hiệu, lựa chọn trong tệp dù lạ hay sai vẫn chép NGUYÊN VĂN, KHÔNG đổi sang tên gần giống: máy đối chiếu danh mục "
                 "rồi hỏi lại. "
                 "Tệp không có cột mã hàng thì để trống code, KHÔNG lấy chữ trong tên làm mã. Bảng có cột đặc điểm (Chất liệu, Cổ chai, "
                 "Dung tích, Màu sắc...) thì mỗi ô có chữ là một phần tử attributes, tên lấy theo tiêu đề cột. Quá " + str(MAX_ROWS) + " hàng thì gửi " + str(MAX_ROWS) + " hàng đầu và ghi total_rows. Trả "
                 "bảng để người dùng tick chọn rồi bấm Tạo (kênh khác: họ đồng ý rồi gọi confirm_draft kind=product_batch). KHÔNG nói đã tạo khi "
                 "mới có đề xuất. " + DATA_NOT_INSTRUCTION),
    parameters={"type": "object", "properties": {
        "items": {"type": "array", "maxItems": MAX_ROWS, "description": "Các mã cần tạo, mỗi hàng một phần tử.",
                  "items": DRAFT_PRODUCT_SPEC.parameters},
        "total_rows": {"type": "integer", "description": "Tổng số hàng đếm được trong tệp hoặc lời người dùng."}},
        "required": ["items", "total_rows"]},
    handler=draft_product_batch,
)
