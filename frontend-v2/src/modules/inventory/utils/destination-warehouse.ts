import { SUB_WAREHOUSE_KIND_CODE, WAREHOUSE_LEVEL_CODE, WAREHOUSE_TYPE_CODE } from '@/shared/constants/statuses'
import type { Warehouse } from '../types/warehouse'

/**
 * Ô *Kho đến* của phiếu chuyển (phase-02 mục 3.1, 5.4). Bản này vẫn gửi `to_warehouse_id` như cũ (luật chuyển tiếp: máy chủ coi đó
 * là Kho đến); phần chọn kho vật lý và gửi `dest_warehouse_id` làm khi máy chủ có bước *máy xếp phiếu*.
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
