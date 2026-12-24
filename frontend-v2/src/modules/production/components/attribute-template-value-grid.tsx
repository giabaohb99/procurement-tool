import { useMemo } from 'react'

import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { useAttributeMutations, useAttributeUnits, useAttributeUsage } from '../hooks/use-attributes'
import { useHiddenAttributeFields } from '../hooks/use-hidden-attribute-fields'
import type { ProductAttributeField } from '../hooks/use-product-attribute-fields'
import type { Attribute } from '../types/attribute'
import { isEmptyDraft, toAttributeDraft, type AttributeDraft, type AttributeDraftMap } from '../utils/product-attribute-draft'
import { AttributeAddChips } from './attribute-add-chips'
import { AttributeFieldCards, AttributeFieldLine } from './attribute-form-row'
import { ProductAttributeInput } from './product-attribute-input'

interface AttributeTemplateValueGridProps {
  /** Phân loại hàng đang chọn: đổi là bộ ô khác. */
  groupName: string
  fields: ProductAttributeField[]
  others: Attribute[]
  drafts: AttributeDraftMap
  onChange: (drafts: AttributeDraftMap) => void
}

/** Các ô giá trị trong trang sửa mẫu (duoc-CR-894): bộ ô của phân loại, cộng ô người dùng thêm. */
export function AttributeTemplateValueGrid({ groupName, fields, others, drafts, onChange }: AttributeTemplateValueGridProps) {
  const once = useSingleFlight()
  const { addOption } = useAttributeMutations()
  const { data: units = [] } = useAttributeUnits()
  const { data: usage } = useAttributeUsage()
  const topOptions = useMemo(() => new Map((usage ?? []).map((u) => [u.attribute_id, u.top_options])), [usage])

  const rows = useHiddenAttributeFields({ fields, others, scope: groupName, hasValue: ({ attribute }) => attribute.id in drafts && !isEmptyDraft(drafts[attribute.id]) })

  const setDraft = (id: number, draft: AttributeDraft) => {
    rows.unhide(id)
    onChange({ ...drafts, [id]: draft })
  }
  const removeField = (id: number) => {
    rows.hide(id)
    if (!(id in drafts)) return
    const { [id]: _removed, ...rest } = drafts
    onChange(rest)
  }
  const addField = (attribute: Attribute) => {
    //  Ô của phân loại vừa bỏ thì chỉ cần hiện lại, chưa nhập gì thì mẫu chưa đổi.
    if (rows.hidden.some((f) => f.attribute.id === attribute.id)) rows.unhide(attribute.id)
    else setDraft(attribute.id, toAttributeDraft(attribute, null))
  }
  const createOption = async (attribute: Attribute, label: string) => {
    let isAdded = false
    await once(async () => {
      try {
        const option = await addOption.mutateAsync({ id: attribute.id, label })
        setDraft(attribute.id, { optionId: option.id })
        isAdded = true
      } catch {
        //  Câu lỗi đã hiện ở thông báo chung.
      }
    })
    return isAdded
  }

  return (
    <div className="@container space-y-4">
      <AttributeFieldCards fields={rows.shown} renderField={({ attribute }) => {
        const id = `template-attribute-${attribute.id}`
        return (
          <AttributeFieldLine key={attribute.id} name={attribute.name} htmlFor={id} onRemove={() => removeField(attribute.id)}>
            <ProductAttributeInput id={id} attribute={attribute} units={units} topOptions={topOptions.get(attribute.id)} draft={drafts[attribute.id] ?? toAttributeDraft(attribute, null)}
              onChange={(draft) => setDraft(attribute.id, draft)} onCreateOption={(label) => createOption(attribute, label)} />
          </AttributeFieldLine>
        )
      }} />
      <AttributeAddChips attributes={rows.others} onAdd={addField} />
    </div>
  )
}
