import { usePermission } from '@/core/authorization/use-permission'
import { AuditTimeline } from '@/shared/audit'
import { useAuditLogs } from '@/shared/audit/use-audit-logs'
import type { ItemGroup } from '../types/item-group'
import { ItemGroupAttributeCard } from './item-group-attribute-card'
import { ProductPreviewCard } from './product-preview-card'

/** Cột phải (điện thoại: phần dưới) trang chi tiết phân loại hàng (duoc-CR-869): ô thuộc tính, sản phẩm thuộc phân loại, rồi lịch sử khi đã có thao tác. */
export function ItemGroupDetailRelated({ group }: { group: ItemGroup }) {
  const { can } = usePermission()
  const { data: logs } = useAuditLogs('item_group', group.id)
  return (
    <div className="space-y-4">
      {can('product', 'read') && <ItemGroupAttributeCard group={group} />}
      {can('product', 'read') && (
        <ProductPreviewCard title="Sản phẩm thuộc phân loại" emptyText="Chưa có sản phẩm nào gắn phân loại này." filterKey="item_group_id" filterValue={group.id} />
      )}
      {(logs?.length ?? 0) > 0 && <AuditTimeline dense entity="item_group" entityId={group.id} />}
    </div>
  )
}
