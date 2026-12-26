import { Tag } from 'lucide-react'

import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import type { ProductBrand } from '../types/product-brand'
import { ActiveStateBadge } from './active-state-badge'

/** Đầu khung thông tin ở trang một thương hiệu hàng hóa (duoc-CR-915): tên, mã, trạng thái. */
export function ProductBrandDetailHero({ brand }: { brand: ProductBrand }) {
  return (
    <div className="-mx-3 flex items-center gap-3 border-b px-3 pb-3 sm:-mx-5 sm:px-5 sm:pb-4">
      <span className={cn('flex size-12 shrink-0 items-center justify-center rounded-xl', TONE_CLASS.progress)}>
        <Tag className="size-6" aria-hidden />
      </span>
      <div className="min-w-0 flex-1">
        <div className="flex items-center justify-between gap-3">
          <h1 className="min-w-0 text-xl leading-tight font-semibold break-words text-navy">{brand.name || brand.code}</h1>
          <span className="shrink-0"><ActiveStateBadge active={brand.is_active} /></span>
        </div>
        <p className="mt-0.5 text-sm text-muted-foreground">Mã {brand.code}</p>
      </div>
    </div>
  )
}
