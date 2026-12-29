import { apiGet, apiPatch, apiPost } from '@/core/api'
import type {
  OrderLineReceipts,
  OrderReceipts,
  ReceiptRetryResult,
  ReceiptSaveInput,
  ReceiptSaveResult,
  StatusChanged,
} from '../types/production-receipt'
import { isMock } from './data-source'
import * as mock from './production-receipt-mock'

const BASE = '/api/production-orders'

/** Số đặt, số mẫu của dòng; ô không gửi là giữ nguyên. */
export type LineQtyInput = { qty_ordered?: string; qty_sample?: string; note?: string }

/** Đơn đã đọc máy chủ thật mà phần nhập kho chưa có đường: các màn báo chưa nối thay vì gọi kho mẫu bằng id thật. */
export function isReceiptOffline(): boolean {
  return isMock('receipt') && !isMock('order')
}

/** Lần nhập kho của đơn, `hop-dong-api.md` mục 7.1 tới 7.3 (và 6.5 cho số đặt, số mẫu). */
export const productionReceiptApi = {
  ofLine: (orderId: number, lineId: number): Promise<OrderLineReceipts> =>
    isMock('receipt') ? mock.mockGetLineReceipts(orderId, lineId) : apiGet(`${BASE}/${orderId}/lines/${lineId}`),

  ofOrder: (orderId: number): Promise<OrderReceipts> =>
    isMock('receipt') ? mock.mockGetOrderReceipts(orderId) : apiGet(`${BASE}/${orderId}/receipts`),

  save: (orderId: number, lineId: number, input: ReceiptSaveInput): Promise<ReceiptSaveResult> =>
    isMock('receipt')
      ? mock.mockSaveReceipts(orderId, lineId, input)
      : apiPost(`${BASE}/${orderId}/lines/${lineId}/receipts`, input),

  /** Chỉ đổi số đặt, số mẫu, không đụng lần nhập nào. */
  saveQty: (orderId: number, lineId: number, input: LineQtyInput): Promise<{ status_changed?: StatusChanged | null } | void> =>
    isMock('order')
      ? mock.mockSaveLineQty(orderId, lineId, input)
      : apiPatch(`${BASE}/${orderId}/lines/${lineId}`, input),

  /** Ghi lại sổ kho cho một lần nhập lỗi hoặc còn chờ. */
  retry: (orderId: number, receiptId: number): Promise<ReceiptRetryResult> =>
    isMock('receipt')
      ? mock.mockRetryReceipt(orderId, receiptId)
      : apiPost(`${BASE}/${orderId}/receipts/${receiptId}/retry`, {}),
}
