import { ChevronDown, ChevronUp } from 'lucide-react'
import { useState } from 'react'

import { Button } from '@/shared/ui/button'
import { useAttributeUnits } from '../hooks/use-attributes'
import type { Attribute } from '../types/attribute'
import type { FinderCondition } from '../types/product-finder'
import { isFilterableAttribute } from '../utils/product-finder-conditions'
import { ProductFinderConditionField } from './product-finder-condition-field'

interface ProductFinderFiltersProps {
  attributes: readonly Attribute[]
  conditions: readonly FinderCondition[]
  onChange: (attributeId: number, next: FinderCondition | null) => void
  /** Số ô bày sẵn; phần còn lại sau nút *Thêm ô lọc*. Ô đang lọc thì luôn bày. */
  visibleCount: number
}

/** Lưới ô lọc theo thuộc tính của phân loại. */
export function ProductFinderFilters({ attributes, conditions, onChange, visibleCount }: ProductFinderFiltersProps) {
  const [expanded, setExpanded] = useState(false)
  const { data: units = [] } = useAttributeUnits()
  const fields = attributes.filter(isFilterableAttribute)
  const byId = new Map(conditions.map((c) => [c.attribute_id, c]))
  const shown = fields.filter((a, index) => expanded || index < visibleCount || byId.has(a.id))
  const hiddenCount = fields.length - shown.length

  if (fields.length === 0) return <p className="text-sm text-muted-foreground">Phân loại này chưa có thuộc tính nào để lọc.</p>
  return (
    <div className="space-y-2">
      <div className="grid empty:hidden gap-x-3 gap-y-2 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
        {shown.map((a) => (
          <ProductFinderConditionField key={a.id} attribute={a} condition={byId.get(a.id)} units={units} onChange={(next) => onChange(a.id, next)} />
        ))}
      </div>
      {(hiddenCount > 0 || expanded) && fields.length > visibleCount && (
        <Button type="button" variant="ghost" size="sm" className="h-8 gap-1 px-2 text-xs text-muted-foreground" aria-expanded={expanded} onClick={() => setExpanded((v) => !v)}>
          {expanded ? <><ChevronUp className="size-3.5" /> Thu gọn</> : <><ChevronDown className="size-3.5" /> {shown.length === 0 ? `Lọc theo thuộc tính (${hiddenCount})` : `Thêm ${hiddenCount} ô lọc`}</>}
        </Button>
      )}
    </div>
  )
}
