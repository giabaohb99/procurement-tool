import {
  BOM_LINE_ROLE,
  BOM_PURPOSE,
  BOM_QTY_BASIS,
  BOM_STATUS,
  BOM_SUPPLIER,
  ITEM_ROLE,
  PRODUCT_BIZ_STATUS,
  PRODUCT_DESIGN_STATUS,
  PRODUCT_LEGAL_STATUS,
  STOCK_CONDITION,
  SUPPLIER_CODE_STATUS,
  type StatusOption,
} from '@/shared/constants/statuses'

/**
 * Nhãn bảng, nhãn ô và KIỂU ô cho lịch sử thay đổi của bốn bảng P1, P4, P5 (duoc-CR-817).
 *
 * Backend trả tên cột thô và giá trị dạng chuỗi nên giao diện tự dịch. Khi backend trả `field_label` / `field_type` (màn tổng B15
 * của P9) thì xóa tệp này. Kiểu ô quyết định cách hiện, và CHỈ ô `number` mới qua `formatDecimal`: đưa ô chữ (mã `NH-001`, tên) qua
 * hàm số là cách làm ô trống.
 */
export type HistoryFieldKind = 'number' | 'text' | 'date' | 'code' | 'bool'

export interface HistoryFieldDef {
  label: string
  kind: HistoryFieldKind
  /** Bộ mã sinh tự động của ô kiểu `code`; không gõ tay nhãn. */
  codes?: readonly StatusOption[]
}

const text = (label: string): HistoryFieldDef => ({ label, kind: 'text' })
const num = (label: string): HistoryFieldDef => ({ label, kind: 'number' })
const date = (label: string): HistoryFieldDef => ({ label, kind: 'date' })
const bool = (label: string): HistoryFieldDef => ({ label, kind: 'bool' })
const code = (label: string, codes: readonly StatusOption[]): HistoryFieldDef => ({ label, kind: 'code', codes })

export const HISTORY_TABLE_LABELS: Record<string, string> = {
  tab_product: 'Mã sản phẩm',
  tab_bom: 'Bản định mức',
  tab_bom_line: 'Dòng định mức',
  tab_bom_fee: 'Phí gia công',
  tab_product_supplier_code: 'Cặp mã nhà cung cấp',
}

export const HISTORY_FIELDS: Record<string, Record<string, HistoryFieldDef>> = {
  tab_product: {
    code: text('Mã'),
    name: text('Tên'),
    invoice_name: text('Tên hóa đơn'),
    legal_name: text('Tên pháp lý (chữ)'),
    item_group: text('Phân loại'),
    unit: text('Đơn vị'),
    hh_code: text('Mã HH'),
    hh_name: text('Tên HH'),
    specs: text('Thông số kỹ thuật'),
    is_active: bool('Đang dùng'),
    item_role: code('Vai trò mặt hàng', ITEM_ROLE),
    trade_name: text('Tên thương mại'),
    tax_code: text('Mã thuế'),
    biz_status: code('Tình trạng kinh doanh', PRODUCT_BIZ_STATUS),
    design_status: code('Tình trạng thiết kế', PRODUCT_DESIGN_STATUS),
    legal_status: code('Trạng thái pháp lý (người phụ trách đặt)', PRODUCT_LEGAL_STATUS),
    is_stock_item: bool('Là hàng tồn kho'),
    track_lot: bool('Theo dõi lô'),
    shelf_life_days: num('Hạn dùng (ngày)'),
    design_note: text('Ghi chú thiết kế'),
  },
  tab_bom: {
    code: text('Mã định mức'),
    product_code: text('Mã sản phẩm'),
    version_no: num('Phiên bản'),
    status: code('Trạng thái', BOM_STATUS),
    is_default: bool('Mặc định'),
    carton_qty: num('Số đơn vị một thùng'),
    box_qty: num('Số đơn vị một hộp'),
    base_qty: num('Lượng đầu ra'),
    density: num('Tỷ trọng'),
    purpose: code('Mục đích', BOM_PURPOSE),
    valid_from: date('Hiệu lực từ'),
    valid_to: date('Hiệu lực đến'),
    note: text('Ghi chú'),
  },
  tab_bom_fee: {
    fee_role: code('Loại phí', BOM_LINE_ROLE),
    amount: num('Tiền cho 1 đơn vị'),
  },
  tab_bom_line: {
    line_no: num('Số thứ tự'),
    line_role: code('Vai', BOM_LINE_ROLE),
    component_code: text('Mã thành phần'),
    component_text: text('Tên thành phần'),
    qty: num('Lượng cần'),
    qty_basis: code('Cách tính', BOM_QTY_BASIS),
    density: num('Tỷ trọng'),
    loss_pct: num('Hao hụt (%)'),
    supplied_by: code('Bên lo', BOM_SUPPLIER),
    note: text('Ghi chú'),
  },
  tab_product_supplier_code: {
    supplier_item_code: text('Mã bên họ'),
    supplier_item_name: text('Tên bên họ'),
    conversion_factor: num('Hệ số quy đổi'),
    stock_condition: code('Tình trạng hàng', STOCK_CONDITION),
    is_default: bool('Mặc định'),
    status: code('Trạng thái', SUPPLIER_CODE_STATUS),
    approved_at: date('Duyệt lúc'),
    note: text('Ghi chú'),
  },
}

/** Cột kỹ thuật (khóa, vết ghi, cột chỉ mục) không hiện trong bản chụp thêm / xóa: người đọc không cần. */
export const HISTORY_HIDDEN_COLUMNS: ReadonlySet<string> = new Set([
  'id',
  'created_at',
  'created_by',
  'updated_at',
  'updated_by',
  'import_batch_id',
  'default_slot',
  'resolve_slot',
  'processor_key',
  'company_key',
  'search_text',
])

export function getHistoryFieldDef(table: string, column: string): HistoryFieldDef | undefined {
  return HISTORY_FIELDS[table]?.[column]
}
