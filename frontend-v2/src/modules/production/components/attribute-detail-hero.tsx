import { SlidersHorizontal } from 'lucide-react'

import { Card } from '@/shared/ui/card'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import type { AttributeDetail } from '../types/attribute'
import { getAttributeTypeText } from '../utils/attribute-display'
import { ActiveStateBadge } from './active-state-badge'

/** Đầu trang một thuộc tính (duoc-CR-886): tên, kiểu, số mã đang dùng, trạng thái. */
export function AttributeDetailHero({ attribute }: { attribute: AttributeDetail }) {
  return (
    <Card className="gap-3 p-3 sm:p-5">
      <div className="flex items-start gap-3">
        <span className={cn('flex size-12 shrink-0 items-center justify-center rounded-xl', TONE_CLASS.progress)}>
          <SlidersHorizontal className="size-6" aria-hidden />
        </span>
        <div className="min-w-0 flex-1">
          <div className="flex items-start justify-between gap-3">
            <h1 className="min-w-0 text-xl leading-tight font-semibold break-words text-navy">{attribute.name}</h1>
            <span className="shrink-0"><ActiveStateBadge active={attribute.is_active} /></span>
          </div>
          <p className="mt-0.5 text-sm text-muted-foreground">
            {getAttributeTypeText(attribute)} · {attribute.product_count > 0 ? `${attribute.product_count.toLocaleString('vi-VN')} mã đang dùng` : 'Chưa mã nào dùng'}
          </p>
        </div>
      </div>
    </Card>
  )
}
