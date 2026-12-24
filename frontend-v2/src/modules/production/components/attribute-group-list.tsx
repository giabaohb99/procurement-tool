import { useState } from 'react'
import { Link } from 'react-router-dom'

import { usePermission } from '@/core/authorization/use-permission'
import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { Card } from '@/shared/ui/card'
import type { AttributeDetail } from '../types/attribute'
import { AttributeGroupDialog } from './attribute-group-dialog'

/** Tab *Phân loại* của trang một thuộc tính (duoc-CR-886): mã thuộc các phân loại này có sẵn ô để nhập. */
export function AttributeGroupList({ attribute }: { attribute: AttributeDetail }) {
  const { can } = usePermission()
  const canPick = can('product', 'approve') && can('item_group', 'read') && attribute.is_active
  const [open, setOpen] = useState(false)

  return (
    <Card className="gap-4 p-4 max-md:gap-3 max-md:p-3">
      <div className="flex items-center justify-between gap-3">
        <p className="text-sm text-muted-foreground">
          {attribute.groups.length > 0 ? `Mã thuộc các phân loại dưới đây có sẵn ô ${attribute.name} để nhập.` : 'Chưa gắn phân loại nào, nên chưa mã nào có sẵn ô này.'}
        </p>
        {canPick && <Button type="button" size="sm" className="shrink-0" onClick={() => setOpen(true)}>Chọn phân loại</Button>}
      </div>
      {attribute.groups.length > 0 && (
        <ul className="grid gap-2 md:grid-cols-2 xl:grid-cols-3">
          {attribute.groups.map((group) => (
            <li key={group.id}>
              <Link to={appRoutes.production.itemGroupDetail(group.id)} className="flex min-h-10 items-center rounded-lg border px-3 py-2 text-sm font-medium break-words transition-colors hover:border-primary/40 hover:bg-muted/40">
                {group.name}
              </Link>
            </li>
          ))}
        </ul>
      )}
      {open && <AttributeGroupDialog attribute={attribute} onClose={() => setOpen(false)} />}
    </Card>
  )
}
