import { useMemo } from 'react'

import { useSingleFlight } from '@/shared/hooks/use-single-flight'
import { Label } from '@/shared/ui/label'
import { useAttributeMutations, useAttributeUnits, useAttributeUsage } from '../hooks/use-attributes'
import type { ProductAttributeField } from '../hooks/use-product-attribute-fields'
import type { Attribute } from '../types/attribute'
import { toAttributeDraft, type AttributeDraft, type AttributeDraftMap } from '../utils/product-attribute-draft'
import { AttributeAddChips } from './attribute-add-chips'
import { ProductAttributeInput } from './product-attribute-input'

interface AttributeTemplateValueGridProps {
  fields: ProductAttributeField[]
  others: Attribute[]
  drafts: AttributeDraftMap
  onChange: (drafts: AttributeDraftMap) => void
}

/** Các ô giá trị trong trang sửa mẫu (duoc-CR-894): bộ ô của phân loại, cộng ô người dùng thêm. */
export function AttributeTemplateValueGrid({ fields, others, drafts, onChange }: AttributeTemplateValueGridProps) {
  const once = useSingleFlight()
  const { addOption } = useAttributeMutations()
  const { data: units = [] } = useAttributeUnits()
  const { data: usage } = useAttributeUsage()
  const topOptions = useMemo(() => new Map((usage ?? []).map((u) => [u.attribute_id, u.top_options])), [usage])

  const setDraft = (id: number, draft: AttributeDraft) => onChange({ ...drafts, [id]: draft })
  const removeField = (id: number) => {
    const { [id]: _removed, ...rest } = drafts
    onChange(rest)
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
    <div className="@container space-y-3">
      <div className="grid gap-x-4 gap-y-3 @md:grid-cols-2 @3xl:grid-cols-3">
        {fields.map(({ attribute, added }) => {
          const id = `template-attribute-${attribute.id}`
          return (
            <div key={attribute.id} className="min-w-0 space-y-1.5">
              <div className="flex items-center justify-between gap-2">
                <Label htmlFor={id}>{attribute.name}</Label>
                {added && (
                  <button type="button" aria-label={`Bỏ ô ${attribute.name}`} className="cursor-pointer text-xs text-muted-foreground hover:text-destructive" onClick={() => removeField(attribute.id)}>Bỏ ô này</button>
                )}
              </div>
              <ProductAttributeInput id={id} attribute={attribute} units={units} topOptions={topOptions.get(attribute.id)} draft={drafts[attribute.id] ?? toAttributeDraft(attribute, null)}
                onChange={(draft) => setDraft(attribute.id, draft)} onCreateOption={(label) => createOption(attribute, label)} />
            </div>
          )
        })}
      </div>
      <AttributeAddChips attributes={others} onAdd={(attribute) => setDraft(attribute.id, toAttributeDraft(attribute, null))} />
    </div>
  )
}
