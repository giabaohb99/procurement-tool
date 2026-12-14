import type { WarehouseSite, WarehouseTree } from '../types/warehouse-site'

/**
 * Dòng của màn Danh mục kho (màn 1, bao-CR-810): Kho tổng ghim đầu, các kho vật lý theo bộ lọc, hai kho hệ thống ghim cuối.
 * Dòng ghim không bị bộ lọc ẩn đi (bản phác 8: người dùng luôn thấy Kho tổng và hai kho hệ thống).
 */
export type WarehouseListRow =
  | { kind: 'total'; id: string; total: WarehouseSite }
  | { kind: 'site'; id: string; site: WarehouseSite }
  | { kind: 'system'; id: string; site: WarehouseSite }

/** Mốc *tất cả* của ô chọn: không dùng `0` (id = 0 là giá trị thật, luật bảng có bộ lọc). */
export const ALL_FILTER = 'all'
/** Giá trị ô *Loại địa điểm* cho hai kho hệ thống (không phải một mã `warehouse_type`). */
export const SYSTEM_KIND_FILTER = 'system'
export const STATUS_ACTIVE = 'on'
export const STATUS_INACTIVE = 'off'

export interface WarehouseListFilters {
  q: string
  /** Mã `warehouse_type`, `SYSTEM_KIND_FILTER` hoặc `ALL_FILTER`. */
  kind: string
  /** id công ty hoặc `ALL_FILTER`. */
  companyId: string
  /** Tên tỉnh / thành đúng như dữ liệu, hoặc `ALL_FILTER`. */
  province: string
  /** `STATUS_ACTIVE`, `STATUS_INACTIVE` hoặc `ALL_FILTER`. */
  status: string
  shortOnly: boolean
}

export const DEFAULT_WAREHOUSE_LIST_FILTERS: WarehouseListFilters = {
  q: '',
  kind: ALL_FILTER,
  companyId: ALL_FILTER,
  province: ALL_FILTER,
  status: STATUS_ACTIVE,
  shortOnly: false,
}

/** So khớp không phân biệt hoa thường, không phân biệt dấu (người gõ *can tho* vẫn ra *Cần Thơ*). */
function normalizeText(text: string): string {
  return text
    .normalize('NFD')
    .replace(/[̀-ͯ]/g, '')
    .replace(/đ/g, 'd')
    .replace(/Đ/g, 'D')
    .toLowerCase()
    .trim()
}

function matchesKeyword(site: WarehouseSite, keyword: string): boolean {
  if (!keyword) return true
  const haystack = [site.code, site.name, site.alias, site.address, site.ward, site.province, site.misa_code]
    .concat(site.subs.flatMap((sub) => [sub.code, sub.name]))
    .filter(Boolean)
    .map((text) => normalizeText(String(text)))
  return haystack.some((text) => text.includes(keyword))
}

/** Một kho vật lý thường có qua bộ lọc không. */
export function matchesSiteFilters(site: WarehouseSite, filters: WarehouseListFilters): boolean {
  if (!matchesKeyword(site, normalizeText(filters.q))) return false
  if (filters.kind === SYSTEM_KIND_FILTER) return false
  if (filters.kind !== ALL_FILTER && String(site.warehouse_type) !== filters.kind) return false
  if (filters.companyId !== ALL_FILTER && String(site.company_id ?? '') !== filters.companyId) return false
  if (filters.province !== ALL_FILTER && (site.province ?? '') !== filters.province) return false
  if (filters.status === STATUS_ACTIVE && !site.is_active) return false
  if (filters.status === STATUS_INACTIVE && site.is_active) return false
  if (filters.shortOnly && !((site.short_count ?? 0) > 0)) return false
  return true
}

/**
 * Dựng dòng cho bảng: Kho tổng · kho vật lý khớp lọc · hai kho hệ thống.
 *
 * Kho vật lý giữ ĐÚNG thứ tự máy chủ trả (`sort_order` rồi mã, `warehouse_tree._sort_key`; `SiteOut` không mang
 * `sort_order`), cùng thứ tự cột kho của màn 3. Chỉ đẩy kho ngừng dùng xuống sau (sắp ổn định, không đảo thứ tự còn lại).
 */
export function buildWarehouseListRows(tree: WarehouseTree | undefined, filters: WarehouseListFilters): WarehouseListRow[] {
  if (!tree) return []
  const rows: WarehouseListRow[] = []
  if (tree.total) rows.push({ kind: 'total', id: `total-${tree.total.id}`, total: tree.total })
  const sites = tree.sites
    .filter((site) => matchesSiteFilters(site, filters))
    .sort((a, b) => Number(b.is_active) - Number(a.is_active))
  for (const site of sites) rows.push({ kind: 'site', id: `site-${site.id}`, site })
  for (const site of tree.system_sites) rows.push({ kind: 'system', id: `system-${site.id}`, site })
  return rows
}

/** Bộ lọc có đang khác mặc định không — để câu *bảng rỗng* phân biệt rỗng vì lọc với chưa có kho. */
export function isFilteringWarehouses(filters: WarehouseListFilters): boolean {
  return (
    Boolean(filters.q.trim()) ||
    filters.kind !== ALL_FILTER ||
    filters.companyId !== ALL_FILTER ||
    filters.province !== ALL_FILTER ||
    filters.status !== STATUS_ACTIVE ||
    filters.shortOnly
  )
}

/** Các tỉnh / thành có trong dữ liệu, xếp theo bảng chữ cái — ô lọc chỉ bày giá trị có thật. */
export function listProvinces(tree: WarehouseTree | undefined): string[] {
  const names = new Set((tree?.sites ?? []).map((site) => (site.province ?? '').trim()).filter(Boolean))
  return [...names].sort((a, b) => a.localeCompare(b, 'vi'))
}

/** Tìm một kho vật lý (thường hoặc hệ thống) theo id. */
export function findSite(tree: WarehouseTree | undefined, id: number): WarehouseSite | undefined {
  return tree?.sites.find((site) => site.id === id) ?? tree?.system_sites.find((site) => site.id === id)
}
