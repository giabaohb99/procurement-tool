import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { ImageIcon } from 'lucide-react'

import { appRoutes } from '@/shared/constants/app-routes'
import { Badge } from '@/shared/ui/badge'
import type { ProductCard } from '../types/product-related'

/** Ảnh nhỏ của một mã; chưa có ảnh thì ô trống có biểu tượng. */
export function ProductThumb({ url }: { url: string | undefined }) {
  return url ? (
    <img
      src={url}
      alt=""
      className="size-11 shrink-0 rounded-md border object-cover"
      loading="lazy"
    />
  ) : (
    <span className="flex size-11 shrink-0 items-center justify-center rounded-md border bg-muted/40">
      <ImageIcon className="size-4 text-muted-foreground" aria-hidden="true" />
    </span>
  )
}

/** Một mã vật tư / thành phẩm: ảnh nhỏ, nhãn vai trò, mã, tên và các thuộc tính đã khai. */
export function ProductCardRow({
  card,
  tag,
  aside,
}: {
  card: ProductCard
  tag: string
  aside?: ReactNode
}) {
  return (
    <li className="flex items-center gap-3 py-2.5 first:pt-0 last:pb-0">
      <ProductThumb url={card.thumbnail_url} />
      <div className="min-w-0 flex-1 space-y-0.5">
        <div className="flex flex-wrap items-center gap-2">
          {tag && (
            <Badge variant="secondary" className="h-5 py-0 text-[11px] leading-none">
              {tag}
            </Badge>
          )}
          {card.product_id > 0 ? (
            <Link
              className="font-medium text-primary underline-offset-4 hover:underline"
              to={appRoutes.production.productDetail(card.product_id)}
            >
              {card.code}
            </Link>
          ) : (
            <span className="font-medium" title="Mã này chưa có trên danh mục sản phẩm">
              {card.code}
            </span>
          )}
          {card.code_type_name && tag !== card.code_type_name && (
            <span className="text-xs text-muted-foreground">{card.code_type_name}</span>
          )}
        </div>
        <p className="truncate text-sm" title={card.name}>
          {card.name || (
            <span className="text-muted-foreground">Chưa có trên danh mục sản phẩm</span>
          )}
        </p>
        {card.specs.length > 0 && (
          <p className="text-xs text-muted-foreground">{card.specs.join(' · ')}</p>
        )}
      </div>
      {aside}
    </li>
  )
}
