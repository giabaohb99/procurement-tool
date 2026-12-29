"""Sổ kho của phần Kho cho Sản xuất gia công (bao-CR-810) — chín bảng của đợt 1.

Thiết kế từng cột, từng luật: `doc/erp/kho/tai-lieu-ky-thuat/01-co-so-du-lieu-so-kho.md` mục 4. Sổ kho cũ của Thu mua
(`tab_inventory`, `tab_inventory_move`, `tab_goods_receipt`) là bảng khác, KHÔNG đụng.

Ba điều phải nhớ khi sửa tệp này:
- `tab_stock_ledger` và `tab_stock_balance` chỉ được ghi bởi hàm xác nhận phiếu (`posting_service.py`); không nơi nào khác.
- Một **dòng tồn** là một dòng của `tab_stock_balance`, tách theo tám thông tin (công ty, kho, mã, thương hiệu, tình trạng, lô,
  loại chủ hàng, chủ hàng). Đổi bộ tám thông tin đó là phải hỏi chủ dự án.
- Cột sinh `brand_key` / `lot_key` / `supplier_key` có mặt vì MySQL không chặn trùng khi khóa duy nhất có NULL.
"""
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (JSON, BigInteger, Boolean, CheckConstraint, Computed, Date, DateTime, ForeignKey, Index, Integer,
                        Numeric, SmallInteger, String, UniqueConstraint)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import AuditMixin, Base

QTY = Numeric(18, 3)        # số lượng theo đơn vị tồn của mã
UNIT_COST = Numeric(18, 4)  # đơn giá
MONEY = Numeric(18, 2)      # tiền


def _fk(target: str, *, nullable: bool = False, ondelete: str = "RESTRICT", **kw):
    return mapped_column(BigInteger, ForeignKey(target, ondelete=ondelete), nullable=nullable, **kw)


class StockReason(Base, AuditMixin):
    """Loại nhập xuất (cột Phân loại trên sheet). Mang nhãn, cờ báo cáo và ngăn đi / ngăn đến; chiều tăng giảm do loại phiếu
    quyết định.

    `from_sub_kind` / `to_sub_kind` (`SubWarehouseKind`, plan `doc/erp/kho/plans/261219-o-chon-kho-theo-kho-vat-ly/plan.md` mục
    5): phiếu xuất, chuyển, điều chỉnh lập ở kho vật lý thì máy lấy hàng ở ngăn đi và đưa vào ngăn đến cùng kho vật lý. Trống =
    người lập chọn ở ô Lấy từ (ngăn đi), hoặc ra khỏi kho / vào từ ngoài / kho đến khác quyết định (ngăn đến). Quản trị sửa được.
    """

    __tablename__ = "tab_stock_reason"

    code: Mapped[str] = mapped_column(String(25), unique=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    doc_type: Mapped[int] = mapped_column(SmallInteger)                    # `StockDocType`
    report_group: Mapped[int] = mapped_column(SmallInteger)                # `StockReportGroup`
    is_loss: Mapped[bool] = mapped_column(Boolean, default=False)          # tính vào hao hụt
    is_zero_cost: Mapped[bool] = mapped_column(Boolean, default=False)     # phiếu nhập loại này mang giá 0
    needs_source: Mapped[bool] = mapped_column(Boolean, default=False)     # thiếu chứng từ gốc thì không xác nhận được
    needs_cost_note: Mapped[bool] = mapped_column(Boolean, default=False, server_default="0")  # phiếu hiện ô Khoản mục chi phí
    is_system: Mapped[bool] = mapped_column(Boolean, default=False)        # loại hệ thống: không ngưng, không đổi loại phiếu
    account_hint: Mapped[str] = mapped_column(String(50), default="")      # tài khoản kế toán gợi ý, kế toán chốt
    description: Mapped[str] = mapped_column(String(255), default="")
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    from_sub_kind: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)   # ngăn đi; trống = chọn ở ô Lấy từ
    to_sub_kind: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)     # ngăn đến cùng kho vật lý; trống = không gắn


class StockLot(Base, AuditMixin):
    """Lô. Vật tư bao bì không theo lô: dòng phiếu để trống lô."""

    __tablename__ = "tab_stock_lot"
    __table_args__ = (
        UniqueConstraint("product_id", "lot_no", "supplier_key", name="uq_tab_stock_lot_product_lot_supplier"),
        Index("ix_tab_stock_lot_exp_date", "exp_date"),
    )

    product_id: Mapped[int] = _fk("tab_product.id")
    product_code: Mapped[str] = mapped_column(String(50), default="")
    lot_no: Mapped[str] = mapped_column(String(50))
    supplier_id: Mapped[int | None] = _fk("tab_supplier.id", nullable=True)   # nơi làm ra lô
    mfg_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    exp_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    cas_no: Mapped[str] = mapped_column(String(50), default="")
    lab_note: Mapped[str] = mapped_column(String(255), default="")
    is_usable: Mapped[bool] = mapped_column(Boolean, default=True)   # chỉ là cờ để lọc; tình trạng hàng mới quyết định
    note: Mapped[str] = mapped_column(String(255), default="")
    supplier_key: Mapped[int] = mapped_column(BigInteger, Computed("COALESCE(supplier_id, 0)", persisted=False))


class StockDoc(Base, AuditMixin):
    """Đầu phiếu kho: một loại phiếu chung cho nhập, xuất, chuyển, điều chỉnh."""

    __tablename__ = "tab_stock_doc"
    __table_args__ = (
        UniqueConstraint("company_id", "doc_no", name="uq_tab_stock_doc_company_doc_no"),
        Index("ix_tab_stock_doc_warehouse_date", "warehouse_id", "doc_date"),
        Index("ix_tab_stock_doc_status_date", "status", "doc_date"),
        Index("ix_tab_stock_doc_source", "source_type", "source_id"),
        Index("ix_tab_stock_doc_partner_date", "partner_id", "doc_date"),
    )

    code: Mapped[str] = mapped_column(String(30), unique=True)             # số tạm, sinh lúc tạo
    doc_type: Mapped[int] = mapped_column(SmallInteger)                    # `StockDocType`
    transfer_kind: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")   # `TransferKind`, chỉ phiếu chuyển
    reason_id: Mapped[int | None] = _fk("tab_stock_reason.id", nullable=True)
    status: Mapped[int] = mapped_column(SmallInteger, default=1)           # `StockDocStatus`
    doc_date: Mapped[date] = mapped_column(Date)                           # ngày hàng thật sự vào, ra
    posted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    posted_by: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    company_id: Mapped[int | None] = _fk("tab_company.id", nullable=True)  # bắt buộc khi xác nhận
    warehouse_id: Mapped[int] = _fk("tab_warehouse.id")
    to_warehouse_id: Mapped[int | None] = _fk("tab_warehouse.id", nullable=True)   # kho nhận của phiếu chuyển
    partner_id: Mapped[int | None] = _fk("tab_supplier.id", nullable=True)
    source_type: Mapped[int] = mapped_column(SmallInteger, default=0)      # `StockSourceType`
    source_id: Mapped[int] = mapped_column(BigInteger, default=0)          # trỏ nhiều loại bảng: không khóa ngoài
    source_code: Mapped[str] = mapped_column(String(50), default="")
    #  Phiếu này hủy phiếu nào. Duy nhất: một phiếu chỉ bị hủy một lần.
    reverses_doc_id: Mapped[int | None] = _fk("tab_stock_doc.id", nullable=True, unique=True)
    #  Phiếu này lập lại thay cho phiếu đã hủy nào (sao chép từ phiếu đã hủy). Không duy nhất: lập lại nhiều lần vẫn được.
    replaces_doc_id: Mapped[int | None] = _fk("tab_stock_doc.id", nullable=True, index=True)
    #  Phiếu nhập lập ở kho vật lý, lúc xác nhận máy tách theo kho con (plan 261216 mục 2.3): phiếu tách ra trỏ về phiếu gốc.
    #  Trống = không thuộc nhóm (phiếu gốc của nhóm cũng trống). Không dùng `source_*` vì phiếu nhập theo ĐMH đang dùng.
    group_doc_id: Mapped[int | None] = mapped_column(   # tên khóa ngoài khớp migration stock824
        BigInteger, ForeignKey("tab_stock_doc.id", ondelete="RESTRICT", name="fk_tab_stock_doc_group_doc_id"), nullable=True,
        index=True)
    invoice_no: Mapped[str] = mapped_column(String(255), default="")
    invoice_date: Mapped[date | None] = mapped_column(Date, nullable=True)   # ngày hóa đơn; sửa được sau xác nhận (stock829)
    ext_order_code: Mapped[str] = mapped_column(String(50), default="")    # mã đơn bên phần mềm kế toán
    sales_order_code: Mapped[str] = mapped_column(String(50), default="")  # mã đơn đặt hàng của Kinh doanh
    cost_note: Mapped[str] = mapped_column(String(255), default="")        # khoản mục chi phí và bên chịu
    extra_cost: Mapped[Decimal] = mapped_column(MONEY, default=0)          # chi phí kèm lần nhập, chưa VAT
    extra_cost_in_stock: Mapped[bool] = mapped_column(Boolean, default=True)
    extra_cost_note: Mapped[str] = mapped_column(String(255), default="")
    driver_name: Mapped[str] = mapped_column(String(100), default="")
    vehicle_no: Mapped[str] = mapped_column(String(30), default="")
    requested_by: Mapped[int | None] = mapped_column(BigInteger, nullable=True)    # id NHÂN SỰ yêu cầu
    note: Mapped[str] = mapped_column(String(500), default="")
    print_note: Mapped[str] = mapped_column(String(500), default="")
    is_auto: Mapped[bool] = mapped_column(Boolean, default=False)          # phiếu hệ thống sinh ngầm từ chứng từ khác
    doc_no: Mapped[str | None] = mapped_column(String(30), nullable=True)  # số chính thức, cấp lúc xác nhận
    counter_company_id: Mapped[int | None] = _fk("tab_company.id", nullable=True)  # công ty bên kia của giao dịch nội bộ
    dest_warehouse_id: Mapped[int | None] = _fk("tab_warehouse.id", nullable=True)  # kho chuyến hàng sẽ tới
    receiver_name: Mapped[str] = mapped_column(String(100), default="")
    deliverer_name: Mapped[str] = mapped_column(String(100), default="")
    delivery_address: Mapped[str] = mapped_column(String(255), default="")
    #  bao-CR-810 (`doc/erp/kho/chuc-nang/03-...md` mục 8.1): phiếu theo ĐMH thế nào (`PoSyncMode`). Mã 1, 2: xác nhận, hủy
    #  thì cộng, trừ số nhận trên lần giao ngay trong cùng giao dịch. Mã 3: phiếu tự sinh từ phần chênh của ĐMH, không đụng ĐMH.
    po_sync_mode: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")


class StockDocLine(Base, AuditMixin):
    """Dòng phiếu kho."""

    __tablename__ = "tab_stock_doc_line"
    __table_args__ = (
        Index("ix_tab_stock_doc_line_doc_line", "doc_id", "line_no"),
        Index("ix_tab_stock_doc_line_source_line", "source_line_id"),
        Index("ix_tab_stock_doc_line_reservation", "reservation_id"),
    )

    doc_id: Mapped[int] = _fk("tab_stock_doc.id", ondelete="CASCADE")
    line_no: Mapped[int] = mapped_column(SmallInteger, default=1)
    product_id: Mapped[int] = _fk("tab_product.id")
    product_code: Mapped[str] = mapped_column(String(50), default="")
    brand_id: Mapped[int | None] = _fk("tab_product_brand.id", nullable=True)     # thương hiệu sở hữu tồn; NULL = chưa có thương hiệu
    condition: Mapped[int] = mapped_column(SmallInteger, default=1)               # `StockCondition`
    lot_id: Mapped[int | None] = _fk("tab_stock_lot.id", nullable=True)
    #  Ai chọn lô (`LotSource`, 08-lo-han-dung-so-seri mục 4.1): 0 chưa chọn, 1 người chọn, 2 máy chọn theo hạn (luật tạm).
    lot_source: Mapped[int] = mapped_column(SmallInteger, default=0, server_default="0")
    owner_type: Mapped[int] = mapped_column(SmallInteger, default=1)              # `StockOwner`
    owner_id: Mapped[int] = mapped_column(BigInteger, default=0)                  # trỏ nhiều loại bảng: không khóa ngoài
    #  Ba cột `to_*` chỉ dùng cho phiếu chuyển, luôn ghi giá trị đích thật.
    to_brand_id: Mapped[int | None] = _fk("tab_product_brand.id", nullable=True)
    to_condition: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    to_lot_id: Mapped[int | None] = _fk("tab_stock_lot.id", nullable=True)
    #  Luôn dương, trừ phiếu điều chỉnh: dương là tăng, âm là giảm, 0 là chỉ đổi giá trị.
    qty: Mapped[Decimal] = mapped_column(QTY, default=0)
    unit_id: Mapped[int] = _fk("tab_unit.id")                                     # đơn vị tồn của mã lúc lập phiếu
    pack_qty: Mapped[Decimal | None] = mapped_column(QTY, nullable=True)          # số thùng: chỉ để in
    pack_size: Mapped[int | None] = mapped_column(Integer, nullable=True)
    unit_cost: Mapped[Decimal | None] = mapped_column(UNIT_COST, nullable=True)   # đơn giá vốn chưa VAT
    amount: Mapped[Decimal | None] = mapped_column(MONEY, nullable=True)          # thành tiền theo giá vốn
    sale_price: Mapped[Decimal | None] = mapped_column(UNIT_COST, nullable=True)  # đơn giá bán: chỉ in và đối chiếu
    source_line_id: Mapped[int] = mapped_column(BigInteger, default=0)            # id lần giao của đơn mua hàng...
    qty_requested: Mapped[Decimal | None] = mapped_column(QTY, nullable=True)
    #  Đơn vị giao dịch: gõ theo đơn vị trên chứng từ; `qty = entry_qty × entry_factor`.
    entry_unit_id: Mapped[int | None] = _fk("tab_unit.id", nullable=True)
    entry_qty: Mapped[Decimal | None] = mapped_column(QTY, nullable=True)
    entry_factor: Mapped[Decimal] = mapped_column(Numeric(18, 6), default=1)
    vat_rate: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)   # chỉ để hiện giá đã gồm VAT
    sale_amount: Mapped[Decimal | None] = mapped_column(MONEY, nullable=True)
    expense_amount: Mapped[Decimal | None] = mapped_column(MONEY, nullable=True)     # phần chênh lệch đưa thẳng vào chi phí
    ref_line_id: Mapped[int | None] = _fk("tab_stock_doc_line.id", nullable=True)    # dòng phiếu gốc mà dòng này sửa, trả
    aged_from: Mapped[date | None] = mapped_column(Date, nullable=True)              # chỉ phiếu nhập tồn ban đầu
    #  Dòng xuất này trừ vào phần giữ nào. Bảng giữ hàng dựng ở phần K2: lúc đó mới gắn khóa ngoài.
    reservation_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    #  Kiểm kê bản nhẹ (chỉ phiếu điều chỉnh). `book_qty` khác NULL nghĩa là DÒNG ĐẾM: tồn sổ của dòng tồn tại ngày của phiếu,
    #  máy tính lại mỗi lần lưu nháp và chốt lúc xác nhận. `counted_qty` là số đếm (NULL = chưa đếm, chặn xác nhận).
    #  Dòng đếm có `qty = counted_qty - book_qty`. Dòng gõ chênh tay kiểu cũ để trống cả hai cột.
    book_qty: Mapped[Decimal | None] = mapped_column(QTY, nullable=True)
    counted_qty: Mapped[Decimal | None] = mapped_column(QTY, nullable=True)
    note: Mapped[str] = mapped_column(String(255), default="")


class StockSerial(Base, AuditMixin):
    """Sổ seri (08-lo-han-dung-so-seri mục 6.1): một dòng cho mỗi số seri đã từng vào phiếu xác nhận. Chỉ hàm xác nhận, hủy
    phiếu ghi bảng này. Sổ ghi theo phiếu, không ràng buộc: hàng đi bằng phiếu không ghi seri thì sổ không biết."""

    __tablename__ = "tab_stock_serial"
    __table_args__ = (
        UniqueConstraint("product_id", "serial_no", name="uq_tab_stock_serial_product_serial"),
        Index("ix_tab_stock_serial_pick", "warehouse_id", "product_id", "status"),
        Index("ix_tab_stock_serial_serial_no", "serial_no"),
    )

    product_id: Mapped[int] = _fk("tab_product.id")
    product_code: Mapped[str] = mapped_column(String(50), default="")
    serial_no: Mapped[str] = mapped_column(String(80))
    lot_id: Mapped[int | None] = _fk("tab_stock_lot.id", nullable=True)          # lô của dòng phiếu gần nhất
    status: Mapped[int] = mapped_column(SmallInteger, default=1)                  # `StockSerialStatus`
    #  Pháp nhân gần nhất: GIỮ cả khi đã ra khỏi kho, để người có phạm vi công ty vẫn tra được.
    company_id: Mapped[int | None] = _fk("tab_company.id", nullable=True)
    #  Chỗ đứng, trùng khóa dòng tồn; trống khi đã ra khỏi kho.
    warehouse_id: Mapped[int | None] = _fk("tab_warehouse.id", nullable=True)
    brand_id: Mapped[int | None] = _fk("tab_product_brand.id", nullable=True)
    condition: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    owner_type: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    owner_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    last_doc_id: Mapped[int | None] = _fk("tab_stock_doc.id", nullable=True)
    last_doc_line_id: Mapped[int | None] = _fk("tab_stock_doc_line.id", nullable=True)
    last_partner_id: Mapped[int | None] = _fk("tab_supplier.id", nullable=True)


class StockSerialLine(Base, AuditMixin):
    """Nối số seri với dòng phiếu (08 mục 6.1). Không có `doc_id`: phiếu nhập tách theo ngăn dời cả dòng sang phiếu con, đọc phiếu
    qua dòng. `serial_no` có từ lúc lưu nháp; `serial_id` và `prev_snapshot` điền lúc xác nhận. Thứ tự gõ là thứ tự `id`."""

    __tablename__ = "tab_stock_serial_line"
    __table_args__ = (
        UniqueConstraint("doc_line_id", "serial_no", name="uq_tab_stock_serial_line_line_serial"),
        Index("ix_tab_stock_serial_line_serial", "serial_id"),
    )

    doc_line_id: Mapped[int] = _fk("tab_stock_doc_line.id", ondelete="CASCADE")
    serial_no: Mapped[str] = mapped_column(String(80))
    serial_id: Mapped[int | None] = _fk("tab_stock_serial.id", nullable=True)
    #  Toàn bộ cột chỗ đứng, `status`, `lot_id`, ba cột `last_*` của seri ngay trước khi phiếu ghi sổ (để hủy phiếu trả về).
    prev_snapshot: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class StockLedger(Base, AuditMixin):
    """Sổ kho: mỗi lần một dòng tồn đổi là một dòng, không bao giờ sửa, không bao giờ xóa."""

    __tablename__ = "tab_stock_ledger"
    __table_args__ = (
        Index("ix_tab_stock_ledger_wh_product_date", "warehouse_id", "product_id", "doc_date", "id"),
        Index("ix_tab_stock_ledger_date_wh", "doc_date", "warehouse_id"),
        Index("ix_tab_stock_ledger_product_date", "product_id", "doc_date"),
    )

    doc_id: Mapped[int] = _fk("tab_stock_doc.id")
    doc_line_id: Mapped[int] = _fk("tab_stock_doc_line.id")
    doc_type: Mapped[int] = mapped_column(SmallInteger)
    reason_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)   # chép từ phiếu, để báo cáo không phải nối
    doc_date: Mapped[date] = mapped_column(Date)
    posted_at: Mapped[datetime] = mapped_column(DateTime)                      # thứ tự tính giá theo cột này và id
    company_id: Mapped[int] = _fk("tab_company.id")
    warehouse_id: Mapped[int] = _fk("tab_warehouse.id")
    product_id: Mapped[int] = _fk("tab_product.id")
    product_code: Mapped[str] = mapped_column(String(50), default="")
    brand_id: Mapped[int | None] = _fk("tab_product_brand.id", nullable=True)
    lot_id: Mapped[int | None] = _fk("tab_stock_lot.id", nullable=True)
    condition: Mapped[int] = mapped_column(SmallInteger, default=1)
    owner_type: Mapped[int] = mapped_column(SmallInteger, default=1)
    owner_id: Mapped[int] = mapped_column(BigInteger, default=0)
    qty: Mapped[Decimal] = mapped_column(QTY, default=0)                # có dấu: dương là vào, âm là ra
    unit_cost: Mapped[Decimal] = mapped_column(UNIT_COST, default=0)    # để hiện; số đúng là `amount`
    amount: Mapped[Decimal] = mapped_column(MONEY, default=0)           # có dấu: số tiền thật đã cộng, trừ vào giá trị tồn
    is_transfer_leg: Mapped[bool] = mapped_column(Boolean, default=False)
    is_reversal: Mapped[bool] = mapped_column(Boolean, default=False)


class StockBalance(Base, AuditMixin):
    """Tồn hiện tại: mỗi dòng là một dòng tồn. Dựng lại được từ sổ kho bất kỳ lúc nào."""

    __tablename__ = "tab_stock_balance"
    __table_args__ = (
        UniqueConstraint("company_id", "warehouse_id", "product_id", "brand_key", "condition", "lot_key", "owner_type",
                         "owner_id", name="uq_tab_stock_balance_key"),
        CheckConstraint("qty >= 0", name="ck_tab_stock_balance_qty_nonneg"),
        CheckConstraint("value >= 0", name="ck_tab_stock_balance_value_nonneg"),
        Index("ix_tab_stock_balance_product", "product_id"),
        Index("ix_tab_stock_balance_wh_qty", "warehouse_id", "qty"),
        Index("ix_tab_stock_balance_lot_cover", "lot_id", "warehouse_id", "owner_type", "company_id", "qty"),   # màn Lô hàng
    )

    company_id: Mapped[int] = _fk("tab_company.id")
    warehouse_id: Mapped[int] = _fk("tab_warehouse.id")
    product_id: Mapped[int] = _fk("tab_product.id")
    product_code: Mapped[str] = mapped_column(String(50), default="")
    brand_id: Mapped[int | None] = _fk("tab_product_brand.id", nullable=True)
    lot_id: Mapped[int | None] = _fk("tab_stock_lot.id", nullable=True)
    condition: Mapped[int] = mapped_column(SmallInteger, default=1)
    owner_type: Mapped[int] = mapped_column(SmallInteger, default=1)
    owner_id: Mapped[int] = mapped_column(BigInteger, default=0)
    qty: Mapped[Decimal] = mapped_column(QTY, default=0)
    value: Mapped[Decimal] = mapped_column(MONEY, default=0)
    avg_cost: Mapped[Decimal] = mapped_column(UNIT_COST, default=0)     # chỉ để hiện; phép tính dùng value / qty
    last_in_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    last_out_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    brand_key: Mapped[int] = mapped_column(BigInteger, Computed("COALESCE(brand_id, 0)", persisted=False))
    lot_key: Mapped[int] = mapped_column(BigInteger, Computed("COALESCE(lot_id, 0)", persisted=False))


class StockPeriod(Base, AuditMixin):
    """Chốt sổ tháng theo từng kho. Chưa có dòng là tháng đang mở."""

    __tablename__ = "tab_stock_period"
    __table_args__ = (UniqueConstraint("warehouse_id", "period", name="uq_tab_stock_period_wh_period"),)

    warehouse_id: Mapped[int] = _fk("tab_warehouse.id")
    period: Mapped[str] = mapped_column(String(6))                      # năm tháng, dạng 202612
    status: Mapped[int] = mapped_column(SmallInteger, default=1)        # `StockPeriodStatus`
    closed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    closed_by: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    reopened_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    reopened_by: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    note: Mapped[str] = mapped_column(String(255), default="")


class StockLevel(Base, AuditMixin):
    """Mức tồn tối thiểu và lượng đặt tối thiểu của một mã ở một kho (có thể tách theo thương hiệu)."""

    __tablename__ = "tab_stock_level"
    __table_args__ = (UniqueConstraint("warehouse_id", "product_id", "brand_key", name="uq_tab_stock_level_key"),)

    warehouse_id: Mapped[int] = _fk("tab_warehouse.id")
    product_id: Mapped[int] = _fk("tab_product.id")
    product_code: Mapped[str] = mapped_column(String(50), default="")
    brand_id: Mapped[int | None] = _fk("tab_product_brand.id", nullable=True)   # NULL = mức chung cho mọi thương hiệu
    min_qty: Mapped[Decimal] = mapped_column(QTY, default=0)
    moq: Mapped[Decimal] = mapped_column(QTY, default=0)
    supplier_id: Mapped[int | None] = _fk("tab_supplier.id", nullable=True)
    note: Mapped[str] = mapped_column(String(255), default="")
    brand_key: Mapped[int] = mapped_column(BigInteger, Computed("COALESCE(brand_id, 0)", persisted=False))


class StockDocSeq(Base, AuditMixin):
    """Bộ đếm số phiếu cũ (công ty + loại phiếu + năm). KHÔNG còn dùng từ 11/12/2026: số phiếu là tiền tố + id."""

    __tablename__ = "tab_stock_doc_seq"
    __table_args__ = (UniqueConstraint("company_id", "doc_type", "year", name="uq_tab_stock_doc_seq_key"),)

    company_id: Mapped[int] = _fk("tab_company.id")
    doc_type: Mapped[int] = mapped_column(SmallInteger)
    year: Mapped[int] = mapped_column(SmallInteger)
    last_no: Mapped[int] = mapped_column(Integer, default=0)


class PoReceiptDelta(Base, AuditMixin):
    """Phần chênh số nhận CHỜ ghi sang bên kia (bao-CR-810, `doc/erp/kho/chuc-nang/03-...md` mục 8.1).

    Chiều 1 (ĐMH sang sổ kho): mọi phần chênh `received_qty` của lần giao ở kho đã bật sổ, bắt trong cùng giao dịch lưu ĐMH.
    Chiều 2 (sổ kho sang ĐMH): chỉ phần phiếu kho đã xác nhận mà chưa ghi được vào ĐMH. `po_item_id`, `delivery_id` không có
    khóa ngoài để dòng còn sống khi dòng hàng, lần giao bị xóa.
    """

    __tablename__ = "tab_po_receipt_delta"
    __table_args__ = (
        Index("ix_tab_po_receipt_delta_po_state", "po_id", "state"),
        Index("ix_tab_po_receipt_delta_delivery_state", "delivery_id", "state"),
    )

    direction: Mapped[int] = mapped_column(SmallInteger)                  # `ReceiptDeltaDirection`
    po_id: Mapped[int] = _fk("tab_purchase_order.id", ondelete="CASCADE")
    po_item_id: Mapped[int] = mapped_column(BigInteger, default=0)
    delivery_id: Mapped[int] = mapped_column(BigInteger, default=0)
    delivery_no: Mapped[int] = mapped_column(Integer, default=0)
    product_code: Mapped[str] = mapped_column(String(50), default="")
    warehouse_code: Mapped[str] = mapped_column(String(50), default="")   # chiều 1: kho hiệu lực lúc bắt; chiều 2: kho của phiếu
    receipt_date: Mapped[date] = mapped_column(Date)
    qty_delta: Mapped[Decimal] = mapped_column(QTY, default=0)            # theo đơn vị dòng ĐMH; khác 0
    cause: Mapped[int] = mapped_column(SmallInteger)                      # `ReceiptDeltaCause`
    state: Mapped[int] = mapped_column(SmallInteger, default=1)           # `ReceiptDeltaState`
    stock_doc_id: Mapped[int | None] = _fk("tab_stock_doc.id", nullable=True, ondelete="SET NULL")
    error: Mapped[str] = mapped_column(String(500), default="")
    note: Mapped[str] = mapped_column(String(255), default="")
