import { ChevronRight, Tag } from 'lucide-react'

import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import type { ProductBrand } from '../types/product-brand'
import { ActiveStateBadge } from './active-state-badge'

/** Một thương hiệu hàng hóa ở khổ điện thoại (duoc-CR-915). Mã chỉ hiện khi khác tên; nhãn trạng thái chỉ hiện khi đã ngừng. */
export function ProductBrandListCard({ brand }: { brand: ProductBrand }) {
  const detail = [brand.name && brand.code !== brand.name && brand.code, brand.order_dept_code && `Bộ phận đặt hàng: ${brand.order_dept_code}`]
    .filter(Boolean)
    .join(' · ')
  return (
    <div className="flex items-center gap-3">
      <span className={cn('flex size-9 shrink-0 items-center justify-center rounded-lg', TONE_CLASS.progress)}>
        <Tag className="size-4" aria-hidden />
      </span>
      <span className="min-w-0 flex-1">
        <span className="block text-[15px] leading-snug font-semibold break-words text-foreground">{brand.name || brand.code}</span>
        {detail && <span className="block text-xs leading-relaxed break-words text-muted-foreground">{detail}</span>}
      </span>
      {!brand.is_active && <ActiveStateBadge active={false} />}
      <ChevronRight className="size-4 shrink-0 text-muted-foreground" aria-hidden />
    </div>
  )
}
