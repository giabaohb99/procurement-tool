import { SUB_WAREHOUSE_KIND_CODE, WAREHOUSE_LEVEL_CODE, WAREHOUSE_TYPE_CODE } from '@/shared/constants/statuses'
import type { Warehouse } from '../types/warehouse'

/**
 * Ô *Kho đến* của phiếu chuyển (phase-02 mục 3.1, 5.4). Từ phần A (15/12) giao diện gửi `dest_warehouse_id` = kho người dùng chọn;
 * máy xếp phiếu (`route_via_transit`) tự đặt `to_warehouse_id`: kho con Đang vận chuyển khi khác kho vật lý, chính kho con đó khi
 * cùng kho vật lý.
 */

type WarehouseRef = Pick<Warehouse, 'id' | 'warehouse_type' | 'parent_id' | 'level' | 'sub_kind'>

const SYSTEM_TYPES: readonly number[] = [WAREHOUSE_TYPE_CODE.TRANSIT, WAREHOUSE_TYPE_CODE.PORT]

/** Kho hệ thống (Đang vận chuyển, Kho cảng) hoặc kho con của nó. */
export function isSystemWarehouse(warehouse: WarehouseRef, byId: ReadonlyMap<number, WarehouseRef>): boolean {
  if (SYSTEM_TYPES.includes(warehouse.warehouse_type ?? 0)) return true
  const parent = warehouse.parent_id ? byId.get(warehouse.parent_id) : undefined
  return !!parent && SYSTEM_TYPES.includes(parent.warehouse_type ?? 0)
}

/** Kho được chọn làm Kho đến: không phải kho con Hủy, Giữ hộ, không phải kho hệ thống (máy chủ cũng chặn). */
export function filterDestinationWarehouses<T extends WarehouseRef>(warehouses: readonly T[]): T[] {
  const byId = new Map<number, WarehouseRef>(warehouses.map((w) => [w.id, w]))
  return warehouses.filter(
    (w) =>
      w.sub_kind !== SUB_WAREHOUSE_KIND_CODE.SCRAP &&
      w.sub_kind !== SUB_WAREHOUSE_KIND_CODE.HELD &&
      !isSystemWarehouse(w, byId),
  )
}

type DestinationCandidate = WarehouseRef & Pick<Warehouse, 'is_active' | 'is_group' | 'uses_stock_ledger'>

/**
 * Lựa chọn của ô *Kho đến* (phần A, 15/12): kho vật lý khác kho đi (máy chủ gửi qua Đang vận chuyển, thủ kho kho đến chọn kho
 * con lúc nhận) cùng các kho con nhận được phiếu (`filterDestinationWarehouses`). Không có chính kho vật lý của kho đi: cùng
 * kho vật lý thì phải chọn kho con (máy chủ trả 400), và không có chính kho con đang giao (bấm thử 15/12: ô từng liệt kê
 * *Bao bì* khi Kho giao là *Bao bì*). Kho đi chưa chọn thì liệt kê mọi kho vật lý.
 */
export function pickDestinationWarehouses<T extends DestinationCandidate>(warehouses: readonly T[], sourceId: number | null | undefined): T[] {
  const byId = new Map<number, WarehouseRef>(warehouses.map((w) => [w.id, w]))
  const sourceSite = sourceId ? siteIdOf(byId.get(sourceId)) : null
  const sites = warehouses.filter(
    (w) => w.level === WAREHOUSE_LEVEL_CODE.SITE && w.is_active && !isSystemWarehouse(w, byId) && w.id !== sourceSite,
  )
  //  Xét kho hệ thống theo CẢ danh mục: lọc trước rồi mới dò cha thì kho cha (Đang vận chuyển) không có trong danh sách đã lọc và
  //  kho con của nó lọt vào ô (lỗi bắt được 15/12).
  const subs = warehouses.filter(
    (w) =>
      w.level !== WAREHOUSE_LEVEL_CODE.SITE &&
      w.uses_stock_ledger &&
      !w.is_group &&
      w.is_active &&
      w.id !== sourceId &&
      w.sub_kind !== SUB_WAREHOUSE_KIND_CODE.SCRAP &&
      w.sub_kind !== SUB_WAREHOUSE_KIND_CODE.HELD &&
      !isSystemWarehouse(w, byId),
  )
  return [...sites, ...subs]
}

/**
 * Ô *Kho* / *Kho giao* của phiếu kho cho thủ kho (L11, 15/12): chỉ kho trong `/api/warehouses/mine`. `null` / chưa tải được thì
 * không lọc (máy chủ vẫn gác lúc lưu); `[]` là thủ kho chưa được giao kho nên ô rỗng.
 */
export function filterKeeperWarehouses<T extends Pick<Warehouse, 'id'>>(
  warehouses: readonly T[],
  myIds: readonly number[] | null | undefined,
): T[] {
  if (!myIds) return [...warehouses]
  const mine = new Set(myIds)
  return warehouses.filter((w) => mine.has(w.id))
}

/** Kho vật lý chứa kho này: kho con thì kho cha, kho vật lý thì chính nó; kho cũ chưa xếp cấp thì `null`. */
export function siteIdOf(warehouse: WarehouseRef | undefined): number | null {
  if (!warehouse) return null
  if (warehouse.level === WAREHOUSE_LEVEL_CODE.SUB) return warehouse.parent_id ?? null
  if (warehouse.level === WAREHOUSE_LEVEL_CODE.SITE) return warehouse.id
  return null
}

/**
 * Phiếu chuyển này đi hai bước không: kho đi, kho đến thuộc hai kho vật lý khác nhau, kho đi không phải Kho cảng (một bước, thủ
 * kho kho đến xác nhận) và kho đến không phải kho hệ thống (cách cũ chọn tay *Đang vận chuyển*).
 */
export function goesInTwoSteps(
  fromId: number | null | undefined,
  toId: number | null | undefined,
  warehouses: readonly WarehouseRef[],
): boolean {
  if (!fromId || !toId) return false
  const byId = new Map<number, WarehouseRef>(warehouses.map((w) => [w.id, w]))
  const from = byId.get(fromId)
  const to = byId.get(toId)
  if (!from || !to || isSystemWarehouse(from, byId) || isSystemWarehouse(to, byId)) return false
  const fromSite = siteIdOf(from)
  const toSite = siteIdOf(to)
  return fromSite !== null && toSite !== null && fromSite !== toSite
}
