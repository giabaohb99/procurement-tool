import type { QueryClient } from '@tanstack/react-query'

import { queryKeys } from '@/shared/constants/query-keys'
import { ATTRIBUTE_DATA_TYPE_CODE } from '@/shared/constants/statuses'
import type { CrudRecord } from '@/shared/crud'
import { attributeApi } from '../api/attribute-api'
import type { Attribute, ProductAttributePatchItem, ProductAttributeValue } from '../types/attribute'

/** Tên ô trong biểu mẫu sản phẩm: chỉ chứa thuộc tính người dùng VỪA ĐỔI, khóa là id thuộc tính. */
export const ATTRIBUTE_DRAFT_FIELD = 'attribute_values'

/** Giá trị đang sửa của một thuộc tính. Trống (`''`, `null`, số 0) nghĩa là xóa giá trị. */
export type AttributeDraft =
  | { text: string }
  | { optionId: number | null }
  | { flag: boolean | null }
  | { number: number; unitId: number | null }

export type AttributeDraftMap = Record<string, AttributeDraft>

/** Giá trị máy chủ -> giá trị của ô nhập. */
export function toAttributeDraft(attribute: Attribute, value: ProductAttributeValue | null): AttributeDraft {
  switch (attribute.data_type) {
    case ATTRIBUTE_DATA_TYPE_CODE.CHOICE:
      return { optionId: value?.option_id ?? null }
    case ATTRIBUTE_DATA_TYPE_CODE.BOOLEAN:
      return { flag: value?.flag ?? null }
    case ATTRIBUTE_DATA_TYPE_CODE.NUMBER:
      return { number: Number(value?.input_number ?? value?.number ?? 0) || 0, unitId: value?.unit_id ?? attribute.unit_id }
    default:
      return { text: value?.text ?? '' }
  }
}

export function isEmptyDraft(draft: AttributeDraft): boolean {
  if ('text' in draft) return draft.text.trim() === ''
  if ('optionId' in draft) return draft.optionId === null
  if ('flag' in draft) return draft.flag === null
  return !draft.number
}

export function toPatchItem(attributeId: number, draft: AttributeDraft): ProductAttributePatchItem {
  if (isEmptyDraft(draft)) return { attribute_id: attributeId, clear: true }
  if ('text' in draft) return { attribute_id: attributeId, value: draft.text.trim() }
  if ('optionId' in draft) return { attribute_id: attributeId, option_id: Number(draft.optionId) }
  if ('flag' in draft) return { attribute_id: attributeId, value: Boolean(draft.flag) }
  return { attribute_id: attributeId, value: draft.number, ...(draft.unitId ? { unit_id: draft.unitId } : {}) }
}

export function toAttributePatch(drafts: AttributeDraftMap | undefined | null): ProductAttributePatchItem[] {
  return Object.entries(drafts ?? {}).map(([id, draft]) => toPatchItem(Number(id), draft))
}

/** `CrudConfig.saveLinked` của Sản phẩm: gửi phần thuộc tính vừa đổi, rồi trả ô nháp về trống. */
export async function saveProductAttributes(ctx: { id: string | number; values: CrudRecord; queryClient: QueryClient }): Promise<CrudRecord> {
  const items = toAttributePatch(ctx.values[ATTRIBUTE_DRAFT_FIELD] as AttributeDraftMap)
  if (items.length > 0) {
    const saved = await attributeApi.saveOfProduct(Number(ctx.id), items)
    ctx.queryClient.setQueryData(queryKeys.production.productAttributes(Number(ctx.id)), saved)
    void ctx.queryClient.invalidateQueries({ queryKey: queryKeys.production.attributeUsage })
    void ctx.queryClient.invalidateQueries({ queryKey: queryKeys.production.allProductHistory })
  }
  return { [ATTRIBUTE_DRAFT_FIELD]: {} }
}
