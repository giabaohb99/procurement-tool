import { Download, Loader2, Printer } from 'lucide-react'
import { useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Skeleton } from '@/shared/ui/skeleton'
import { downloadOrderPrint } from '../api/production-order-api'
import { useOrderPrintPreview } from '../hooks/use-production-orders'
import { MockApiError } from '../mock/mock-util'
import { headerValue, OrderPrintSheet } from './order-print-sheet'

interface OrderPrintDialogProps {
  orderId: number
  orderCode: string
  open: boolean
  onOpenChange: (open: boolean) => void
}

/**
 * M11 nút *In* (bản cơ bản, thiết kế mẫu in mục 9): hộp xem trước đọc `print-preview` của máy chủ (tên mẫu, dải BẢN
 * NHÁP, đầu đơn, bảng theo cột mẫu, hàng tổng, hai ô ký). Chân hộp: *Tải tệp Excel* (đường in của máy chủ) và *In*.
 * *In* mở trang in riêng ngoài khung (tab mới), vì in từ trong hộp thì lớp phủ cố định cắt mất phần quá một trang.
 */
export function OrderPrintDialog({ orderId, orderCode, open, onOpenChange }: OrderPrintDialogProps) {
  const { data, isLoading, isError } = useOrderPrintPreview(orderId, open)
  const [downloading, setDownloading] = useState(false)

  const download = async () => {
    if (downloading) return
    setDownloading(true)
    try {
      await downloadOrderPrint(orderId, orderCode)
    } catch (error) {
      //  Lỗi máy chủ đã có thông báo tự động; lỗi dữ liệu mẫu phải tự báo.
      if (error instanceof MockApiError) toast.error(extractErrorMessage(error))
    } finally {
      setDownloading(false)
    }
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="sm:max-w-6xl">
        <DialogHeader>
          <DialogTitle>In đơn {orderCode}</DialogTitle>
          <DialogDescription>
            {data
              ? `Mẫu đang dùng${headerValue(data, 'noi_gia_cong') ? ` cho ${headerValue(data, 'noi_gia_cong')}` : ''}: ${data.template_name}.`
              : 'Đang tải bản xem trước...'}
          </DialogDescription>
        </DialogHeader>

        {isLoading ? (
          <Skeleton className="h-64 w-full" />
        ) : isError || !data ? (
          <p className="text-sm text-destructive">Không tải được bản xem trước. Thử lại sau.</p>
        ) : (
          <OrderPrintSheet data={data} orderCode={orderCode} />
        )}

        <DialogFooter>
          <Button type="button" variant="outline" disabled={!data || downloading} onClick={() => void download()}>
            {downloading ? <Loader2 className="size-4 animate-spin" /> : <Download className="size-4" />}
            Tải tệp Excel
          </Button>
          <Button
            type="button"
            disabled={!data}
            onClick={() => window.open(appRoutes.production.orderPrint(orderId), '_blank', 'noopener')}
          >
            <Printer className="size-4" />
            In
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
