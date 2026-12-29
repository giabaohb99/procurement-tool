import type { DataTableColumn } from '@/shared/data-table'
import { appConfig } from '@/core/config/app-config'
import type { ListParams } from '@/shared/types/api'
import { formatMoney, formatQuantity } from '@/shared/utils/format-money'
import { formatDate } from '@/shared/utils/format-date'
import { SUB_KIND, subKindStyle } from '../config/sub-warehouse-kind-style'
import type { Num, StockLevelFields, TotalMatrixExpand, TransitLine, UnitQty } from '../types/stock-matrix'

/**
 * Hàm thuần của ba màn tồn (bao-CR-810 phần C): đọc số, định dạng ô, tình trạng so mức tối thiểu, bộ lọc thành tham số API.
 * Luật số theo mục 3 `plan.md` — máy chủ tính, giao diện chỉ bày.
 */

/** Mốc *tất cả* của các ô chọn. KHÔNG dùng `0`: `brand_id=0` là hàng chưa có thương hiệu, một giá trị lọc thật. */
export const ALL = 'all'
/** Ngưỡng *quá N ngày* của phiếu đang vận chuyển (plan mục 5, màn 3). */
export const TRANSIT_LATE_DAYS = 7

export function toNum(value: Num): number | null {
  if (value === null || value === undefined || value === '') return null
  const num = typeof value === 'number' ? value : Number(value)
  return Number.isFinite(num) ? num : null
}

/** Ô số lượng trên ma trận: 0 hay trống thì để trống như bản phác (ô trống dễ đọc hơn một cột số 0). */
export function qtyText(value: Num): string {
  const num = toNum(value)
  return num === null || num === 0 ? '' : formatQuantity(num)
}

export const UNCONVERTED_HINT =
  'Đặt theo đơn vị khác đơn vị tồn mà mã chưa từng nhận theo đơn vị đó, nên chưa cộng vào ĐMH đang về và chưa trừ vào Cần đặt thêm'

/** Phần ĐMH đang về chưa quy đổi: *10 Thùng, 3 Kiện*; không có thì chuỗi rỗng. */
export function unconvertedText(rows: UnitQty[] | undefined): string {
  return (rows ?? []).map((row) => `${qtyText(row.qty) || '0'} ${row.unit_name || '(chưa ghi đơn vị)'}`).join(', ')
}

/** Ô tiền: `null` (thiếu quyền, hoặc máy chủ không có) trả chuỗi rỗng; 0 vẫn hiện 0. */
export function moneyText(value: Num): string {
  const num = toNum(value)
  return num === null ? '' : formatMoney(num)
}

/**
 * Tiền rút gọn cho ô số đầu màn: từ 10 triệu trở lên ghi theo tỷ, hai chữ số lẻ (*4,12 tỷ*, *0,18 tỷ* như bản phác); nhỏ
 * hơn thì ghi đủ kèm *đ*. `null` trả `-` (thiếu quyền xem tiền thì ô số không lộ gì).
 */
export function formatCompactMoney(value: Num): string {
  const num = toNum(value)
  if (num === null) return '-'
  if (Math.abs(num) >= 10_000_000) {
    return `${(num / 1_000_000_000).toLocaleString(appConfig.locale, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} tỷ`
  }
  return `${formatMoney(num)} đ`
}

export type StockStatusTone = 'short' | 'ok' | 'pending' | 'none'

export interface StockStatus {
  tone: StockStatusTone
  text: string
}

/**
 * Cột *Tình trạng*. *Thiếu so với mức* = mức tối thiểu − (dùng được + đang tới), plan bản 0.4 mục 3.1; *đang tới* chỉ tính
 * hàng thường (Đang vận chuyển, Kho cảng › Hàng về cảng). Máy chủ tính sẵn ở `short_qty`.
 * - có mức và thiếu > 0: *Thiếu N*;
 * - có mức, không thiếu: *Đủ*;
 * - chưa đặt mức: dòng chỉ có hàng chờ kiểm thì *Chờ kiểm* (bản phác màn 8), còn lại *Chưa đặt mức*.
 */
export function stockStatus(row: StockLevelFields): StockStatus {
  const min = toNum(row.min_qty)
  //  Mức 0 là mức đã đặt (không cần giữ hàng): không thiếu thì *Đủ*, không phải *Chưa đặt mức* (lượt rà, gợi ý 6).
  if (min === null) {
    const pending = toNum(row.pending_qc_qty) ?? 0
    const usable = toNum(row.usable_qty) ?? 0
    if (pending > 0 && usable <= 0) return { tone: 'pending', text: 'Chờ kiểm' }
    return { tone: 'none', text: 'Chưa đặt mức' }
  }
  const short = toNum(row.short_qty) ?? 0
  if (short > 0) return { tone: 'short', text: `Thiếu ${formatQuantity(short)}` }
  return { tone: 'ok', text: 'Đủ' }
}

export interface StockMatrixFilters {
  q: string
  /** Công ty của dòng tồn (plan 3.2, N8). */
  companyId: string
  /** Loại mã (`ITEM_ROLE`, `0` là *Chưa phân loại*, một giá trị lọc thật). */
  itemRole: string
  /** Phân loại (chữ, ví dụ *Nhãn*); mốc *tất cả* là `ALL`. */
  itemGroup: string
  brandId: string
  siteId: string
  subKind: string
  shortOnly: boolean
  defectOnly: boolean
}

export const EMPTY_FILTERS: StockMatrixFilters = {
  q: '',
  companyId: ALL,
  itemRole: ALL,
  itemGroup: ALL,
  brandId: ALL,
  siteId: ALL,
  subKind: ALL,
  shortOnly: false,
  defectOnly: false,
}

/**
 * Bộ lọc thành tham số `total-matrix` / `lookup`. Mốc *tất cả* không gửi; giá trị không phải số (đường dẫn sửa tay) bỏ, vì
 * máy chủ trả 400 cho tham số số hỏng. `0` chỉ có nghĩa ở thương hiệu (hàng chưa có thương hiệu) và công ty (Dego Organic mang
 * `company_id = 0` trên prod).
 */
export function buildMatrixParams(filters: StockMatrixFilters): ListParams {
  const params: ListParams = {}
  const putId = (key: string, raw: string, allowZero = false) => {
    if (raw === ALL || !/^\d+$/.test(raw)) return
    const num = Number(raw)
    if (num === 0 && !allowZero) return
    params[key] = num
  }
  putId('company_id', filters.companyId, true)
  //  bao-CR-810 rút gọn kho con (plan 261216 mục 3.5): `product_group` cũ tách thành `item_role` (số Loại mã, nhận cả 0
  //  *Chưa phân loại*) và `item_group` (chữ Phân loại).
  putId('item_role', filters.itemRole, true)
  const group = filters.itemGroup === ALL ? '' : filters.itemGroup.trim()
  if (group) params.item_group = group
  putId('brand_id', filters.brandId, true)
  putId('site_id', filters.siteId)
  putId('sub_kind', filters.subKind)
  if (filters.shortOnly) params.short = 1
  if (filters.defectOnly) params.defect = 1
  const keyword = filters.q.trim()
  if (keyword) params.q = keyword
  return params
}

/** Khóa xếp theo tiền: người thiếu `stock_value.read` không được xếp theo các khóa này (đường dẫn có sẵn thì bỏ). */
export const MONEY_SORT_KEYS: ReadonlySet<string> = new Set(['total_value', 'value', 'avg_cost'])

/** Khóa xếp được gửi lên máy chủ: bỏ khóa tiền khi không được xem tiền. */
export function allowedSort(sortBy: string, canSeeValue: boolean): string {
  return sortBy && !(MONEY_SORT_KEYS.has(sortBy) && !canSeeValue) ? sortBy : ''
}

/**
 * Mũi tên trên tiêu đề cột: người dùng đã chọn cột mà máy chủ báo đang xếp theo cột khác (tên lạ, cột kho vừa mất quyền) thì
 * theo máy chủ, kẻo mũi tên chỉ một thứ bảng không làm (rà Agent 4). Chưa chọn cột thì để trống như cũ; máy chủ cũ không trả thì
 * theo đường dẫn.
 */
export function shownSort(
  sortBy: string,
  sortDir: 'asc' | 'desc',
  server?: { sort_by?: string; sort_dir?: 'asc' | 'desc' },
): { sortBy: string; sortDir: 'asc' | 'desc' } {
  if (!sortBy || !server?.sort_by) return { sortBy, sortDir }
  return { sortBy: server.sort_by, sortDir: server.sort_dir ?? sortDir }
}

/** Công ty đang lọc dạng số (`0` hợp lệ); *tất cả* hoặc giá trị hỏng thì không lọc. */
export function companyFilterId(filters: StockMatrixFilters): number | undefined {
  return /^\d+$/.test(filters.companyId) ? Number(filters.companyId) : undefined
}

/** Id kho đang lọc ở ô *Kho*, hoặc `undefined` khi xem mọi kho. */
export function siteFilterId(filters: StockMatrixFilters): number | undefined {
  return /^\d+$/.test(filters.siteId) ? Number(filters.siteId) : undefined
}

export function isFiltering(filters: StockMatrixFilters): boolean {
  return (
    Boolean(filters.q.trim()) ||
    [filters.companyId, filters.itemRole, filters.itemGroup, filters.brandId, filters.siteId, filters.subKind].some(
      (v) => v !== ALL,
    ) ||
    filters.shortOnly ||
    filters.defectOnly
  )
}

/**
 * Dòng con khi mở một mã, mỗi kho vật lý một dòng: *Dego CT › Dùng được 8.400 · Lỗi 150 · (Chờ hủy 30)* (Chờ hủy, Giữ hộ trong
 * ngoặc vì không tính), rồi mỗi phiếu đang chuyển một dòng *Vận chuyển › PCK00041 Dego CT → Agri, xuất 10/12*.
 */
/** Một dòng con khi mở một mã ở màn 3. `detail`: phiếu thuộc dòng *Hàng đang đi đường* ngay trên, không cộng thêm. */
export interface ExpandLine {
  text: string
  detail?: boolean
}

/** Phiếu đang chuyển viết gọn: mã phiếu, đường đi, ngày xuất, số trong ngoặc. */
export function transitDocText(t: TransitLine): string {
  const route = [t.from_name, t.to_name].filter(Boolean).join(' → ')
  const shipped = t.shipped_at ? `, xuất ${formatDate(t.shipped_at).slice(0, 5)}` : ''
  const qty = qtyText(t.qty)
  return `${t.doc_code}${route ? ` ${route}` : ''}${shipped}${qty ? ` (${qty})` : ''}`
}

/**
 * Dòng con khi mở một mã ở màn 3: mỗi kho một dòng (gộp theo id kho, hai kho trùng tên không dồn vào nhau). Dòng kho con
 * *Hàng đang đi đường* mang số; các phiếu đang chuyển chỉ là chi tiết thụt vào dưới dòng đó, không cộng thêm (lượt rà
 * vòng 2, M1). Máy chủ cũ không trả dòng kho con đang vận chuyển thì phiếu đứng riêng như cũ.
 */
export function expandLines(data: TotalMatrixExpand): ExpandLine[] {
  const bySite = new Map<string, { name: string; transit: boolean; parts: string[] }>()
  for (const sub of data.subs ?? []) {
    const qty = qtyText(sub.qty)
    if (!qty) continue
    const key = sub.site_id != null ? `id:${sub.site_id}` : `name:${sub.site_name ?? ''}`
    const style = subKindStyle(sub.sub_kind)
    //  bao-CR-810 rút gọn kho con: ngăn Dùng được (tên cũ có thể còn *Bao bì*, *Nguyên liệu*) ghi theo loại, *Dùng được*.
    const name = sub.sub_kind === SUB_KIND.USABLE ? style?.label : sub.sub_name || style?.label
    const part = `${name || ''} ${qty}`.trim()
    const group = bySite.get(key) ?? {
      name: sub.site_name || 'Kho',
      transit: sub.site_kind === 'transit',
      parts: [],
    }
    group.parts.push(style && !style.countsInTotal ? `(${part})` : part)
    bySite.set(key, group)
  }
  const docs = data.transit ?? []
  const lines: ExpandLine[] = []
  let docsPlaced = false
  for (const group of bySite.values()) {
    lines.push({ text: `${group.name} › ${group.parts.join(' · ')}` })
    if (group.transit && !docsPlaced) {
      docs.forEach((t) => lines.push({ text: `└ ${transitDocText(t)}`, detail: true }))
      docsPlaced = true
    }
  }
  if (!docsPlaced) docs.forEach((t) => lines.push({ text: `Vận chuyển › ${transitDocText(t)}` }))
  return lines.length > 0 ? lines : [{ text: 'Mã này không còn số ở ngăn nào.' }]
}

/** Canh giữa mọi tiêu đề của bảng tồn kho (bao-CR-810, 16/12/2026): tiêu đề chữ thường và tiêu đề hai dòng cùng một kiểu. */
export function centerHeaders<T>(cols: DataTableColumn<T>[]): DataTableColumn<T>[] {
  return cols.map((col) => ({ ...col, headerAlign: col.headerAlign ?? 'center' }))
}
