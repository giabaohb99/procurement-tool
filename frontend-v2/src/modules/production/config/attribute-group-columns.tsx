import type { DataTableColumn } from '@/shared/data-table'
import { stripDiacritics } from '@/shared/utils/vn-text'
import { AttributeNameChips } from '../components/attribute-name-chips'
import type { AttributeGroupRef } from '../types/attribute'
import type { AttributeRow } from './attribute-columns'

/** Một phân loại kèm các ô mà mã thuộc phân loại đó có sẵn. */
export type AttributeGroupRow = AttributeGroupRef & { attributes: { id: number; name: string }[] }

/**
 * Đảo *thuộc tính -> phân loại* thành *phân loại -> thuộc tính* (duoc-CR-886). Phân loại chưa có ô xếp cuối. `groups` trống khi người xem
 * không có `item_group.read`: lúc đó chỉ bày được các phân loại đang gắn.
 */
export function buildAttributeGroupRows(attributes: AttributeRow[], groups: AttributeGroupRef[] | undefined, keyword: string): AttributeGroupRow[] {
  const byId = new Map<number, AttributeGroupRow>((groups ?? []).map((g) => [g.id, { id: g.id, name: g.name, attributes: [] }]))
  for (const attribute of attributes) {
    for (const group of attribute.groups) {
      const row = byId.get(group.id) ?? { ...group, attributes: [] }
      row.attributes.push({ id: attribute.id, name: attribute.name })
      byId.set(group.id, row)
    }
  }
  const needle = stripDiacritics(keyword.trim())
  return [...byId.values()]
    .filter((g) => [g.name, ...g.attributes.map((a) => a.name)].some((text) => stripDiacritics(text).includes(needle)))
    .sort((a, b) => Number(a.attributes.length === 0) - Number(b.attributes.length === 0) || a.name.localeCompare(b.name, 'vi') || a.id - b.id)
}

export const ATTRIBUTE_GROUP_COLUMNS: DataTableColumn<AttributeGroupRow>[] = [
  { key: 'name', header: 'Phân loại', width: 220, hideable: false, wrap: true, cell: (g) => <span className="font-medium">{g.name}</span> },
  { key: 'attributes', header: 'Các ô có sẵn ở mỗi mã', width: 620, wrap: true, cell: (g) => <AttributeNameChips attributes={g.attributes} /> },
]
