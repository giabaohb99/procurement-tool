import { usePermission } from '@/core/authorization/use-permission'
import { DocumentAttachmentsCard } from '@/modules/procurement/components/document-attachments-card'

/**
 * Tab *Tệp thiết kế, chứng nhận* của trang mã (duoc-CR-824, đợt 3b): hai thẻ tệp độc lập, cùng thẻ tệp dùng chung của Thu mua.
 * - `product_artwork`: file in, bản duyệt mẫu. - `product_certificate`: giấy chứng nhận, công bố, kiểm nghiệm.
 * Cả hai nhận tài liệu lẫn ảnh, tối đa 50 MB một tệp (`FILE_POLICY` ở `file_registry.py`), gác theo khóa `product`: xem cần
 * `product.read` (người mở được trang mã), tải lên và xóa cần `product.write`. Tab chỉ dựng khi người dùng mở nên danh sách tệp
 * không được nạp trước (Radix hủy mount tab ẩn). Mỗi thẻ tự có tiêu đề, nên không bọc thêm khung để khỏi lồng thẻ trong thẻ.
 */
export function ProductFilesTab({ productId }: { productId: number }) {
  const { can } = usePermission()
  const canManage = can('product', 'write')
  return (
    <div className="space-y-4 max-md:space-y-3">
      <DocumentAttachmentsCard entity="product_artwork" entityId={productId} canManage={canManage} title="Tệp thiết kế (file in, bản duyệt mẫu)" />
      <DocumentAttachmentsCard entity="product_certificate" entityId={productId} canManage={canManage} title="Tệp chứng nhận" />
    </div>
  )
}
