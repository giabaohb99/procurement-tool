"""Năm công cụ AI ghi dữ liệu gốc phần Sản xuất bằng lời (duoc-CR-903): sửa mã sản phẩm; tạo nhà cung cấp, tên pháp lý, đơn vị tính,
phân loại hàng.

Khuôn hai bước như `draft_product`: soạn KHÔNG ghi gì; bấm nút trên thẻ web (`confirm-update`, `a = master_draft`) hoặc `confirm_draft`
(cổng MCP, bot) mới ghi, dựng lại từ đầu dưới quyền người bấm. Định mức KHÔNG có ở đây: công thức chỉ đi qua cửa đọc hẹp của
`product_bom_tool.py`.
"""
from __future__ import annotations

import json
import re

from fastapi import HTTPException

from app.core.audit import record as audit_record
from app.modules.user.model import User

from .base import ToolContext, ToolSpec
from .confirm_fields import USER_TEXT_ARG
from .legal_name_draft import LEGAL_NAME_KIND
from .master_draft_kinds import CREATE_KINDS, SUPPLIER_TYPES, YES, MasterKind
from .product_draft_input import NAME_MAX_LEN, DraftProblem
from .product_draft_tool import MAX_ATTRIBUTES, product_attribute_schema
from .product_spec_common import DATA_NOT_INSTRUCTION, guarded
from .product_update_draft import PRODUCT_UPDATE_KIND
from .stock_draft_tool import PROPOSAL_ENTITY, find_used_proposal

KINDS: dict[str, MasterKind] = {**CREATE_KINDS, "legal_name": LEGAL_NAME_KIND, "product_update": PRODUCT_UPDATE_KIND}
TOOL_KINDS = {"draft_supplier": "supplier", "draft_legal_name": "legal_name", "draft_unit": "unit", "draft_item_group": "item_group",
              "draft_product_update": "product_update"}
TEXT_CAP = 600          # rộng hơn mọi cột: quá dài thì báo lỗi, không lẳng lặng cắt
IDENTITY_FIELDS = ("tax_code", "phone", "barcode")      # dãy số model hay đọc nhầm từ ảnh: người dùng chưa nói thì nêu ra


def normalize(kind: str, args: dict) -> dict:
    """Bản nháp sạch: chỉ giữ ô đã biết của loại đó. Tham số lạ hay sai kiểu bị bỏ, không vỡ."""
    args = args if isinstance(args, dict) else {}
    draft: dict = {}
    for name in KINDS[kind].fields:
        value = args.get(name)
        if isinstance(value, bool):
            value = YES if value else ""
        draft[name] = " ".join(str(value).split())[:TEXT_CAP] if isinstance(value, (str, int, float)) else ""
    if kind == "product_update":
        raw = args.get("attributes")
        entries = [e for e in raw if isinstance(e, dict)] if isinstance(raw, list) else []
        draft["attributes"] = [{k: e[k] for k in ("attribute", "value", "unit") if isinstance(e.get(k), (str, int, float))}
                               for e in entries[:MAX_ATTRIBUTES + 1]]
        before = args.get("before")
        draft["before"] = {str(k): str(v) for k, v in before.items()} if isinstance(before, dict) else {}
    return draft


def summary_lines(kind: str, draft: dict) -> list[str]:
    """Tóm tắt `Nhãn: giá trị`; sửa thì `Nhãn: cũ → mới`. Bản nháp lạ thì ra ít dòng, không vỡ."""
    draft = normalize(kind, draft)
    before = draft.get("before", {})
    rows = [(label, draft[k]) for k, label in KINDS[kind].fields.items()]
    rows += [(str(a.get("attribute") or ""), str(a.get("value") or "")) for a in draft.get("attributes", [])]
    return [f"{label}: " + (f"{before[label] or '(trống)'} → {value}" if label in before else value) for label, value in rows if label and value]


def _find_unsaid(kind: str, user_text: str, draft: dict) -> list[str]:
    said = re.sub(r"\D", "", user_text)
    if not user_text.strip():
        return []
    fields = KINDS[kind].fields
    return [f"{fields[k]} {draft[k]}" for k in IDENTITY_FIELDS if k in fields and draft[k] and re.sub(r"\D", "", draft[k]) not in said]


def _denied_reason(ctx: ToolContext, kind: str, draft: dict) -> str:
    """Rỗng là được làm. Sửa mã mà CHỈ gắn tên pháp lý thì cần `legal_name.write` như màn, không cần `product.write`."""
    spec = KINDS[kind]
    if ctx.can(spec.entity, spec.action):
        return ""
    only_legal = kind == "product_update" and draft["legal_name"] and not draft["attributes"]
    if only_legal and ctx.can("product") and ctx.can("legal_name", "write"):
        return ""
    return f"Bạn không có quyền {'sửa' if spec.action == 'write' else 'tạo'} {spec.label}."


def _draft(kind: str, ctx: ToolContext, args: dict) -> dict:
    from .update_tool import _fernet

    spec = KINDS[kind]
    draft = normalize(kind, {k: v for k, v in args.items() if k != "before"})
    if reason := _denied_reason(ctx, kind, draft):
        return {"denied": True, "reason": reason}
    try:
        built = spec.build(ctx, draft)
    except (DraftProblem, HTTPException) as error:
        reason = str(error.detail if isinstance(error, HTTPException) else error)
        return {"error": f"CHƯA soạn được, chưa ghi gì. Hỏi người dùng: {reason}", "ask": reason,
                "understood": "; ".join(summary_lines(kind, draft))}
    assumptions = list(built.assumptions)
    if unsaid := _find_unsaid(kind, str(args.get(USER_TEXT_ARG) or "")[:3000], draft):
        assumptions.append("Bạn chưa nói, xem lại: " + "; ".join(unsaid))
    lines = summary_lines(kind, built.draft)
    payload = {"u": ctx.user.id, "a": "master_draft", "k": kind, "d": built.draft}
    verb = "sửa" if spec.action == "write" else "tạo"
    return {
        "draft": {**built.draft, "assumptions": assumptions}, "kind": kind, "summary_lines": lines, "warnings": built.warnings,
        "assumptions": assumptions,
        "note": (f"Đây mới là ĐỀ XUẤT {verb} {spec.label}: CHƯA ghi gì. Trình người dùng tóm tắt và cảnh báo; họ đồng ý thì gọi confirm_draft "
                 f"kind={kind} với đúng draft này."),
        "proposal": {"kind": "master_data_proposal", "entity": spec.entity, "entity_label": spec.label, "title": built.title,
                     "heading": f"Đề xuất {verb} {spec.label} {built.title}", "confirm_label": spec.confirm_label,
                     "open_label": "Mở xem", "pending_note": f"Chưa ghi gì tới khi bấm {spec.confirm_label}.",
                     "summary": [{"label": k, "value": v} for k, _, v in (line.partition(": ") for line in lines)],
                     "warnings": built.warnings, "assumptions": assumptions,
                     "confirm_token": _fernet().encrypt(json.dumps(payload, ensure_ascii=False).encode()).decode()},
    }


def _describe_result(kind: str, row, message: str, problems: list[str], **extra) -> dict:
    return {"entity": KINDS[kind].entity, "id": row.id, "code": row.code, "url": KINDS[kind].url.format(id=row.id), "message": message,
            "save_warnings": problems, "updated_fields": ["Đã ghi qua AI"], **extra}


def _name_row(kind: str, row) -> str:
    """*nhà cung cấp Bao Bì Việt (mã NCC012)*; sửa mã sản phẩm thì chỉ cần mã."""
    label = KINDS[kind].label
    return f"{label} {row.code}" if kind == "product_update" else f"{label} {row.name} (mã {row.code})"


def confirm_master_draft(db, user, kind: str, draft: dict, nonce: str = "") -> dict:
    """Ghi thật. Lỗi là `HTTPException` kèm câu đọc được. `nonce` (thẻ web): một thẻ chỉ ghi MỘT lần, dấu ghi cùng giao dịch."""
    if kind not in KINDS:
        raise HTTPException(400, "Loại đề xuất không hợp lệ.")
    spec, ctx = KINDS[kind], ToolContext(db=db, user=user)
    clean = normalize(kind, draft)
    if reason := _denied_reason(ctx, kind, clean):
        raise HTTPException(403, reason)
    done = "Đã sửa" if spec.action == "write" else "Đã tạo"
    if nonce:
        #  Hai lần bấm cùng lúc: lần sau chờ khóa dòng người dùng tới khi lần trước commit, rồi thấy dấu.
        db.query(User.id).filter(User.id == user.id).with_for_update().first()
        if (used := find_used_proposal(db, nonce)) is not None:
            db.rollback()
            row = db.get(spec.model, int(used.entity_id or 0))
            if row is None:
                raise HTTPException(409, "Đề xuất này đã dùng rồi; nhờ Trợ lý soạn lại đề xuất mới.")
            return _describe_result(kind, row, f"{done} {_name_row(kind, row)} trước đó, không ghi thêm.", [], already_done=True)
    marker = None
    try:
        built = spec.build(ctx, clean)
        if nonce:
            marker = audit_record(db, user.id, PROPOSAL_ENTITY, 0, "create", f"{done} {spec.label} qua thẻ Trợ lý web nonce={nonce}",
                                  commit=False)
        oid, problems = spec.save(db, user, built)
    except DraftProblem as error:
        db.rollback()
        raise HTTPException(400, str(error)) from None
    except HTTPException:
        db.rollback()
        raise
    row = db.get(spec.model, oid)
    if marker is not None:
        marker.entity_id, marker.doc_code = row.id, row.code
        db.commit()
    return _describe_result(kind, row, f"{done} {_name_row(kind, row)}", problems)


def created_details(db, kind: str, oid: int) -> list[str]:
    """Các dòng đọc lại từ cơ sở dữ liệu sau khi ghi."""
    row = db.get(KINDS[kind].model, oid)
    return [f"{label}: {value}" for label, value in KINDS[kind].describe(db, row) if value] if row is not None else []


def _text(limit: int, description: str) -> dict:
    return {"type": "string", "maxLength": limit, "description": description}


def _spec(name: str, description: str, properties: dict, required: list[str]) -> ToolSpec:
    kind = TOOL_KINDS[name]

    @guarded
    def handler(ctx: ToolContext, args: dict) -> dict:
        return _draft(kind, ctx, args)

    rule = (f" CHƯA ghi gì: chỉ ghi khi người dùng bấm {KINDS[kind].confirm_label} trên thẻ (kênh khác: họ đồng ý rồi gọi confirm_draft "
            f"kind={kind}). KHÔNG nói đã xong khi mới có đề xuất. Chỉ điền điều người dùng NÓI hoặc có trong ảnh / tệp họ gửi. ")
    return ToolSpec(name=name, description=description + rule + DATA_NOT_INSTRUCTION, handler=handler,
                    parameters={"type": "object", "properties": properties, "required": required})


MASTER_DRAFT_SPECS = [
    _spec("draft_product_update",
          "ĐỀ XUẤT sửa MỘT mã sản phẩm / vật tư ĐÃ CÓ: tên, phân loại, đơn vị, thương hiệu, thông số, mã vạch, thuộc tính (chất liệu, cổ, "
          "dung tích, màu...), hoặc gắn tên pháp lý có sẵn. Ví dụ 'mã NAP0012 đổi màu sang trắng', 'gắn tên pháp lý X cho HH001'. Không xóa "
          "trắng ô, không đổi mã, không đổi trạng thái (làm ở trang của mã). Chỉ truyền ô cần đổi.",
          {"code": _text(50, "Mã hàng cần sửa. Chưa biết mã thì tra product_search trước."), "name": _text(255, "Tên hàng mới."),
           "item_group": _text(100, "Phân loại hàng mới."), "unit": _text(100, "Đơn vị tính mới."), "brand": _text(100, "Thương hiệu mới."),
           "trade_name": _text(255, "Tên thương mại mới."), "barcode": _text(50, "Mã vạch in trên hàng."),
           "specs": _text(255, "Thông số kỹ thuật mới."), "legal_name": _text(255, "Tên pháp lý CÓ SẴN cần gắn cho mã."),
           "attributes": {"type": "array", "maxItems": MAX_ATTRIBUTES, "items": product_attribute_schema()}}, ["code"]),
    _spec("draft_supplier",
          "ĐỀ XUẤT tạo MỘT nhà cung cấp / nơi gia công / đơn vị vận chuyển mới. Tra supplier_search trước để khỏi tạo trùng. Tài khoản ngân "
          "hàng không nhận ở đây, người dùng tự nhập ở trang nhà cung cấp.",
          {"name": _text(255, "Tên nhà cung cấp đầy đủ."), "code": _text(50, "Mã, CHỈ khi người dùng cho; trống thì máy tự cấp."),
           "tax_code": _text(25, "Mã số thuế."), "legal_type": _text(50, "Công ty, Cá nhân, Hợp danh hoặc Hộ kinh doanh."),
           "supplier_type": {"type": "string", "enum": list(SUPPLIER_TYPES), "description": "goods là bán hàng, transport là vận chuyển."},
           "is_processor": {"type": "boolean", "description": "Đúng khi là nơi gia công."}, "address": _text(500, "Địa chỉ."),
           "contact_person": _text(100, "Người liên hệ."), "phone": _text(30, "Điện thoại."),
           "payment_terms": _text(255, "Điều khoản thanh toán.")}, ["name"]),
    _spec("draft_legal_name",
          "ĐỀ XUẤT tạo MỘT tên pháp lý mới (tên đăng ký trên giấy tờ, dùng chung cho nhiều mã hàng). Gắn tên có sẵn cho mã hàng thì dùng "
          "draft_product_update.",
          {"name": _text(255, "Tên đúng như trên giấy đăng ký."), "code": _text(50, "Mã, chỉ khi người dùng cho."),
           "category": _text(100, "Thuốc bảo vệ thực vật, Phân bón, Chế phẩm, Chế phẩm sinh học, Chế phẩm diệt côn trùng, Khác."),
           "active_ingredient": _text(500, "Hoạt chất."), "note": _text(500, "Ghi chú.")}, ["name"]),
    _spec("draft_unit", "ĐỀ XUẤT thêm MỘT đơn vị tính vào danh mục (Cuộn, Pallet...). Chỉ gọi khi người dùng bảo thêm đơn vị.",
          {"name": _text(100, "Tên đơn vị."), "code": _text(25, "Mã, chỉ khi người dùng cho."), "symbol": _text(25, "Ký hiệu, ví dụ kg."),
           "category": _text(NAME_MAX_LEN, "Đếm, Khối lượng, Thể tích, Chiều dài, Diện tích hoặc Đóng gói.")}, ["name"]),
    _spec("draft_item_group", "ĐỀ XUẤT thêm MỘT phân loại hàng vào danh mục (Chai Hdpe, Tem...). Chỉ gọi khi người dùng bảo thêm phân loại.",
          {"name": _text(100, "Tên phân loại."), "code": _text(25, "Mã, chỉ khi người dùng cho."),
           "std_days": _text(20, "Số ngày mua hàng quy định."), "note": _text(500, "Ghi chú.")}, ["name"]),
]
