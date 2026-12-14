import { apiGet, apiPatch, apiPost } from '@/core/api'

import type {
  StockDoc,
  StockDocAvailability,
  StockDocInput,
  StockDocPickOptions,
  StockTxnType,
} from '../types/stock-doc'

export const STOCK_DOC_API = '/api/stock-docs'
export const STOCK_TXN_TYPE_API = '/api/stock-txn-types'

/**
 * Phiếu kho: lập, sửa (nháp / trả lại), trình Trưởng bộ phận, duyệt / trả lại / từ chối, ghi sổ phiếu đã duyệt (chặn tồn âm ở
 * máy chủ), hủy phiếu chưa ghi sổ; thiếu tồn theo công ty thì lập phiếu chuyển công ty.
 */
export const stockDocApi = {
  get: (id: number) => apiGet<StockDoc>(`${STOCK_DOC_API}/${id}`),
  pickOptions: () => apiGet<StockDocPickOptions>(`${STOCK_DOC_API}/pick-options`),
  availability: (id: number) => apiGet<StockDocAvailability>(`${STOCK_DOC_API}/${id}/availability`),
  create: (body: StockDocInput) => apiPost<StockDoc>(STOCK_DOC_API, body),
  update: (id: number, body: Partial<StockDocInput>) => apiPatch<StockDoc>(`${STOCK_DOC_API}/${id}`, body),
  submit: (id: number) => apiPost<StockDoc>(`${STOCK_DOC_API}/${id}/submit`),
  approve: (id: number) => apiPost<StockDoc>(`${STOCK_DOC_API}/${id}/approve`),
  returnToRequester: (id: number, reason: string) => apiPost<StockDoc>(`${STOCK_DOC_API}/${id}/return`, { reason }),
  reject: (id: number, reason: string) => apiPost<StockDoc>(`${STOCK_DOC_API}/${id}/reject`, { reason }),
  companyTransfer: (id: number, sourceCompanyId: number) =>
    apiPost<StockDoc>(`${STOCK_DOC_API}/${id}/company-transfer`, { source_company_id: sourceCompanyId }),
  post: (id: number) => apiPost<StockDoc>(`${STOCK_DOC_API}/${id}/post`),
  cancel: (id: number, reason: string) => apiPost<StockDoc>(`${STOCK_DOC_API}/${id}/cancel`, { reason }),
  /** Loại giao dịch đang dùng (danh mục 23 dòng). */
  listTxnTypes: () =>
    apiGet<{ total: number; items: StockTxnType[] }>(STOCK_TXN_TYPE_API, {
      params: { page: 1, page_size: 200, is_active: true, sort_by: 'sort_order', sort_dir: 'asc' },
    }),
}
