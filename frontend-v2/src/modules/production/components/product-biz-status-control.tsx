import { useState } from 'react'
import { toast } from 'sonner'

import { usePermission } from '@/core/authorization/use-permission'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { productStatusApi } from '../api/product-status-api'
import type { Product } from '../types/product'
import { getProductBizLabel, getProductBizStatus, getProductBizTone } from '../utils/product-biz-status'
import { ProductBizStatusDialog } from './product-biz-status-dialog'

/**
 * Nhãn trạng thái ở đầu trang mã kèm nút **Đổi trạng thái** (duoc-CR-881). Thiếu `product.write` thì chỉ có nhãn. Biểu mẫu đang sửa
 * dở thì nhắc lưu trước: đổi trạng thái xong trang nạp lại bản ghi, chữ chưa lưu sẽ mất.
 */
export function ProductBizStatusControl({ product, formDirty = false }: { product: Product; formDirty?: boolean }) {
  const { can } = usePermission()
  const [open, setOpen] = useState(false)
  const openDialog = () => {
    if (formDirty) return void toast.warning('Phần Thông tin đang sửa dở. Bấm Lưu trước rồi hãy đổi trạng thái.')
    setOpen(true)
  }
  return (
    <span className="inline-flex items-center gap-1.5">
      <Badge variant="outline" className={cn('border-transparent', TONE_CLASS[getProductBizTone(product)])}>{getProductBizLabel(product)}</Badge>
      {can('product', 'write') && (
        <Button type="button" variant="link" size="sm" className="h-6 px-0 text-xs" onClick={openDialog}>Đổi trạng thái</Button>
      )}
      {open && (
        <ProductBizStatusDialog
          subject={`Mã ${product.code}`}
          current={getProductBizStatus(product)}
          change={async (status, note) => {
            await productStatusApi.changeBizStatus(product.id, status, note)
            return 'Đã đổi trạng thái'
          }}
          onClose={() => setOpen(false)}
        />
      )}
    </span>
  )
}
