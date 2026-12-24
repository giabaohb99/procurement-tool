import { UserPlus } from 'lucide-react'
import { useState } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { useSiteKeepers } from '../hooks/use-site-keepers'
import type { WarehouseSite } from '../types/warehouse-site'
import { isLegacySubRow } from '../utils/site-keepers'
import { WarehouseKeepersTab } from './warehouse-keepers-tab'

/**
 * Ô *Thủ kho* ở thẻ Thông tin chung của màn Chi tiết kho vật lý (bao-CR-810 phần B; cụm b đổi sang đường theo kho vật lý).
 * Danh sách chỉ đọc, dòng gán cũ còn ở kho con ghi kèm tên kho con; người có `role.write` có nút *Gán thủ kho* mở hộp thoại.
 * Màn chỉ dựng ô này khi người xem có `role.read` (đường thủ kho đòi quyền đó).
 */
export function SiteKeepersField({ site }: { site: Pick<WarehouseSite, 'id' | 'code' | 'name'> }) {
  const { can } = usePermission()
  const canWrite = can('role', 'write')
  const [open, setOpen] = useState(false)
  const { data, isLoading, isError } = useSiteKeepers(site.id)

  let list
  if (isLoading) list = <span className="text-muted-foreground">Đang tải…</span>
  else if (isError) list = <span className="text-muted-foreground">Không tải được danh sách thủ kho.</span>
  else if (!data || data.length === 0) list = <span className="text-muted-foreground">Chưa giao cho thủ kho nào.</span>
  else
    list = (
      <ul aria-label="Thủ kho của kho này" className="space-y-0.5">
        {data.map((keeper) => (
          <li key={keeper.id}>
            {keeper.user_name || `Tài khoản đã xóa (mã ${keeper.user_id})`}
            <span className="text-xs text-muted-foreground"> · {keeper.company_name}</span>
            {isLegacySubRow(keeper, site.id) && (
              <span className="text-xs text-amber-700 dark:text-amber-400">
                {' '}
                · đang gán ở {keeper.warehouse_name ? `ngăn ${keeper.warehouse_name}` : `ngăn đã xóa (mã ${keeper.warehouse_id})`}
              </span>
            )}
          </li>
        ))}
      </ul>
    )

  return (
    <div className="space-y-1.5">
      {list}
      {canWrite && (
        <>
          <Button type="button" variant="outline" size="sm" onClick={() => setOpen(true)}>
            <UserPlus className="size-4" />
            Gán thủ kho
          </Button>
          <Dialog open={open} onOpenChange={setOpen}>
            <DialogContent closeLabel="Đóng" className="sm:max-w-4xl">
              <DialogHeader>
                <DialogTitle>Thủ kho của {site.name}</DialogTitle>
                <DialogDescription>
                  Gán ở kho vật lý là gồm mọi ngăn. Thủ kho được gán thấy đơn mua hàng có hàng về kho này ở màn Nhận hàng
                  theo ĐMH.
                </DialogDescription>
              </DialogHeader>
              <WarehouseKeepersTab warehouse={{ id: site.id, code: site.code }} />
            </DialogContent>
          </Dialog>
        </>
      )}
    </div>
  )
}
