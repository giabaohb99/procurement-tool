import { apiDelete, apiGet, apiPost, apiPut } from '@/core/api'
import type { BomWasteItem, MaterialExtraInput, MaterialNeedResult, WasteCopyResult, WasteLineInput } from '../types/bom-waste'

const BASE_URL = '/api/boms'
const SILENT = { _silent: true } as never

/** Hao hụt và phần *Tính vật tư* của định mức (duoc-CR-920, 924). Xem đòi `bom.read`, sửa khoản đòi `bom.write`. */
export const bomWasteApi = {
  /** Có ghi dấu *xem công thức* nên chỉ gọi khi người dùng đang xem phần tính. */
  calculate: (id: number, qty: number, extras: MaterialExtraInput[] = []) => apiPost<MaterialNeedResult>(`${BASE_URL}/${id}/materials`, extras.length ? { qty, extras } : { qty }, SILENT),
  items: (id: number) => apiGet<BomWasteItem[]>(`${BASE_URL}/${id}/waste-items`),
  /** `waste_set_id` chỉ gửi khi hoàn tác việc xóa, để khoản còn nhớ bộ của nó. */
  addItem: (id: number, body: WasteLineInput & { waste_set_id?: number | null }) => apiPost<BomWasteItem>(`${BASE_URL}/${id}/waste-items`, body, SILENT),
  /** Chỉ gửi trường đổi. */
  updateItem: (id: number, itemId: number, body: Partial<WasteLineInput>) => apiPut<BomWasteItem>(`${BASE_URL}/${id}/waste-items/${itemId}`, body, SILENT),
  removeItem: (id: number, itemId: number) => apiDelete<null>(`${BASE_URL}/${id}/waste-items/${itemId}`, SILENT),
  /** Chép những khoản bản này chưa có. */
  copyItems: (id: number, sourceId: number) => apiPost<WasteCopyResult>(`${BASE_URL}/${id}/waste-items/copy`, { source_bom_id: sourceId }, SILENT),
  /** Chép các khoản của một bộ hao hụt, bỏ qua khoản trùng tên. */
  addFromSet: (id: number, setId: number) => apiPost<WasteCopyResult>(`${BASE_URL}/${id}/waste-items/from-set`, { set_id: setId }, SILENT),
  /** Gỡ nhiều khoản một lúc (Hoàn tác lần chép). */
  removeItems: (id: number, itemIds: number[]) => apiPost<null>(`${BASE_URL}/${id}/waste-items/remove`, { item_ids: itemIds }, SILENT),
}
