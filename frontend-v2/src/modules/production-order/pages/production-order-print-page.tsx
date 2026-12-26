import { ArrowLeft, Download, Printer, X } from 'lucide-react'
import { useEffect, useMemo, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { toast } from 'sonner'

import { extractErrorMessage } from '@/core/api'
import { useAuthStore } from '@/core/auth/auth-store'
import { appRoutes } from '@/shared/constants/app-routes'
import { Button } from '@/shared/ui/button'
import { ErrorState } from '@/shared/ui/error-state'
import { Skeleton } from '@/shared/ui/skeleton'
import { formatDateTime } from '@/shared/utils/format-date'
import { downloadOrderPrint } from '../api/production-order-api'
import { OrderPrintSheet } from '../components/order-print-sheet'
import { useOrderPrintPreview } from '../hooks/use-production-orders'
import { MockApiError } from '../mock/mock-util'

//  Khổ ngang như tệp Excel; đầu bảng lặp lại mỗi trang, một dòng không bị cắt đôi giữa hai trang.
const PRINT_STYLES = `
@page { size: A4 landscape; margin: 10mm; }
.order-sheet { font-size: 10pt; color: #111; }
.order-sheet thead { display: table-header-group; }
.order-sheet tfoot { display: table-row-group; }
.order-sheet tr { break-inside: avoid; }
@media print {
  body { background: #fff !important; }
  .order-print-root { background: #fff !important; padding: 0 !important; }
  .order-sheet { box-shadow: none !important; margin: 0 !important; max-width: none !important; padding: 0 !important; }
}`

/**
 * M11 trang in *Đơn đặt hàng gia công*: đứng ngoài khung (nằm trong luồng trang thường nên in được nhiều trang), cổng
 * quyền `production_order.print` ở `print-route-access.ts`. Cùng tờ với hộp xem trước, đọc `print-preview` của máy chủ.
 */
export function ProductionOrderPrintPage() {
  const { id } = useParams()
  const navigate = useNavigate()
  const orderId = /^\d+$/.test(id ?? '') ? Number(id) : 0
  const { data, isLoading, isError } = useOrderPrintPreview(orderId, orderId > 0)
  const user = useAuthStore((s) => s.user)
  const printedAt = useMemo(() => formatDateTime(new Date()), [])
  const [downloading, setDownloading] = useState(false)
  const code = data?.header.find((item) => item.key === 'so_don')?.value ?? ''

  useEffect(() => {
    if (!code) return
    const previous = document.title
    document.title = `${code} - Đơn đặt hàng gia công`
    return () => {
      document.title = previous
    }
  }, [code])

  const download = async () => {
    if (!data || downloading) return
    setDownloading(true)
    try {
      await downloadOrderPrint(orderId, code)
    } catch (error) {
      if (error instanceof MockApiError) toast.error(extractErrorMessage(error))
    } finally {
      setDownloading(false)
    }
  }

  if (orderId > 0 && isLoading) {
    return (
      <main className="min-h-[100dvh] bg-slate-200 p-5">
        <Skeleton className="mx-auto mb-3 h-10 max-w-[297mm]" />
        <Skeleton className="mx-auto h-[180mm] max-w-[297mm] bg-white" />
      </main>
    )
  }
  if (orderId === 0 || isError || !data) {
    return (
      <ErrorState title="Không mở được bản in" description="Đơn có thể đã bị xóa, hoặc bạn không có quyền in đơn này.">
        <Button variant="outline" onClick={() => void navigate(appRoutes.production.orders)}>
          <ArrowLeft /> Về danh sách đơn
        </Button>
      </ErrorState>
    )
  }

  return (
    <main className="order-print-root min-h-[100dvh] bg-slate-200 p-4 text-slate-950 [@media_screen_and_(max-width:767px)]:p-2">
      <style>{PRINT_STYLES}</style>
      <div className="mx-auto mb-3 flex max-w-[297mm] flex-wrap items-center gap-2 print:hidden">
        <Button onClick={() => window.print()}>
          <Printer /> In / Lưu PDF
        </Button>
        <Button variant="outline" disabled={downloading} onClick={() => void download()}>
          <Download /> Tải tệp Excel
        </Button>
        <Button variant="outline" onClick={() => window.close()}>
          <X /> Đóng
        </Button>
      </div>
      <article className="order-sheet mx-auto max-w-[297mm] bg-white p-[10mm] shadow [@media_screen_and_(max-width:767px)]:p-3">
        <OrderPrintSheet data={data} orderCode={code} />
        <p className="mt-6 border-t pt-1 text-[9pt] text-slate-600">
          In lúc {printedAt}
          {user?.full_name ? `, người in: ${user.full_name}` : ''}
        </p>
      </article>
    </main>
  )
}
