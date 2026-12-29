import { apiDelete, apiGet, apiPost, apiPut } from '@/core/api'
import type { WasteLineInput, WasteSet, WasteSetDetail, WasteSetItem, WasteSetSummary } from '../types/bom-waste'

const BASE_URL = '/api/waste-sets'
const SILENT = { _silent: true } as never

/** Bộ hao hụt (duoc-CR-924). Xem đòi `bom.read`, còn lại `bom.write`. */
export const wasteSetApi = {
  list: () => apiGet<WasteSetSummary[]>(BASE_URL),
  get: (id: number) => apiGet<WasteSetDetail>(`${BASE_URL}/${id}`, SILENT),
  create: (body: Pick<WasteSet, 'name' | 'note'>) => apiPost<WasteSetDetail>(BASE_URL, body, SILENT),
  /** Chỉ gửi trường đổi. */
  update: (id: number, body: Partial<Omit<WasteSet, 'id'>>) => apiPut<WasteSetDetail>(`${BASE_URL}/${id}`, body, SILENT),
  remove: (id: number) => apiDelete<null>(`${BASE_URL}/${id}`, SILENT),
  duplicate: (id: number) => apiPost<WasteSetDetail>(`${BASE_URL}/${id}/duplicate`, undefined, SILENT),
  /** `line_no` trống là xuống cuối bộ. */
  addItem: (id: number, body: WasteLineInput & { line_no?: number }) => apiPost<WasteSetItem>(`${BASE_URL}/${id}/items`, body, SILENT),
  /** Chỉ gửi trường đổi. */
  updateItem: (id: number, itemId: number, body: Partial<WasteLineInput>) => apiPut<WasteSetItem>(`${BASE_URL}/${id}/items/${itemId}`, body, SILENT),
  removeItem: (id: number, itemId: number) => apiDelete<null>(`${BASE_URL}/${id}/items/${itemId}`, SILENT),
}
