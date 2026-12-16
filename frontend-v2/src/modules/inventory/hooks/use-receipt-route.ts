import { useQuery } from '@tanstack/react-query'
import { useMemo } from 'react'

import { extractErrorMessage } from '@/core/api'
import { queryKeys } from '@/shared/constants/query-keys'
import { stockApi } from '../api/stock-api'
import type { ReceiptRouteLine, StockDocLineDraft } from '../types/stock-doc'
import { buildReceiptRouteRequest, failReceiptRoutes, mapReceiptRoutes } from '../utils/receipt-route'

interface UseReceiptRouteOptions {
  enabled?: boolean
  /** Công ty của phiếu đang lập; máy chủ kiểm kho nhận thuộc kho được giao theo công ty này. */
  companyId?: number | null
}

/**
 * Cột *Vào kho con* của phiếu nhập ở kho vật lý (plan 261216 mục 2.1): MỘT lượt gọi `receipt-route` cho mọi dòng, gọi lại khi
 * đổi kho, công ty, mã, tình trạng hay chủ hàng của dòng nào đó (khóa truy vấn gồm đúng các ô đó, gõ số lượng không gọi lại).
 * `siteId` null hoặc không có dòng nào chọn mã thì không gọi.
 *
 * Không giữ kết quả cũ trong lúc chờ: kết quả của bộ dòng trước gắn theo vị trí, đổi tình trạng một dòng mà còn hiện kho con
 * cũ thì người dùng đọc sai. Cột hiện *Đang xếp* tới khi có kết quả mới (thường dưới nửa giây). Cả lượt hỏng (403 kho ngoài
 * phạm vi) thì mọi dòng mang câu lỗi của máy chủ, biểu mẫu vẫn dùng được.
 */
export function useReceiptRoute(
  siteId: number | null,
  lines: readonly StockDocLineDraft[],
  { enabled = true, companyId = null }: UseReceiptRouteOptions = {},
) {
  const request = buildReceiptRouteRequest(lines)
  const signature = request.lines.map((line) => [line.product_id, line.condition, line.owner_type])
  const query = useQuery({
    queryKey: queryKeys.inventory.receiptRoute(siteId ?? 0, companyId, signature),
    queryFn: () => stockApi.routeReceiptLines(siteId ?? 0, request.lines, companyId),
    enabled: enabled && !!siteId && request.lines.length > 0,
    staleTime: 60_000,
    retry: false,
  })
  const keysText = request.keys.join('|')
  const data = query.data
  const failure = query.isError ? extractErrorMessage(query.error) : null
  const routes = useMemo<Map<string, ReceiptRouteLine>>(() => {
    const keys = keysText ? keysText.split('|') : []
    return failure !== null ? failReceiptRoutes(keys, failure) : mapReceiptRoutes(keys, data)
  }, [data, keysText, failure])
  return { routes, isFetching: query.isFetching, isError: query.isError }
}

interface UseItemReceiptRouteArgs {
  /** Kho vật lý đang chọn; `null` (kho cũ, chưa chọn) thì không gọi. */
  siteId: number | null
  /** Công ty của ĐMH. */
  companyId: number | null
  /** Id mã của dòng ĐMH; `null` (mã ngoài danh mục) thì không gọi, hộp lùi về cách đoán từ `subs`. */
  productId: number | null
  condition: number
  enabled?: boolean
}

/**
 * Kho con của MỘT dòng ĐMH ở hộp *Ghi lần nhận* (bao-CR-810): một lượt `receipt-route` với hàng của công ty (`owner_type` 1).
 * Cùng khóa truy vấn với phiếu nhập nên kết quả dùng chung bộ nhớ đệm. `failure` mang câu lỗi khi cả lượt hỏng (403...).
 */
export function useItemReceiptRoute({ siteId, companyId, productId, condition, enabled = true }: UseItemReceiptRouteArgs) {
  const lines = productId ? [{ product_id: productId, condition, owner_type: 1 }] : []
  const signature = lines.map((line) => [line.product_id, line.condition, line.owner_type])
  const query = useQuery({
    queryKey: queryKeys.inventory.receiptRoute(siteId ?? 0, companyId, signature),
    queryFn: () => stockApi.routeReceiptLines(siteId ?? 0, lines, companyId),
    enabled: enabled && !!siteId && lines.length > 0,
    staleTime: 60_000,
    retry: false,
  })
  return {
    route: query.data?.[0] ?? null,
    failure: query.isError ? extractErrorMessage(query.error) : null,
    isFetching: query.isFetching,
  }
}
