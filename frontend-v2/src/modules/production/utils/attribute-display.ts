import { ATTRIBUTE_DATA_TYPE_CODE } from '@/shared/constants/statuses'
import type { Attribute, ProductAttributeValue } from '../types/attribute'

/** Bốn kiểu máy chủ cho tạo, gọi theo việc người nhập sẽ làm, kèm ví dụ. */
export const CREATABLE_ATTRIBUTE_TYPES = [
  { value: ATTRIBUTE_DATA_TYPE_CODE.CHOICE, label: 'Chọn có sẵn', hint: 'Bấm chọn một giá trị có sẵn, như Màu sắc, Chất liệu.' },
  { value: ATTRIBUTE_DATA_TYPE_CODE.NUMBER, label: 'Gõ số', hint: 'Gõ con số, như Dung tích 500 ml, Trọng lượng 72 gram.' },
  { value: ATTRIBUTE_DATA_TYPE_CODE.TEXT, label: 'Gõ chữ', hint: 'Gõ chữ tự do, như Mô tả ngắn.' },
  { value: ATTRIBUTE_DATA_TYPE_CODE.BOOLEAN, label: 'Có / Không', hint: 'Chỉ trả lời Có hoặc Không, như Có in nhãn.' },
] as const

export function isChoiceAttribute(attribute: Pick<Attribute, 'data_type'>): boolean {
  return attribute.data_type === ATTRIBUTE_DATA_TYPE_CODE.CHOICE
}

/** Kiểu kèm đơn vị: *Số (ML)*, *Chọn một*. */
export function getAttributeTypeText(attribute: Pick<Attribute, 'data_type_label' | 'unit_name'>): string {
  return attribute.unit_name ? `${attribute.data_type_label} (${attribute.unit_name})` : attribute.data_type_label
}

/** Vài phân loại đầu rồi *và n nữa*, để ô bảng không dài thêm khi thuộc tính dùng ở nhiều phân loại. */
export function getGroupSummary(groups: readonly { name: string }[], max = 3): string {
  const names = groups.slice(0, max).map((group) => group.name).join(', ')
  return groups.length > max ? `${names} và ${groups.length - max} nữa` : names
}

/** Giá trị đang lưu dưới dạng chữ, cho người chỉ xem. */
export function getAttributeValueText(value: ProductAttributeValue | null): string {
  if (!value) return ''
  if (value.flag !== undefined) return value.flag ? 'Có' : 'Không'
  if (value.option_label !== undefined) return value.option_label
  if (value.text !== undefined) return value.text
  const shown = Number(value.input_number ?? value.number)
  return `${shown.toLocaleString('vi-VN', { maximumFractionDigits: 4 })} ${value.unit_name ?? ''}`.trim()
}

type SampleSource = Pick<Attribute, 'data_type' | 'unit_name' | 'options'> & { top_options: readonly string[] }

/** Vài lựa chọn dùng nhiều nhất (chưa mã nào dùng thì lấy mấy cái đầu) và số lựa chọn còn lại. */
export function getSampleOptions(attribute: SampleSource, max = 5): { names: string[]; rest: number } {
  const all = [...new Set([...attribute.top_options, ...attribute.options.filter((o) => o.is_active).map((o) => o.label)])]
  const names = all.slice(0, max)
  return { names, rest: Math.max(0, attribute.options.length - names.length) }
}

/** Thuộc tính chứa gì, một dòng chữ: *PET, HDPE, Nhôm +35*. */
export function getSampleText(attribute: SampleSource): string {
  if (isChoiceAttribute(attribute)) {
    const { names, rest } = getSampleOptions(attribute, 3)
    if (names.length === 0) return 'Chưa có lựa chọn'
    return rest > 0 ? `${names.join(', ')} +${rest}` : names.join(', ')
  }
  if (attribute.data_type === ATTRIBUTE_DATA_TYPE_CODE.BOOLEAN) return 'Có hoặc Không'
  if (attribute.data_type === ATTRIBUTE_DATA_TYPE_CODE.NUMBER) return attribute.unit_name ? `Gõ số theo ${attribute.unit_name}` : 'Gõ số'
  return 'Gõ chữ'
}
