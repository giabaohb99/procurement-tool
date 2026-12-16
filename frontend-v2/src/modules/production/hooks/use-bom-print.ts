import { useQuery } from '@tanstack/react-query'

import { apiGet } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'
import { queryKeys } from '@/shared/constants/query-keys'
import { bomApi } from '../api/bom-api'
import type { BomPrintLevels } from '../types/bom-print'
import type { Product } from '../types/product'

const TEN_MINUTES = 10 * 60 * 1000

/**
 * Dữ liệu phiếu in một bản (B04). Mỗi lượt gọi máy chủ ghi một dòng *in* và dấu *xem công thức*, nên `staleTime` dài và không
 * tự tải lại khi quay lại cửa sổ (React StrictMode ở bản dev gọi hai lần cũng chỉ ra một lượt nhờ bộ nhớ đệm).
 */
export function useBomPrintData(id: number, levels: BomPrintLevels, qty: string, enabled: boolean) {
  return useQuery({
    queryKey: queryKeys.production.bomPrint(id, levels, qty),
    queryFn: () => bomApi.print(id, { levels, qty }),
    staleTime: TEN_MINUTES,
    refetchOnWindowFocus: false,
    retry: false,
    enabled: enabled && id > 0,
  })
}

/**
 * Tên pháp lý của mã đầu ra (đầu phiếu). Thiếu `product.read` hoặc máy chủ từ chối (403) thì trả `undefined` và phiếu ẩn dòng này,
 * không chặn việc in.
 */
export function usePrintProductLegalName(productId: number | undefined) {
  const { can } = usePermission()
  const query = useQuery({
    queryKey: [...queryKeys.production.allBoms, 'print-product', productId ?? 0] as const,
    queryFn: () => apiGet<Product>(`/api/products/${productId}`),
    enabled: can('product', 'read') && !!productId,
    staleTime: TEN_MINUTES,
    retry: false,
    refetchOnWindowFocus: false,
  })
  return query.data?.legal_name?.trim() || undefined
}
