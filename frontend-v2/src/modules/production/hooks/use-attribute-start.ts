import { useState } from 'react'
import { useWatch, type Control } from 'react-hook-form'

import type { CrudRecord } from '@/shared/crud'
import type { Attribute, AttributeUsage } from '../types/attribute'
import { getStartGroups } from '../utils/start-group-options'
import type { ProductAttributeField } from './use-product-attribute-fields'

/** Vừa hai hàng ba cột ở laptop. */
const MAX_SUGGESTED = 6

interface AttributeStartInput {
  control: Control<CrudRecord>
  /** Mã chưa lưu giá trị nào và phân loại (nếu có) không có bộ ô riêng. */
  isBare: boolean
  fields: ProductAttributeField[]
  others: Attribute[]
  usage: AttributeUsage[]
}

/**
 * Khối Thuộc tính lúc mã chưa có bộ ô nào (duoc-CR-892, 894). Chưa chọn phân loại thì hỏi loại hàng (`startGroups`); còn lại bày sẵn các ô
 * hay dùng nhất để điền thẳng. Ô bày sẵn giữ nguyên chỗ khi đang gõ, và để trống thì không lưu gì.
 */
export function useAttributeStart({ control, isBare, fields, others, usage }: AttributeStartInput) {
  const [isGroupSkipped, setGroupSkipped] = useState(false)
  const groupName = useWatch({ control, name: 'item_group' })
  const itemRole = useWatch({ control, name: 'item_role' })
  const productName = String(useWatch({ control, name: 'name' }) ?? '')

  const counts = new Map(usage.map((u) => [u.attribute_id, u.product_count]))
  const rank = (list: Attribute[]) => [...list].sort((a, b) => (counts.get(b.id) ?? 0) - (counts.get(a.id) ?? 0) || a.sort_order - b.sort_order || a.id - b.id)

  const canAskGroup = isBare && !groupName && !isGroupSkipped && fields.length === 0
  const startGroups = canAskGroup ? getStartGroups(usage, others, itemRole, productName) : []
  if (!isBare || startGroups.length > 0) return { startGroups, fields, others: rank(others), skipGroups: () => setGroupSkipped(true) }

  const suggested = rank([...others, ...fields.map((f) => f.attribute)]).slice(0, MAX_SUGGESTED)
  const suggestedIds = new Set(suggested.map((a) => a.id))
  return {
    startGroups,
    fields: [
      ...suggested.map((attribute): ProductAttributeField => ({ attribute, value: null, added: false, required: false })),
      ...fields.filter((f) => !suggestedIds.has(f.attribute.id)),
    ],
    others: rank(others.filter((a) => !suggestedIds.has(a.id))),
    skipGroups: () => setGroupSkipped(true),
  }
}
