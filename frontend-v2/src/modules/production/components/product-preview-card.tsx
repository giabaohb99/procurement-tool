import { ChevronRight } from 'lucide-react'
import { Link } from 'react-router-dom'

import { appRoutes } from '@/shared/constants/app-routes'
import { useCrudList } from '@/shared/crud/use-crud'
import { Card } from '@/shared/ui/card'
import type { Product } from '../types/product'
import { ALL_ITEM_ROLES } from '../utils/item-roles'

/** Số sản phẩm bày sẵn; phần còn lại xem ở màn Sản phẩm đã lọc sẵn. */
const PREVIEW_SIZE = 6

interface ProductPreviewCardProps {
  title: string
  emptyText: string
  /** Khóa lọc của `/api/products`, cũng là khóa trên URL màn Sản phẩm. */
  filterKey: 'item_group_id' | 'brand_id'
  filterValue: number
}

/** Vài sản phẩm thuộc một dòng danh mục (phân loại, thương hiệu), kèm lối sang danh sách đầy đủ. Chỉ dựng khi người xem có `product.read`. */
export function ProductPreviewCard({ title, emptyText, filterKey, filterValue }: ProductPreviewCardProps) {
  const { data, isLoading } = useCrudList<Product>('/api/products', { [filterKey]: filterValue, item_role: ALL_ITEM_ROLES, page_size: PREVIEW_SIZE })
  const total = data?.total ?? 0
  return (
    <Card className="gap-0 overflow-hidden p-0">
      <h2 className="flex items-baseline justify-between gap-3 px-3 pt-3 pb-2 text-sm font-semibold sm:px-5 sm:pt-4">
        {title}
        {data && <span className="font-normal text-muted-foreground tabular-nums">{total.toLocaleString('vi-VN')}</span>}
      </h2>
      {!isLoading && data && total === 0 && <p className="border-t px-3 py-3 text-sm text-muted-foreground sm:px-5">{emptyText}</p>}
      <ul className="divide-y border-t empty:hidden">
        {(data?.items ?? []).map((p) => (
          <li key={p.id}>
            <Link to={appRoutes.production.productDetail(p.id)} className="flex items-center gap-3 px-3 py-2 hover:bg-muted/50 sm:px-5">
              <span className="min-w-0 flex-1">
                <span className="line-clamp-2 text-sm font-medium break-words">{p.name}</span>
                <span className="block truncate text-xs text-muted-foreground">{p.code}</span>
              </span>
              <ChevronRight className="size-4 shrink-0 text-muted-foreground" aria-hidden />
            </Link>
          </li>
        ))}
      </ul>
      {total > PREVIEW_SIZE && (
        <Link to={`${appRoutes.production.products}?${filterKey}=${filterValue}`} className="block border-t px-3 py-2.5 text-center text-sm font-medium text-primary hover:bg-muted/50 sm:px-5">
          Xem tất cả
        </Link>
      )}
    </Card>
  )
}
