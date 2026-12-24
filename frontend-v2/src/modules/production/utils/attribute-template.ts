import { ATTRIBUTE_DATA_TYPE_CODE } from '@/shared/constants/statuses'
import { stripDiacritics } from '@/shared/utils/vn-text'
import type { AttributeTemplate } from '../api/attribute-template-api'
import type { ProductAttributeField } from '../hooks/use-product-attribute-fields'
import type { Attribute, ProductAttributePatchItem } from '../types/attribute'
import type { Unit } from '../types/unit'
import { isEmptyDraft, toAttributeDraft, toPatchItem, type AttributeDraft, type AttributeDraftMap } from './product-attribute-draft'

/** Trần độ dài tên mẫu ở máy chủ. */
export const MAX_TEMPLATE_NAME = 100

/** Hai tên khác nhau chỉ ở dấu, hoa thường hay khoảng trắng là một, đúng luật máy chủ. */
export const toTemplateNameKey = (name: string) => stripDiacritics(name.trim().replace(/\s+/g, ' '))

function getDraftLabel(attribute: Attribute | undefined, draft: AttributeDraft, units: readonly Unit[]): string {
  if (!attribute) return ''
  if ('optionId' in draft) return attribute.options.find((o) => o.id === draft.optionId)?.label ?? ''
  if ('number' in draft) {
    const unit = units.find((u) => u.id === (draft.unitId ?? attribute.unit_id))?.name ?? attribute.unit_name
    return `${draft.number.toLocaleString('vi-VN', { maximumFractionDigits: 3 })} ${unit}`.trim()
  }
  if ('text' in draft) return draft.text.trim()
  return draft.flag === null ? '' : draft.flag ? 'Có' : 'Không'
}

function toDraft(attribute: Attribute, item: ProductAttributePatchItem): AttributeDraft {
  const { value } = item
  switch (attribute.data_type) {
    case ATTRIBUTE_DATA_TYPE_CODE.CHOICE:
      return { optionId: attribute.options.find((o) => o.id === item.option_id && o.is_active)?.id ?? null }
    case ATTRIBUTE_DATA_TYPE_CODE.BOOLEAN:
      return { flag: typeof value === 'boolean' ? value : null }
    case ATTRIBUTE_DATA_TYPE_CODE.NUMBER:
      return { number: typeof value === 'number' ? value : 0, unitId: item.unit_id ?? attribute.unit_id }
    default:
      return { text: typeof value === 'string' ? value : '' }
  }
}

/** Giá trị các ô khi điền theo mẫu. Thuộc tính đã ngưng hay đã xóa thì bỏ; lựa chọn không còn dùng thì ô hiện ra để trống. */
export function toTemplateDrafts(template: Pick<AttributeTemplate, 'items'>, attributes: readonly Attribute[]): AttributeDraftMap {
  const drafts: AttributeDraftMap = {}
  for (const item of template.items) {
    const attribute = attributes.find((a) => a.id === item.attribute_id && a.is_active)
    if (attribute) drafts[attribute.id] = toDraft(attribute, item)
  }
  return drafts
}

/** Mẫu điền gì, một dòng chữ: *HDPE, Tròn, 500 ML, Cổ chai 43*. Con số trơn hay *Có / Không* thì kèm tên ô mới hiểu được. */
export function getTemplateSummary(template: Pick<AttributeTemplate, 'items'>, attributes: readonly Attribute[], units: readonly Unit[]): string {
  const drafts = toTemplateDrafts(template, attributes)
  const shown = template.items.flatMap(({ attribute_id: id }) => {
    const attribute = attributes.find((a) => a.id === id)
    const draft = drafts[id]
    return attribute && draft ? [{ name: attribute.name, text: isEmptyDraft(draft) ? '' : getDraftLabel(attribute, draft, units) }] : []
  })
  const filled = shown.filter((s) => s.text).map((s) => (/^([\d.,]+|Có|Không)$/.test(s.text) ? `${s.name} ${s.text}` : s.text))
  return filled.length > 0 ? filled.join(', ') : `Các ô: ${shown.map((s) => s.name).join(', ')}`
}

export interface TemplateCandidate {
  attribute: Attribute
  item: ProductAttributePatchItem
  /** Giá trị dạng chữ; rỗng là ô để trống. */
  text: string
}

/** Các ô đang có trên biểu mẫu mà mẫu giữ được: ô đã điền, và ô người dùng tự thêm còn để trống. */
export function getTemplateCandidates(fields: readonly ProductAttributeField[], drafts: AttributeDraftMap, units: readonly Unit[]): TemplateCandidate[] {
  return fields.flatMap(({ attribute, value, added }) => {
    if (!attribute.is_active) return []
    const draft = drafts[attribute.id] ?? toAttributeDraft(attribute, value)
    const isStopped = 'optionId' in draft && !attribute.options.some((o) => o.id === draft.optionId && o.is_active)
    if (isEmptyDraft(draft) || isStopped) return added ? [{ attribute, item: { attribute_id: attribute.id }, text: '' }] : []
    return [{ attribute, item: toPatchItem(attribute.id, draft), text: getDraftLabel(attribute, draft, units) }]
  })
}

/** Nội dung mẫu khi SỬA ở màn quản lý: ô có giá trị, và ô bày ra để trống cho người dùng tự điền. */
export function toTemplateItems(fields: readonly ProductAttributeField[], drafts: AttributeDraftMap): ProductAttributePatchItem[] {
  return fields.flatMap(({ attribute }) => {
    const draft = drafts[attribute.id]
    if (draft === undefined) return []
    return [isEmptyDraft(draft) ? { attribute_id: attribute.id } : toPatchItem(attribute.id, draft)]
  })
}
