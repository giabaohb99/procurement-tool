"""Dữ liệu vào của phiếu kho (bao-CR-810). Mọi cột chữ có trần độ dài khớp `String(n)` ở `model.py`.

Phiếu nháp nhận gần như mọi thứ (luật 1: xác nhận mới kiểm đủ); ở đây chỉ chặn kiểu dữ liệu, độ dài và trần số dòng.
"""
from datetime import date, datetime
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field, StringConstraints, model_validator

from app.modules.employee.field_limits import Str30, Str50, Str100, Str255, Str500

#  Một phiếu nhiều nhất chừng này dòng (`line_no` là SMALLINT; phiếu tồn ban đầu của một kho lớn cỡ vài trăm dòng).
MAX_DOC_LINES = 2000

Qty = Annotated[Decimal, Field(max_digits=18, decimal_places=3)]
UnitCost = Annotated[Decimal, Field(max_digits=18, decimal_places=4, ge=0)]
Money = Annotated[Decimal, Field(max_digits=18, decimal_places=2)]
Factor = Annotated[Decimal, Field(max_digits=18, decimal_places=6, gt=0)]
VatRate = Annotated[Decimal, Field(max_digits=5, decimal_places=2, ge=0, le=100)]
DocDate = Annotated[date, Field(ge=date(2000, 1, 1), le=date(2100, 12, 31))]
#  id trỏ bảng khác: số dương trong BIGINT (gửi 2**63 trước đây ra lỗi 500 vì tràn số).
RefId = Annotated[int, Field(ge=1, le=2**63 - 1)]
ZeroId = Annotated[int, Field(ge=0, le=2**63 - 1)]
#  Danh sách số seri gửi lên (bao-CR-810, hợp đồng seri): chặn gói quá lớn ở đây; trần thật (80 ký tự, 5.000 số một dòng,
#  20.000 số một phiếu) kiểm ở `serial_service` để câu báo có số dòng.
SerialText = Annotated[str, StringConstraints(max_length=200)]
SerialList = Annotated[list[SerialText], Field(max_length=20000)]


class StockDocLineIn(BaseModel):
    id: RefId | None = None                 # có id là sửa dòng đang có; trống là dòng mới
    product_id: RefId
    brand_id: RefId | None = None
    condition: int = Field(1, ge=1, le=4)
    lot_id: RefId | None = None
    #  Màn Lô hàng đợt 1 (plan 261229 mục 4, 6): gõ thẳng số lô khi `lot_id` trống; máy tìm hoặc tạo lô lúc LƯU
    #  (`lot_service.resolve_typed_lots`). Không lưu ba ô này vào dòng.
    lot_no: Annotated[str, StringConstraints(max_length=50)] | None = None
    lot_mfg_date: DocDate | None = None
    lot_exp_date: DocDate | None = None
    lot_create_new: bool = False          # người dùng chọn *Tạo lô mới cho nơi này* ở hộp hỏi `lot_ambiguous`
    lot_source: int | None = Field(None, ge=0, le=2)   # `LotSource`; bỏ trống thì máy suy từ việc đổi lô (08 mục 4.1)
    owner_type: int = Field(1, ge=1, le=3)
    owner_id: ZeroId = 0
    to_brand_id: RefId | None = None
    to_condition: int | None = Field(None, ge=1, le=4)
    to_lot_id: RefId | None = None
    qty: Qty = Decimal("0")
    pack_qty: Qty | None = None
    pack_size: int | None = Field(None, ge=0, le=1_000_000)
    unit_cost: UnitCost | None = None
    amount: Money | None = None           # chỉ dòng điều chỉnh giá trị do người lập nhập; dòng khác hệ thống tính
    sale_price: UnitCost | None = None
    source_line_id: ZeroId = 0
    qty_requested: Qty | None = None
    entry_unit_id: RefId | None = None
    entry_qty: Qty | None = None
    #  Null là *không quy cách* (3 Kiện, gõ tổng), phải kèm `qty_overridden` (hợp đồng API quy đổi đợt 2 mục 4).
    entry_factor: Factor | None = Decimal("1")
    #  Giữ `qty` gửi lên làm số vào kho thay vì `entry_qty × entry_factor` (thủ kho đếm 238 trên 10 Thùng × 24). Không lưu.
    qty_overridden: bool = False
    entry_unit_cost: Annotated[Decimal, Field(max_digits=18, decimal_places=2, ge=0)] | None = None   # giá một đơn vị giao dịch; không lưu, chỉ để tính `unit_cost`
    vat_rate: VatRate | None = None
    sale_amount: Money | None = None
    expense_amount: Money | None = None
    ref_line_id: RefId | None = None
    aged_from: DocDate | None = None
    #  Kiểm kê bản nhẹ, chỉ phiếu điều chỉnh: số đếm (không âm); máy tự tính `qty = số đếm - tồn sổ`. `is_count_line` giữ
    #  dòng là dòng đếm khi chưa có số đếm (dòng lấy từ tồn sổ); bỏ trống thì dòng đang có giữ nguyên loại của nó.
    counted_qty: Annotated[Decimal, Field(max_digits=18, decimal_places=3, ge=0)] | None = None
    is_count_line: bool | None = None
    #  Số seri của dòng (hợp đồng seri mục 1): không gửi thì giữ, gửi `[]` thì xóa. Trần 80 ký tự, 5.000 số một dòng kiểm ở
    #  `serial_service` để câu báo có số dòng; ở đây chỉ chặn gói quá lớn.
    serial_nos: SerialList | None = None
    note: Str255 = ""


class _StockDocText(BaseModel):
    source_code: Str50 = ""
    invoice_no: Str255 = ""
    invoice_date: DocDate | None = None
    ext_order_code: Str50 = ""
    sales_order_code: Str50 = ""
    cost_note: Str255 = ""
    extra_cost_note: Str255 = ""
    driver_name: Str100 = ""
    vehicle_no: Str30 = ""
    note: Str500 = ""
    print_note: Str500 = ""
    receiver_name: Str100 = ""
    deliverer_name: Str100 = ""
    delivery_address: Str255 = ""


class StockDocCreate(_StockDocText):
    doc_type: int = Field(ge=1, le=4)
    company_id: RefId                       # phải chọn công ty ngay lúc tạo (quy ước 1, mục 16 của thiết kế)
    warehouse_id: RefId
    doc_date: DocDate | None = None       # trống là hôm nay
    reason_id: RefId | None = None
    to_warehouse_id: RefId | None = None
    partner_id: RefId | None = None
    source_type: int = Field(0, ge=0, le=7)
    source_id: ZeroId = 0
    extra_cost: Annotated[Decimal, Field(max_digits=18, decimal_places=2, ge=0)] = Decimal("0")
    extra_cost_in_stock: bool = True
    requested_by: RefId | None = None
    counter_company_id: RefId | None = None
    dest_warehouse_id: RefId | None = None
    #  Ngăn người lập chọn ở ô Lấy từ (`SubWarehouseKind`), chỉ đọc khi loại nhập xuất để trống ngăn đi; không lưu cột riêng: ngăn
    #  đã nằm trong `warehouse_id` (plan 261219 ô chọn kho theo kho vật lý mục 4.1).
    source_sub_kind: int | None = Field(None, ge=1, le=5)
    lines: list[StockDocLineIn] = Field(default_factory=list, max_length=MAX_DOC_LINES)


class StockDocUpdate(BaseModel):
    """Chỉ ghi các ô gửi lên. `lines` gửi lên là THAY cả bộ dòng (dòng có id thì sửa, thiếu id thì thêm, vắng mặt thì xóa)."""

    company_id: RefId | None = None
    warehouse_id: RefId | None = None
    doc_date: DocDate | None = None
    reason_id: RefId | None = None
    to_warehouse_id: RefId | None = None
    partner_id: RefId | None = None
    source_type: int | None = Field(None, ge=0, le=7)
    source_id: ZeroId | None = None
    source_code: Str50 | None = None
    invoice_no: Str255 | None = None
    invoice_date: DocDate | None = None
    ext_order_code: Str50 | None = None
    sales_order_code: Str50 | None = None
    cost_note: Str255 | None = None
    extra_cost: Annotated[Decimal, Field(max_digits=18, decimal_places=2, ge=0)] | None = None
    extra_cost_in_stock: bool | None = None
    extra_cost_note: Str255 | None = None
    driver_name: Str100 | None = None
    vehicle_no: Str30 | None = None
    requested_by: RefId | None = None
    note: Str500 | None = None
    print_note: Str500 | None = None
    counter_company_id: RefId | None = None
    dest_warehouse_id: RefId | None = None
    receiver_name: Str100 | None = None
    deliverer_name: Str100 | None = None
    delivery_address: Str255 | None = None
    source_sub_kind: int | None = Field(None, ge=1, le=5)     # như `StockDocCreate.source_sub_kind`
    lines: list[StockDocLineIn] | None = Field(None, max_length=MAX_DOC_LINES)


class InternalMoveLineIn(BaseModel):
    product_id: RefId
    brand_id: RefId | None = None
    condition: int = Field(1, ge=1, le=4)   # tình trạng của dòng tồn ở kho con đi (máy ghi lại theo loại kho con nếu có)
    lot_id: RefId | None = None
    owner_type: int = Field(1, ge=1, le=3)
    owner_id: ZeroId = 0
    qty: Annotated[Decimal, Field(max_digits=18, decimal_places=3, gt=0)]


class InternalMoveIn(BaseModel):
    """Ghi nhận nội bộ (05-man-hinh D15): chuyển giữa hai kho con cùng kho vật lý, máy lập và xác nhận ngay."""

    company_id: RefId
    from_sub_id: RefId
    to_sub_id: RefId
    doc_date: DocDate | None = None       # trống là hôm nay
    note: Str500 = ""
    lines: list[InternalMoveLineIn] = Field(min_length=1, max_length=MAX_DOC_LINES)


PositiveQty = Annotated[Decimal, Field(max_digits=18, decimal_places=3, gt=0)]


class ConfirmLineIn(BaseModel):
    """phase-02 mục 3.2, luật 37: ô *Thực xuất* của hộp *Xác nhận xuất* — số thủ kho kho đi thực bốc, ghi vào `qty` của dòng
    ngay trong giao dịch xác nhận; `qty_requested` giữ số đề nghị. Không lớn hơn số trên phiếu, không vượt tồn.

    Gửi MỘT trong hai ô (bản rà hợp đồng N3; có cả hai hoặc không có ô nào: 422):
    - `qty`: số theo ĐƠN VỊ TỒN, cho dòng không có đơn vị giao dịch;
    - `entry_qty`: số theo ĐƠN VỊ GIAO DỊCH của dòng (`entry_unit_id`), máy tính lại `qty = entry_qty × entry_factor` (G20).
    Bấm lần hai sau cảnh báo (`acknowledged`) phải gửi lại `lines` (G19)."""

    line_id: RefId
    qty: PositiveQty | None = None
    entry_qty: PositiveQty | None = None

    @model_validator(mode="after")
    def _one_quantity(self):
        if (self.qty is None) == (self.entry_qty is None):
            raise ValueError("Gửi một trong hai ô: qty (đơn vị tồn) hoặc entry_qty (đơn vị giao dịch)")
        return self


class StockDocConfirm(BaseModel):
    acknowledged: bool = False            # đã đọc cảnh báo; thiếu cờ mà có cảnh báo thì chưa xác nhận
    lines: list[ConfirmLineIn] | None = Field(None, max_length=MAX_DOC_LINES)   # ô *Thực xuất*; trống: giữ số trên phiếu


class StockDocCancel(BaseModel):
    reason: Str255                        # bắt buộc ghi lý do hủy
    use_original_date: bool = False       # phiếu hủy lấy ngày của phiếu gốc (kỳ còn mở); mặc định lấy ngày hủy


class NewDeliveryIn(BaseModel):
    """*Lần nhận mới* từ ô chọn *Theo ĐMH* của phiếu kho (bao-CR-810): kho của phiếu (kho vật lý hoặc kho con)."""
    warehouse_id: RefId


# ════════════════ Nhập kho tự xếp vào kho con (bao-CR-810, plan 261216 mục 2) ════════════════

class ReceiptRouteLineIn(BaseModel):
    """Một dòng hỏi kho con: mã, tình trạng (`StockCondition`), chủ hàng (`StockOwner`, trống là của mình)."""

    product_id: RefId
    condition: int = Field(1, ge=1, le=4)
    owner_type: int = Field(1, ge=1, le=3)


class ReceiptRouteIn(BaseModel):
    """`POST /api/stock/receipt-route`: kho vật lý và các dòng của phiếu nhập đang lập."""

    site_id: RefId
    #  Công ty của phiếu đang lập: xét kho mình của thủ kho theo công ty (dòng gán trống công ty khớp mọi công ty). Không gửi
    #  thì lấy công ty của kho vật lý.
    company_id: int | None = Field(None, ge=0)
    lines: list[ReceiptRouteLineIn] = Field(..., max_length=MAX_DOC_LINES)


class ReceiptRouteLineOut(BaseModel):
    """Kho con máy xếp cho một dòng (cùng thứ tự với dòng gửi lên). Không xếp được: các ô kho null, `error` mang câu báo."""

    index: int
    product_id: int
    warehouse_id: int | None = None
    warehouse_code: str = ""
    warehouse_name: str = ""
    sub_kind: int | None = None             # `SubWarehouseKind`
    uses_stock_ledger: bool = False
    #  Loại mã, Phân loại của mã (plan 261216 rút gọn kho con mục 3.2): màn điền cột chỉ xem *Loại mã* và dòng gom.
    item_role: int = 0                      # `ItemRole`, 0 = chưa phân loại
    item_role_label: str = ""
    item_group: str = ""
    error: str = ""


class GroupDocOut(BaseModel):
    """Một phiếu trong nhóm phiếu nhập tách theo kho con."""

    id: int
    doc_no: str
    status: int                             # `StockDocStatus`
    warehouse_id: int
    warehouse_name: str = ""
    sub_kind: int | None = None
    is_root: bool = False                   # phiếu gốc (phiếu người dùng lập)
    line_count: int = 0


class GroupBlockOut(BaseModel):
    """Khối `group` của `GET /api/stock/docs/{id}`: null khi phiếu không thuộc nhóm. `docs` gồm phiếu gốc đứng đầu rồi các
    phiếu tách ra theo id."""

    root_id: int
    docs: list[GroupDocOut] = Field(default_factory=list)


# ════════════════ phase-02 (bao-CR-810): chuyển hai bước, chuyển hủy nhanh, duyệt, mẫu in — hợp đồng bước 0 ════════════════
#  Thiết kế: `doc/erp/kho/plans/261212-mo-hinh-kho-va-man-chi-tiet/phase-02-chuyen-hai-buoc-va-mau-in.md` mục 5.2, 6, 11.3, 12,
#  13.9. Bước 0 chỉ chốt kiểu dữ liệu; logic làm ở phần A, A2, duyệt, dữ liệu in. Mã số các bộ mã ở `core/stock_codes.py`.

NonNegQty = Annotated[Decimal, Field(max_digits=18, decimal_places=3, ge=0)]


class TransitReceiveLineIn(BaseModel):
    """Một dòng của hộp *Nhận hàng* (mục 6, 8). `usable_qty + defect_qty` không vượt số còn phải nhận của dòng gửi (luật 23)."""

    line_id: RefId                          # id dòng của PHIẾU GỬI
    usable_qty: NonNegQty = Decimal("0")    # vào kho con nhận `to_sub_id` (dòng tình trạng lỗi / chờ kiểm / giữ hộ: kho con cùng loại)
    defect_qty: NonNegQty = Decimal("0")    # vào kho con Lỗi của kho đến
    shortage_action: int | None = Field(None, ge=1, le=2)   # `TransitShortageAction`; bắt buộc khi còn thiếu


class TransitReceiveIn(BaseModel):
    """`POST /api/stock/docs/{id}/receive` (mục 6): nhận hàng của một phiếu gửi đã xác nhận."""

    doc_date: DocDate | None = None         # trống là hôm nay; không sớm hơn ngày phiếu gửi
    to_sub_id: RefId                        # kho con nhận phần dùng được, thuộc kho vật lý đến
    note: Str500 = ""
    #  Có thể thiếu dòng: dòng không gửi lên là lần này chưa nhận, không bắt chọn cách xử lý (A1 chốt 15/12). Trùng dòng: 422.
    lines: list[TransitReceiveLineIn] = Field(min_length=1, max_length=MAX_DOC_LINES)

    @model_validator(mode="after")
    def _unique_lines(self):
        ids = [ln.line_id for ln in self.lines]
        if len(ids) != len(set(ids)):
            raise ValueError("Một dòng phiếu gửi chỉ gửi lên một lần (line_id trùng)")
        return self


class ScrapDraftLineIn(BaseModel):
    """Khóa một dòng tồn của kho con đi (như bảng tồn kho con trả) và số đưa vào Hủy."""

    product_id: RefId
    brand_id: RefId | None = None
    condition: int = Field(1, ge=1, le=4)
    lot_id: RefId | None = None
    owner_type: int = Field(1, ge=1, le=3)
    owner_id: ZeroId = 0
    qty: PositiveQty


class ScrapDraftIn(BaseModel):
    """`POST /api/stock/docs/scrap-draft` (mục 11.3): một phiếu chuyển dạng hủy NHÁP từ các dòng tồn đã chọn."""

    company_id: RefId
    from_sub_id: RefId
    to_sub_id: RefId | None = None          # trống: kho con Hủy đứng trước của cùng kho vật lý
    doc_date: DocDate | None = None         # trống là hôm nay
    note: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)]   # lý do, bắt buộc
    lines: list[ScrapDraftLineIn] = Field(min_length=1, max_length=MAX_DOC_LINES)


class StockIssueOut(BaseModel):
    """Một lỗi chặn / cảnh báo của hàm xác nhận (`rules.Issue.as_dict`)."""

    rule: int
    level: str
    message: str
    line_no: int | None = None


class TransitLineOut(BaseModel):
    """Một dòng gửi trong khối `transit` (mục 4). Số còn phải nhận = gửi − nhận dùng được − nhận lỗi − hao hụt."""

    line_id: int
    sent_qty: Decimal
    received_qty: Decimal                   # nhận dùng được
    defect_qty: Decimal                     # nhận lỗi
    lost_qty: Decimal                       # hao hụt
    remaining_qty: Decimal


class TransitFollowupOut(BaseModel):
    """Phiếu nhận, phiếu hao hụt trỏ về phiếu gửi (dải bốn bước, mục 4)."""

    id: int
    doc_no: str
    doc_type: int
    transfer_kind: int
    to_warehouse_id: int | None = None      # kho con nhận (giao diện dò kho con lần trước theo id, không theo tên)
    to_warehouse_name: str = ""             # tên ngăn trần
    to_warehouse_kind: int | None = None    # loại ngăn (`SubWarehouseKind`): Dùng được thì giao diện không ghi tên ngăn
    doc_date: date
    posted_by_name: str = ""
    posted_at: datetime | None = None       # giờ bấm xác nhận (thẻ lịch sử, bản rà hợp đồng N6)
    status: int


class TransitBlockOut(BaseModel):
    """Khối `transit` của `GET /api/stock/docs/{id}` cho phiếu gửi (mã 3) và phiếu nhận (mã 4); phiếu khác: null."""

    state: int                              # `TransitState` của chuyến (phiếu nhận: của phiếu gửi nó trỏ về)
    days: int                               # số ngày từ ngày phiếu gửi
    dest_site_id: int | None = None
    dest_site_name: str = ""
    send_doc_id: int | None = None          # chỉ phiếu nhận
    send_doc_no: str = ""
    #  Một kho con nhận cho cả lần nhận (A1 chốt G8): gợi ý theo phân loại hàng của dòng đầu ở kho đến; phần lỗi tự vào Lỗi.
    default_sub_id: int | None = None
    lines: list[TransitLineOut] = Field(default_factory=list)
    followups: list[TransitFollowupOut] = Field(default_factory=list)
    can_receive: bool = False


class ReviewBlockOut(BaseModel):
    """Khối `review` của `GET /api/stock/docs/{id}` (mục 12): phiên duyệt MỚI NHẤT của phiếu (phiếu nhận: của phiếu gửi).

    Cả khối là null khi phiếu không thuộc diện duyệt (nháp, ghi nhận nội bộ, phiếu hủy, phiếu đã hủy) và chưa từng có phiên."""

    instance_id: int | None = None          # null: chưa có phiên
    send_doc_id: int | None = None          # phiếu nhận / phiếu hao hụt của chuyến: id phiếu gửi mang phiên; phiếu khác null
    state: int | None = None                # trạng thái phiên của phân hệ Duyệt
    can_restart: bool = False               # hiện nút *Gửi kiểm duyệt lại*
    my_task_id: int | None = None           # người xem có việc đang chờ: hiện nút *Duyệt / Từ chối*
    changed_after_approval: bool = False    # phiên đã duyệt xong nhưng dữ liệu phiếu đổi sau đó
    group_root_id: int | None = None        # phiếu tách ra của nhóm phiếu nhập: id phiếu gốc mang phiên; phiếu khác null


class CreatedDocOut(BaseModel):
    id: int
    doc_no: str
    doc_type: int
    transfer_kind: int


class TransitReceiveOut(BaseModel):
    """Ra của `POST /api/stock/docs/{id}/receive`: các phiếu máy vừa lập và phiếu gửi đã cập nhật (dạng `GET /docs/{id}`)."""

    docs: list[CreatedDocOut]
    warnings: list[StockIssueOut] = Field(default_factory=list)
    send: TransitBlockOut                   # khối `transit` của phiếu gửi sau lần nhận (A1 chốt G3)


class PrintCompanyOut(BaseModel):
    name: str = ""
    address: str = ""
    tax_code: str = ""                      # trống thì trang in bỏ dòng *Mã số thuế*


class PrintDocOut(BaseModel):
    code: str
    doc_no: str = ""
    is_draft: bool
    is_cancelled: bool = False              # phiếu đã hủy: giao diện in dòng *ĐÃ HỦY*, không in bản đi đường
    copy_kind: int | None = None            # `StockPrintCopyKind` (mẫu 6: 1 bản lưu, 2 bản đi đường); mẫu khác null
    doc_date: date
    doc_type: int
    transfer_kind: int
    reason_name: str = ""
    source_code: str = ""
    invoice_no: str = ""
    note: str = ""
    cost_note: str = ""
    driver_name: str = ""
    vehicle_no: str = ""
    receiver_name: str = ""
    deliverer_name: str = ""
    delivery_address: str = ""
    counter_company_name: str = ""
    print_note: str = ""                    # ô *Ghi chú in trên phiếu*
    reverses_doc_no: str = ""               # mẫu 8: số phiếu gốc của phiếu hủy
    send_doc_id: int | None = None          # phiếu nhận / phiếu hao hụt: phiếu gửi của chuyến (liên kết *In cả bộ của chuyến*)
    send_doc_no: str = ""


class PrintRequesterOut(BaseModel):
    name: str = ""
    department: str = ""
    position: str = ""
    manager_name: str = ""                  # mẫu 4: trưởng phòng ban của người đề xuất


class PrintValueToggleOut(BaseModel):
    allowed: bool                           # người in có `stock_value.read` trong phạm vi công ty của phiếu
    default_on: bool                        # mục 13.8: tắt với mẫu 6 và khi dính nơi gia công


class PrintSignatureCellOut(BaseModel):
    """Một ô ký (mục 13.5). Chưa có người thì ba ô trống để ký tay; chế độ in xóa phần nào là việc của giao diện."""

    key: str
    role: str                               # nhãn ô: *Người lập*, *Thủ kho xuất*, *Kế toán* ...
    name: str = ""
    signature: str = ""                     # đường ảnh chữ ký
    signed_at: str | None = None            # giờ ký / xác nhận, dạng ISO


class PrintLineOut(BaseModel):
    """Một dòng in. Ô tiền là null khi không in giá (mục 13.8)."""

    no: int
    product_code: str = ""
    product_name: str = ""
    unit_name: str = ""
    brand_label: str = ""                   # *DEGO → IDA* khi dòng đổi thương hiệu
    condition_label: str = ""               # mẫu 7: tình trạng trước
    to_condition_label: str = ""            # mẫu 7: tình trạng sau
    qty_requested: Decimal | None = None
    qty: Decimal | None = None              # phiếu nháp: null để viết tay
    usable_qty: Decimal | None = None       # tờ nhập của mẫu 6
    defect_qty: Decimal | None = None
    diff_qty: Decimal | None = None
    shortage_action_label: str = ""
    target_sub_name: str = ""
    pack_qty: Decimal | None = None
    entry_qty: Decimal | None = None        # số kiện theo đơn vị đếm (quy đổi đợt 2 mục 7.3)
    entry_unit_name: str = ""
    lot_no: str = ""
    mfg_date: date | None = None
    exp_date: date | None = None        # hạn dùng của lô; dòng không lô thì trống
    unit_cost: Decimal | None = None
    amount: Decimal | None = None
    sale_price: Decimal | None = None       # mẫu 5; null khi không in giá, như ô tiền
    sale_amount: Decimal | None = None
    request_date: date | None = None        # mẫu 5: ngày yêu cầu
    note: str = ""


class PrintSheetOut(BaseModel):
    """Một tờ in. Mẫu 6 in từ phiếu gửi có hai tờ (`issue`, `receipt`); mẫu khác một tờ."""

    key: str
    title: str
    subtitle: str = ""
    number_line: str = ""                   # số phiếu chính
    related_line: str = ""                  # số các phiếu con (*nhận: PC20151, PC20152*); Mẫu thuế bỏ
    date_line: str = ""
    to_label: str = ""
    footer_line: str = ""                   # *Bản đi đường ...* hoặc trống
    receive_note: str = ""                  # ghi chú lúc nhận (tờ 2 của mẫu 6); Mẫu thuế bỏ
    columns: list[str] = Field(default_factory=list)   # khóa cột theo thứ tự, lấy trong các trường của `PrintLineOut`
    lines: list[PrintLineOut] = Field(default_factory=list)
    total_qty: Decimal | None = None
    total_amount: Decimal | None = None
    signature_cells: list[PrintSignatureCellOut] = Field(default_factory=list)


class StockDocPrintOut(BaseModel):
    """Ra của `GET /api/stock/docs/{id}/print?template=&show_value=` (mục 13.9). Máy chủ luôn gửi đủ tên, ảnh, giờ."""

    template: int                           # `StockPrintTemplate` đang in
    templates: list[int] = Field(default_factory=list)   # các mẫu được đổi sang (cột *Đổi được* mục 13.2), gồm mẫu đang in
    company: PrintCompanyOut
    doc: PrintDocOut
    requester: PrintRequesterOut
    from_label: str = ""
    to_label: str = ""
    show_value: bool
    value_toggle: PrintValueToggleOut
    has_brand_change: bool = False
    sheets: list[PrintSheetOut] = Field(default_factory=list)
