import { ATTRIBUTE_DATA_TYPE_CODE } from '@/shared/constants/statuses'
import type { Attribute } from '../types/attribute'
import type { Unit } from '../types/unit'
import { toAttributeDraft } from '../utils/product-attribute-draft'
import { ProductAttributeInput } from './product-attribute-input'

interface AttributeInputPreviewProps {
  name: string
  dataType: number
  tags: readonly string[]
  unitId: number | null
  units: Unit[]
}

/** Xem trước ô sẽ hiện ở trang sản phẩm, vẽ bằng đúng ô nhập thật (duoc-CR-886). Chỉ để nhìn, không bấm được. */
export function AttributeInputPreview({ name, dataType, tags, unitId, units }: AttributeInputPreviewProps) {
  const isChoice = dataType === ATTRIBUTE_DATA_TYPE_CODE.CHOICE
  const attribute: Attribute = {
    id: 0, code: '', name, data_type: dataType, data_type_label: '', unit_id: unitId, unit_name: units.find((u) => u.id === unitId)?.name ?? '',
    is_system: false, sort_order: 0, is_active: true,
    options: isChoice ? tags.map((label, i) => ({ id: i + 1, attribute_id: 0, code: '', label, sort_order: i, is_active: true })) : [],
  }
  return (
    <div className="space-y-1.5 rounded-lg bg-muted/50 p-3">
      <p className="text-xs text-muted-foreground">Ở trang sản phẩm sẽ hiện:</p>
      <div inert aria-hidden className="space-y-1.5">
        <p className="text-sm font-medium break-words">{name}</p>
        <ProductAttributeInput id="attribute-preview" attribute={attribute} draft={toAttributeDraft(attribute, null)} units={units}
          onChange={() => undefined} onCreateOption={async () => false} />
      </div>
    </div>
  )
}
