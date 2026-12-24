import { ChevronRight } from 'lucide-react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { AuditTimeline } from '@/shared/audit'
import { useAuditLogs } from '@/shared/audit/use-audit-logs'
import { appRoutes } from '@/shared/constants/app-routes'
import { useCrudList } from '@/shared/crud/use-crud'
import { Card } from '@/shared/ui/card'
import type { ItemGroup } from '../types/item-group'
import type { Product } from '../types/product'
import { ALL_ITEM_ROLES } from '../utils/item-roles'
import { ItemGroupAttributeCard } from './item-group-attribute-card'

/** Số sản phẩm bày sẵn; phần còn lại xem ở màn Sản phẩm đã lọc theo phân loại. */
const PREVIEW_SIZE = 6

/** Vài sản phẩm thuộc phân loại, kèm lối sang danh sách đầy đủ. Chỉ dựng khi người xem có `product.read`. */
function ItemGroupProducts({ groupId }: { groupId: number }) {
  const { data, isLoading } = useCrudList<Product>('/api/products', { item_group_id: groupId, item_role: ALL_ITEM_ROLES, page_size: PREVIEW_SIZE })
  const total = data?.total ?? 0
  return (
    <Card className="gap-0 overflow-hidden p-0">
      <h2 className="flex items-baseline justify-between gap-3 px-3 pt-3 pb-2 text-sm font-semibold sm:px-5 sm:pt-4">
        Sản phẩm thuộc phân loại
        {data && <span className="font-normal text-muted-foreground tabular-nums">{total.toLocaleString('vi-VN')}</span>}
      </h2>
      {!isLoading && total === 0 && <p className="border-t px-3 py-3 text-sm text-muted-foreground sm:px-5">Chưa có sản phẩm nào gắn phân loại này.</p>}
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
        <Link to={`${appRoutes.production.products}?item_group_id=${groupId}`} className="block border-t px-3 py-2.5 text-center text-sm font-medium text-primary hover:bg-muted/50 sm:px-5">
          Xem tất cả
        </Link>
      )}
    </Card>
  )
}

/** Cột phải (điện thoại: phần dưới) trang chi tiết phân loại hàng (duoc-CR-869): ô thuộc tính, sản phẩm thuộc phân loại, rồi lịch sử khi đã có thao tác. */
export function ItemGroupDetailRelated({ group }: { group: ItemGroup }) {
  const { can } = usePermission()
  const { data: logs } = useAuditLogs('item_group', group.id)
  return (
    <div className="space-y-4">
      {can('product', 'read') && <ItemGroupAttributeCard group={group} />}
      {can('product', 'read') && <ItemGroupProducts groupId={group.id} />}
      {(logs?.length ?? 0) > 0 && <AuditTimeline dense entity="item_group" entityId={group.id} />}
    </div>
  )
}
