import { keepPreviousData, useQuery } from '@tanstack/react-query'

import { apiGet } from '@/core/api'
import type { StockDocPrint } from './stock-print-types'

export interface StockDocPrintParams {
  /** `StockPrintTemplate`; trống thì máy chủ chọn mẫu mở sẵn theo loại phiếu (mục 13.2). */
  template: number | null
  /** Công tắc *In giá*; trống thì máy chủ theo mặc định mục 13.8. */
  showValue: boolean | null
}

/** `GET /api/stock/docs/{id}/print` (phase-02 mục 13.9). */
export function fetchStockDocPrint(id: number, { template, showValue }: StockDocPrintParams) {
  const params: Record<string, unknown> = {}
  if (template !== null) params.template = template
  if (showValue !== null) params.show_value = showValue
  return apiGet<StockDocPrint>(`/api/stock/docs/${id}/print`, { params })
}

/**
 * Dữ liệu in. Khóa đặt tại đây (không ở `query-keys.ts`) vì trang in chỉ được sửa thư mục `components/print/` (phase-02 mục
 * 14.3); gốc `['inventory', 'stock-docs']` trùng gốc phiếu kho nên xác nhận, hủy phiếu dọn luôn bản in.
 */
export function useStockDocPrint(id: number, params: StockDocPrintParams) {
  return useQuery({
    queryKey: ['inventory', 'stock-docs', 'print', id, params.template, params.showValue] as const,
    queryFn: () => fetchStockDocPrint(id, params),
    placeholderData: keepPreviousData,
    enabled: Number.isFinite(id) && id > 0,
    retry: false,
  })
}
