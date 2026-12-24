import type { ReactNode } from 'react'

import { ATTRIBUTE_DATA_TYPE_CODE } from '@/shared/constants/statuses'
import { cn } from '@/shared/utils/cn'
import type { ProductAttributeField } from '../hooks/use-product-attribute-fields'

/** Một hàng của khối Thuộc tính (duoc-CR-894): tên hàng bên trái, ô nhập bên phải; chỗ hẹp thì tên nằm trên. Nơi chứa phải là `@container`. */
export function AttributeFormRow({ title, isSingleLine = false, children }: { title: ReactNode; /** Bên phải chỉ một hàng ô không nhãn: canh giữa tên theo ô. */ isSingleLine?: boolean; children: ReactNode }) {
  return (
    <div className={cn('grid gap-2 border-t py-3 first:border-t-0 first:pt-0 last:pb-0 @2xl:grid-cols-[7.5rem_minmax(0,1fr)] @2xl:gap-x-4', isSingleLine && '@2xl:items-center')}>
      <div className="text-sm font-medium text-muted-foreground">{title}</div>
      <div className="min-w-0">{children}</div>
    </div>
  )
}

const MEASURE_TYPES: number[] = [ATTRIBUTE_DATA_TYPE_CODE.NUMBER, ATTRIBUTE_DATA_TYPE_CODE.RANGE]
const isMeasure = ({ attribute }: ProductAttributeField) => MEASURE_TYPES.includes(attribute.data_type)

/** Chia ô thành *Đặc điểm* (chọn, chữ, có / không) và *Số đo* (gõ số), trong mỗi nhóm giữ thứ tự đã khai. */
export function AttributeFieldRows({ fields, renderField }: { fields: ProductAttributeField[]; renderField: (field: ProductAttributeField) => ReactNode }) {
  const rows = [
    { title: 'Đặc điểm', items: fields.filter((f) => !isMeasure(f)) },
    { title: 'Số đo', items: fields.filter(isMeasure) },
  ]
  return rows.filter((row) => row.items.length > 0).map((row) => (
    <AttributeFormRow key={row.title} title={row.title}>
      <div role="group" aria-label={row.title} className="grid gap-x-4 gap-y-3 @md:grid-cols-2 @3xl:grid-cols-3">{row.items.map(renderField)}</div>
    </AttributeFormRow>
  ))
}
