import { apiDelete, apiGet, apiPatch, apiPost } from '@/core/api'
import type { ListParams, PaginatedResult } from '@/shared/types/api'
import { SILENT } from './request-options'
import type {
  InternalMovePayload,
  StockBalance,
  StockDoc,
  StockPreviewResult,
  StockReason,
  WithScopeMessage,
} from '../types/stock-doc'

/**
 * Đường API của sổ kho sản xuất (bao-CR-810), docstring ở `backend/app/modules/stock/controller.py` và
 * `report_controller.py`.
 *
 * Xác nhận và hủy phiếu gọi với `_silent`: lỗi chặn (400 `stock_doc_blocked`) mang danh sách lỗi ở `error.details`, màn tự
 * bày trong hộp thoại; để toast tự động thì người dùng đọc một câu cụt ở góc màn trong khi hộp thoại vẫn mở.
 */
const BASE = '/api/stock'

export const stockApi = {
  listDocs: (params: ListParams) => apiGet<WithScopeMessage<PaginatedResult<StockDoc>>>(`${BASE}/docs`, { params }),
  getDoc: (id: number) => apiGet<StockDoc>(`${BASE}/docs/${id}`),
  createDoc: (payload: Record<string, unknown>) => apiPost<StockDoc>(`${BASE}/docs`, payload),
  updateDoc: (id: number, payload: Record<string, unknown>) => apiPatch<StockDoc>(`${BASE}/docs/${id}`, payload),
  deleteDoc: (id: number) => apiDelete<null>(`${BASE}/docs/${id}`),
  copyDoc: (id: number) => apiPost<StockDoc>(`${BASE}/docs/${id}/copy`),
  /** Kiểm kê bản nhẹ: thêm vào phiếu điều chỉnh nháp một dòng đếm cho mỗi dòng tồn đang có hàng ở kho của phiếu. */
  fillCountLines: (id: number) => apiPost<StockDoc>(`${BASE}/docs/${id}/count-lines`),
  previewDoc: (id: number) =>
    apiPost<StockPreviewResult>(`${BASE}/docs/${id}/preview`, undefined, SILENT),
  confirmDoc: (id: number, acknowledged: boolean) =>
    apiPost<StockPreviewResult>(`${BASE}/docs/${id}/confirm`, { acknowledged }, SILENT),
  cancelDoc: (id: number, reason: string, useOriginalDate: boolean) =>
    apiPost<StockPreviewResult>(
      `${BASE}/docs/${id}/cancel`,
      { reason, use_original_date: useOriginalDate },
      SILENT,
    ),
  listReasons: (docType?: number) =>
    apiGet<PaginatedResult<StockReason>>(`${BASE}/reasons`, { params: { doc_type: docType || undefined } }),
  listBalances: (params: ListParams) => apiGet<WithScopeMessage<PaginatedResult<StockBalance>>>(`${BASE}/balances`, { params }),
  /** Ghi nhận nội bộ (D15): lập và xác nhận ngay một phiếu chuyển giữa hai kho con cùng kho vật lý. Lỗi chặn trả như xác nhận. */
  internalMove: (payload: InternalMovePayload) =>
    apiPost<StockPreviewResult>(`${BASE}/docs/internal-move`, payload, SILENT),
}

/**
 * Đọc lỗi chặn từ phản hồi 400 `stock_doc_blocked` của xác nhận / hủy: `error.details` cùng dạng kết quả xem trước.
 * Lỗi khác (403, 404, mạng) trả `null` để nơi gọi báo bằng câu chung.
 */
export function readBlockedResult(error: unknown): StockPreviewResult | null {
  const data = (error as { response?: { data?: { error?: { code?: string; details?: unknown } } } })?.response?.data
  if (data?.error?.code !== 'stock_doc_blocked') return null
  const details = data.error.details as Partial<StockPreviewResult> | undefined
  return {
    posted: false,
    errors: details?.errors ?? [],
    warnings: details?.warnings ?? [],
    lines: details?.lines ?? [],
  }
}
