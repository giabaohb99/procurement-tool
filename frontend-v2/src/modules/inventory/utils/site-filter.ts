import { WAREHOUSE_LEVEL_CODE } from '@/shared/constants/statuses'
import type { SearchSelectOption } from '@/shared/ui/search-select'
import type { ReceivingWarehouse } from '../types/receiving'
import type { SiteColumn } from '../types/stock-matrix'
import type { Warehouse } from '../types/warehouse'
import { binKindLabel, buildSiteOptions } from './doc-bin'

/**
 * Ô LỌC Kho dùng chung của phân hệ Kho (LOC-KHO, A1 thử dev 22/12/2026): mỗi kho vật lý một dòng, chia nhóm theo loại kho như ô
 * Kho trên phiếu, không liệt kê ngăn. Chọn kho vật lý là gồm mọi ngăn bên dưới, việc gộp do máy chủ làm.
 */

export type SiteFilterWarehouse = Pick<Warehouse, 'id' | 'name' | 'code'> &
  Partial<Pick<Warehouse, 'level' | 'parent_id' | 'parent_name' | 'warehouse_type' | 'sub_kind' | 'is_active' | 'is_group' | 'uses_stock_ledger' | 'alias'>>

const STOPPED_GROUP = 'Kho ngừng dùng'

/**
 * Kho đưa vào ô lọc: mọi kho vật lý (cả Đang vận chuyển, Kho cảng vì hàng có thể đang nằm ở đó, cả kho ngừng dùng để tra chuyện
 * cũ), cộng kho cũ chưa xếp ba cấp có bật sổ kho. Không có ngăn, không có Kho tổng (đã có *Mọi kho*).
 */
export function pickFilterSites<T extends SiteFilterWarehouse>(warehouses: readonly T[]): T[] {
  const siteIds = new Set(warehouses.filter((w) => w.level === WAREHOUSE_LEVEL_CODE.SITE).map((w) => w.id))
  return warehouses.filter((w) => {
    if (w.level === WAREHOUSE_LEVEL_CODE.SITE) return true
    if (w.level === WAREHOUSE_LEVEL_CODE.TOTAL || w.is_group || !w.uses_stock_ledger) return false
    return !w.parent_id || !siteIds.has(w.parent_id)
  })
}

/** Tên một kho không nằm trong danh sách ô lọc: ngăn thì kèm tên kho vật lý, để đường dẫn cũ giữ id ngăn vẫn đọc được. */
function currentLabel(id: string, all: readonly SiteFilterWarehouse[]): string {
  const warehouse = all.find((w) => String(w.id) === id)
  if (!warehouse) return `Kho #${id}`
  const parent = all.find((w) => w.id === warehouse.parent_id)
  if (parent?.level !== WAREHOUSE_LEVEL_CODE.SITE) return warehouse.name
  //  Ngăn trùng tên kho thì ghi loại ngăn: *Dego Cần Thơ › Dùng được*, kẻo đọc như đang lọc cả kho.
  const bin = warehouse.name === parent.name ? binKindLabel(warehouse.sub_kind) || warehouse.name : warehouse.name
  return `${parent.name} › ${bin}`
}

/**
 * Mục của ô lọc. `sites` là kho được chọn, `all` là cả danh mục (để đọc tên ngăn trên đường dẫn cũ). Giá trị đang lọc mà không có
 * trong `sites` thì đứng đầu danh sách. Kho không rõ loại (người xem không đọc được danh mục kho) thì không chia nhóm.
 */
export function buildSiteFilterOptions(
  sites: readonly SiteFilterWarehouse[],
  value: string,
  all: readonly SiteFilterWarehouse[] = sites,
): SearchSelectOption[] {
  const grouped = sites.some((w) => w.warehouse_type !== undefined)
  const active = buildSiteOptions(sites.filter((w) => w.is_active !== false))
  const stopped = buildSiteOptions(sites.filter((w) => w.is_active === false)).map((option) => ({
    ...option,
    group: STOPPED_GROUP,
    groupTone: 'slate' as const,
  }))
  const options = [...active, ...stopped].map((option) =>
    grouped ? option : { ...option, group: undefined, groupTone: undefined },
  )
  if (!value || options.some((option) => option.value === value)) return options
  return [{ value, label: currentLabel(value, all) }, ...options]
}

/** Kho của màn Kho tổng, Tồn kho (máy chủ trả theo cột) ghép loại kho, tên cũ từ danh mục để chia nhóm và tìm được như màn khác. */
export function sitesFromColumns(columns: readonly SiteColumn[], catalogue: readonly Warehouse[]): SiteFilterWarehouse[] {
  const byId = new Map(catalogue.map((w) => [w.id, w]))
  return columns.map(
    (column) =>
      byId.get(column.id) ?? { id: column.id, code: column.code ?? '', name: column.name, level: WAREHOUSE_LEVEL_CODE.SITE },
  )
}

/**
 * Kho của ô lọc màn Nhận hàng: máy chủ trả sẵn mỗi kho vật lý một dòng kèm `subs`, lấy từ chính các đơn người xem thấy, không mượn
 * danh mục kho (thủ kho thường không đọc được danh mục đó). `all` gồm cả ngăn, để đường dẫn cũ giữ mã ngăn vẫn đọc được tên.
 */
export function sitesFromReceiving(rows: readonly ReceivingWarehouse[]): { sites: SiteFilterWarehouse[]; all: SiteFilterWarehouse[] } {
  const toSite = (row: ReceivingWarehouse, level: number): SiteFilterWarehouse => ({
    id: row.id,
    code: row.code,
    name: row.name,
    level,
    parent_id: row.parent_id,
    sub_kind: row.sub_kind,
    warehouse_type: row.warehouse_type,
  })
  const sites = rows.map((row) => toSite(row, row.is_site ? WAREHOUSE_LEVEL_CODE.SITE : WAREHOUSE_LEVEL_CODE.SUB))
  const subs = rows.flatMap((row) => (row.subs ?? []).map((sub) => ({ ...toSite(sub, WAREHOUSE_LEVEL_CODE.SUB), parent_id: row.id })))
  return { sites, all: [...sites, ...subs] }
}

/** Kho tổng, cho ô bắt buộc chọn được cả Kho tổng (KB13). */
export function pickTotalWarehouses<T extends SiteFilterWarehouse>(warehouses: readonly T[]): T[] {
  return warehouses.filter((w) => w.level === WAREHOUSE_LEVEL_CODE.TOTAL)
}
