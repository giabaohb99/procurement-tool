import { useWarehouseKeeperMutations, useWarehouseKeepers } from './use-receiving'

/**
 * Thủ kho của một kho vật lý (bao-CR-810 phần B, A1 chọn phương án A ngày 14/12/2026).
 *
 * Tạm đi đường cũ `/api/warehouses/{id}/keepers` với id kho vật lý (đường đó nhận mọi id kho). Khi phần A có
 * `/api/stock/sites/{id}/keepers` (phase-01 mục 3.2, cụm b) thì CHỈ đổi hai hàm này, màn và hộp thoại giữ nguyên.
 * Chỗ hở đã biết: dòng gán cũ nằm trên id kho con thì không hiện ở kho vật lý, chờ script dời của phần A.
 */
export function useSiteKeepers(siteId: number, options: { enabled?: boolean } = {}) {
  return useWarehouseKeepers(siteId, options)
}

export function useSiteKeeperMutations(siteId: number) {
  return useWarehouseKeeperMutations(siteId)
}
