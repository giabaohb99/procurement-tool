import { useQuery } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { stockDocApi } from '../api/stock-doc-api'

export function useStockDoc(id: number) {
  return useQuery({
    queryKey: queryKeys.inventory.stockDoc(id),
    queryFn: () => stockDocApi.get(id),
    enabled: id > 0,
  })
}

/** Người lập (chụp từ tài khoản) + danh sách công ty, trưởng bộ phận, người duyệt cho phần đầu phiếu. */
export function useStockDocPickOptions() {
  return useQuery({
    queryKey: queryKeys.inventory.stockDocPickOptions(),
    queryFn: () => stockDocApi.pickOptions(),
    staleTime: 5 * 60_000,
  })
}

/** Tồn của công ty sở hữu so với số cần xuất — chỉ gọi khi phiếu có chiều xuất và chưa ghi sổ / hủy. */
export function useStockDocAvailability(id: number, enabled: boolean) {
  return useQuery({
    queryKey: queryKeys.inventory.stockDocAvailability(id),
    queryFn: () => stockDocApi.availability(id),
    enabled: enabled && id > 0,
  })
}

/** Loại giao dịch đang dùng — danh mục nhỏ, đổi hiếm. */
export function useActiveTxnTypes() {
  return useQuery({
    queryKey: queryKeys.inventory.activeTxnTypes(),
    queryFn: () => stockDocApi.listTxnTypes(),
    staleTime: 5 * 60_000,
  })
}
