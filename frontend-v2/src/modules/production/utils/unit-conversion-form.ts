import { UNIT_CATEGORY_CODE as C } from '@/shared/constants/statuses'
import type { CrudRecord } from '@/shared/crud'
import type { Unit } from '../types/unit'
import { normalizeDecimal } from './decimal-text'

/** Số lẻ và trần của hệ số quy đổi, khớp cột `factor_to_base` ở máy chủ. */
export const FACTOR_PLACES = 10
const FACTOR_MAX = 10 ** 13

/** Nhóm có đơn vị gốc và hệ số quy đổi (`PHYSICAL_UNIT_CATEGORIES` ở máy chủ). */
const PHYSICAL_CATEGORIES: readonly number[] = [C.MASS, C.VOLUME, C.LENGTH, C.AREA]

export const isPhysicalCategory = (category: unknown) => PHYSICAL_CATEGORIES.includes(Number(category))

/** Câu lỗi của hệ số đã chuẩn hóa, `undefined` khi dùng được. Trống là được: chưa khai hệ số thì đơn vị chưa quy đổi. */
export function getFactorError(value: string | null): string | undefined {
  if (value === null) return undefined
  const factor = Number(value)
  if (!(factor > 0)) return 'Hệ số phải lớn hơn 0'
  return factor > FACTOR_MAX ? 'Hệ số quá lớn' : undefined
}

/**
 * Thân gửi của biểu mẫu đơn vị: đơn vị gốc luôn có hệ số 1, nhóm không quy đổi thì hệ số trống và không là gốc.
 * Đơn vị cũ ở nhóm không quy đổi mà lỡ có hệ số thì KHÔNG gửi hệ số nếu nhóm không đổi: máy chủ chặn đổi hệ số của đơn vị đã
 * có chỗ dùng, gửi kèm là sửa mỗi cái tên cũng bị từ chối.
 */
export function buildUnitPayload(payload: CrudRecord, item?: Unit | null): CrudRecord {
  const category = Number(payload.category ?? C.UNCATEGORIZED)
  const physical = isPhysicalCategory(category)
  const isBase = physical && Boolean(payload.is_base)
  const next: CrudRecord = { ...payload, category, is_base: isBase, must_be_whole: Boolean(payload.must_be_whole) }
  if (isBase) next.factor_to_base = '1'
  else if (physical) next.factor_to_base = normalizeDecimal(payload.factor_to_base as string | number | null | undefined, FACTOR_PLACES)
  else if (item && (item.category ?? C.UNCATEGORIZED) === category) delete next.factor_to_base
  else next.factor_to_base = null
  return next
}
