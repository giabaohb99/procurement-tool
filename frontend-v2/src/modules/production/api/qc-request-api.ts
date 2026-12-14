import { apiGet, apiPatch, apiPost } from '@/core/api'
import type { ListParams, PaginatedResult } from '@/shared/types/api'
import type { QcInspectionInput, QcRequest, QcRequestCreateInput, StockInResult } from '../types/qc-request'

export const QC_REQUEST_API = '/api/qc-requests'

/** Yêu cầu kiểm tra chất lượng, phiếu kiểm và nhập kho thành phẩm của một lần NCC báo có hàng. */
export const qcRequestApi = {
  list: (params: ListParams) => apiGet<PaginatedResult<QcRequest>>(QC_REQUEST_API, { params }),
  get: (id: number) => apiGet<QcRequest>(`${QC_REQUEST_API}/${id}`),
  create: (body: QcRequestCreateInput) => apiPost<QcRequest>(QC_REQUEST_API, body),
  addInspection: (id: number, body: QcInspectionInput) => apiPost<QcRequest>(`${QC_REQUEST_API}/${id}/inspections`, body),
  updateInspection: (id: number, inspectionId: number, body: Partial<QcInspectionInput>) =>
    apiPatch<QcRequest>(`${QC_REQUEST_API}/${id}/inspections/${inspectionId}`, body),
  stockIn: (receiptId: number, warehouseCode: string) =>
    apiPost<StockInResult>(`${QC_REQUEST_API}/receipts/${receiptId}/stock-in`, { warehouse_code: warehouseCode }),
}
