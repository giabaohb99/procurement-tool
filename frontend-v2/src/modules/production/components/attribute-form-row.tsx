import type { ReactNode } from 'react'

import type { ProductAttributeField } from '../hooks/use-product-attribute-fields'
import { groupBySection } from '../utils/attribute-section'

/** Hàng một dòng của khối Thuộc tính (duoc-CR-894): tên bên trái, ô bên phải; chỗ hẹp thì tên nằm trên. Nơi chứa phải là `@container`. */
export function AttributeFormRow({ title, children }: { title: ReactNode; children: ReactNode }) {
  return (
    <div className="grid gap-2 @2xl:grid-cols-[5.5rem_minmax(0,1fr)] @2xl:items-center">
      <div className="text-sm font-medium text-muted-foreground">{title}</div>
      <div className="min-w-0">{children}</div>
    </div>
  )
}

/** Chia ô thành các thẻ xếp dọc theo nhóm đã khai ở màn Thuộc tính sản phẩm (duoc-CR-895), trong mỗi thẻ giữ thứ tự ô. */
export function AttributeFieldCards({ fields, renderField }: { fields: ProductAttributeField[]; renderField: (field: ProductAttributeField) => ReactNode }) {
  return (
    <div className="space-y-3">
      {groupBySection(fields, (f) => f.attribute.section).map((card) => (
        <div key={card.key} role="group" aria-label={card.title} className="grid gap-3 rounded-lg border bg-muted/30 p-4 max-md:p-3 @2xl:grid-cols-[5.5rem_minmax(0,1fr)] @2xl:gap-x-2">
          <h4 className="text-sm font-semibold break-words">{card.title}</h4>
          <div className="grid min-w-0 gap-x-4 gap-y-3 @md:grid-cols-2 @3xl:grid-cols-3">{card.items.map(renderField)}</div>
        </div>
      ))}
    </div>
  )
}
