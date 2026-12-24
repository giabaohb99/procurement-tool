import { apiDelete, apiGet, apiPost, apiPut } from '@/core/api'
import type { AttributeSection } from '../types/attribute'

const BASE = '/api/attribute-sections'

/** `attribute_ids` là toàn bộ thuộc tính của nhóm; thuộc tính bị bỏ ra thì về *Khác*. */
export type AttributeSectionInput = { name: string; attribute_ids: number[] }

/** Nhóm hiển thị của thuộc tính (duoc-CR-895). */
export const attributeSectionApi = {
  list: () => apiGet<AttributeSection[]>(BASE),
  create: (input: AttributeSectionInput) => apiPost<{ id: number }>(BASE, input),
  update: (id: number, input: AttributeSectionInput) => apiPut<{ id: number }>(`${BASE}/${id}`, input),
  /** Phải gửi đủ mọi nhóm theo thứ tự mới. */
  reorder: (sectionIds: number[]) => apiPut<AttributeSection[]>(`${BASE}/order`, { section_ids: sectionIds }),
  remove: (id: number) => apiDelete(`${BASE}/${id}`),
}
