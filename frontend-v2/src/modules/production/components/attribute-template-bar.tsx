import { BookmarkPlus } from 'lucide-react'
import { useState } from 'react'
import { useWatch, type Control } from 'react-hook-form'

import type { CrudRecord } from '@/shared/crud'
import { Button } from '@/shared/ui/button'
import { useAttributeUnits } from '../hooks/use-attributes'
import type { ProductAttributeField } from '../hooks/use-product-attribute-fields'
import { getTemplateCandidates } from '../utils/attribute-template'
import type { AttributeDraftMap } from '../utils/product-attribute-draft'
import { AttributeTemplateSaveDialog } from './attribute-template-save-dialog'

interface AttributeTemplateBarProps {
  control: Control<CrudRecord>
  fields: ProductAttributeField[]
  drafts: AttributeDraftMap
}

/** Nút *Lưu thành mẫu* ở đầu khối Thuộc tính (duoc-CR-890). */
export function AttributeTemplateBar({ control, fields, drafts }: AttributeTemplateBarProps) {
  const [isSaving, setSaving] = useState(false)
  const itemRole = Number(useWatch({ control, name: 'item_role' })) || 0
  const groupName = String(useWatch({ control, name: 'item_group' }) ?? '')
  const productName = String(useWatch({ control, name: 'name' }) ?? '')
  const { data: units = [] } = useAttributeUnits()
  const candidates = getTemplateCandidates(fields, drafts, units)


  return (
    <div className="flex flex-wrap items-center gap-2">
      {candidates.length > 0 && <Button type="button" variant="ghost" size="sm" onClick={() => setSaving(true)}><BookmarkPlus aria-hidden />Lưu thành mẫu</Button>}
      {isSaving && (
        <AttributeTemplateSaveDialog suggestedName={productName} itemRole={itemRole} itemGroup={groupName} candidates={candidates} onClose={() => setSaving(false)} />
      )}
    </div>
  )
}
