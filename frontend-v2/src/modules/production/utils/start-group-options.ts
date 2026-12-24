import { ITEM_ROLE_CODE } from '@/shared/constants/statuses'
import type { Attribute, AttributeUsage } from '../types/attribute'
import { filterItemGroupOptions } from './item-group-options'
import { sortByNameFit } from './name-fit'

/** Phân loại có sẵn bộ ô, kèm tên các ô để người dùng biết chọn nó thì được khai gì. */
export type StartGroup = { id: number; name: string; attributeNames: string[] }

/** Bán thành phẩm, thành phẩm và phí dịch vụ chưa có phân loại riêng, gợi ý *Chai*, *Nhãn* cho chúng là sai. */
const ROLES_WITHOUT_GROUP = [ITEM_ROLE_CODE.SEMI_FINISHED, ITEM_ROLE_CODE.FINISHED, ITEM_ROLE_CODE.FEE_SERVICE].map(String)

/** Các phân loại đáng bày thành thẻ: hợp loại mã, đã có bộ ô. Hợp với tên hàng đứng trước, rồi mỗi họ (chai, nắp, nhãn, thùng) một loại, để mấy thẻ đầu không toàn một họ. */
export function getStartGroups(usage: readonly AttributeUsage[], attributes: readonly Attribute[], itemRole: unknown, productName: string): StartGroup[] {
  if (ROLES_WITHOUT_GROUP.includes(String(itemRole ?? ''))) return []
  const usageById = new Map(usage.map((u) => [u.attribute_id, u]))
  const groups = new Map<number, StartGroup>()
  for (const attribute of attributes) {
    for (const { id, name } of usageById.get(attribute.id)?.groups ?? []) {
      const group = groups.get(id) ?? { id, name, attributeNames: [] }
      group.attributeNames.push(attribute.name)
      groups.set(id, group)
    }
  }
  const fitting = new Set(filterItemGroupOptions([...groups.values()].map((g) => ({ value: g.name, label: g.name })), itemRole).map((o) => o.label))
  return sortByNameFit([...groups.values()].filter((g) => fitting.has(g.name)).sort((a, b) => a.id - b.id), productName)
}
