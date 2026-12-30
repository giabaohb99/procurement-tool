import { useQueryClient } from '@tanstack/react-query'
import { useEffect, useRef } from 'react'

import { usePermission } from '@/core/authorization/use-permission'
import { DocumentAttachmentsCard } from '@/modules/procurement/components/document-attachments-card'
import { usePurchaseRequestAttachments } from '@/modules/procurement/hooks/use-purchase-request-support'
import { queryKeys } from '@/shared/constants/query-keys'
import type { Product } from '../types/product'
import { ProductDesignStatusControl } from './product-design-status-control'

/**
 * Phần *Tệp đính kèm* của trang mã (duoc-CR-824, đợt 3b): hai nhóm tệp độc lập, cùng khối tệp dùng chung của Thu mua.
 * - `product_artwork`: file in, bản duyệt mẫu. - `product_certificate`: giấy chứng nhận, công bố, kiểm nghiệm.
 * Cả hai nhận tài liệu lẫn ảnh, tối đa 50 MB một tệp (`FILE_POLICY` ở `file_registry.py`), gác theo khóa `product_file`: xem cần
 * `product_file.read`, tải lên và xóa cần `product_file.write` hoặc `create`. Phần chỉ dựng khi mở thẻ nên danh sách tệp không nạp trước.
 */
export function ProductFilesTab({ product, formDirty = false }: { product: Product; formDirty?: boolean }) {
  const productId = product.id
  const { can } = usePermission()
  const canManage = can('product_file', 'write') || can('product_file', 'create')
  const queryClient = useQueryClient()
  const { data: artwork } = usePurchaseRequestAttachments('product_artwork', productId)
  const { data: certificates } = usePurchaseRequestAttachments('product_certificate', productId)

  //  Vừa tải lên hay xóa tệp thì số trên tiêu đề thẻ phải đổi theo; hook tệp dùng chung không biết tới số tóm tắt đó.
  const count = artwork && certificates ? artwork.length + certificates.length : null
  const lastCount = useRef<number | null>(null)
  useEffect(() => {
    if (count === null) return
    if (lastCount.current !== null && lastCount.current !== count) {
      void queryClient.invalidateQueries({ queryKey: queryKeys.production.productSectionSummary(productId) })
    }
    lastCount.current = count
  }, [count, productId, queryClient])

  return (
    <div className="space-y-5 divide-y [&>*+*]:pt-5">
      <div className="space-y-3">
        <ProductDesignStatusControl product={product} formDirty={formDirty} />
        <DocumentAttachmentsCard bare entity="product_artwork" defaultDocType="product_design" entityId={productId} canManage={canManage} title="Tệp thiết kế (file in, bản duyệt mẫu)" />
      </div>
      <DocumentAttachmentsCard bare entity="product_certificate" defaultDocType="product_certification" entityId={productId} canManage={canManage} title="Tệp chứng nhận" />
    </div>
  )
}
