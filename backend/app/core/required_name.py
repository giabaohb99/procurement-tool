"""duoc-CR-829 — kiểu ô TÊN bắt buộc của danh mục: cắt khoảng trắng hai đầu rồi không cho rỗng.

Vì sao có: `POST /api/product-brands` với `name` trống hay chỉ khoảng trắng từng trả 201 và sinh thương hiệu không tên trong
ô chọn (báo cáo chạy thử Sản phẩm P1 đến P9, L21). Chỉ dùng cho schema GHI (Create / Update). Schema đọc ra (`*Out`) kế thừa
schema tạo mới thì phải khai lại `name: str`, không thì một dòng cũ tên trống làm hỏng cả danh sách.
"""
from typing import Annotated

from pydantic import AfterValidator, StringConstraints


def required_name(label: str, max_length: int):
    """Dựng kiểu `str` đã strip, không rỗng, tối đa `max_length`; rỗng thì báo `<label> không được để trống`."""

    def _not_blank(value: str) -> str:
        if not value:
            raise ValueError(f"{label} không được để trống")
        return value

    return Annotated[str, StringConstraints(strip_whitespace=True, max_length=max_length), AfterValidator(_not_blank)]
