import { ATTRIBUTE_DATA_TYPE_CODE } from '@/shared/constants/statuses'
import type { AttributeValue, TypeAttribute } from '../types/item-master'

/** Chữ hiển thị của một giá trị thuộc tính: ô chọn đổi id giá trị chọn ra nhãn, có / không ra chữ. */
export function describeAttributeValue(field: TypeAttribute, value: AttributeValue | undefined): string {
  if (value === null || value === undefined || value === '') return ''
  if (field.data_type === ATTRIBUTE_DATA_TYPE_CODE.SELECT) {
    return field.options.find((o) => o.id === Number(value))?.value ?? `#${value}`
  }
  if (field.data_type === ATTRIBUTE_DATA_TYPE_CODE.BOOL) return value === true ? 'Có' : 'Không'
  return String(value)
}
