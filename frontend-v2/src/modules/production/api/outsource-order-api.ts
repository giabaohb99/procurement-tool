import { apiGet, apiPatch, apiPost } from '@/core/api'
import type { ListParams, PaginatedResult } from '@/shared/types/api'
import type {
  OutsourceOrder,
  OutsourceOrderCreateInput,
  OutsourceOrderUpdateInput,
  OutsourceProgressInput,
  OutsourceReceiptInput,
  OutsourceTransferInput,
} from '../types/outsource-order'

export const OUTSOURCE_ORDER_API = '/api/outsource-orders'

/**
 * Lệnh gia công. Lời gọi ghi nhận NCC báo có hàng tắt toast lỗi tự động (`_silent`) vì 409 vượt dung sai là một BƯỚC của luồng
 * (hỏi Kinh doanh có nhận dư không), không phải lỗi để báo rồi thôi — nơi gọi tự đọc câu của máy chủ.
 */
export const outsourceOrderApi = {
  list: (params: ListParams) => apiGet<PaginatedResult<OutsourceOrder>>(OUTSOURCE_ORDER_API, { params }),
  get: (id: number) => apiGet<OutsourceOrder>(`${OUTSOURCE_ORDER_API}/${id}`),
  create: (body: OutsourceOrderCreateInput) => apiPost<OutsourceOrder>(OUTSOURCE_ORDER_API, body),
  update: (id: number, body: OutsourceOrderUpdateInput) => apiPatch<OutsourceOrder>(`${OUTSOURCE_ORDER_API}/${id}`, body),
  transfer: (id: number, body: OutsourceTransferInput) =>
    apiPost<OutsourceOrder>(`${OUTSOURCE_ORDER_API}/${id}/transfer`, body),
  send: (id: number) => apiPost<OutsourceOrder>(`${OUTSOURCE_ORDER_API}/${id}/send`),
  progress: (id: number, body: OutsourceProgressInput) =>
    apiPost<OutsourceOrder>(`${OUTSOURCE_ORDER_API}/${id}/progress`, body),
  pause: (id: number, paused: boolean, note: string) =>
    apiPost<OutsourceOrder>(`${OUTSOURCE_ORDER_API}/${id}/pause`, { paused, note }),
  recordReceipt: (id: number, body: OutsourceReceiptInput) =>
    apiPost<OutsourceOrder>(`${OUTSOURCE_ORDER_API}/${id}/receipts`, body, { _silent: true } as never),
  complete: (id: number) => apiPost<OutsourceOrder>(`${OUTSOURCE_ORDER_API}/${id}/complete`),
  cancel: (id: number, reason: string, supplierAccepted: boolean) =>
    apiPost<OutsourceOrder>(`${OUTSOURCE_ORDER_API}/${id}/cancel`, { reason, supplier_accepted: supplierAccepted }),
}
