import { ATTRIBUTE_DATA_TYPE_CODE } from '@/shared/constants/statuses'
import type { Attribute } from '../types/attribute'
import type { Unit } from '../types/unit'
import { isEmptyDraft, type AttributeDraftMap } from './product-attribute-draft'

interface NameSource {
  itemGroup: string
  attributes: readonly Attribute[]
  drafts: AttributeDraftMap
  units: readonly Unit[]
  brandName?: string
}

/** Dưới ngần này thông tin thì chưa gợi ý: *Chai đỏ* chưa đủ thành một cái tên. */
const MIN_PARTS = 2

/** Tên lựa chọn cũ hay kèm tên loại hàng (*Chai HDPE*, *Nhựa PET*, *Màu đỏ*); bỏ đi để tên ghép không lặp *Chai Chai HDPE*. */
const LEADING_NOUN = /^(chai|nắp|nhựa|thùng|màu)\s+/i

const formatNumber = (value: number) => String(Number(value.toFixed(3)))

/** Đọc giá trị vừa nhập theo mã thuộc tính, dưới dạng chữ dùng được trong tên. */
function buildReader({ attributes, drafts, units }: NameSource) {
  const byCode = new Map(attributes.map((a) => [a.code, a]))
  const find = (code: string) => {
    const attribute = byCode.get(code)
    const draft = attribute && drafts[attribute.id]
    return attribute && draft && !isEmptyDraft(draft) ? { attribute, draft } : null
  }
  const getOption = (code: string): string => {
    const found = find(code)
    if (!found || found.attribute.data_type !== ATTRIBUTE_DATA_TYPE_CODE.CHOICE || !('optionId' in found.draft)) return ''
    const { optionId } = found.draft
    return (found.attribute.options.find((o) => o.id === optionId)?.label ?? '').trim().replace(LEADING_NOUN, '')
  }
  const getUnit = (id: number | null) => units.find((u) => u.id === id)
  /** Số giữ đơn vị người nhập đã chọn: *500ml*, *1 lít*, *4.3g*. */
  const getQuantity = (code: string): string => {
    const found = find(code)
    if (!found || !('number' in found.draft)) return ''
    const unit = (getUnit(found.draft.unitId ?? found.attribute.unit_id)?.name ?? found.attribute.unit_name).toLowerCase()
    const short = unit === 'gram' ? 'g' : unit
    return `${formatNumber(found.draft.number)}${short.length > 2 ? ' ' : ''}${short}`
  }
  /** Kích thước ghi theo cm như sổ đang dùng, nhập mm hay m cũng đổi về cm. */
  const getCentimeters = (code: string): string => {
    const found = find(code)
    if (!found || !('number' in found.draft)) return ''
    const from = Number(getUnit(found.draft.unitId ?? found.attribute.unit_id)?.factor_to_base)
    const cm = Number(units.find((u) => u.name.toLowerCase() === 'cm')?.factor_to_base)
    return from > 0 && cm > 0 ? formatNumber((found.draft.number * from) / cm) : ''
  }
  const getCount = (code: string): string => {
    const found = find(code)
    return found && 'number' in found.draft ? formatNumber(found.draft.number) : ''
  }
  return { getOption, getQuantity, getCentimeters, getCount }
}

const wrap = (prefix: string, text: string, suffix = '') => (text ? `${prefix}${text}${suffix}` : '')

/**
 * Tên nội bộ ghép theo mẫu của từng loại hàng (SX-SP-11, tài liệu 11 mục 4.1): *Chai HDPE tròn cổ 43 500ml (72g) trắng*. Mới có mẫu cho
 * chai, nắp, thùng; loại khác hoặc chưa đủ thông tin thì trả chuỗi rỗng.
 */
export function buildProductName(source: NameSource): string {
  const read = buildReader(source)
  const group = source.itemGroup.trim().toLowerCase()
  const color = read.getOption('mau_sac').toLowerCase()
  let head = ''
  let parts: string[] = []
  if (/^chai(\s|$)/.test(group)) {
    head = 'Chai'
    parts = [read.getOption('chat_lieu'), read.getOption('hinh_dang').toLowerCase(), wrap('cổ ', read.getOption('co_chai')), read.getQuantity('dung_tich'), wrap('(', read.getQuantity('trong_luong'), ')'), color]
  } else if (/^nắp(\s|$)/.test(group)) {
    head = 'Nắp'
    parts = [read.getOption('chat_lieu'), wrap('cổ ', read.getOption('co_chai')), wrap('(', read.getQuantity('trong_luong'), ')'), color]
  } else if (/^thùng(\s|$)/.test(group)) {
    const sizes = ['dai', 'rong', 'cao'].map(read.getCentimeters)
    head = `Thùng ${source.brandName?.trim() || 'dùng chung'}`
    parts = [wrap('chai ', read.getQuantity('dung_tich')), wrap('x ', read.getCount('so_chai_mot_thung'), ' chai'), sizes.every(Boolean) ? `(${sizes.join('x')}cm)` : '', color]
  }
  const filled = parts.filter(Boolean)
  return filled.length >= MIN_PARTS ? [head, ...filled].join(' ') : ''
}
