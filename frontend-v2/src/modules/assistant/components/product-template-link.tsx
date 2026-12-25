import { Download } from 'lucide-react'
import { useRef } from 'react'
import { toast } from 'sonner'

import { downloadFile, extractErrorMessage } from '@/core/api'
import { usePermission } from '@/core/authorization/use-permission'

/** Tải file Excel mẫu để nhờ Trợ lý tạo nhiều sản phẩm (duoc-CR-905). Chỉ hiện với người được tạo sản phẩm; ẩn trên điện thoại. */
export function ProductTemplateLink() {
  const { can } = usePermission()
  const busy = useRef(false)
  if (!can('product', 'create')) return null

  const handleDownload = async () => {
    if (busy.current) return
    busy.current = true
    try {
      await downloadFile('/api/assistant/product-template', 'mau-tao-san-pham.xlsx')
    } catch (error) {
      toast.error(extractErrorMessage(error))
    } finally {
      busy.current = false
    }
  }

  return (
    <p className="mt-1 text-center text-xs text-muted-foreground max-md:hidden">
      Tạo nhiều sản phẩm:{' '}
      <button
        type="button"
        onClick={() => void handleDownload()}
        className="inline-flex items-center gap-1 text-primary hover:underline"
      >
        <Download className="size-3" />
        tải file Excel mẫu
      </button>
      , điền rồi gửi ở đây
    </p>
  )
}
