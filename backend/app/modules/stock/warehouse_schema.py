"""Hợp đồng dữ liệu của bộ màn kho ba cấp (bao-CR-810 phần A).

Thiết kế: `doc/erp/kho/plans/261212-mo-hinh-kho-va-man-chi-tiet/plan.md` (mô hình, luật số) và `phase-01-chia-viec-va-api.md` mục 3.2
(bảng đường). Mô tả từng trường cho người dựng giao diện: `doc/erp/kho/tai-lieu-ky-thuat/api.md` mục 2.

Quy ước chung của mọi bản trả về ở đây:
- Phong bì `{success, message, data}`; `data` là đúng các lớp `*Out` dưới đây.
- Danh sách: `items` + `total` (số dòng trước phân trang) + `kpi`; tham số `page`, `page_size`, `sort_by`, `sort_dir`.
- Số lượng theo đơn vị kho của mã (`Decimal`, ra JSON là số).
- **Trường tiền** (`avg_cost`, `value`, `*_value`, `amount`, `unit_cost`, `unit_price`) là `None` khi người xem không giữ `stock_value.read` trong phạm
  vi công ty của dòng tồn; giao diện ẩn cột, không cho xếp theo cột đó.
- *ĐMH đang về* (`incoming_po_qty`) KHÔNG cộng vào tồn nào.
- Kho con loại Giữ hộ không có giá trị: trường tiền của nó luôn `None`.
- Dòng gộp nhiều công ty (màn 3, 7, 8) chỉ có tiền khi người xem được xem tiền MỌI công ty có trong dòng (plan bản 0.4 mục 3.2); ba
  màn này nhận tham số `company_id`. Số theo công ty lấy công ty của dòng tồn, không lấy của kho.
- Tên số theo plan bản 0.4 mục 3.1: *Đang tới* `arriving_qty`, *Thiếu so với mức* `short_qty`, *Cần đặt thêm* `reorder_qty`.
"""
from datetime import date
from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

from app.core.code_format import NewCode, NewCodeOrAuto
from app.modules.employee.field_limits import Str30, Str50, Str100, Str255, Str500

from .schema import RefId

Qty = Decimal
Money = Decimal | None
#  Email tùy chọn: trống hoặc dạng `a@b.c` (image chưa có `email-validator` nên không dùng `EmailStr`).
OptEmail = Annotated[str, StringConstraints(strip_whitespace=True, max_length=255, pattern=r"^$|^[^@\s]+@[^@\s]+\.[^@\s]+$")]


# ════════════════════════════ Dữ liệu vào (màn 4: tạo, sửa kho vật lý và kho con) ════════════════════════════

class _SiteContact(BaseModel):
    """Địa chỉ và liên hệ của kho vật lý (plan mục 2.5). Ghi chú giao hàng là `note`."""

    address: str = Field("", max_length=2000)
    ward: Str100 = ""
    province: Str100 = ""
    contact_name: Str100 = ""
    contact_phone: Str30 = ""
    contact_email: OptEmail = ""
    receiving_hours: Str100 = ""
    note: Str500 = ""


class SiteSubIn(BaseModel):
    """Một kho con trong hộp tạo kho vật lý. Trống cả danh sách thì máy tạo theo mẫu của loại địa điểm (plan mục 2.4).

    Mã trống: máy gợi ý mã kho vật lý + hậu tố theo loại (`Q` chờ kiểm, `L` lỗi, `H` hủy, `G` giữ hộ; Dùng được đánh số).
    """

    code: NewCodeOrAuto = ""
    name: Str255
    sub_kind: int = Field(ge=1, le=5)           # `SubWarehouseKind`
    sort_order: int = Field(0, ge=0, le=32767)
    #  Plan 261216 rút gọn kho con: máy không đọc phân loại hàng của kho con nữa; giữ ô cho giao diện cũ, gửi lên thì bỏ qua.
    item_group_ids: list[RefId] = Field(default_factory=list, max_length=200)


class SiteCreate(_SiteContact):
    """`POST /api/stock/sites`. `warehouse_type` chỉ nhận Nhà máy (1), Nơi gia công (2), Thương mại (3)."""

    code: NewCode
    name: Str255
    warehouse_type: int = Field(ge=1, le=3)
    company_id: RefId | None = None
    supplier_id: RefId | None = None            # bắt buộc khi là Nơi gia công
    misa_code: Str50 = ""
    alias: Str255 = ""
    subs: list[SiteSubIn] | None = Field(None, max_length=50)


class SiteUpdate(BaseModel):
    """`PATCH /api/stock/sites/{id}`: chỉ ghi các ô gửi lên. Không đổi mã, không đổi loại địa điểm; kho hệ thống: 400."""

    name: Str255 | None = None
    company_id: RefId | None = None
    supplier_id: RefId | None = None
    misa_code: Str50 | None = None
    alias: Str255 | None = None
    is_active: bool | None = None
    address: str | None = Field(None, max_length=2000)
    ward: Str100 | None = None
    province: Str100 | None = None
    contact_name: Str100 | None = None
    contact_phone: Str30 | None = None
    contact_email: OptEmail | None = None
    receiving_hours: Str100 | None = None
    note: Str500 | None = None


class SubCreate(BaseModel):
    """`POST /api/stock/sites/{id}/subs`. Mã trống thì máy gợi ý: mã kho vật lý + hậu tố theo loại."""

    code: NewCodeOrAuto = ""
    name: Str255
    sub_kind: int = Field(ge=1, le=5)
    sort_order: int | None = Field(None, ge=0, le=32767)   # trống: đứng cuối
    misa_code: Str50 = ""                       # chỉ để xem; mã Misa đọc ở kho vật lý (plan 261216 mục 3.7)
    alias: Str255 = ""
    #  Plan 261216 rút gọn kho con: máy không đọc phân loại hàng của kho con nữa; giữ ô cho giao diện cũ, gửi lên thì bỏ qua.
    item_group_ids: list[RefId] = Field(default_factory=list, max_length=200)


class SubUpdate(BaseModel):
    """`PATCH /api/stock/subs/{id}`. Đổi `code` / `sub_kind` chỉ khi kho con chưa có phiếu (400 nếu đã có).

    `item_group_ids` gửi lên thì bỏ qua (plan 261216 rút gọn kho con: bảng phân loại hàng của kho con không còn đọc).
    """

    code: NewCode | None = None
    name: Str255 | None = None
    sub_kind: int | None = Field(None, ge=1, le=5)
    sort_order: int | None = Field(None, ge=0, le=32767)
    is_active: bool | None = None
    misa_code: Str50 | None = None
    alias: Str255 | None = None
    item_group_ids: list[RefId] | None = Field(None, max_length=200)


# ════════════════════════════ Màn 1: cây kho (`GET /api/stock/warehouse-tree`) ════════════════════════════

class SubOut(BaseModel):
    id: int
    code: str
    name: str
    sub_kind: int
    sub_kind_label: str
    sort_order: int
    is_active: bool
    counted: bool                               # có tính vào tồn tại kho / kho tổng (máy suy từ loại, hiện chữ xám)
    misa_code: str = ""                         # trống: lấy của kho vật lý
    alias: str = ""
    item_group_ids: list[int] = Field(default_factory=list)
    item_group_names: list[str] = Field(default_factory=list)
    uses_stock_ledger: bool                     # sai: nhãn *Chưa bật sổ* (kho cũ chưa chuyển dữ liệu)
    has_stock: bool                             # còn dòng tồn khác 0
    has_docs: bool                              # đã có phiếu: không xóa, không đổi mã / loại
    item_count: int = 0                         # số mã đang có tồn khác 0 trong kho con này


class SiteOut(BaseModel):
    id: int
    code: str
    name: str
    warehouse_type: int
    warehouse_type_label: str
    kind: Literal["total", "site", "transit", "port"]
    is_system: bool                             # Kho tổng, Đang vận chuyển, Kho cảng: không sửa, không xóa
    is_active: bool
    company_id: int | None = None
    company_name: str = ""
    supplier_id: int | None = None
    supplier_name: str = ""
    misa_code: str = ""
    alias: str = ""
    address: str = ""
    ward: str = ""
    province: str = ""
    contact_name: str = ""
    contact_phone: str = ""
    contact_email: str = ""
    receiving_hours: str = ""
    note: str = ""                              # ghi chú giao hàng
    subs: list[SubOut]
    item_count: int                             # số mã còn hàng (tồn tại kho khác 0)
    short_count: int | None = None              # số mã thiếu so với mức (cùng luật màn 2); `None` khi thiếu `stock.read`
    value: Money = None                         # giá trị tồn tại kho


class WarehouseTreeOut(BaseModel):
    total: SiteOut                              # dòng Kho tổng (`subs` rỗng; số mã, số thiếu theo mức kho tổng)
    sites: list[SiteOut]                        # kho vật lý thường, theo `sort_order` rồi mã
    system_sites: list[SiteOut]                 # Đang vận chuyển, Kho cảng


# ════════════════════════════ Phần chung của các bảng tồn ════════════════════════════
#  Tên trường theo đề xuất của Agent 4 (màn 3 / 7 / 8, 12/12/2026) để giao diện dựng ngay; màn 2 dùng cùng cách đặt tên.

class ProductCols(BaseModel):
    """Các trường mã hàng đứng đầu mọi dòng bảng tồn."""

    product_id: int
    product_code: str
    product_name: str
    brand_id: int | None = None
    brand_name: str = ""
    unit_name: str = ""
    group_name: str = ""
    item_role: int = 0   # ItemRole: 1 bao bì, 2 nguyên liệu, 3 bán thành phẩm, 4 thành phẩm


class ColumnOut(BaseModel):
    """Một cột số: kho con (màn 2) hoặc kho vật lý / kho hệ thống (màn 3). Khóa trong `by_sub` / `by_site` là `str(id)`."""

    id: int
    code: str
    name: str
    kind: Literal["site", "transit", "port", "sub"]
    sub_kind: int | None = None                 # chỉ cột kho con
    counted: bool                               # có cộng vào *Tồn tại kho* / kho tổng không


# ════════════════════════════ Màn 2: tồn một kho vật lý (`GET /api/stock/sites/{id}/matrix`) ════════════════════════════
#  Tham số: q, item_role (số Loại mã, 0 = chưa phân loại), item_group (chữ Phân loại), brand_id, sub_id, short=1, defect=1,
#  pending_qc=1, incoming=1, page, page_size, sort_by, sort_dir. `product_group` cũ đã bỏ (plan 261216 rút gọn kho con mục 3.5).

class UnitTotal(BaseModel):
    unit_name: str                              # tên đơn vị; trống khi mã (hoặc dòng ĐMH) chưa có đơn vị
    qty: Qty


class SiteMatrixRow(ProductCols):
    by_sub: dict[str, Qty]                      # số theo kho con; kho con không có hàng thì vắng khóa
    on_hand_qty: Qty                            # tồn tại kho = Dùng được + Chờ kiểm + Lỗi
    usable_qty: Qty
    pending_qc_qty: Qty
    defect_qty: Qty
    scrap_qty: Qty                              # không cộng vào tồn tại kho
    held_qty: Qty                               # giữ hộ: không cộng, không giá trị
    arriving_qty: Qty                           # *Đang tới*: hàng thường của phiếu gửi tới kho này chưa nhận. CHƯA cộng Kho cảng › Hàng về cảng có kho đích (cụm c, N-b)
    incoming_qty: Qty | None = None             # ĐMH đang về kho này, không cộng; null khi thiếu `purchase_order.read`
    incoming_unconverted: list[UnitTotal] = []  # phần đặt theo đơn vị chưa đổi được sang đơn vị tồn; không cộng ở trên
    min_qty: Qty | None = None                  # mức tối thiểu ở kho vật lý; `None` là chưa đặt mức
    level_common: bool = False                  # `min_qty` là mức chung của mã, không phải mức của thương hiệu dòng này
    short_qty: Qty | None = None                # *Thiếu so với mức* = mức − (dùng được + đang tới), không âm; `None` khi chưa đặt mức
    avg_cost: Money = None
    value: Money = None                         # tồn tại kho × giá bình quân, không gồm VAT
    scrap_value: Money = None


class SubStockRow(ProductCols):
    """`?sub_id=`: tồn riêng một kho con, mỗi dòng tồn một dòng (thương hiệu, tình trạng, lô, chủ hàng)."""

    company_id: int                             # công ty của dòng tồn (một kho vật lý có thể giữ hàng nhiều công ty)
    condition: int                              # `StockCondition`
    lot_id: int | None = None
    lot_code: str = ""
    owner_type: int                             # `StockOwner`
    owner_id: int = 0                           # nơi gia công / khách khi `owner_type` khác 1
    owner_name: str = ""                        # tên chủ hàng (`owner_names.list_owner_names`): công ty / nơi gia công; trống khi không tra được
    qty: Qty
    avg_cost: Money = None
    value: Money = None
    last_in_date: date | None = None
    last_out_date: date | None = None
    last_in_doc_id: int | None = None           # phiếu của lần vào gần nhất của dòng tồn này (05-man-hinh D6)
    last_in_doc_code: str = ""
    last_in_reason: str = ""                    # lý do của phiếu đó


class SiteKpi(BaseModel):
    items_in_stock: int
    value: Money = None
    defect_items: int
    pending_qc_items: int
    short_items: int
    arriving_docs: int                          # phiếu gửi tới kho này chưa nhận đủ


class RoleGroupSummary(BaseModel):
    item_group: str                             # chữ Phân loại của mã; trống là mã chưa có Phân loại
    totals: list[UnitTotal]                     # cộng Dùng được theo đơn vị
    item_count: int                             # số dòng (mã, thương hiệu) có Dùng được


class RoleSummary(BaseModel):
    """Một mục dòng gom đầu màn kho vật lý (plan 261216 rút gọn kho con mục 3.5): Loại mã → Phân loại, cộng Dùng được theo đơn vị."""

    item_role: int                              # ItemRole, 0 = chưa phân loại
    item_role_label: str
    totals: list[UnitTotal]
    item_count: int
    groups: list[RoleGroupSummary]


class SiteMatrixOut(BaseModel):
    site: SiteOut
    subs: list[ColumnOut]                       # thứ tự cột; bỏ ngăn đã tắt không còn tồn
    items: list[SiteMatrixRow] | list[SubStockRow]
    total: int                                  # số dòng trước phân trang
    kpi: SiteKpi
    role_summary: list[RoleSummary] = []        # dòng gom theo Loại mã (không có khi xem riêng một kho con `sub_id`)
    can_see_value: bool
    scope_message: str | None = None   # *Chưa được giao kho nào* (phạm vi `stock` chỉ của mình, chưa gán kho)
    can_see_incoming: bool = True               # có `purchase_order.read`; không thì *ĐMH đang về*, *Cần đặt thêm* là null


# ════════════════════════════ Màn 3: tồn kho tổng (`GET /api/stock/total-matrix`) ════════════════════════════
#  Tham số: q, company_id, item_role, item_group, brand_id, site_id (có hàng ở kho), sub_kind, short=1, defect=1, page, page_size,
#  sort_by, sort_dir.

class TotalMatrixRow(ProductCols):
    by_site: dict[str, Qty]                     # tồn tại kho theo kho vật lý thường (khóa = `ColumnOut.id`)
    held_qty: Qty = 0                           # giữ hộ: không cộng vào kho tổng; `sub_kind=4` lọc mã có giữ hộ
    transit_qty: Qty
    port_qty: Qty
    total_qty: Qty                              # kho tổng = tồn tại kho mọi kho vật lý + Kho cảng + Đang vận chuyển
    total_value: Money = None
    usable_qty: Qty                             # chỉ kho con Dùng được của kho vật lý thường
    pending_qc_qty: Qty
    defect_qty: Qty
    defect_value: Money = None
    scrap_qty: Qty
    arriving_qty: Qty                           # *Đang tới* = hàng thường ở Đang vận chuyển + Kho cảng › Hàng về cảng (Chờ thông quan không bù)
    incoming_qty: Qty | None = None             # ĐMH đang về, không cộng; null khi thiếu `purchase_order.read`
    incoming_unconverted: list[UnitTotal] = []  # phần đặt theo đơn vị chưa đổi được sang đơn vị tồn; không cộng ở trên
    min_qty: Qty | None = None                  # mức ở kho tổng
    level_common: bool = False                  # `min_qty` là mức chung của mã, không phải mức của thương hiệu dòng này
    short_qty: Qty | None = None                # *Thiếu so với mức* = mức − (dùng được + đang tới)
    reorder_qty: Qty | None = None              # *Cần đặt thêm* = thiếu so với mức − ĐMH đang về (nhỏ hơn 0 thì 0)


class TotalKpi(BaseModel):
    items_in_stock: int
    total_value: Money = None
    defect_value: Money = None
    defect_items: int
    short_items: int
    transit_docs: int
    transit_late_docs: int                      # quá `late_days` (mặc định 7)


class TotalMatrixOut(BaseModel):
    sites: list[ColumnOut]                      # thứ tự cột: kho vật lý thường, rồi Đang vận chuyển, Kho cảng
    items: list[TotalMatrixRow]
    total: int
    kpi: TotalKpi
    can_see_value: bool
    scope_message: str | None = None   # *Chưa được giao kho nào* (phạm vi `stock` chỉ của mình, chưa gán kho)
    can_see_incoming: bool = True               # có `purchase_order.read`; không thì *ĐMH đang về*, *Cần đặt thêm* là null


class SerialRanges(BaseModel):
    """Dải gọn các số seri (`serial_service.compact_ranges`, plan 261223 bản 0.4 R6): tối đa 3 dải số liền nhau."""

    ranges: list[str]                           # *IT004 → IT010*; một số đứng riêng thì chỉ số đó
    more: int                                   # số seri không nằm trong các dải đã trả (*và 5 seri khác*)


class SubQty(BaseModel):
    """Số của một mã ở một kho con (phần mở dòng màn 3, ô kho con màn 7)."""

    site_id: int
    site_name: str
    sub_id: int
    sub_name: str
    sub_kind: int | None = None                 # `None` chỉ ở kho con của Đang vận chuyển (M2); Kho cảng có loại
    site_kind: Literal["site", "transit", "port"] = "site"
    brand_id: int | None = None
    brand_name: str = ""
    company_id: int | None = None               # màn 7: tồn tách theo công ty (A1 19/12); màn 3: null
    company_name: str = ""
    qty: Qty
    value: Money = None
    last_in_date: date | None = None
    last_in_doc_id: int | None = None
    last_in_doc_code: str = ""
    serial_qty: int | None = None               # màn 7 (S3): seri đang Trong kho ở ô này; None khi mã chưa từng có seri
    serial_ranges: SerialRanges | None = None


class TransitLine(BaseModel):
    """Một phiếu chuyển hai bước còn hàng của một mã ở Đang vận chuyển."""

    doc_id: int
    doc_code: str
    from_site_id: int | None = None             # kho vật lý đi / đến (so theo id, tên kho không duy nhất)
    from_name: str
    to_site_id: int | None = None
    to_name: str
    shipped_at: date
    qty: Qty
    direction: Literal["out", "in"] | None = None   # theo kho đang xem (`site_id`); `None` ở Kho tổng


class TotalExpandOut(BaseModel):
    """`GET /api/stock/total-matrix/expand?product_code=&brand_id=`."""

    subs: list[SubQty]
    transit: list[TransitLine]


# ════════════════════════════ Màn 3: phiếu đang vận chuyển (`GET /api/stock/transit-docs?late_days=7&only_late=1`) ════════════

class TransitDocOut(BaseModel):
    id: int
    code: str
    from_site_id: int | None = None
    from_name: str
    to_site_id: int | None = None
    to_name: str
    shipped_at: date
    item_count: int
    days: int                                   # số ngày từ lúc xuất
    is_late: bool                               # `days` > `late_days`
    direction: Literal["out", "in"] | None = None   # có `site_id`: `out` phiếu gửi đi, `in` phiếu gửi tới; không có: `None`


class TransitDocsOut(BaseModel):
    items: list[TransitDocOut]
    total: int


# ════════════════════════════ Màn 8: tra tồn (`GET /api/stock/lookup?mode=item|sub`) ════════════════════════════
#  Cùng bộ lọc, phân trang, sắp xếp như `total-matrix`.

class LookupItemRow(ProductCols):
    usable_qty: Qty
    held_qty: Qty = 0
    defect_qty: Qty
    pending_qc_qty: Qty
    transit_qty: Qty
    port_qty: Qty
    total_qty: Qty
    scrap_qty: Qty
    incoming_qty: Qty | None = None             # null khi thiếu `purchase_order.read` (N2-5)
    incoming_unconverted: list[UnitTotal] = []  # phần đặt theo đơn vị chưa đổi được sang đơn vị tồn; không cộng ở trên
    arriving_qty: Qty
    avg_cost: Money = None
    value: Money = None
    min_qty: Qty | None = None
    level_common: bool = False                  # `min_qty` là mức chung của mã, không phải mức của thương hiệu dòng này
    short_qty: Qty | None = None
    reorder_qty: Qty | None = None


class LookupSubRow(ProductCols):
    """Mỗi mã mỗi kho con một dòng; có cả Giữ hộ, Hủy, Đang vận chuyển, Kho cảng."""

    site_id: int
    site_name: str
    sub_id: int
    sub_name: str
    sub_kind: int | None = None                 # `None` chỉ ở dòng Đang vận chuyển; Kho cảng có loại (Hàng về cảng, Chờ thông quan)
    site_kind: Literal["site", "transit", "port"] = "site"
    qty: Qty
    avg_cost: Money = None
    value: Money = None
    last_in_date: date | None = None
    last_in_doc_id: int | None = None
    last_in_doc_code: str = ""
    #  Khóa dòng tồn: chỉ có khi gọi `by_stock_line=1` (chọn nhiều dòng để chuyển hủy, phase-02 mục 11.1); mặc định null.
    company_id: int | None = None
    condition: int | None = None                # `StockCondition`
    lot_id: int | None = None
    lot_code: str = ""
    owner_type: int | None = None               # `StockOwner`
    owner_id: int | None = None
    owner_name: str = ""                        # tên chủ hàng như `SubStockRow.owner_name`; chỉ có khi `by_stock_line=1`


class LookupKpi(BaseModel):
    items_in_stock: int
    total_value: Money = None
    defect_value: Money = None
    scrap_value: Money = None
    short_items: int


class LookupOut(BaseModel):
    mode: Literal["item", "sub"]
    sites: list[ColumnOut] = Field(default_factory=list)   # cột cho ô lọc Kho, giống total-matrix
    items: list[LookupItemRow] | list[LookupSubRow]
    total: int
    kpi: LookupKpi
    can_see_value: bool
    scope_message: str | None = None   # *Chưa được giao kho nào* (phạm vi `stock` chỉ của mình, chưa gán kho)
    can_see_incoming: bool = True               # có `purchase_order.read`; không thì *ĐMH đang về*, *Cần đặt thêm* là null


# ════════════════════════════ Màn 7: chi tiết một mã (`GET /api/stock/items/{product_code}?site_id=&date_from=&date_to=`) ═════

class ItemProduct(BaseModel):
    id: int
    code: str
    name: str
    brand_name: str = ""
    group_name: str = ""
    item_role: int = 0   # ItemRole: 1 bao bì, 2 nguyên liệu, 3 bán thành phẩm, 4 thành phẩm
    unit_name: str = ""


class SiteRef(BaseModel):
    id: int
    name: str


class ItemKpi(BaseModel):
    qty: Qty                                    # tồn tại kho (kho vật lý) hoặc kho tổng
    usable_qty: Qty
    defect_qty: Qty
    transit_qty: Qty
    arriving_qty: Qty
    incoming_qty: Qty | None = None             # null khi thiếu `purchase_order.read` (N2-5)
    incoming_unconverted: list[UnitTotal] = []  # phần đặt theo đơn vị chưa đổi được sang đơn vị tồn; không cộng ở trên
    avg_cost: Money = None
    value: Money = None
    min_qty: Qty | None = None
    level_common: bool = False                  # ô mức có phần mức chung (cùng nghĩa cờ của dòng)
    short_qty: Qty | None = None
    reorder_qty: Qty | None = None
    serial_in_stock_qty: int | None = None      # S2: seri đang Trong kho, cùng lọc kho, công ty, thương hiệu; None khi không seri
    serial_left_qty: int | None = None          # S2: seri đã ra, chỉ khi xem Kho tổng (seri đã ra không còn kho)


class ItemPeriod(BaseModel):
    """Ô *Tiền trong kỳ*; cả ô là `None` khi thiếu `stock_value.read`."""

    date_from: date
    date_to: date
    opening_qty: Qty
    opening_value: Decimal
    in_value: Decimal           # chỉ dòng có số lượng
    out_value: Decimal
    adjust_value: Decimal       # dòng chỉ đổi giá trị (điều chỉnh giá trị, giá theo ĐMH), có dấu
    expense_value: Decimal      # phần của các dòng điều chỉnh đưa vào chi phí trong kỳ, có dấu; không nằm trong tồn
    closing_value: Decimal      # = opening_value + in_value - out_value + adjust_value
    scrap_value: Decimal


class ItemMove(BaseModel):
    """Một dòng sổ của mã. `internal` = chuyển giữa hai kho con cùng phạm vi đang xem (không đổi tồn tổng)."""

    id: int | None = None                       # id dòng sổ: khóa phụ khi cùng ngày, cùng giờ
    date: date
    doc_id: int
    doc_code: str
    reason: str = ""                            # loại nhập xuất; dòng của phiếu hủy: *Hủy phiếu <số gốc>* (L8)
    is_reversal: bool = False                   # dòng của phiếu hủy (tồn đi ngược chiều phiếu gốc)
    sub_label: str = ""
    in_qty: Qty
    out_qty: Qty
    balance_qty: Qty
    unit_cost: Money = None
    in_value: Money = None
    out_value: Money = None
    balance_value: Money = None
    internal: bool = False
    source_label: str = ""                      # chứng từ gốc, ví dụ mã ĐMH
    source_url: str = ""                        # đường dẫn trong ERP v2 tới chứng từ gốc
    doc_line_id: int | None = None              # dòng phiếu của dòng sổ (mở hộp xem đủ seri của dòng)
    serial_ranges: SerialRanges | None = None   # S5: seri của mã trên dòng phiếu; None khi dòng không có seri


class DocRef(BaseModel):
    id: int
    code: str


class ItemPurchaseOrder(BaseModel):
    po_id: int
    po_item_id: int                             # một ĐMH có thể có nhiều dòng cùng mã
    po_code: str
    supplier_name: str = ""
    order_date: date | None = None
    ordered_qty: Qty
    received_qty: Qty
    unit_name: str = ""                         # đơn vị của dòng ĐMH: ba cột số đặt, đã nhận, còn về theo đơn vị này
    remaining_qty: Qty                          # 0 khi đơn hoặc dòng đã đóng
    remaining_stock_qty: Qty | None = None      # *Còn về* theo đơn vị tồn, cộng cột = `kpi.incoming_qty`; null khi chưa đổi được
    remaining_elsewhere_qty: Qty = Decimal("0")  # xem tại một kho: phần còn về của chính dòng này nhưng giao kho khác
    closed_label: str = ""                      # *Hoàn thành* / *Tạm ngưng* / *Hủy đơn*; rỗng là còn mở
    unit_price: Decimal
    amount: Decimal
    receipts: list[DocRef]                      # phiếu nhập kho theo ĐMH
    payment_requests: list[DocRef]              # yêu cầu thanh toán
    payment_label: str = ""                     # ví dụ *Đã trả 60%*


class ItemDetailOut(BaseModel):
    product: ItemProduct
    site: SiteRef | None = None                 # `None` = Kho tổng
    sites: list[SiteRef]                        # ô *Đang xem tại*
    has_serials: bool = False                   # mã đã từng có seri: các chỗ seri S2-S5 chỉ hiện khi đúng
    kpi: ItemKpi
    subs: list[SubQty]
    transit: list[TransitLine]
    period: ItemPeriod | None = None
    moves: list[ItemMove]                       # trang 1 = các dòng mới nhất của kỳ; trong trang cũ trước
    moves_total: int
    #  Tồn trước dòng đầu của trang này (để tính cột *Tồn sau*). Lọc `serial` (R7: bỏ giới hạn kỳ, chỉ dòng có seri đó) thì None:
    #  không có dòng tồn đầu kỳ.
    moves_opening_qty: Qty | None = 0
    moves_opening_value: Money = None
    purchase_orders: list[ItemPurchaseOrder] | None = None   # `None` khi thiếu quyền xem giá
    can_see_value: bool
    scope_message: str | None = None   # *Chưa được giao kho nào* (phạm vi `stock` chỉ của mình, chưa gán kho)
    can_see_incoming: bool = True               # có `purchase_order.read`; không thì *ĐMH đang về*, *Cần đặt thêm* là null


#  Màn 6 (đợt 2) nhận phiếu chuyển hai bước: hợp đồng ở `stock/schema.py` (`TransitReceiveIn`, phase-02 mục 6), thay khung
#  `ReceiveIn` cũ của phase-01 (chưa đường nào dùng, 15/12/2026).
