import {
  STOCK_DOC_TYPE_CODE,
  SUB_WAREHOUSE_KIND,
  SUB_WAREHOUSE_KIND_CODE,
  WAREHOUSE_LEVEL_CODE,
  WAREHOUSE_TYPE,
  WAREHOUSE_TYPE_CODE,
} from '@/shared/constants/statuses'
import type { SearchSelectGroupTone, SearchSelectOption } from '@/shared/ui/search-select'
import type { StockReason } from '../types/stock-doc'
import type { Warehouse } from '../types/warehouse'

/**
 * Phiếu kho chọn KHO VẬT LÝ, loại nhập xuất quyết định ngăn (bao-CR-810, plan
 * `doc/erp/kho/plans/261219-o-chon-kho-theo-kho-vat-ly/plan.md`). Một phiếu một ngăn đi, một ngăn đến; máy chủ đặt
 * `warehouse_id` = ngăn lúc lưu. Tệp này chỉ dựng ô chọn và chữ hiện trên màn, không tự đoán ngăn thay máy chủ.
 */

type SiteWarehouse = Pick<Warehouse, 'id' | 'name' | 'code' | 'level' | 'parent_id' | 'warehouse_type'> & { alias?: string | null }

/** Thứ tự và màu nhóm của ô Kho (bản phác khung 2): Nhà máy, Nơi gia công, Thương mại, Kho cảng, rồi Chưa phân loại.
 * Đang vận chuyển chỉ có ở ô lọc (`site-filter.ts`), phiếu không chọn được. */
const SITE_GROUPS: readonly { type: number; tone: SearchSelectGroupTone }[] = [
  { type: WAREHOUSE_TYPE_CODE.COMPANY, tone: 'sky' },
  { type: WAREHOUSE_TYPE_CODE.PROCESSOR, tone: 'emerald' },
  { type: WAREHOUSE_TYPE_CODE.TRADING, tone: 'amber' },
  { type: WAREHOUSE_TYPE_CODE.PORT, tone: 'violet' },
  { type: WAREHOUSE_TYPE_CODE.TRANSIT, tone: 'slate' },
  { type: WAREHOUSE_TYPE_CODE.UNSET, tone: 'slate' },
]

/** Kho cũ chưa xếp ba cấp (không có kho vật lý cha) vẫn chọn được, đứng nhóm cuối. */
const LEGACY_GROUP = 'Kho chưa xếp ba cấp'

function groupOf(warehouse: SiteWarehouse): { label: string; tone: SearchSelectGroupTone; rank: number } {
  if (warehouse.level !== WAREHOUSE_LEVEL_CODE.SITE) return { label: LEGACY_GROUP, tone: 'slate', rank: SITE_GROUPS.length }
  const type = warehouse.warehouse_type ?? WAREHOUSE_TYPE_CODE.UNSET
  const index = SITE_GROUPS.findIndex((group) => group.type === type)
  const rank = index < 0 ? SITE_GROUPS.length - 1 : index
  const label = WAREHOUSE_TYPE.find((option) => option.value === String(type))?.label ?? 'Chưa phân loại'
  return { label, tone: SITE_GROUPS[rank].tone, rank }
}

//  Tên cũ là tên công ty (Misa đặt kho trùng tên công ty, vd *CÔNG TY TNHH DEGO HOLDING*): bày ra dưới tên kho thì người xem tưởng
//  là công ty sở hữu kho (N11, chạy thử demo 21/12).
const COMPANY_NAME = /^(c[oô]ng\s+ty|cty)\b/iu

/** Tên cũ đáng hiện dưới tên kho: các tên trong `alias` (cách nhau dấu phẩy) trừ tên công ty. */
function shownAliases(alias: string | null | undefined): string {
  return (alias ?? '')
    .split(',')
    .map((name) => name.trim())
    .filter((name) => name && !COMPANY_NAME.test(name))
    .join(', ')
}

/**
 * Lựa chọn của ô Kho / Kho đến: chia nhóm theo loại kho, trong nhóm xếp theo tên. Chữ phụ là mã kho kèm tên cũ (`alias`), trừ tên
 * cũ là tên công ty; cả `alias` vào `keywords` để gõ tên cũ nào cũng ra kho.
 */
export function buildSiteOptions(warehouses: readonly SiteWarehouse[]): SearchSelectOption[] {
  return [...warehouses]
    .map((warehouse) => ({ warehouse, group: groupOf(warehouse) }))
    .sort((a, b) => a.group.rank - b.group.rank || a.warehouse.name.localeCompare(b.warehouse.name, 'vi'))
    .map(({ warehouse, group }) => ({
      value: String(warehouse.id),
      label: warehouse.name,
      hint: [warehouse.code, shownAliases(warehouse.alias) ? `tên cũ: ${shownAliases(warehouse.alias)}` : '']
        .filter(Boolean)
        .join(' · '),
      keywords: warehouse.alias?.trim() || undefined,
      group: group.label,
      groupTone: group.tone,
    }))
}

/** Id kho vật lý để hiện ở ô Kho: phiếu đã lưu ở ngăn thì lấy kho cha; kho vật lý hoặc kho cũ thì chính nó. */
export function siteValueOf(warehouseId: number | null | undefined, warehouses: readonly SiteWarehouse[]): number | null {
  if (!warehouseId) return null
  const warehouse = warehouses.find((w) => w.id === warehouseId)
  if (warehouse?.level === WAREHOUSE_LEVEL_CODE.SUB && warehouse.parent_id) {
    const parent = warehouses.find((w) => w.id === warehouse.parent_id)
    if (parent?.level === WAREHOUSE_LEVEL_CODE.SITE) return parent.id
  }
  return warehouseId
}

/** Nhãn loại ngăn: Dùng được, Lỗi, Chờ hủy... theo bộ mã sinh sẵn. */
export function binKindLabel(kind: number | null | undefined): string {
  if (kind === null || kind === undefined) return ''
  return SUB_WAREHOUSE_KIND.find((option) => option.value === String(kind))?.label ?? ''
}

type BinWarehouse = Pick<Warehouse, 'id' | 'level' | 'parent_id' | 'sub_kind' | 'is_active' | 'uses_stock_ledger' | 'is_group'>

/**
 * Loại ngăn chọn được ở ô *Lấy từ* khi loại nhập xuất không gắn sẵn ngăn đi: các ngăn đang dùng của kho vật lý, theo thứ tự bộ
 * mã. Không có Giữ hộ (trả hàng giữ hộ cần ô chủ hàng ở dòng, để đợt sau). Chờ hủy chỉ cho phiếu điều chỉnh (kiểm kê ngăn Chờ
 * hủy); hàng chờ hủy đi ra bằng *Xuất hủy*, loại đó đã gắn sẵn ngăn.
 */
export function sourceBinKinds(siteId: number | null, warehouses: readonly BinWarehouse[], docType: number): number[] {
  if (!siteId) return []
  const allowScrap = docType === STOCK_DOC_TYPE_CODE.ADJUSTMENT
  const present = new Set(
    warehouses
      .filter(
        (w) =>
          w.level === WAREHOUSE_LEVEL_CODE.SUB &&
          w.parent_id === siteId &&
          w.is_active &&
          w.uses_stock_ledger &&
          !w.is_group &&
          w.sub_kind !== null &&
          w.sub_kind !== undefined,
      )
      .map((w) => w.sub_kind as number),
  )
  return SUB_WAREHOUSE_KIND.map((option) => Number(option.value)).filter(
    (kind) =>
      present.has(kind) &&
      kind !== SUB_WAREHOUSE_KIND_CODE.HELD &&
      kind !== SUB_WAREHOUSE_KIND_CODE.NONE &&
      (allowScrap || kind !== SUB_WAREHOUSE_KIND_CODE.SCRAP),
  )
}

/** Kho vật lý này có ngăn loại `kind` đang dùng không (để báo *Kho X chưa có ngăn Lỗi* ngay trên màn, máy chủ cũng chặn). */
export function siteHasBin(siteId: number | null, kind: number, warehouses: readonly BinWarehouse[]): boolean {
  if (!siteId) return false
  return warehouses.some(
    (w) => w.level === WAREHOUSE_LEVEL_CODE.SUB && w.parent_id === siteId && w.is_active && w.sub_kind === kind,
  )
}

/**
 * Kho để tìm lô, seri cho dòng lấy hàng ra. Phiếu chưa lưu mới có kho vật lý, hỏi theo đó thì máy chủ trả cả hàng ở ngăn Lỗi, Chờ
 * hủy (X2 rà seri 22/12/2026): kho có đúng một ngăn loại đang lấy thì hỏi theo ngăn đó. Kho cũ nhiều ngăn cùng loại thì hỏi cả
 * kho, vì máy có thể lấy từ ngăn nào trong số đó.
 */
export function sourceStockWarehouseId(
  warehouseId: number | null,
  siteId: number | null,
  kind: number | null,
  warehouses: readonly BinWarehouse[],
): number | null {
  if (!warehouseId || !siteId || kind === null) return warehouseId
  const bins = warehouses.filter(
    (w) => w.level === WAREHOUSE_LEVEL_CODE.SUB && w.parent_id === siteId && w.is_active && w.sub_kind === kind,
  )
  if (bins.length === 0 || bins.some((w) => w.id === warehouseId)) return warehouseId
  return bins.length === 1 ? bins[0].id : siteId
}

type ReasonBins = Pick<StockReason, 'from_sub_kind' | 'to_sub_kind'> | null | undefined

/**
 * Phiếu chuyển trong MỘT kho vật lý (Phát hiện lỗi, Xử lý xong, Kiểm đạt, Chuyển chờ hủy): loại gắn sẵn ngăn đến. Ô Kho đến ẩn,
 * máy chủ đặt ngăn đến cùng kho vật lý.
 */
export function isSameSiteReason(reason: ReasonBins, docType: number): boolean {
  return docType === STOCK_DOC_TYPE_CODE.TRANSFER && reason?.to_sub_kind !== null && reason?.to_sub_kind !== undefined
}

/**
 * Loại ngăn đi đang áp cho phiếu: loại gắn sẵn thì theo loại; không thì theo ô Lấy từ; chưa chọn thì Dùng được (mặc định như
 * máy chủ).
 */
export function effectiveSourceKind(reason: ReasonBins, chosen: number | null | undefined): number {
  if (reason?.from_sub_kind !== null && reason?.from_sub_kind !== undefined) return reason.from_sub_kind
  return chosen ?? SUB_WAREHOUSE_KIND_CODE.USABLE
}

/** Ngăn Lỗi hoặc Chờ hủy: phiếu chuyển chạm một trong hai là *chuyển lỗi / hủy*, bắt ghi lý do (luật 32). */
export function isDefectOrScrapKind(kind: number | null | undefined): boolean {
  return kind === SUB_WAREHOUSE_KIND_CODE.DEFECT || kind === SUB_WAREHOUSE_KIND_CODE.SCRAP
}
