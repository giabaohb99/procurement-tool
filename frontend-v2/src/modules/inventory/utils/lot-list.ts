import { appRoutes } from '@/shared/constants/app-routes'
import type { LotListItem, LotListState } from '../types/stock-lot-list'
import type { StockReportFilterSpec, StockReportFilterType } from '../types/stock-report'
import { formatQuantity } from '@/shared/utils/format-money'
import { EXPIRY_SOON_DAYS } from './lot-expiry'

/** Mã báo cáo *Lô và hạn dùng*: nút Xuất Excel của màn Lô hàng sang báo cáo này với cùng bộ lọc (mục 3.1). */
export const LOT_REPORT_CODE = 'KB05'

/** Cột xếp được của danh sách lô và bảng phiếu của lô (plan 0.3 mục 5.2, mục 9 điểm 10). */
export const LOT_LIST_SORT_KEYS: ReadonlySet<string> = new Set(['lot_no', 'product_code', 'mfg_date', 'exp_date', 'qty'])
export const LOT_MOVES_SORT_KEYS: ReadonlySet<string> = new Set(['doc_date', 'doc_code', 'qty_in', 'qty_out'])

/**
 * Đổi cặp sắp xếp của tiêu đề cột sang tham số `sort` của máy chủ: dấu trừ là giảm, khóa rỗng là để máy chủ xếp mặc định.
 * `allowed`: tên cột ngoài danh sách (gõ tay trên đường dẫn) thì bỏ, kẻo máy chủ trả 400 làm cả bảng báo lỗi.
 */
export function toServerSort(sortBy: string, sortDir: 'asc' | 'desc', allowed?: ReadonlySet<string>): string | undefined {
  if (!sortBy || (allowed && !allowed.has(sortBy))) return undefined
  return sortDir === 'desc' ? `-${sortBy}` : sortBy
}

/** Mục của ô lọc Tình trạng (máy chủ nhận `state`). */
export const LOT_STATE_OPTIONS: { value: LotListState; label: string }[] = [
  { value: 'in_stock', label: 'Còn hàng' },
  { value: 'expiring', label: `Sắp hết hạn (${EXPIRY_SOON_DAYS} ngày)` },
  { value: 'expired', label: 'Đã hết hạn' },
  { value: 'unusable', label: 'Không dùng được' },
  { value: 'no_expiry', label: 'Chưa ghi hạn' },
]

const STATE_VALUES = new Set<string>(LOT_STATE_OPTIONS.map((option) => option.value))

export function parseLotState(value: string): LotListState | undefined {
  return STATE_VALUES.has(value) ? (value as LotListState) : undefined
}

export type LotStatusTone = 'ok' | 'warn' | 'bad' | 'muted'

/**
 * Cột Tình trạng của một lô. Thứ tự: hết hàng trước (không còn gì để dùng), rồi không dùng được, đã hết hạn, sắp hết hạn.
 */
export function lotStatus(item: Pick<LotListItem, 'qty' | 'is_usable' | 'days_left'>): { text: string; tone: LotStatusTone } {
  if (!(item.qty > 0)) return { text: 'Hết hàng', tone: 'muted' }
  if (!item.is_usable) {
    //  Lô vừa không dùng được vừa hết hạn nằm ở cả hai ô số: nhãn ghi gộp để khớp ô vừa bấm (rà Agent 4).
    if (item.days_left !== null && item.days_left < 0) return { text: 'Không dùng được, đã hết hạn', tone: 'bad' }
    if (item.days_left !== null && item.days_left <= EXPIRY_SOON_DAYS) return { text: 'Không dùng được, sắp hết hạn', tone: 'bad' }
    return { text: 'Không dùng được', tone: 'bad' }
  }
  if (item.days_left !== null && item.days_left < 0) return { text: 'Đã hết hạn', tone: 'bad' }
  if (item.days_left !== null && item.days_left <= EXPIRY_SOON_DAYS) return { text: 'Sắp hết hạn', tone: 'warn' }
  return { text: 'Dùng được', tone: 'ok' }
}

/**
 * Cột *Đang ở*: một kho thì ghi tên kho, từ hai kho thì *2 kho*; `title` liệt kê từng kho kèm số để rê chuột xem (mục 3.1).
 */
export function lotSitesText(item: Pick<LotListItem, 'sites' | 'site_count' | 'product'>): { text: string; title: string } {
  const count = item.site_count || item.sites.length
  const title = item.sites.map((site) => `${site.name}: ${formatQuantity(site.qty)} ${item.product.unit}`.trim()).join('\n')
  if (count === 0) return { text: '', title: '' }
  if (count === 1) return { text: item.sites[0]?.name ?? '1 kho', title }
  return { text: `${count} kho`, title }
}

/**
 * Chữ ô tìm của màn Lô hàng tìm cả số lô, mã, tên hàng; KB05 thì đọc nó là số lô. Chỉ mang sang KB05 khi chữ tìm đúng là số lô
 * của một dòng đang thấy; đúng là mã hàng thì mang theo mã hàng (khi chưa lọc mã); còn lại thì bỏ, kẻo KB05 ra rỗng (L-3).
 */
export function lotReportSearch(
  q: string | undefined,
  items: readonly Pick<LotListItem, 'lot_no' | 'product'>[],
): { q?: string; productId?: number } {
  const text = q?.trim().toLowerCase()
  if (!text) return {}
  if (items.some((item) => item.lot_no.trim().toLowerCase() === text)) return { q: q?.trim() }
  const product = items.find((item) => item.product.code.trim().toLowerCase() === text)?.product
  return product ? { productId: product.id } : {}
}

export interface LotReportFilters {
  q?: string
  warehouseId?: number
  companyId?: number
  productId?: number
}

/**
 * Đường sang báo cáo KB05 với cùng bộ lọc: tên tham số lấy theo loại ô lọc của báo cáo (như `buildSubLedgerUrl`), ô chữ nhận
 * chuỗi tìm. Chỉ mang Kho, Công ty, Mã hàng, Số lô (plan mục 9 điểm 9: KB05 không thêm ô lọc đợt này). Báo cáo không có ô nào
 * thì chỉ mở báo cáo.
 */
export function buildLotReportUrl(specs: readonly StockReportFilterSpec[] | undefined, filters: LotReportFilters): string {
  const byType: Partial<Record<StockReportFilterType, string>> = {
    ...(filters.warehouseId ? { warehouse: String(filters.warehouseId) } : {}),
    ...(filters.companyId ? { company: String(filters.companyId) } : {}),
    ...(filters.productId ? { product: String(filters.productId) } : {}),
    ...(filters.q ? { text: filters.q } : {}),
  }
  const params = new URLSearchParams()
  for (const spec of specs ?? []) {
    const value = byType[spec.type]
    if (value !== undefined && !params.has(spec.key)) params.set(spec.key, value)
  }
  const base = appRoutes.inventory.stockReport(LOT_REPORT_CODE)
  const query = params.toString()
  return query ? `${base}?${query}` : base
}
