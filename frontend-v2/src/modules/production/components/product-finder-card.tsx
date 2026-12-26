import { ChevronRight } from 'lucide-react'

import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import type { Attribute } from '../types/attribute'
import type { ProductFinderRow } from '../types/product-finder'
import { getAttributeValueText } from '../utils/attribute-display'
import { getProductBizTone } from '../utils/product-biz-status'
import { ProductThumbnail } from './product-thumbnail'

/** Một mã ở khổ điện thoại: ảnh, mã, tên, rồi các thuộc tính đã ghi theo thứ tự của phân loại. */
export function ProductFinderCard({ row, attributes }: { row: ProductFinderRow; attributes: readonly Attribute[] }) {
  const facts = attributes.flatMap((a) => {
    const text = getAttributeValueText(row.values[a.id] ?? null)
    return text ? [{ id: a.id, label: a.name, text }] : []
  })
  return (
    <div className="flex items-stretch gap-3">
      <div className="min-w-0 flex-1 space-y-2">
        <div className="flex items-start gap-3">
          <span className="flex size-10 shrink-0 items-center justify-center overflow-hidden rounded-lg bg-muted/60 text-muted-foreground/60">
            <ProductThumbnail product={row} className="size-full" />
          </span>
          <div className="min-w-0 flex-1 space-y-1">
            <div className="flex min-w-0 items-center gap-2">
              <span className="truncate font-mono text-[13px] font-semibold text-primary">{row.code}</span>
              <span className={cn('ml-auto shrink-0 rounded-full px-2 py-px text-[11px] font-medium', TONE_CLASS[getProductBizTone(row)])}>{row.biz_status_label}</span>
            </div>
            <span className="line-clamp-2 text-[15px] leading-snug font-semibold break-words">{row.name}</span>
            {row.brand_name && <span className="block text-xs text-muted-foreground">{row.brand_name}</span>}
          </div>
        </div>
        {facts.length > 0 ? (
          <dl className="grid grid-cols-2 gap-x-3 gap-y-1 rounded-md bg-muted/40 px-2.5 py-2 text-[13px]">
            {facts.map((f) => (
              <div key={f.id} className="flex min-w-0 gap-1.5" title={`${f.label}: ${f.text}`}>
                <dt className="shrink-0 text-muted-foreground">{f.label}</dt>
                <dd className="min-w-0 truncate font-medium">{f.text}</dd>
              </div>
            ))}
          </dl>
        ) : (
          <p className="text-xs text-muted-foreground">Chưa ghi thuộc tính nào.</p>
        )}
      </div>
      <ChevronRight className="size-4 shrink-0 self-center text-muted-foreground" aria-hidden="true" />
    </div>
  )
}
