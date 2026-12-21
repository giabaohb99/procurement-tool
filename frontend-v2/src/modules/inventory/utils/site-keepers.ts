import type { WarehouseKeeper } from '../types/warehouse-site'

/** Dòng gán cũ còn nằm ở một kho con (chưa dời lên kho vật lý): `warehouse_id` khác id kho vật lý đang xem. */
export function isLegacySubRow(
  keeper: Pick<WarehouseKeeper, 'warehouse_id'>,
  siteId: number,
): boolean {
  return keeper.warehouse_id !== siteId
}

/** Chữ ô *Gán ở*: cả kho vật lý, hoặc tên kho con của dòng gán cũ. */
export function formatKeeperPlace(
  keeper: Pick<WarehouseKeeper, 'warehouse_id' | 'warehouse_name'>,
  siteId: number,
): string {
  if (!isLegacySubRow(keeper, siteId)) return 'Cả kho (mọi ngăn)'
  return `${keeper.warehouse_name ? `Ngăn ${keeper.warehouse_name}` : `Ngăn đã xóa (mã ${keeper.warehouse_id})`} (dòng gán cũ)`
}
