import { apiGet, apiPost } from '@/core/api'
import type { PaginatedResult } from '@/shared/types/api'
import { SILENT } from './request-options'
import type {
  SerialParseInput,
  SerialParseResult,
  StockSerialHistory,
  StockSerialListParams,
  StockSerialRow,
} from '../types/stock-serial'

/**
 * Đường API số seri (bao-CR-810, hợp đồng `hop-dong-api-seri.md`). `parse` gọi `_silent`: hộp nhập seri tự bày lỗi tại chỗ, lỗi
 * mạng thì vẫn quét, gõ tay được.
 */
export const stockSerialApi = {
  parse: (body: SerialParseInput) => apiPost<SerialParseResult>('/api/stock/serials/parse', body, SILENT),
  list: (params: StockSerialListParams) =>
    apiGet<PaginatedResult<StockSerialRow>>('/api/stock/serials', { params, ...SILENT }),
  history: (id: number) => apiGet<StockSerialHistory>(`/api/stock/serials/${id}/history`),
}
