import { useState } from 'react'
import { toast } from 'sonner'

import { usePermission } from '@/core/authorization/use-permission'
import { PRODUCT_DESIGN_STATUS, PRODUCT_DESIGN_STATUS_CODE } from '@/shared/constants/statuses'
import { Badge } from '@/shared/ui/badge'
import { Button } from '@/shared/ui/button'
import { TONE_CLASS } from '@/shared/ui/status-tone'
import { cn } from '@/shared/utils/cn'
import { productStatusApi } from '../api/product-status-api'
import type { Product } from '../types/product'
import {
  canHaveDesign, getProductDesignLabel, getProductDesignTone, needsDesignStatusNote, PRODUCT_DESIGN_STATUS_MEANING,
} from '../utils/product-design-status'
import { ProductStatusDialog } from './product-status-dialog'

/**
 * Nhãn trạng thái thiết kế kèm nút đổi (duoc-CR-915), nằm trên khối *Tệp thiết kế* của phần Tệp đính kèm (duoc-CR-934). Giá trị *Không áp dụng* không hiện nhãn: phần lớn mã ở giá trị này,
 * hiện ra chỉ thêm rối; người có `product.write` vẫn thấy nút **Đặt trạng thái thiết kế** ở loại mã có thể có thiết kế.
 */
export function ProductDesignStatusControl({ product, formDirty = false }: { product: Product; formDirty?: boolean }) {
  const { can } = usePermission()
  const [open, setOpen] = useState(false)
  const status = product.design_status ?? PRODUCT_DESIGN_STATUS_CODE.NOT_APPLICABLE
  const applies = status !== PRODUCT_DESIGN_STATUS_CODE.NOT_APPLICABLE
  const canChange = can('product', 'write') && (applies || canHaveDesign(product))
  if (!applies && !canChange) return null

  const openDialog = () => {
    if (formDirty) return void toast.warning('Phần Thông tin đang sửa dở. Bấm Lưu trước rồi hãy đổi trạng thái thiết kế.')
    setOpen(true)
  }
  return (
    <span className="inline-flex items-center gap-1.5">
      {applies && (
        <Badge variant="outline" className={cn('border-transparent', TONE_CLASS[getProductDesignTone(status)])}>
          Thiết kế: {getProductDesignLabel(status)}
        </Badge>
      )}
      {canChange && (
        <Button type="button" variant="link" size="sm" className="h-6 px-0 text-xs" onClick={openDialog}>
          {applies ? 'Đổi thiết kế' : 'Đặt trạng thái thiết kế'}
        </Button>
      )}
      {open && (
        <ProductStatusDialog
          title="Đổi trạng thái thiết kế"
          options={PRODUCT_DESIGN_STATUS}
          meaning={PRODUCT_DESIGN_STATUS_MEANING}
          requiresNote={needsDesignStatusNote}
          subject={`Mã ${product.code}`}
          current={status}
          change={async (next, note) => {
            await productStatusApi.changeDesignStatus(product.id, next, note)
            return 'Đã đổi trạng thái thiết kế'
          }}
          onClose={() => setOpen(false)}
        />
      )}
    </span>
  )
}
