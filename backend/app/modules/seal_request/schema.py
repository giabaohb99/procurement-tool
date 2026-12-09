from pydantic import BaseModel, Field, field_validator


# --- Loại con dấu (danh mục nền — giữ API cho tương thích, không còn trên form) ---

class SealTypeBase(BaseModel):
    name: str = Field(..., max_length=100)
    description: str = Field("", max_length=255)
    is_active: bool = True


class SealTypeCreate(SealTypeBase):
    pass


class SealTypeUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    is_active: bool | None = None


class SealTypeResponse(SealTypeBase):
    id: int

    class Config:
        from_attributes = True


# --- Yêu cầu đóng dấu -------------------------------------------------------

class SealRequestBase(BaseModel):
    title: str = ""
    purpose: str = Field("", description="Mục đích sử dụng — tiêu đề hiển thị của phiếu")
    copies: int = 1
    #  NHIỀU công ty cần đóng dấu (bảng nối tab_seal_request_company).
    company_ids: list[int] = Field(default_factory=list)
    department_id: int = 0
    first_approver_id: int = 0
    note: str = ""


class SealRequestCreate(SealRequestBase):
    pass


class SealRequestUpdate(BaseModel):
    title: str | None = None
    purpose: str | None = None
    copies: int | None = None
    company_ids: list[int] | None = None
    department_id: int | None = None
    first_approver_id: int | None = None
    note: str | None = None


class ReasonIn(BaseModel):
    """Lý do đi kèm khi Yêu cầu chỉnh sửa / Từ chối (TBP hoặc Văn thư)."""
    reason: str = Field("", max_length=1000)


class CompleteSealIn(BaseModel):
    """Văn thư HOÀN THÀNH (đã đóng dấu ngoài thực tế): ghi chú."""
    note: str = Field("", max_length=1000)


class CompanyRef(BaseModel):
    """Công ty gắn trên phiếu — có tên + MST + logo cho hiển thị."""
    id: int
    name: str = ""
    tax_code: str = ""
    logo: str = ""

    class Config:
        from_attributes = True


class SealRequestResponse(SealRequestBase):
    id: int
    code: str
    status: int
    status_label: str = ""
    requester: str = ""
    requester_id: int = 0
    # Nhãn nối thêm (backend join) — hiển thị trên chi tiết.
    companies: list[dict] = Field(default_factory=list)
    requester_email: str = ""
    requester_phone: str = ""
    requester_role: str = ""
    #  Khối "Thông tin phê duyệt": TBP duyệt + mốc duyệt · Văn thư đóng dấu + mốc hoàn thành.
    approver_name: str = ""         # tên Trưởng bộ phận phê duyệt
    approved_at: str = ""           # thời điểm TBP duyệt
    completed_by_name: str = ""     # tên Văn thư đã đóng dấu
    completed_at: str = ""          # thời điểm hoàn thành (đóng dấu)
    #  Đang chạy LUỒNG DUYỆT NHIỀU BƯỚC (engine) → FE ẩn nút duyệt một bước (cổng 1).
    approval_running: bool = False
    #  ĐÃ TỪNG vào bộ máy nhiều bước (phiên mới nhất, kể cả đã xong) → FE vẫn vẽ
    #  thẻ Lịch sử phê duyệt sau khi luồng kết thúc. Khác `approval_running`.
    approval_instance_id: int | None = None
    #  Câu một dòng "Đang ở chặng 3/3 · Duyệt Brand & Pháp chế" — đứng CẠNH badge
    #  trạng thái chứ không thay nó. Badge chỉ nói *Chờ duyệt*, còn phiếu nạp từ
    #  app cũ thường đã ký xong một hai chặng; thiếu câu này người xem đọc thành
    #  "chưa ai duyệt" rồi đi hỏi lại. Rỗng = phiếu chưa vào bộ máy duyệt.
    approval_summary: str = ""
    #  duoc-CR-806: từng chặng THẬT của luồng nhiều bước cho thẻ Tiến trình (chỉ ở CHI TIẾT):
    #  [{seq, name, state, assignee_names, decided_at}] — `state` theo `steps_service`
    #  (done · current · todo · rejected · returned · cancelled · skipped). Rỗng = chưa vào luồng.
    approval_steps: list[dict] = Field(default_factory=list)
    #  Tên văn thư SẼ đóng dấu (theo bảng Phân công văn thư, cùng luật `notify._clerks`).
    #  Chỉ dựng khi phiếu Chờ duyệt / Đã duyệt; rỗng = công ty chưa phân công văn thư.
    stamp_clerk_names: list[str] = Field(default_factory=list)
    created_at: str | None = None

    @field_validator("created_at", mode="before")
    @classmethod
    def _fmt_created_at(cls, v):
        """AuditMixin trả datetime; API dùng chuỗi ISO. Không có validator này thì
        `model_validate(req)` vỡ ngay (đúng lỗi 500 khi tạo phiếu)."""
        if v is None:
            return None
        return v.isoformat() if hasattr(v, "isoformat") else str(v)

    class Config:
        from_attributes = True
