import { apiDelete, apiGet, apiPatch, apiPost, apiPut } from '@/core/api'
import type { PaginatedResult } from '@/shared/types/api'
import type {
  Attribute,
  AttributeCreateInput,
  AttributeDetail,
  AttributeGroupRef,
  AttributeOption,
  AttributeProduct,
  AttributeProductParams,
  AttributePatch,
  AttributeUsage,
  GroupAttribute,
  ProductAttributePatchItem,
  ProductAttributes,
  SimilarProduct,
} from '../types/attribute'
import type { Unit } from '../types/unit'

const BASE = '/api/attributes'
const getGroupUrl = (groupId: number) => `/api/item-groups/${groupId}/attributes`

/** Từ điển thuộc tính, bộ ô của phân loại và giá trị của từng mã (duoc-CR-811, màn quản lý duoc-CR-886). */
export const attributeApi = {
  list: async (params: { is_active?: boolean; item_group_id?: number } = {}) =>
    (await apiGet<{ items: Attribute[] }>(BASE, { params })).items,
  listUsage: () => apiGet<AttributeUsage[]>(`${BASE}/usage`),
  getDetail: (id: number) => apiGet<AttributeDetail>(`${BASE}/${id}`),
  listProducts: (id: number, params: AttributeProductParams) =>
    apiGet<{ total: number; items: AttributeProduct[] }>(`${BASE}/${id}/products`, { params }),
  create: (input: AttributeCreateInput) => apiPost<Attribute>(BASE, input),
  update: (id: number, patch: AttributePatch) => apiPatch<Attribute>(`${BASE}/${id}`, patch),
  remove: (id: number) => apiDelete(`${BASE}/${id}`),

  addOption: (id: number, label: string) => apiPost<AttributeOption>(`${BASE}/${id}/options`, { label }),
  updateOption: (id: number, optionId: number, patch: { label?: string; is_active?: boolean }) =>
    apiPatch<AttributeOption>(`${BASE}/${id}/options/${optionId}`, patch),
  removeOption: (id: number, optionId: number) => apiDelete(`${BASE}/${id}/options/${optionId}`),
  mergeOption: (id: number, optionId: number, targetId: number) =>
    apiPost<{ moved: number }>(`${BASE}/${id}/options/${optionId}/merge`, { target_option_id: targetId }),

  listOfGroup: (groupId: number) => apiGet<GroupAttribute[]>(getGroupUrl(groupId)),
  /** Không gửi `requiredIds` thì máy chủ giữ nguyên ô nào đang bắt buộc. */
  replaceOfGroup: (groupId: number, attributeIds: number[], requiredIds?: number[]) =>
    apiPut<GroupAttribute[]>(getGroupUrl(groupId), { attribute_ids: attributeIds, ...(requiredIds && { required_ids: requiredIds }) }),
  copyToGroup: (groupId: number, fromGroupId: number) =>
    apiPost<GroupAttribute[]>(`${getGroupUrl(groupId)}/copy-from/${fromGroupId}`),

  getOfProduct: (productId: number) => apiGet<ProductAttributes>(`/api/products/${productId}/attributes`),
  saveOfProduct: (productId: number, items: ProductAttributePatchItem[]) =>
    apiPatch<ProductAttributes>(`/api/products/${productId}/attributes`, { items }),

  /** Mã đã có trùng phân loại và mọi thuộc tính vừa nhập; `body` là thân đã dựng sẵn. */
  findSimilar: (body: unknown) => apiPost<SimilarProduct[]>('/api/products/similar', body),

  listGroupRefs: async () =>
    (await apiGet<PaginatedResult<AttributeGroupRef>>('/api/item-groups', { params: { page_size: 1000 } })).items,
  listUnits: async () => (await apiGet<PaginatedResult<Unit>>('/api/units', { params: { page_size: 1000 } })).items,
}
