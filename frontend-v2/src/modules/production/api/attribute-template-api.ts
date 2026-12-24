import { apiDelete, apiGet, apiPost, apiPut } from '@/core/api'
import type { ProductAttributePatchItem } from '../types/attribute'

/** Mẫu thuộc tính dùng chung (duoc-CR-890). Ô chỉ có `attribute_id` là ô hiện sẵn, để người dùng tự điền. */
export type AttributeTemplate = {
  id: number
  name: string
  item_role: number
  item_group: string
  items: ProductAttributePatchItem[]
  /** Người đang xem được thay và xóa mẫu này. */
  can_manage: boolean
}

export type AttributeTemplateInput = Pick<AttributeTemplate, 'name' | 'item_role' | 'item_group' | 'items'>

const BASE = '/api/attribute-templates'

export const attributeTemplateApi = {
  list: () => apiGet<AttributeTemplate[]>(BASE),
  create: (input: AttributeTemplateInput) => apiPost<{ id: number }>(BASE, input),
  replace: (id: number, input: AttributeTemplateInput) => apiPut<{ id: number }>(`${BASE}/${id}`, input),
  remove: (id: number) => apiDelete(`${BASE}/${id}`),
}
