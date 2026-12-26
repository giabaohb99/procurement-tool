import { Download, Loader2, Printer } from 'lucide-react'
import { useState } from 'react'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { Button } from '@/shared/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '@/shared/ui/dialog'
import { Skeleton } from '@/shared/ui/skeleton'
import { downloadOrderPrint } from '../api/production-order-api'
import { useOrderPrintPreview } from '../hooks/use-production-orders'
import { MockApiError } from '../mock/mock-util'
import type { OrderPrintPreview } from '../types/production-order'

/** Khi in từ hộp xem trước: chỉ tờ đơn hiện ra, trang chi tiết phía sau và khung hộp ẩn. Khổ ngang như tệp Excel. */
const PRINT_ONLY_SHEET = `
@media print {
  @page { size: A4 landscape; margin: 10mm; }
  body * { visibility: hidden !important; }
  .order-print-sheet, .order-print-sheet * { visibility: visible !important; }
  .order-print-sheet { position: absolute; left: 0; top: 0; width: 100%; }
}`

/** Khóa đã đưa lên dòng Số · Ngày và Kính gửi thì không lặp ở danh sách dưới. */
const SHOWN_KEYS = new Set(['so_don', 'ngay_gui', 'ngay_don', 'noi_gia_cong'])

function headerValue(data: OrderPrintPreview, key: string): string {
  return data.header.find((item) => item.key === key)?.value ?? ''
}

function otherHeader(data: OrderPrintPreview) {
  return data.header.filter((item) => !SHOWN_KEYS.has(item.key) && item.value)
}

interface OrderPrintDialogProps {
  orderId: number
  orderCode: string
  open: boolean
  onOpenChange: (open: boolean) => void
}

/**
 * M11 nút *In* (bản cơ bản, thiết kế mẫu in mục 9): hộp xem trước đọc `print-preview` của máy chủ (tên mẫu, dải BẢN
 * NHÁP, đầu đơn, bảng theo cột mẫu, hàng tổng, hai ô ký). Màn chỉ hiện đúng chuỗi máy chủ trả, không tự tính. Chân hộp:
 * *Tải tệp Excel* (đường in của máy chủ) và *In* (in khung xem trước). Mẫu riêng theo nơi gia công để đợt sau.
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
        <DialogHeader className="print:hidden">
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
          <div className="order-print-sheet space-y-3 text-sm" data-testid="order-print-sheet">
            <style>{PRINT_ONLY_SHEET}</style>
            {data.banner && (
              <p className="rounded-md border border-amber-400 bg-amber-50 py-1 text-center font-semibold text-amber-900">
                {data.banner}
              </p>
            )}
            {/*  Đầu tờ như bản mẫu: tiêu đề, Số · Ngày, Kính gửi; các khóa đầu đơn còn lại máy chủ trả thì liệt kê dưới. */}
            <h2 className="text-center text-base font-bold uppercase">Đơn đặt hàng gia công</h2>
            <p className="text-center text-muted-foreground">
              Số: {headerValue(data, 'so_don') || orderCode}
              {(headerValue(data, 'ngay_gui') || headerValue(data, 'ngay_don')) &&
                ` · Ngày: ${headerValue(data, 'ngay_gui') || headerValue(data, 'ngay_don')}`}
            </p>
            {headerValue(data, 'noi_gia_cong') && (
              <p>
                Kính gửi: <span className="font-semibold">{headerValue(data, 'noi_gia_cong')}</span>
              </p>
            )}
            {otherHeader(data).length > 0 && (
              <dl className="grid gap-x-6 gap-y-1 sm:grid-cols-2">
                {otherHeader(data).map((item) => (
                  <div key={item.key} className="flex gap-2">
                    <dt className="text-muted-foreground">{item.label}:</dt>
                    <dd className="font-medium">{item.value}</dd>
                  </div>
                ))}
              </dl>
            )}
            <div className="overflow-x-auto">
              <table className="w-full border-collapse text-xs">
                <thead>
                  <tr>
                    {data.columns.map((column) => (
                      <th key={column.key} className="border px-2 py-1 text-left font-semibold">
                        {column.label}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {data.rows.map((row, index) => (
                    <tr key={index}>
                      {data.columns.map((column) => (
                        <td key={column.key} className="border px-2 py-1 align-top whitespace-pre-line">
                          {row[column.key] ?? ''}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
                <tfoot>
                  <tr>
                    <td colSpan={data.columns.length} className="border px-2 py-1 text-right font-semibold">
                      Tổng: {data.totals.so_thung && `${data.totals.so_thung} thùng · `}
                      {data.totals.so_thanh_pham} thành phẩm
                    </td>
                  </tr>
                </tfoot>
              </table>
            </div>
            <div className="grid grid-cols-2 gap-6 pt-6 text-center">
              <div>
                Bên đặt hàng
                <p className="text-xs text-muted-foreground">(ký, ghi rõ họ tên)</p>
              </div>
              <div>
                Nơi gia công xác nhận
                <p className="text-xs text-muted-foreground">(ký, ghi rõ họ tên)</p>
              </div>
            </div>
          </div>
        )}

        <DialogFooter className="print:hidden">
          <Button type="button" variant="outline" disabled={!data || downloading} onClick={() => void download()}>
            {downloading ? <Loader2 className="size-4 animate-spin" /> : <Download className="size-4" />}
            Tải tệp Excel
          </Button>
          <Button type="button" disabled={!data} onClick={() => window.print()}>
            <Printer className="size-4" />
            In
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  )
}
