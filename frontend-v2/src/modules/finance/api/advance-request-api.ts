import { apiDelete, apiGet, apiPatch, apiPost, apiPut } from '@/core/api'
import type { ListParams, PaginatedResult } from '@/shared/types/api'
import type {
  AdvanceOffsetInput,
  AdvanceOrderLines,
  AdvanceRequest,
  AdvanceRequestInput,
  AdvanceRequestPrint,
  AdvanceRequestSummary,
  AdvanceSettlement,
  OrderAdvanceSummary,
} from '../types/advance-request'

const BASE_URL = '/api/advance-requests'

/** Phiếu đề nghị tạm ứng thu mua (PĐNTU). Bộ lọc danh sách: code · po_code · supplier_name · status · request_date. */
export const advanceRequestApi = {
  list: (params: ListParams) => apiGet<PaginatedResult<AdvanceRequestSummary>>(BASE_URL, { params }),

  getById: (id: number) => apiGet<AdvanceRequest>(`${BASE_URL}/${id}`),

  printData: (id: number) => apiGet<AdvanceRequestPrint>(`${BASE_URL}/${id}/print`),

  /** Tổng hợp tạm ứng của một đơn: từng phiếu, đã cấn trừ, còn cấn trừ được. */
  byOrder: (poCode: string) => apiGet<OrderAdvanceSummary>(`${BASE_URL}/by-order`, { params: { po_code: poCode } }),

  orderLines: (poId: number) => apiGet<AdvanceOrderLines>(`${BASE_URL}/order-lines`, { params: { po_id: poId } }),

  create: (payload: AdvanceRequestInput & { po_id: number }) => apiPost<AdvanceRequest>(BASE_URL, payload),

  update: (id: number, payload: Partial<AdvanceRequestInput>) =>
    apiPatch<AdvanceRequest>(`${BASE_URL}/${id}`, payload),

  remove: (id: number) => apiDelete<null>(`${BASE_URL}/${id}`),

  submit: (id: number) => apiPost<AdvanceRequest>(`${BASE_URL}/${id}/submit`),

  approve: (id: number) => apiPost<AdvanceRequest>(`${BASE_URL}/${id}/approve`),

  reject: (id: number, reason: string) => apiPost<AdvanceRequest>(`${BASE_URL}/${id}/reject`, { reason }),

  pay: (id: number) => apiPost<AdvanceRequest>(`${BASE_URL}/${id}/pay`),

  /** Ghi lại toàn bộ phần cấn trừ tạm ứng của một phiếu đề nghị thanh toán còn Nháp. */
  putSettlement: (paymentRequestId: number, offsets: AdvanceOffsetInput[]) =>
    apiPut<AdvanceSettlement>(`${BASE_URL}/settlement/${paymentRequestId}`, { offsets }),
}
