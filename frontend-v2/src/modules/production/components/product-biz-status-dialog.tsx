import { PRODUCT_BIZ_STATUS, PRODUCT_BIZ_STATUS_CODE } from '@/shared/constants/statuses'
import { PRODUCT_BIZ_STATUS_MEANING } from '../utils/product-biz-status'
import { ProductStatusDialog, type ProductStatusDialogProps } from './product-status-dialog'

type ProductBizStatusDialogProps = Pick<ProductStatusDialogProps, 'subject' | 'current' | 'change' | 'onClose'>

/**
 * Hộp *Đổi trạng thái* sử dụng của một mã (duoc-CR-881) hoặc nhiều mã đã tick (duoc-CR-909), thay công tắc bật / tắt ở biểu mẫu vốn
 * không chọn được *Tạm ngưng*. Rời khỏi *Đang dùng* thì phải ghi lý do.
 */
export function ProductBizStatusDialog(props: ProductBizStatusDialogProps) {
  return (
    <ProductStatusDialog
      title="Đổi trạng thái"
      options={PRODUCT_BIZ_STATUS}
      meaning={PRODUCT_BIZ_STATUS_MEANING}
      requiresNote={(status) => status !== PRODUCT_BIZ_STATUS_CODE.IN_USE}
      {...props}
    />
  )
}
