import { appRoutes } from '@/shared/constants/app-routes'
import type { ListParams } from '@/shared/types/api'
import { formatDate } from '@/shared/utils/format-date'
import { formatMoney, formatPercent, formatQuantity, formatUnitPrice } from '@/shared/utils/format-money'
import type { StockReportCellKind, StockReportFilterSpec, StockReportFilterType } from '../types/stock-report'

/** Mã báo cáo Sổ giao dịch: có mục menu riêng `/inventory/ledger` (M5). */
export const LEDGER_REPORT_CODE = 'KB02'

/**
 * Tham số ẩn `lot_id` của KB02: khớp đúng một lô (ô *Số lô* gõ tay khớp một phần, gõ L-05 ra cả L-0512). Máy chủ không khai ô
 * này trong bộ ô lọc nên thanh lọc không dựng ô; nút *Xem mọi phiếu của lô* đặt nó trên đường dẫn kèm `lot_no` để người đọc thấy
 * số lô. Người dùng đổi ô Số lô hay bấm *Xóa lọc* thì bỏ luôn tham số này, không để một bộ lọc vô hình còn lại.
 */
export const LEDGER_LOT_ID_KEY = 'lot_id'
/** Ô hiện số lô đi cùng `lot_id`. */
export const LEDGER_LOT_NO_KEY = 'lot_no'

/** `lot_id` trên đường dẫn của KB02; báo cáo khác, vắng, hay không phải số nguyên dương thì `null` (máy chủ trả 400 với số hỏng). */
export function readLedgerLotId(code: string, searchParams: URLSearchParams, prefix = ''): number | null {
  if (code !== LEDGER_REPORT_CODE) return null
  const raw = (searchParams.get(prefix + LEDGER_LOT_ID_KEY) ?? '').trim()
  if (!/^\d+$/.test(raw)) return null
  const num = Number(raw)
  return num > 0 ? num : null
}

/** Giá trị bật / tắt của ô kiểu `bool` trên đường dẫn và khi gửi máy chủ. */
export const BOOL_ON = '1'
export const BOOL_OFF = '0'

/** Ô lọc chọn một id: chỉ nhận chuỗi số; riêng thương hiệu nhận cả `0` (*Chưa có thương hiệu*). */
const ID_TYPES: ReadonlySet<StockReportFilterType> = new Set([
  'warehouse',
  'warehouse_group',
  'brand',
  'product',
  'company',
  'supplier',
  'condition',
  'doc_type',
  'reason',
])

const DATE_PATTERN = /^\d{4}-\d{2}-\d{2}$/

/** Đường của một báo cáo: KB02 đi về Sổ giao dịch để menu sáng đúng mục. */
export function getStockReportPath(code: string): string {
  return code === LEDGER_REPORT_CODE ? appRoutes.inventory.ledger : appRoutes.inventory.stockReport(code)
}

/**
 * Đường mở báo cáo của một ô số ở trang tổng quan: ô có `filter` thì đặt sẵn các ô lọc đó trên đường dẫn (vd *Lô sắp hết hạn*
 * mở KB05 với `expiring_days=30`, đối chiếu vòng 2 mục B11). Ô không có báo cáo trả `undefined`.
 */
export function getTileReportUrl(tile: { report?: string; filter?: Record<string, string | number | boolean> }): string | undefined {
  if (!tile.report) return undefined
  const path = getStockReportPath(tile.report)
  const entries = Object.entries(tile.filter ?? {}).filter(([, value]) => value !== '' && value !== false)
  if (!entries.length) return path
  return `${path}?${new URLSearchParams(entries.map(([key, value]) => [key, value === true ? '1' : String(value)])).toString()}`
}

/** Giá trị mặc định của ô dưới dạng chuỗi đường dẫn; không có mặc định thì rỗng. */
export function getFilterDefault(spec: StockReportFilterSpec): string {
  const value = spec.default
  if (value === undefined || value === null) return ''
  if (typeof value === 'boolean') return value ? BOOL_ON : BOOL_OFF
  return String(value)
}

/**
 * Giá trị đang chọn của từng ô: lấy trên đường dẫn, vắng mặt hoặc rỗng thì lấy mặc định của máy chủ.
 *
 * Rỗng cũng về mặc định vì máy chủ làm đúng như vậy (ô trống mà có mặc định thì dùng mặc định, `_read_report_params`):
 * để giao diện hiện ô trống trong khi máy chủ lọc theo mặc định thì người xem đọc sai báo cáo. Ô có mặc định vì thế không
 * bỏ trống được, chỉ đổi sang giá trị khác; nút *Xóa lọc* đưa mọi ô về mặc định.
 */
export function readReportFilterValues(
  specs: readonly StockReportFilterSpec[],
  searchParams: URLSearchParams,
  prefix = '',
): Record<string, string> {
  const values: Record<string, string> = {}
  for (const spec of specs) values[spec.key] = searchParams.get(prefix + spec.key) || getFilterDefault(spec)
  return values
}

/**
 * Ghi thay đổi của các ô lên đường dẫn trong MỘT lượt (ô khoảng ngày đổi hai đầu cùng lúc). Giá trị rỗng hoặc bằng mặc
 * định thì bỏ khỏi đường dẫn cho link sạch.
 *
 * `prefix` (cả ở `readReportFilterValues`): báo cáo nằm trong một tab của trang khác (Sổ giao dịch trong màn chi tiết kho)
 * thì tên trên đường dẫn có tiền tố riêng, không đụng tham số của các bảng khác cùng trang. `changes` vẫn theo `spec.key`.
 */
export function applyReportFilterChanges(
  current: URLSearchParams,
  specs: readonly StockReportFilterSpec[],
  changes: Record<string, string>,
  prefix = '',
): URLSearchParams {
  const next = new URLSearchParams(current)
  for (const [key, value] of Object.entries(changes)) {
    const spec = specs.find((item) => item.key === key)
    const fallback = spec ? getFilterDefault(spec) : ''
    if (value === '' || value === fallback) next.delete(prefix + key)
    else next.set(prefix + key, value)
  }
  return next
}

/** Có ô nào khác mặc định không — để câu bảng rỗng nói đúng *rỗng vì bộ lọc* hay *chưa có gì*. */
export function isReportFiltering(specs: readonly StockReportFilterSpec[], values: Record<string, string>): boolean {
  return specs.some((spec) => (values[spec.key] ?? '') !== getFilterDefault(spec))
}

/**
 * Giá trị các ô thành tham số gửi máy chủ. Ô rỗng không gửi (máy chủ hiểu là không lọc, hoặc báo thiếu ô bắt buộc).
 * Giá trị hỏng (đường dẫn sửa tay) bị bỏ thay vì gửi lên để máy chủ trả 400 khó hiểu.
 */
export function buildReportFilterParams(
  specs: readonly StockReportFilterSpec[],
  values: Record<string, string>,
): ListParams {
  const params: ListParams = {}
  for (const spec of specs) {
    const raw = (values[spec.key] ?? '').trim()
    if (!raw) continue
    if (ID_TYPES.has(spec.type)) {
      if (!/^\d+$/.test(raw)) continue
      const num = Number(raw)
      //  `0` chỉ có nghĩa ở thương hiệu (hàng chưa có thương hiệu); id 0 của kho, mã... là giá trị không tồn tại.
      if (num === 0 && spec.type !== 'brand') continue
      params[spec.key] = num
    } else if (spec.type === 'date_from' || spec.type === 'date_to') {
      //  Ngày bằng đúng mặc định thì KHÔNG gửi: máy chủ tự tính mặc định khi ô vắng (`_read_report_params`). Gửi đi thì tab mở
      //  qua nửa đêm vẫn gửi ngày của hôm qua, vì mặc định giao diện cầm là con số máy chủ trả lúc nạp danh sách báo cáo.
      if (DATE_PATTERN.test(raw) && raw !== getFilterDefault(spec)) params[spec.key] = raw
    } else if (spec.type === 'number') {
      if (/^-?\d+$/.test(raw)) params[spec.key] = Number(raw)
    } else if (spec.type === 'bool') {
      if (raw === BOOL_ON) params[spec.key] = 1
      else if (raw === BOOL_OFF) params[spec.key] = 0
    } else if (spec.type === 'select') {
      if (!spec.options?.length || spec.options.some((option) => String(option.value) === raw)) params[spec.key] = raw
    } else {
      params[spec.key] = raw
    }
  }
  return params
}

/** Dòng tồn M4 cần mở Sổ giao dịch lọc sẵn. */
export interface LedgerDrillTarget {
  warehouseId: number
  productId: number
  /** `null` = hàng chưa có thương hiệu, gửi `0`. */
  brandId: number | null
  condition: number
}

/**
 * Đường Sổ giao dịch lọc sẵn đúng kho, mã, thương hiệu, tình trạng của một dòng tồn (mục 7 tệp 05).
 *
 * Tên tham số lấy theo LOẠI ô trong bộ ô lọc KB02 máy chủ trả về (`warehouse`, `product`, `brand`, `condition`), không đoán
 * tên — máy chủ đổi tên khóa thì đường vẫn đúng. Chưa có bộ ô lọc (đang tải, lỗi) thì trả `null`: ô số hiện chữ thường.
 */
export function buildLedgerDrillUrl(
  ledgerFilters: readonly StockReportFilterSpec[] | undefined,
  target: LedgerDrillTarget,
): string | null {
  if (!ledgerFilters?.length) return null
  const byType: Partial<Record<StockReportFilterType, string>> = {
    warehouse: String(target.warehouseId),
    product: String(target.productId),
    brand: String(target.brandId ?? 0),
    condition: String(target.condition),
  }
  const params = new URLSearchParams()
  for (const spec of ledgerFilters) {
    const value = byType[spec.type]
    if (value !== undefined && !params.has(spec.key)) params.set(spec.key, value)
  }
  if (!params.toString()) return null
  return `${appRoutes.inventory.ledger}?${params.toString()}`
}

/** Ô kiểu số căn phải, ngày và có / không căn giữa. */
export function getReportColumnAlign(kind: StockReportCellKind): 'left' | 'center' | 'right' {
  if (kind === 'qty' || kind === 'money' || kind === 'price' || kind === 'int' || kind === 'percent' || kind === 'days') {
    return 'right'
  }
  if (kind === 'date' || kind === 'bool') return 'center'
  return 'left'
}

const COLUMN_WIDTHS: Record<StockReportCellKind, number> = {
  text: 180,
  qty: 120,
  money: 140,
  price: 130,
  int: 100,
  date: 110,
  percent: 100,
  bool: 90,
  doc: 150,
  days: 100,
  breakdown: 280,
}

export function getReportColumnWidth(kind: StockReportCellKind): number {
  return COLUMN_WIDTHS[kind] ?? 160
}

/**
 * Một giá trị của báo cáo thành chữ hiển thị theo `kind`. Trống, `null`, số hỏng ra chuỗi rỗng (ô trống), không ra `NaN`.
 * `bool` hiện *Có* / *Không* (sai mà để trống thì đọc như chưa có dữ liệu). `breakdown` là đối tượng `{tên: số}` hiện gọn `Kho A: 10 · Kho B: 5`, bỏ phần tử số 0 để ô không dài vô ích.
 */
export function formatReportValue(kind: StockReportCellKind, value: unknown): string {
  if (value === null || value === undefined || value === '') return ''
  switch (kind) {
    case 'qty':
      return formatQuantity(toNumeric(value))
    case 'money':
      return formatMoney(toNumeric(value))
    case 'price':
      return formatUnitPrice(toNumeric(value))
    case 'int':
    case 'days':
      return formatMoney(toNumeric(value))
    case 'percent':
      return formatPercent(toNumeric(value))
    case 'date':
      return typeof value === 'string' ? formatDate(value) : ''
    case 'bool':
      if (value === true || value === 1 || value === '1') return 'Có'
      if (value === false || value === 0 || value === '0') return 'Không'
      return ''
    case 'breakdown':
      return formatBreakdown(value)
    default:
      return typeof value === 'object' ? '' : String(value)
  }
}

function toNumeric(value: unknown): number | string | null {
  return typeof value === 'number' || typeof value === 'string' ? value : null
}

function formatBreakdown(value: unknown): string {
  if (!value || typeof value !== 'object' || Array.isArray(value)) return ''
  return Object.entries(value as Record<string, unknown>)
    .filter(([, qty]) => Number(qty) !== 0 && formatQuantity(toNumeric(qty)) !== '')
    .map(([name, qty]) => `${name}: ${formatQuantity(toNumeric(qty))}`)
    .join(' · ')
}
