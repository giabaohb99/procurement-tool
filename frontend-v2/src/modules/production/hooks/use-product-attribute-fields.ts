import { useMemo } from 'react'

import type { Attribute, ProductAttributeValue } from '../types/attribute'
import type { AttributeDraftMap } from '../utils/product-attribute-draft'
import { useAttributes, useItemGroupRefs, useProductAttributes } from './use-attributes'

/** `added`: ô người dùng vừa thêm tay, ngoài bộ ô của phân loại và chưa có giá trị lưu. */
export type ProductAttributeField = { attribute: Attribute; value: ProductAttributeValue | null; added: boolean; required: boolean }

/**
 * Các ô thuộc tính phải hiện cho một mã (duoc-CR-886), theo thứ tự: bộ ô của phân loại ĐANG CHỌN trên biểu mẫu (đổi phân loại là đổi ô ngay,
 * chưa cần lưu), rồi thuộc tính đã có giá trị nằm ngoài bộ ô, rồi ô người dùng vừa thêm tay. `productId = 0` là đang tạo mã mới.
 */
export function useProductAttributeFields(productId: number, groupName: string, drafts: AttributeDraftMap, canEdit: boolean) {
  const saved = useProductAttributes(productId)
  const groups = useItemGroupRefs(groupName !== '')
  //  Biểu mẫu giữ TÊN phân loại. Người thiếu `item_group.read` không tra được id thì dùng phân loại đang lưu của mã.
  const groupId = groupName ? (groups.data?.find((g) => g.name === groupName)?.id ?? saved.data?.item_group_id ?? 0) : 0
  const groupSet = useAttributes({ is_active: true, item_group_id: groupId }, groupId > 0)
  const all = useAttributes({ is_active: true }, canEdit)

  const fields = useMemo(() => {
    const byId = new Map((saved.data?.items ?? []).map((item) => [item.id, item]))
    const shown = new Map<number, ProductAttributeField>()
    const requiredIds = new Set(groupId > 0 ? (groupSet.data ?? []).filter((a) => a.is_required).map((a) => a.id) : [])
    const add = (attribute: Attribute, added = false) => {
      if (!shown.has(attribute.id)) shown.set(attribute.id, { attribute, value: byId.get(attribute.id)?.value ?? null, added, required: requiredIds.has(attribute.id) })
    }
    if (groupId > 0) (groupSet.data ?? []).forEach((attribute) => add(attribute))
    ;(saved.data?.items ?? []).filter((item) => item.value !== null).forEach((attribute) => add(attribute))
    ;(all.data ?? []).filter((attribute) => String(attribute.id) in drafts).forEach((attribute) => add(attribute, true))
    return [...shown.values()]
  }, [saved.data, groupSet.data, all.data, drafts, groupId])

  const shownIds = new Set(fields.map((field) => field.attribute.id))
  return {
    fields,
    /** Thuộc tính còn lại, để thêm tay khi mã có thứ nằm ngoài bộ ô của phân loại. */
    others: (all.data ?? []).filter((attribute) => !shownIds.has(attribute.id)),
    /** Mã đã lưu giá trị thuộc tính nào chưa; chưa tải xong thì coi như có. */
    hasSavedValue: saved.data ? (saved.data.items ?? []).some((item) => item.value !== null) : productId > 0,
    /** Phân loại đang chọn có bộ ô riêng. */
    hasGroupSet: groupId > 0 && (groupSet.data ?? []).length > 0,
    isLoading: saved.isLoading || groupSet.isLoading || groups.isLoading,
    isError: saved.isError,
  }
}
