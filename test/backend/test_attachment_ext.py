"""Test file attachment extension policy for Purchase Order & other entities."""

import pytest
from app.core.file_registry import FILE_POLICY, policy, ext_of
from app.modules.attachment.controller import _valid_doc_type


def test_ext_of_helper():
    assert ext_of("note_hop.txt") == "txt"
    assert ext_of("hoadon.xml") == "xml"
    assert ext_of("baogia.ZIP") == "zip"
    assert ext_of("file_no_ext") == ""


def test_file_policy_extensions():
    parent, exts, max_mb = policy("purchase_order")
    assert parent == "purchase_order"
    assert "txt" in exts
    assert "xml" in exts
    assert "pdf" in exts
    assert "docx" in exts
    assert "xlsx" in exts

    # Archive and Executable files must be rejected
    assert "zip" not in exts
    assert "rar" not in exts
    assert "7z" not in exts
    assert "exe" not in exts
    assert "bat" not in exts
    assert "sh" not in exts
    assert "dll" not in exts


def test_cdr_allowed_for_documents():
    """File thiết kế CorelDRAW (.cdr) — NCC hay gửi kèm mẫu bao bì/nhãn."""
    for entity in ("purchase_request", "purchase_order", "survey", "contract", "ticket_message"):
        _, exts, _ = policy(entity)
        assert "cdr" in exts, entity
    # Ô chỉ nhận ảnh thì vẫn chỉ ảnh
    for entity in ("product", "company", "purchase_request_line_image"):
        _, exts, _ = policy(entity)
        assert "cdr" not in exts, entity


def test_anh_dai_dien_KHONG_phai_mot_o_dinh_kem():
    """`avatar` cố ý KHÔNG có trong `FILE_POLICY` — đừng thêm lại.

    Ảnh đại diện không đi qua `FileLink`: nó lưu thẳng `tab_user.avatar_file_id`
    → `tab_file` và do `user/service.set_user_avatar` quản (1 file = 1 người, đổi
    ảnh là thay luôn tệp cũ). Khai lại nó ở đây là mở một đường thứ hai gắn ảnh
    đại diện qua API đính kèm chung, và hai đường đó sẽ lệch nhau ở chỗ xóa.

    Bài kiểm này từng đỏ vì hai bài khác còn dùng `avatar` như một entity đính
    kèm sau khi nó đã bị gỡ — giữ lại đây để lần sau thấy ngay ý đồ.
    """
    assert policy("avatar") is None


def test_document_size_floor_50mb():
    """Mọi ô đính kèm chứng từ tối thiểu 50MB (CR-148) — PDF in ấn/.cdr thường 30-50MB."""
    for entity, (_, exts, max_mb) in FILE_POLICY.items():
        if "pdf" in exts:                       # ô chứng từ (khác ô chỉ nhận ảnh)
            assert max_mb >= 50, f"{entity} = {max_mb}MB"


def test_doc_type_validation():
    assert _valid_doc_type("", "purchase_order") == ""
    assert _valid_doc_type("quotation", "purchase_order") == "quotation"
    assert _valid_doc_type("other", "purchase_order") == "other"
    with pytest.raises(Exception):
        _valid_doc_type("invalid_type_xyz", "purchase_order")
