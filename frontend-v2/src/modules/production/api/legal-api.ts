import { apiDelete, apiGet, apiPatch, apiPost, apiPut, downloadFile } from '@/core/api'
import type { Product } from '../types/product'
import type {
  LegalCheckResult,
  LegalDocument,
  LegalDocumentCreate,
  LegalDocumentPatch,
  LegalExpiringPage,
  LegalExpiringParams,
  LegalLinkResult,
  LegalNameDetail,
  LegalNameInput,
  LegalNameListItem,
  LegalNameListParams,
  LegalNamePatch,
  LegalPartyItem,
  LegalRecord,
  LegalRecordInput,
  LegalRecordListItem,
  LegalRecordListParams,
  LegalRecordPatch,
  LegalScopeItem,
} from '../types/legal'

/** Mọi nơi gọi lệnh GHI tự hiện toast lỗi nguyên văn; tắt toast chung của `http-client` kẻo một lỗi hiện hai lần. */
const SILENT = { _silent: true } as never

/**
 * Tên pháp lý, hồ sơ, bên, phạm vi, giấy tờ (duoc-CR-824, đợt 1c). Quyền `legal_name.read/create/write/delete/export`.
 * Đường ghi con (hồ sơ, giấy) trả bản ghi con, KHÔNG trả cả tên: nơi gọi tải lại chi tiết tên sau mỗi lần ghi.
 */
export const legalApi = {
  list: (params: LegalNameListParams) => apiGet<{ total: number; items: LegalNameListItem[] }>('/api/legal-names', { params }),
  get: (id: number) => apiGet<LegalNameDetail>(`/api/legal-names/${id}`),
  create: (body: LegalNameInput) => apiPost<LegalNameDetail>('/api/legal-names', body, SILENT),
  update: (id: number, body: LegalNamePatch) => apiPatch<LegalNameDetail>(`/api/legal-names/${id}`, body, SILENT),
  remove: (id: number) => apiDelete<void>(`/api/legal-names/${id}`, SILENT),
  /** Xuất Excel cùng bộ lọc và thứ tự đang xem (bỏ trang). */
  exportXlsx: (params: Omit<LegalNameListParams, 'page' | 'page_size'>) =>
    downloadFile('/api/legal-names/export', 'ten-phap-ly.xlsx', params),

  /** Danh sách theo hồ sơ (B10): một dòng một hồ sơ. */
  listRecords: (params: LegalRecordListParams) =>
    apiGet<{ total: number; items: LegalRecordListItem[] }>('/api/legal-records', { params }),
  exportRecordsXlsx: (params: Omit<LegalRecordListParams, 'page' | 'page_size'>) =>
    downloadFile('/api/legal-records/export', 'ho-so-phap-ly.xlsx', params),
  createRecord: (nameId: number, body: LegalRecordInput) => apiPost<LegalRecord>(`/api/legal-names/${nameId}/records`, body, SILENT),
  updateRecord: (rid: number, body: LegalRecordPatch) => apiPatch<LegalRecord>(`/api/legal-records/${rid}`, body, SILENT),
  removeRecord: (rid: number) => apiDelete<void>(`/api/legal-records/${rid}`, SILENT),
  setParties: (rid: number, items: LegalPartyItem[]) => apiPut<LegalRecord>(`/api/legal-records/${rid}/parties`, { items }, SILENT),
  setScopes: (rid: number, items: LegalScopeItem[]) => apiPut<LegalRecord>(`/api/legal-records/${rid}/scopes`, { items }, SILENT),

  createDocument: (rid: number, body: LegalDocumentCreate) => apiPost<LegalDocument>(`/api/legal-records/${rid}/documents`, body, SILENT),
  updateDocument: (did: number, body: LegalDocumentPatch) => apiPatch<LegalDocument>(`/api/legal-documents/${did}`, body, SILENT),
  removeDocument: (did: number) => apiDelete<void>(`/api/legal-documents/${did}`, SILENT),

  /** Mã đang gắn một tên: đủ sáu loại mã (khóa trần `item_role`). */
  listProducts: (legalNameId: number, params: { page: number; page_size: number }) =>
    apiGet<{ total: number; items: Product[] }>('/api/products', {
      params: { legal_name_id: legalNameId, item_role: '0,1,2,3,4,5', ...params },
    }),
  /** Mọi pháp lý của một mã, mỗi pháp lý kèm hồ sơ của nó (duoc-CR-919). */
  listOfProduct: (productId: number) => apiGet<LegalNameDetail[]>(`/api/products/${productId}/legal-names`),
  /** Gắn THÊM một pháp lý cho 1 đến 500 mã. */
  linkProducts: (productIds: number[], legalNameId: number) =>
    apiPut<LegalLinkResult>('/api/products/legal-name', { product_ids: productIds, legal_name_id: legalNameId }, SILENT),
  /** Bỏ đúng một pháp lý khỏi mã, các pháp lý khác giữ nguyên. */
  unlinkProduct: (productId: number, legalNameId: number) =>
    apiPut<LegalLinkResult>('/api/products/legal-name', { product_ids: [productId], legal_name_id: legalNameId, remove: true }, SILENT),
  /** Kiểm pháp lý của một mã, kèm từng hồ sơ. Đường chỉ đọc (POST vì thân dài), KHÔNG chặn việc nào. */
  checkProduct: (productId: number) =>
    apiPost<Record<string, LegalCheckResult>>('/api/legal-checks', { product_ids: [productId], detail: true }, SILENT),
}

/**
 * Tab *Giấy sắp hết hạn* (B11). Hàm RIÊNG của màn Tên pháp lý: không đụng `processor-api.ts` của màn *Hạn giấy tờ nơi gia công*.
 * Hợp đồng đường API đã ghim bằng bài kiểm CR-819 (18 khóa); CR-915 thêm ba bộ lọc `processor_id`, `brand_id`, `q`. `state` lặp thành `state=soon&state=expired`.
 */
export function listLegalDocumentsExpiring(params: LegalExpiringParams) {
  return apiGet<LegalExpiringPage>('/api/legal-documents/expiring', { params })
}
