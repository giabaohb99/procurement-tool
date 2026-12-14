"""Thân yêu cầu của ba đường ghi (duoc-CR-818). `extra="forbid"`: KHÔNG có trường giờ, người dùng, hay bất kỳ trường lạ nào; số khai là
`StrictInt` (chuỗi, số thực, `true` đều 422)."""
from pydantic import BaseModel, ConfigDict, Field, StrictInt

from .rules import MAX_DELTA_MS, MAX_ID


class OpenSessionBody(BaseModel):
    model_config = ConfigDict(extra="forbid")
    bom_id: StrictInt = Field(ge=1, le=MAX_ID)


class BeatBody(BaseModel):
    """Một nhịp (hay lần đóng): số thứ tự nhịp và HAI khoảng đo bằng đồng hồ đơn điệu của trình duyệt kể từ nhịp trước."""

    model_config = ConfigDict(extra="forbid")
    seq: StrictInt = Field(ge=1, le=100_000)
    active_ms: StrictInt = Field(ge=0, le=MAX_DELTA_MS)
    visible_ms: StrictInt = Field(ge=0, le=MAX_DELTA_MS)
