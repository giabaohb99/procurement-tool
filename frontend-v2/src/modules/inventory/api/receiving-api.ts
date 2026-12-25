import { apiDelete, apiGet, apiPatch, apiPost, extractErrorMessage } from '@/core/api'
import type { ListParams } from '@/shared/types/api'
import { SILENT } from './request-options'
import type {
  DeliveryPatchInput,
  ExistingLot,
  ReceiptCorrectInput,
  ReceiptInput,
  ReceiptResult,
  ReceivingDeliveryLogEntry,
  ReceivingFilterOptions,
  ReceivingPoDetail,
  ReceivingPoPage,
  RetrySyncResult,
  PackDeltaResult,
} from '../types/receiving'

/**
 * Đường API màn thủ kho nhận hàng theo ĐMH (bao-CR-810, tài liệu Kho 03 mục 6.2), docstring ở
 * `backend/app/modules/goods_receipt/receiving_controller.py`. Gán thủ kho theo kho vật lý ở `warehouse-site-api.ts`.
 *
 * Ghi lần nhận gọi `_silent`: phiếu nháp nằm lại (400 `receipt_blocked`) mang `doc_id` ở `error.details`, hộp thoại tự bày
 * lý do và gợi ý *Thử ghi lại sổ kho*; để toast tự động thì người dùng đọc một câu cụt trong khi hộp vẫn mở.
 */
const BASE = '/api/goods-receipt'

export const receivingApi = {
  listPos: (params: ListParams) => apiGet<ReceivingPoPage>(`${BASE}/purchase-orders`, { params }),
  filterOptions: () => apiGet<ReceivingFilterOptions>(`${BASE}/filter-options`),
  getPo: (id: number) => apiGet<ReceivingPoDetail>(`${BASE}/purchase-orders/${id}`),
  recordReceipt: (poId: number, payload: ReceiptInput) =>
    apiPost<ReceiptResult>(`${BASE}/purchase-orders/${poId}/receipts`, payload, SILENT),
  cancelReceipt: (docId: number, reason: string) =>
    apiPost<{ doc_id: number; reversal_no: string; warnings?: string[] }>(`${BASE}/receipts/${docId}/cancel`, { reason }),
  fillStock: (deliveryId: number, qty: number) =>
    apiPost<{ delivery_id: number; qty: number; sync_errors: string[] }>(`${BASE}/deliveries/${deliveryId}/stock-fill`, { qty }),
  correctReceipt: (docId: number, payload: ReceiptCorrectInput) =>
    apiPost<ReceiptResult & { cancelled_doc_no: string; reversal_no: string }>(`${BASE}/receipts/${docId}/correct`, payload),
  updateDelivery: (deliveryId: number, payload: DeliveryPatchInput) =>
    apiPatch<{ delivery_id: number; warnings: string[] }>(`${BASE}/deliveries/${deliveryId}`, payload),
  deleteDelivery: (deliveryId: number) => apiDelete<null>(`${BASE}/deliveries/${deliveryId}`),
  deliveryLog: (deliveryId: number) =>
    apiGet<{ items: ReceivingDeliveryLogEntry[] }>(`${BASE}/deliveries/${deliveryId}/log`),
  /**
   * Lô đã có của mã, chỉ của NCC trên đơn (`supplier_code`, đúng khóa lô của lần nhận). Gợi ý thôi nên gọi `_silent`: thiếu
   * quyền hay lỗi mạng thì ô số lô vẫn gõ tay được, không bật toast. `q` lọc theo số lô đang gõ (G1a: máy chủ trả tối đa 50 lô).
   */
  listLots: (productId: number, supplierCode: string, q = '') =>
    apiGet<ExistingLot[]>('/api/stock/lots', {
      params: { product_id: productId, supplier_code: supplierCode, ...(q ? { q } : {}) },
      ...SILENT,
    }),
  retrySync: (poId: number) => apiPost<RetrySyncResult>(`${BASE}/purchase-orders/${poId}/stock-sync`),
  /** *Chọn quy cách* cho dòng chờ thiếu quy cách: máy ghi vào sổ kho với hệ số này và nhớ làm quy cách của nhà cung cấp. */
  packDelta: (rowId: number, entryFactor: number) =>
    apiPost<PackDeltaResult>(`${BASE}/receipt-deltas/${rowId}/pack`, { entry_factor: entryFactor }),
  skipDelta: (rowId: number, reason: string) =>
    apiPost<{ id: number; state: number }>(`${BASE}/receipt-deltas/${rowId}/skip`, { reason }),
}

/**
 * Lỗi của lần ghi lần nhận. `blocked` = 400 `receipt_blocked`: hàm xác nhận phiếu chặn, phiếu nháp `docNo` nằm lại, `errors`
 * là mọi lý do chặn, `warnings` là cảnh báo không chặn của cùng lần ghi. Lỗi khác chỉ có câu lỗi.
 */
export interface ReceiptFailure {
  message: string
  docNo: string
  blocked: boolean
  errors: string[]
  warnings: string[]
}

function readTexts(value: unknown): string[] {
  return Array.isArray(value) ? value.filter((text): text is string => typeof text === 'string' && text !== '') : []
}

/** Đọc lỗi của lần ghi lần nhận (gọi `_silent` nên không có toast chung). */
export function readReceiptFailure(error: unknown): ReceiptFailure {
  const data = (error as {
    response?: { data?: { message?: string; error?: { code?: string; message?: string; details?: unknown } } }
  })?.response?.data
  const err = data?.error
  const details = (err?.details && typeof err.details === 'object' ? err.details : {}) as Record<string, unknown>
  const blocked = err?.code === 'receipt_blocked'
  return {
    //  Ca không phải chặn ở bước xác nhận (422 kiểm dữ liệu, rớt mạng...) đọc câu như toast chung, để hai nơi nói cùng một câu.
    message: blocked ? err?.message || 'Không ghi được lần nhận, thử lại sau' : extractErrorMessage(error),
    docNo: blocked && typeof details.doc_no === 'string' ? details.doc_no : '',
    blocked,
    errors: blocked ? readTexts(details.errors) : [],
    warnings: blocked ? [...readTexts(details.warnings), ...readTexts(details.sync_errors)] : [],
  }
}
