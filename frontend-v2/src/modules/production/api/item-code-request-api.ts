import { apiGet, apiPatch, apiPost, downloadFile } from '@/core/api'

import type { ItemCodeRequest, ItemCodeRequestInput } from '../types/item-code-request'

export const ITEM_CODE_REQUEST_API = '/api/item-code-requests'

/** Phiếu khai mã mới: lập, sửa nháp, gửi duyệt, duyệt / trả lại / hủy, Kế toán ghi mã MISA (hệ kích hoạt mã). */
export const itemCodeRequestApi = {
  get: (id: number) => apiGet<ItemCodeRequest>(`${ITEM_CODE_REQUEST_API}/${id}`),
  create: (body: ItemCodeRequestInput) => apiPost<ItemCodeRequest>(ITEM_CODE_REQUEST_API, body),
  update: (id: number, body: Partial<ItemCodeRequestInput>) =>
    apiPatch<ItemCodeRequest>(`${ITEM_CODE_REQUEST_API}/${id}`, body),
  submit: (id: number) => apiPost<ItemCodeRequest>(`${ITEM_CODE_REQUEST_API}/${id}/submit`),
  approve: (id: number) => apiPost<ItemCodeRequest>(`${ITEM_CODE_REQUEST_API}/${id}/approve`),
  returnToRequester: (id: number, reason: string) =>
    apiPost<ItemCodeRequest>(`${ITEM_CODE_REQUEST_API}/${id}/return`, { reason }),
  cancel: (id: number, reason: string) => apiPost<ItemCodeRequest>(`${ITEM_CODE_REQUEST_API}/${id}/cancel`, { reason }),
  recordMisaCode: (id: number, misaCode: string) =>
    apiPost<ItemCodeRequest>(`${ITEM_CODE_REQUEST_API}/${id}/misa`, { misa_code: misaCode }),
  exportForMisa: () => downloadFile(`${ITEM_CODE_REQUEST_API}/export/misa`, 'phieu-cho-ma-misa.xlsx'),
}
