import { apiDelete, apiGet, apiPatch, apiPost, apiPut } from '@/core/api'
import type { ListParams } from '@/shared/types/api'

import type {
  BulkRequestProductionResult,
  SalesApprovalLimit,
  SalesOrder,
  SalesOrderFormulaLines,
  SalesOrderLineBatch,
  SalesOrderInput,
  SalesOrderListResult,
  SalesOrderPickOptions,
  SalesOrderStockRow,
  StockCheckResult,
  StockChoiceInput,
} from '../types/sales-order'

export const SALES_ORDER_API = '/api/sales-orders'
export const SALES_ORDER_EXPORT_PATH = `${SALES_ORDER_API}/export/xlsx`

/**
 * Đơn hàng (kế hoạch 261207 P9): lập / sửa đơn nháp hoặc bị trả lại, trình Trưởng bộ phận duyệt trong hạn mức, duyệt / trả
 * lại / từ chối, hủy, gửi / thu hồi yêu cầu sản xuất (một đơn hoặc nhiều đơn), tra tồn thành phẩm, hạn mức duyệt theo người.
 * Mọi thao tác trả lại cả đơn kèm dòng để màn cập nhật một lần.
 */
export const salesOrderApi = {
  list: (params: ListParams) => apiGet<SalesOrderListResult>(SALES_ORDER_API, { params }),
  get: (id: number) => apiGet<SalesOrder>(`${SALES_ORDER_API}/${id}`),
  pickOptions: () => apiGet<SalesOrderPickOptions>(`${SALES_ORDER_API}/pick-options`),
  stockLookup: (id: number) => apiGet<SalesOrderStockRow[]>(`${SALES_ORDER_API}/${id}/stock-lookup`),
  /** Đối chiếu tồn lúc đang gõ đơn (chưa lưu cũng hỏi được). */
  stockCheck: (body: { company_id: number; order_id: number; lines: { product_code: string; qty: number }[] }) =>
    apiPost<StockCheckResult>(`${SALES_ORDER_API}/stock-check`, body),
  /** Chọn lại dùng tồn kho trên đơn đã duyệt: chưa gửi đi, hoặc Điều phối trả lại phương án. */
  changeStockChoice: (id: number, body: StockChoiceInput) =>
    apiPost<SalesOrder>(`${SALES_ORDER_API}/${id}/stock-choice`, body),
  create: (body: SalesOrderInput) => apiPost<SalesOrder>(SALES_ORDER_API, body),
  update: (id: number, body: Partial<SalesOrderInput>) => apiPatch<SalesOrder>(`${SALES_ORDER_API}/${id}`, body),
  submit: (id: number) => apiPost<SalesOrder>(`${SALES_ORDER_API}/${id}/submit`),
  approve: (id: number) => apiPost<SalesOrder>(`${SALES_ORDER_API}/${id}/approve`),
  returnToRequester: (id: number, reason: string) => apiPost<SalesOrder>(`${SALES_ORDER_API}/${id}/return`, { reason }),
  reject: (id: number, reason: string) => apiPost<SalesOrder>(`${SALES_ORDER_API}/${id}/reject`, { reason }),
  cancel: (id: number, reason: string) => apiPost<SalesOrder>(`${SALES_ORDER_API}/${id}/cancel`, { reason }),
  requestProduction: (id: number) => apiPost<SalesOrder>(`${SALES_ORDER_API}/${id}/request-production`),
  withdrawProduction: (id: number) => apiPost<SalesOrder>(`${SALES_ORDER_API}/${id}/withdraw-production`),
  bulkRequestProduction: (ids: number[]) =>
    apiPost<BulkRequestProductionResult>(`${SALES_ORDER_API}/bulk/request-production`, { ids }),
  listApprovalLimits: () => apiGet<SalesApprovalLimit[]>(`${SALES_ORDER_API}/approval-limits`),
  setApprovalLimit: (body: { user_id: number; max_amount: number; note: string }) =>
    apiPut<SalesApprovalLimit>(`${SALES_ORDER_API}/approval-limits`, body),
  removeApprovalLimit: (userId: number) => apiDelete<null>(`${SALES_ORDER_API}/approval-limits/${userId}`),
  /** Dòng công thức (V1 / V2) theo tên pháp lý kèm màu BTP ruột — không trả mã ruột (bảo mật cấp 2). */
  formulaLines: (legalName: string, productCode: string) =>
    apiGet<SalesOrderFormulaLines>(`${SALES_ORDER_API}/formula-lines`, {
      params: { legal_name: legalName, product_code: productCode },
    }),
  /** Số ngày quy định để có hàng của một mã (theo Phân loại) — tính cờ Đơn gấp trước khi lưu. */
  leadDays: (productCode: string) =>
    apiGet<{ product_code: string; standard_production_days: number }>(`${SALES_ORDER_API}/lead-days`, {
      params: { product_code: productCode },
    }),
  /** Kinh doanh gửi lại đơn sản xuất bị trả *Trả Kinh doanh chỉnh sửa* (đường của phân hệ đơn sản xuất). */
  resubmitProduction: (productionOrderId: number, note: string) =>
    apiPost<{ id: number; dispatch_status: number }>(`/api/production-orders/${productionOrderId}/dispatch/resubmit`, { note }),
  /** Phía sản xuất: nội dung bổ sung và các lần sản xuất / đã nhận của một dòng hàng. */
  setLineProductionNote: (id: number, lineId: number, productionNote: string) =>
    apiPut<SalesOrder>(`${SALES_ORDER_API}/${id}/lines/${lineId}/production-note`, { production_note: productionNote }),
  setLineBatches: (id: number, lineId: number, batches: SalesOrderLineBatch[]) =>
    apiPut<SalesOrder>(`${SALES_ORDER_API}/${id}/lines/${lineId}/batches`, {
      batches: batches.map((b) => ({
        ...(b.id ? { id: b.id } : {}),
        ready_date: b.ready_date || null,
        ready_qty: Number(b.ready_qty) || 0,
        received_date: b.received_date || null,
        received_qty: Number(b.received_qty) || 0,
        note: (b.note ?? '').trim(),
        committed_date: b.committed_date || null,
        std_days: Number(b.std_days) || 0,
        warehouse_code: b.warehouse_code ?? '',
        carrier_code: b.carrier_code ?? '',
        carrier_name: b.carrier_name ?? '',
        ship_qty: Number(b.ship_qty) || 0,
        ship_unit: (b.ship_unit ?? '').trim(),
        shipping_unit_price: Number(b.shipping_unit_price) || 0,
        shipping_amount: Number(b.shipping_amount) || 0,
        other_cost: Number(b.other_cost) || 0,
        invoice_no: (b.invoice_no ?? '').trim(),
        invoice_date: b.invoice_date || null,
      })),
    }),
}
