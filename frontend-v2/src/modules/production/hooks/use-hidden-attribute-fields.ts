import { useState } from 'react'

import type { Attribute } from '../types/attribute'
import type { ProductAttributeField } from './use-product-attribute-fields'

interface HiddenAttributeFieldsInput {
  fields: ProductAttributeField[]
  others: Attribute[]
  /** Đổi phạm vi (phân loại hàng) là bộ ô khác, các ô đã bỏ hiện lại. */
  scope: string
  hasValue: (field: ProductAttributeField) => boolean
}

/**
 * Các ô người dùng bấm bỏ cho gọn (duoc-CR-898): rời khỏi thẻ, đứng đầu dòng *Thêm ô* để lấy lại. Chỉ nhớ trên màn đang mở, không đổi bộ ô của
 * phân loại. Ô có giá trị không bao giờ bị giấu: vừa chọn mẫu điền vào ô đã bỏ thì ô đó hiện lại.
 */
export function useHiddenAttributeFields({ fields, others, scope, hasValue }: HiddenAttributeFieldsInput) {
  const [state, setState] = useState<{ scope: string; ids: readonly number[] }>({ scope, ids: [] })
  const ids = state.scope === scope ? state.ids : []
  const isHidden = (f: ProductAttributeField) => ids.includes(f.attribute.id) && !hasValue(f)
  const hidden = fields.filter(isHidden)
  return {
    shown: fields.filter((f) => !isHidden(f)),
    hidden,
    others: [...hidden.map((f) => f.attribute), ...others],
    hide: (id: number) => setState({ scope, ids: [...ids.filter((i) => i !== id), id] }),
    unhide: (id: number) => {
      if (ids.includes(id)) setState({ scope, ids: ids.filter((i) => i !== id) })
    },
  }
}
