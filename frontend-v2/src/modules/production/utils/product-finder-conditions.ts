import { ATTRIBUTE_DATA_TYPE_CODE } from '@/shared/constants/statuses'
import type { Attribute } from '../types/attribute'
import type { FinderCondition } from '../types/product-finder'

/** Trần của máy chủ cho một lượt tra. */
export const MAX_FINDER_CONDITIONS = 15
const MAX_NUMBER = 1_000_000_000

const KIND_BY_TYPE: Record<number, FinderCondition['kind'] | undefined> = {
  [ATTRIBUTE_DATA_TYPE_CODE.CHOICE]: 'option_in',
  [ATTRIBUTE_DATA_TYPE_CODE.NUMBER]: 'num_between',
  [ATTRIBUTE_DATA_TYPE_CODE.BOOLEAN]: 'bool',
}

type TypedAttribute = Pick<Attribute, 'id' | 'data_type'>

/** Kiểu chữ tự do chỉ hiện thành cột, không có ô lọc. */
export function isFilterableAttribute(attribute: Pick<Attribute, 'data_type'>): boolean {
  return KIND_BY_TYPE[attribute.data_type] !== undefined
}

const isId = (value: unknown): value is number => Number.isSafeInteger(value) && Number(value) > 0
const toNumber = (value: unknown) => (typeof value === 'number' && value > 0 && value <= MAX_NUMBER ? value : undefined)

function toCondition(item: unknown, kinds: Map<number, FinderCondition['kind'] | undefined>): FinderCondition | null {
  if (typeof item !== 'object' || item === null) return null
  const raw = item as Record<string, unknown>
  const id = raw.attribute_id
  if (!isId(id) || raw.kind !== kinds.get(id)) return null
  if (raw.kind === 'option_in') {
    const ids = Array.isArray(raw.option_ids) ? raw.option_ids.filter(isId) : []
    return ids.length > 0 ? { attribute_id: id, kind: 'option_in', option_ids: ids } : null
  }
  if (raw.kind === 'num_between') {
    return { attribute_id: id, kind: 'num_between', min: toNumber(raw.min), max: toNumber(raw.max), unit_id: isId(raw.unit_id) ? raw.unit_id : undefined }
  }
  return raw.state === 'yes' || raw.state === 'no' || raw.state === 'unset' ? { attribute_id: id, kind: 'bool', state: raw.state } : null
}

/** Đọc điều kiện từ đường dẫn; phần gõ tay sai, thuộc tính lạ hay sai kiểu thì bỏ, khỏi ăn lỗi máy chủ. */
export function readConditions(raw: string | null, attributes: readonly TypedAttribute[]): FinderCondition[] {
  if (!raw) return []
  let data: unknown
  try {
    data = JSON.parse(raw)
  } catch {
    return []
  }
  if (!Array.isArray(data)) return []
  const kinds = new Map(attributes.map((a) => [a.id, KIND_BY_TYPE[a.data_type]]))
  const found = new Map<number, FinderCondition>()
  for (const item of data) {
    const condition = toCondition(item, kinds)
    if (condition) found.set(condition.attribute_id, condition)
  }
  return [...found.values()]
}

/** Khoảng số mới chọn đơn vị mà chưa gõ số thì chưa lọc gì. */
export function isActiveCondition(condition: FinderCondition): boolean {
  return condition.kind !== 'num_between' || condition.min !== undefined || condition.max !== undefined
}

export function replaceCondition(all: readonly FinderCondition[], id: number, next: FinderCondition | null): FinderCondition[] {
  const rest = all.filter((c) => c.attribute_id !== id)
  return next ? [...rest, next] : rest
}

/** Khoảng số có *từ* lớn hơn *đến*. */
export function isReversedRange(condition: FinderCondition | undefined): boolean {
  return condition?.kind === 'num_between' && condition.min !== undefined && condition.max !== undefined && condition.min > condition.max
}

/** Câu nói vì sao chưa tra được; rỗng là tra được. */
export function getConditionError(conditions: readonly FinderCondition[]): string {
  if (conditions.length > MAX_FINDER_CONDITIONS) return `Chỉ lọc được tối đa ${MAX_FINDER_CONDITIONS} thuộc tính một lượt, hãy bỏ bớt.`
  if (conditions.some(isReversedRange)) return 'Có khoảng số đang ghi số từ lớn hơn số đến.'
  return ''
}

export const getSortKey = (attributeId: number) => `attr_${attributeId}`
