import { useState } from 'react'
import { useController, type Control } from 'react-hook-form'
import { toast } from 'sonner'

import type { CrudRecord } from '@/shared/crud'
import type { AttributeTemplate } from '../api/attribute-template-api'
import type { Attribute } from '../types/attribute'
import { toTemplateDrafts } from '../utils/attribute-template'
import type { AttributeDraftMap } from '../utils/product-attribute-draft'

/** Điền biểu mẫu theo một mẫu và nhớ tên mẫu vừa chọn: cả Loại mã và Phân loại hàng, vì ô thuộc tính đi theo phân loại. Có *Hoàn tác* trên thông báo. `keepsClass` (mã đã có): chỉ điền hai ô đó khi đang trống. */
export function useTemplateFill(
  control: Control<CrudRecord>, attributes: readonly Attribute[], drafts: AttributeDraftMap, onDraftsChange: (drafts: AttributeDraftMap) => void, keepsClass: boolean,
) {
  const { field: role } = useController({ control, name: 'item_role' })
  const { field: group } = useController({ control, name: 'item_group' })

  const [pickedName, setPickedName] = useState('')

  const fill = (template: AttributeTemplate) => {
    const before = { role: role.value, group: group.value, drafts, pickedName }
    setPickedName(template.name)
    if (template.item_role > 0 && !(keepsClass && Number(role.value) > 0)) role.onChange(String(template.item_role))
    if (template.item_group && !(keepsClass && group.value)) group.onChange(template.item_group)
    //  Thay cả bộ, không trộn: đổi từ mẫu này sang mẫu kia không được sót giá trị của mẫu trước.
    onDraftsChange(toTemplateDrafts(template, attributes))
    toast.success(`Đã điền theo mẫu ${template.name}`, {
      action: {
        label: 'Hoàn tác',
        onClick: () => {
          role.onChange(before.role)
          group.onChange(before.group)
          onDraftsChange(before.drafts)
          setPickedName(before.pickedName)
        },
      },
    })
  }
  return { fill, pickedName }
}
